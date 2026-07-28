import logging
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_mistralai import ChatMistralAI

load_dotenv()

logger = logging.getLogger(__name__)


def get_llm() -> Optional[ChatMistralAI]:
    """Create a Mistral client when an API key is available."""
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        logger.warning("MISTRAL_API_KEY is not set. Falling back to default extraction text.")
        return None

    return ChatMistralAI(model="mistral-small-latest", api_key=api_key, temperature=0.2)


def build_chain(system_prompt: str):
    """Build a simple prompt chain for extraction tasks."""
    llm = get_llm()
    if llm is None:
        return None

    return (
        RunnablePassthrough()
        | RunnableLambda(lambda text: {"text": text})
        | ChatPromptTemplate.from_messages([("system", system_prompt), ("human", "{text}")])
        | llm
        | StrOutputParser()
    )


def _fallback_extraction(transcript: str, heading: str) -> str:
    """Return a simple fallback when LLM extraction is unavailable."""
    return f"{heading}\n- No structured extraction was available. Transcript preview: {transcript[:400]}"


def extract_action_items(transcript: str) -> str:
    """Extract action items from the transcript."""
    if not transcript.strip():
        return "No action items found."
    chain = build_chain(
        "You are an expert meeting analyst. From the meeting transcript, extract all action items. For each provide:\n"
        "- Task description\n"
        "- Owner (who is responsible)\n"
        "- Deadline (if mentioned, else write 'Not specified')\n\n"
        "Format as a numbered list. If none found say 'No action items found.'"
    )
    if chain is None:
        return _fallback_extraction(transcript, "Action Items")
    return chain.invoke(transcript)


def extract_key_decisions(transcript: str) -> str:
    """Extract key decisions from the transcript."""
    if not transcript.strip():
        return "No key decisions found."
    chain = build_chain(
        "You are an expert meeting analyst. From the meeting transcript, extract all key decisions made. Format as a numbered list. If none found say 'No key decisions found.'"
    )
    if chain is None:
        return _fallback_extraction(transcript, "Key Decisions")
    return chain.invoke(transcript)


def extract_questions(transcript: str) -> str:
    """Extract open questions from the transcript."""
    if not transcript.strip():
        return "No open questions found."
    chain = build_chain(
        "From the meeting transcript, extract all unresolved questions or topics needing follow-up. Format as a numbered list. If none found say 'No open questions found.'"
    )
    if chain is None:
        return _fallback_extraction(transcript, "Open Questions")
    return chain.invoke(transcript)
