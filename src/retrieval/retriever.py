from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from src.retrieval.vectorstore import get_or_create_vectorstore, get_all_documents
from src.config import BM25_WEIGHT, SEMANTIC_WEIGHT, TOP_K

def get_hybrid_retriever():
    vs = get_or_create_vectorstore()
    semantic_retriever = vs.as_retriever(search_kwargs={"k": TOP_K})
    
    all_docs = get_all_documents()
    
    if len(all_docs) > 0:
        bm25_retriever = BM25Retriever.from_documents(all_docs)
        bm25_retriever.k = TOP_K
        
        ensemble_retriever = EnsembleRetriever(
            retrievers=[bm25_retriever, semantic_retriever],
            weights=[BM25_WEIGHT, SEMANTIC_WEIGHT]
        )
        return ensemble_retriever
    else:
        return semantic_retriever
