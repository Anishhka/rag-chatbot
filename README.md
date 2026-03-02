# Professional RAG Chatbot with Mistral AI

This is a high-performance **Retrieval-Augmented Generation (RAG)** chatbot designed to provide accurate, grounded answers based on uploaded documents (PDF/TXT). It features a structured multi-stage chunking strategy and a secondary verification layer to eliminate hallucinations.

## 🔹 What It Does
The system ingests documents, indexes them into a vector database, and uses a hybrid retrieval mechanism (BM25 + Semantic Search) to find the most relevant context for user queries. It then synthesizes a response using the **Mistral AI** API, ensuring every claim is backed by the source text.

## 🔹 Architecture Overview

```text
User Question
    ↓
Hybrid Retriever (Semantic + BM25)
    ↓
Top-k Context Retrieval
    ↓
LLM Argument Generation (Mistral-Large)
    ↓
Faithfulness Verification (Self-Correction)
    ↓
Final Response + Sources
```

## 🔹 Tech Stack
- **LLM:** Mistral Large Latest (`mistral-large-latest`)
- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`
- **Vector DB:** ChromaDB
- **Retrieval:** Hybrid Ensemble (BM25 + Semantic Search)
- **Chunking:** Markdown-Aware Recursive Splitter
- **Backend:** FastAPI (Python 3.12)
- **Frontend:** Vanilla JS / CSS (Clean UI)

## 🔹 Hallucination Handling
To guarantee trust, the system implements:
1. **Strict Prompting:** The LLM is instructed to answer *only* using context.
2. **Refusal Pattern:** Explicitly responds with *"The document does not specify this information"* for out-of-scope questions.
3. **Verification Layer:** A secondary "Auditor" pass verifies the answer against retrieved chunks before display.
4. **Low Temperature:** Set to `0.1` for maximum determinism and consistency.

## 🔹 Example Queries
| Query | Expected Behavior |
|-------|-------------------|
| "What is the candidate's degree?" | Extracts B.Tech information from PDF. |
| "What is the return period?" | Answers based on Policy document. |
| "What is the capital of France?" | Refuses (Not in context). |

## 🔹 Setup Instructions

### 1. Prerequisite
Ensure you have Python 3.12+ installed.

### 2. Environment Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory:
```text
MISTRAL_API_KEY=your_key_here
```

### 4. Run the Application
```bash
# From project root
export PYTHONPATH=$PYTHONPATH:$(pwd)
python main.py
```
Visit `http://localhost:8000` to start chatting.

---
*Created for secure, grounded document intelligence.*
