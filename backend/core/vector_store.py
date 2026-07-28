import logging
import os
from pathlib import Path
from typing import Optional

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_DIR = str(BASE_DIR / "vector_db")
COLLECTION_NAME = "meeting_transcript"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def get_embeddings() -> HuggingFaceEmbeddings:
    """Create the embedding model used for transcript indexing."""
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def build_vector_store(transcript: str) -> Optional[Chroma]:
    """Split the transcript, create embeddings, and persist them to Chroma."""
    if not transcript.strip():
        logger.warning("A non-empty transcript is required to build the vector store.")
        return None

    os.makedirs(CHROMA_DIR, exist_ok=True)
    logger.info("Building vector store at %s", CHROMA_DIR)

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(transcript)
    docs = [Document(page_content=chunk, metadata={"chunk_index": index}) for index, chunk in enumerate(chunks)]

    embeddings = get_embeddings()
    return Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
    )


def load_vector_store() -> Optional[Chroma]:
    """Load an existing Chroma collection from disk if it exists."""
    if not os.path.exists(CHROMA_DIR):
        return None

    embeddings = get_embeddings()
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )


def get_retriever(vector_store: Optional[Chroma], k: int = 4):
    """Return a retriever for the vector store."""
    if vector_store is None:
        return None
    return vector_store.as_retriever(search_type="similarity", search_kwargs={"k": k})
