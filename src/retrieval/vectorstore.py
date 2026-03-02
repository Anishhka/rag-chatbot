import os
import hashlib
from typing import List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

from src.config import CHROMA_PERSIST_DIR, EMBEDDING_MODEL

_embedding_model = None

def get_embedding_function():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return _embedding_model

_vectorstore = None

def get_or_create_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
        _vectorstore = Chroma(
            collection_name="rag_collection",
            embedding_function=get_embedding_function(),
            persist_directory=CHROMA_PERSIST_DIR
        )
    return _vectorstore

def add_documents(documents: List[Document]):
    if not documents:
        return
        
    vs = get_or_create_vectorstore()
    
    ids = []
    for doc in documents:
        content_hash = hashlib.md5(doc.page_content.encode('utf-8')).hexdigest()
        source = doc.metadata.get("source", "unknown")
        chunk_idx = doc.metadata.get("chunk_index", 0)
        doc_id = f"{source}_{chunk_idx}_{content_hash[:8]}"
        ids.append(doc_id)
        doc.metadata["doc_id"] = doc_id
        
    vs.add_documents(documents, ids=ids)

def clear_vectorstore():
    global _vectorstore
    if _vectorstore is not None:
        try:
            _vectorstore.delete_collection()
        except Exception:
            pass
        _vectorstore = None
    
    import shutil
    try:
        if os.path.exists(CHROMA_PERSIST_DIR):
            shutil.rmtree(CHROMA_PERSIST_DIR)
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
    except Exception as e:
        print(f"Error clearing vector store: {e}")
    
def get_all_documents() -> List[Document]:
    vs = get_or_create_vectorstore()
    try:
        result = vs.get()
        documents = []
        for i in range(len(result['ids'])):
            doc = Document(
                page_content=result['documents'][i],
                metadata=result['metadatas'][i] or {}
            )
            documents.append(doc)
        return documents
    except Exception as e:
        print(f"Error retrieving all documents: {e}")
        return []
