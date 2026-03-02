import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from pydantic import BaseModel
from typing import List, Optional

from src.retrieval.ingest import process_file_bytes
from src.retrieval.vectorstore import add_documents, clear_vectorstore, get_all_documents
from src.generation.chain import answer_query, clear_session_history

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLIENT_DIR = os.path.join(BASE_DIR, "client")

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(lifespan=lifespan, title="RAG Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"

class VerificationResult(BaseModel):
    verdict: str
    reason: str

class SourceChunk(BaseModel):
    source: str
    page: int
    chunk_index: int
    content: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
    verification: Optional[VerificationResult] = None

@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")
        
    uploaded_docs_metadata = []
    
    for file in files:
        file_bytes = await file.read()
        try:
            chunks = process_file_bytes(file_bytes, file.filename)
            add_documents(chunks)
            uploaded_docs_metadata.append({
                "filename": file.filename,
                "chunks": len(chunks)
            })
        except Exception as e:
            print(f"Failed processing {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to process {file.filename}: {str(e)}")
            
    return {"message": "Files successfully uploaded and processed.", "details": uploaded_docs_metadata}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        result = answer_query(request.query, request.session_id)
        
        sources = []
        for doc in result.get("context", []):
            sources.append(SourceChunk(
                source=doc.metadata.get("source", "unknown"),
                page=doc.metadata.get("page", 0),
                chunk_index=doc.metadata.get("chunk_index", 0),
                content=doc.page_content
            ))
            
        return ChatResponse(
            answer=result["answer"],
            sources=sources,
            verification=result.get("verification")
        )
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def list_documents():
    docs = get_all_documents()
    unique_sources = set()
    for doc in docs:
        unique_sources.add(doc.metadata.get("source", "unknown"))
    return {"documents": list(unique_sources)}

@app.delete("/api/documents/{filename}")
async def delete_document(filename: str):
    raise HTTPException(status_code=501, detail="Deleting specific files is not implemented yet. Use clear all.")

@app.post("/api/clear")
async def clear_all(session_id: str = "default"):
    try:
        clear_vectorstore()
        clear_session_history(session_id)
        return {"message": "Vector store and chat history cleared successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    import requests
    from src.config import OLLAMA_MODEL
    try:
        resp = requests.get("http://localhost:11434/api/tags")
        if resp.status_code == 200:
            models = [m["name"] for m in resp.json().get("models", [])]
            if any(OLLAMA_MODEL in m for m in models):
                return {"status": "ok", "ollama_status": "running", "model_available": True}
            return {"status": "ok", "ollama_status": "running", "model_available": False, "message": f"Model {OLLAMA_MODEL} not found."}
        return {"status": "error", "ollama_status": "unreachable"}
    except Exception as e:
        return {"status": "error", "ollama_status": f"failed: {e}"}

app.mount("/", StaticFiles(directory=CLIENT_DIR, html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, reload_dirs=["src"])
