import os
import io
import fitz  # PyMuPDF
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from src.config import CHUNK_SIZE, CHUNK_OVERLAP

def parse_pdf(file_bytes: bytes) -> tuple[str, list[str]]:
    text = ""
    pages_text = []
    
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for i, page in enumerate(doc):
            page_text = page.get_text()
            if not page_text.strip():
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    if i < len(pdf.pages):
                        page_text = pdf.pages[i].extract_text() or ""
            text += page_text + "\n"
            pages_text.append(page_text)
    except Exception as e:
        print(f"Error parsing PDF: {e}")
    
    return text, pages_text

def chunk_text(text: str, filename: str, pages_text: list[str] = None) -> list[Document]:
    from langchain_text_splitters import MarkdownHeaderTextSplitter
    
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]
    markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    
    # Second-stage text splitter matching user requirements:
    # 1. Paragraphs (\n\n)
    # 2. Sentences (. ? !)
    # 3. Words/Characters
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\\n\\n", "\\n", ". ", "? ", "! ", " ", ""],
        keep_separator=True,
        is_separator_regex=False
    )
    
    documents = []
    
    def process_md_docs(md_docs, page_num=None):
        for md_doc in md_docs:
            chunks = text_splitter.split_text(md_doc.page_content)
            for j, chunk in enumerate(chunks):
                doc_metadata = md_doc.metadata.copy()
                
                # Consolidate headers into a structured "section" metadata field
                section_parts = []
                for h in ["Header 1", "Header 2", "Header 3"]:
                    if h in doc_metadata:
                        section_parts.append(doc_metadata[h])
                
                if section_parts:
                    doc_metadata["section"] = " > ".join(section_parts)
                
                # Add base metadata
                doc_metadata.update({
                    "source": filename,
                    "chunk_index": j
                })
                
                if page_num is not None:
                    doc_metadata["page"] = page_num
                    
                documents.append(
                    Document(
                        page_content=chunk,
                        metadata=doc_metadata
                    )
                )

    if pages_text:
        # We maintain page numbers across the chunks
        for i, page_text in enumerate(pages_text):
            if not page_text.strip():
                continue
            
            # 1. Split page by markdown headers first
            md_docs = markdown_splitter.split_text(page_text)
            
            # 2. Extract sections & split by chars/sentences
            process_md_docs(md_docs, page_num=i+1)
    else:
        # Text file without page numbers
        md_docs = markdown_splitter.split_text(text)
        process_md_docs(md_docs)
                
    return documents

def process_file_bytes(file_bytes: bytes, filename: str) -> list[Document]:
    if filename.lower().endswith(".pdf"):
        text, pages_text = parse_pdf(file_bytes)
        return chunk_text(text, filename, pages_text)
    elif filename.lower().endswith(".txt"):
        text = file_bytes.decode("utf-8")
        return chunk_text(text, filename)
    else:
        raise ValueError(f"Unsupported file type: {filename}")
