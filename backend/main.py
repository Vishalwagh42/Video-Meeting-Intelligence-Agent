import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

import streamlit as st
from dotenv import load_dotenv

from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import ask_question, build_rag_chain
from core.summarize import generate_title, summarize
from core.transcriber import transcribe_all
from utils.audio_processor import process_input

load_dotenv()


@st.cache_resource(show_spinner=False)
def run_pipeline(source: str, language: str = "english") -> Dict[str, Any]:
    """Run the full AI Video Assistant pipeline for a source URL or file path."""
    chunks = process_input(source)
    transcript = transcribe_all(chunks, language=language)
    if not transcript or not transcript.strip():
        transcript = "No audible speech detected in the audio file."

    title = generate_title(transcript)
    summary = summarize(transcript)
    action_items = extract_action_items(transcript)
    key_decisions = extract_key_decisions(transcript)
    open_questions = extract_questions(transcript)
    rag_chain = build_rag_chain(transcript)

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": key_decisions,
        "open_questions": open_questions,
        "rag_chain": rag_chain,
    }


def _save_uploaded_file(uploaded_file) -> Optional[str]:
    """Persist an uploaded file to the downloads directory and return the path."""
    if uploaded_file is None:
        return None
    downloads_dir = Path("downloads") / "uploads"
    downloads_dir.mkdir(parents=True, exist_ok=True)
    file_path = downloads_dir / uploaded_file.name
    file_path.write_bytes(uploaded_file.getvalue())
    return str(file_path)


def _render_results(result: Dict[str, Any]) -> None:
    """Render the processed results in the Streamlit UI."""
    st.success("Processing complete")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Title")
        st.write(result["title"])
        st.subheader("Summary")
        st.write(result["summary"])
    with col2:
        st.subheader("Action Items")
        st.write(result["action_items"])
        st.subheader("Key Decisions")
        st.write(result["key_decisions"])
        st.subheader("Open Questions")
        st.write(result["open_questions"])

    with st.expander("Transcript Preview"):
        st.text_area("Transcript", value=result["transcript"][:5000], height=280)

    st.subheader("Ask about the meeting")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Ask a question about the transcript")
    if prompt:
        with st.spinner("Checking the transcript..."):
            answer = ask_question(result["rag_chain"], prompt)
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()


def main() -> None:
    """Render the Streamlit UI for the AI Video Assistant."""
    st.set_page_config(page_title="AI Video Assistant", page_icon="🎬", layout="wide")
    st.title("🎬 AI Video Assistant")
    st.caption("Transcribe, summarize, and chat with local video or YouTube audio.")

    with st.sidebar:
        st.header("Inputs")
        source_url = st.text_input(
            "YouTube URL or local file path",
            placeholder="https://www.youtube.com/watch?v=... or C:/videos/demo.mp4",
        )
        uploaded_file = st.file_uploader(
            "Or upload a local audio/video file",
            type=["mp4", "mkv", "mov", "wav", "mp3", "m4a", "webm", "avi"],
        )
        language = st.selectbox("Language", ["english", "hinglish"])
        process_button = st.button("Process", use_container_width=True)

    if process_button:
        source = source_url.strip()
        if uploaded_file is not None:
            source = _save_uploaded_file(uploaded_file) or source

        if not source:
            st.error("Please provide either a YouTube URL, a local file path, or upload a file.")
            return

        try:
            with st.spinner("Processing audio, transcription, summarization, and RAG setup..."):
                result = run_pipeline(source, language=language)
            st.session_state.result = result
            _render_results(result)
        except Exception as exc:  # pragma: no cover - UI error handling
            st.error(f"Processing failed: {exc}")
            return

    if "result" in st.session_state:
        _render_results(st.session_state.result)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in {"--cli", "cli"}:
        source = input("Enter YouTube URL or local file path: ").strip()
        language = input("Language (english/hinglish): ").strip() or "english"
        result = run_pipeline(source, language)
        print("\n" + "=" * 60)
        print(f"📌 Title: {result['title']}")
        print(f"\n📋 Summary:\n{result['summary']}")
        print(f"\n✅ Action Items:\n{result['action_items']}")
        print(f"\n🔑 Key Decisions:\n{result['key_decisions']}")
        print(f"\n❓ Open Questions:\n{result['open_questions']}")
        print("=" * 60)
    else:
        main()
