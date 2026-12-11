import logging
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_mistralai import ChatMistralAI

from core.vector_store import build_vector_store, get_retriever, load_vector_store

load_dotenv()

logger = logging.getLogger(__name__)


def get_llm() -> Optional[ChatMistralAI]:
    """Create a Mistral client when an API key is available."""
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        logger.warning("MISTRAL_API_KEY is not set. RAG chat will use a fallback response.")
        return None

    return ChatMistralAI(model="mistral-small-latest", api_key=api_key, temperature=0.3)


def format_docs(docs) -> str:
    """Join retrieved documents into one context block."""
    return "\n\n".join(doc.page_content for doc in docs)


def build_rag_chain(transcript: str):
    """Build a retrieval chain that answers questions using the transcript."""
    vector_store = build_vector_store(transcript)
    retriever = get_retriever(vector_store, k=4)
    llm = get_llm()

    if llm is None or retriever is None:
        return RunnableLambda(lambda question: "Mistral API key is not configured. Please set MISTRAL_API_KEY in your environment to enable chat." )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are an expert meeting assistant. Answer the user's question based ONLY on the meeting transcript context provided below.

If the answer is not found in the context, say: "I could not find this information in the meeting transcript."

Always be concise and precise. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}""",
            ),
            ("human", "{question}"),
        ]
    )

    return (
        {"context": retriever | RunnableLambda(format_docs), "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )


def load_rag_chain():
    """Load a previously persisted RAG chain from disk."""
    vector_store = load_vector_store()
    retriever = get_retriever(vector_store, k=4)
    llm = get_llm()

    if llm is None or retriever is None:
        return RunnableLambda(lambda question: "No persisted transcript knowledge base was found. Process a transcript first.")

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are an expert meeting assistant. Answer the user's question based ONLY on the meeting transcript context provided below.

If the answer is not found in the context, say: "I could not find this information in the meeting transcript."

Always be concise and precise. If quoting someone, mention it clearly.

Context from meeting transcript:
{context}""",
            ),
            ("human", "{question}"),
        ]
    )

    return (
        {"context": retriever | RunnableLambda(format_docs), "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )


def ask_question(rag_chain, question: str) -> str:
    """Ask a question to the RAG chain and return the answer."""
    if hasattr(rag_chain, "invoke"):
        return rag_chain.invoke(question)
    return str(rag_chain(question))
