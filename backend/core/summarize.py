import logging
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_mistralai import ChatMistralAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

logger = logging.getLogger(__name__)


def get_llm() -> Optional[ChatMistralAI]:
    """Create a Mistral client when an API key is available."""
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        logger.warning("MISTRAL_API_KEY is not set. Using fallback text generation.")
        return None

    return ChatMistralAI(model="mistral-small-latest", api_key=api_key, temperature=0.3)


def split_transcript(transcript: str) -> list[str]:
    """Split the transcript into smaller chunks for summarization."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=3000, chunk_overlap=200)
    return splitter.split_text(transcript)


def _fallback_summary(transcript: str) -> str:
    """Provide a simple deterministic summary when the LLM is unavailable."""
    preview = transcript.strip().replace("\n", " ")
    if not preview:
        return "No transcript content was available."
    return f"Transcript preview: {preview[:800]}"


def _run_prompt(prompt: str, system_prompt: str, fallback: str) -> str:
    """Run a prompt with Mistral or return a simple fallback."""
    llm = get_llm()
    if llm is None:
        return fallback

    try:
        chain = (
            RunnablePassthrough()
            | RunnableLambda(lambda text: {"text": text})
            | ChatPromptTemplate.from_messages(
                [("system", system_prompt), ("human", "{text}")]
            )
            | llm
            | StrOutputParser()
        )
        return chain.invoke(prompt)
    except Exception as exc:  # pragma: no cover - network/runtime fallback
        logger.warning("LLM invocation failed: %s", exc)
        return fallback


def summarize(transcript: str) -> str:
    """Create a concise summary for the transcript."""
    if not transcript.strip():
        return "No transcript content was available."

    chunks = split_transcript(transcript)
    chunk_summaries = [
        _run_prompt(
            chunk,
            "Summarize this portion of a meeting transcript concisely.",
            f"Summary unavailable for portion: {chunk[:200]}",
        )
        for chunk in chunks
    ]
    combined = "\n\n".join(chunk_summaries)
    return _run_prompt(
        combined,
        "You are an expert meeting summarizer. Combine these partial summaries into one concise professional meeting summary in bullet points.",
        _fallback_summary(transcript),
    )


def generate_title(transcript: str) -> str:
    """Generate a short professional title for the transcript."""
    if not transcript.strip():
        return "Untitled Meeting"

    title = _run_prompt(
        transcript[:2000],
        "Based on the meeting transcript, generate a short professional meeting title (max 8 words). Only return the title, nothing else.",
        "Untitled Meeting",
    )
    return title.strip() or "Untitled Meeting"
