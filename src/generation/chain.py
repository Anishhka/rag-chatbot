from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.history_aware_retriever import create_history_aware_retriever
from langchain_core.runnables import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory

import logging
import json
from datetime import datetime
from src.config import MISTRAL_API_KEY
from src.retrieval.retriever import get_hybrid_retriever

# Setup logging
logging.basicConfig(
    filename='logs/rag_debug.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("RAG")

llm_instance = None

def get_llm():
    global llm_instance
    if llm_instance is None:
        if not MISTRAL_API_KEY:
            raise ValueError("MISTRAL_API_KEY not found in environment variables.")
        llm_instance = ChatMistralAI(
            model="mistral-large-latest",
            mistral_api_key=MISTRAL_API_KEY,
            temperature=0.1,
            max_retries=1
        )
    return llm_instance

store = {}

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

def clear_session_history(session_id: str):
    if session_id in store:
        store[session_id] = ChatMessageHistory()

def verify_faithfulness(question: str, context: str, answer: str) -> dict:
    llm = get_llm()
    verification_prompt = (
        "You are a strict Auditor. Your task is to verify if the provided Answer is 100% supported by the Context.\\n"
        "Rules:\\n"
        "1. If the Answer contains any information NOT found in the Context, output 'FAIL'.\\n"
        "2. If the Answer is fully supported, output 'PASS'.\\n"
        "3. Provide a one-sentence explanation for your decision.\\n\\n"
        "Context: {context}\\n"
        "Question: {question}\\n"
        "Answer: {answer}\\n\\n"
        "Format your response exactly as follows:\\n"
        "VERDICT: [PASS/FAIL]\\n"
        "REASON: [your explanation]"
    )
    
    prompt = ChatPromptTemplate.from_template(verification_prompt)
    chain = prompt | llm
    
    try:
        response = chain.invoke({"context": context, "question": question, "answer": answer})
        text = response.content
        verdict = "PASS" if "VERDICT: PASS" in text.upper() else "FAIL"
        reason = text.split("REASON:")[1].strip() if "REASON:" in text else text
        return {"verdict": verdict, "reason": reason}
    except Exception as e:
        logger.error(f"Verification error: {e}")
        return {"verdict": "ERROR", "reason": str(e)}
def build_rag_chain():
    llm = get_llm()
    retriever = get_hybrid_retriever()
    
    qa_system_prompt = (
        "You must answer using ONLY the provided context.\\n"
        "If the answer is not explicitly stated in the context, respond with:\\n"
        '"The document does not specify this information."\\n'
        "Do not use prior knowledge.\\n"
        "Do not make assumptions.\\n"
        "Do not add explanations not supported by the text.\\n"
        "Keep the answer concise.\\n\\n"
        "Context:\\n{context}"
    )
    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", qa_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    conversational_rag_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )
    
    return conversational_rag_chain

def answer_query(query: str, session_id: str = "default"):
    start_time = datetime.now()
    chain = build_rag_chain()
    
    result = chain.invoke(
        {"input": query},
        config={"configurable": {"session_id": session_id}}
    )
    
    # Extract data for logging/verification
    answer = result.get("answer", "")
    context_docs = result.get("context", [])
    full_context = "\\n---\\n".join([doc.page_content for doc in context_docs])
    
    # Verify Faithfulness
    verification = verify_faithfulness(query, full_context, answer)
    result["verification"] = verification
    
    # Logging
    duration = (datetime.now() - start_time).total_seconds()
    log_entry = {
        "timestamp": start_time.isoformat(),
        "session_id": session_id,
        "query": query,
        "retrieved_chunks_count": len(context_docs),
        "answer": answer,
        "verification_verdict": verification["verdict"],
        "verification_reason": verification["reason"],
        "latency_seconds": duration
    }
    
    logger.info(f"CHAIN_INVOCATION: {json.dumps(log_entry)}")
    
    return result
