import logging
from pathlib import Path
from typing import Optional, Sequence

from faster_whisper import WhisperModel

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "model" / "whisper" / "small"

_model: Optional[WhisperModel] = None


def _get_model() -> WhisperModel:
    """Load the local Faster-Whisper model once and reuse it."""
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "The local Whisper model was not found. Run python download_model.py first."
            )
        logger.info("Loading local Whisper model from %s", MODEL_PATH)
        _model = WhisperModel(str(MODEL_PATH), device="cpu", compute_type="int8")
    return _model


def _normalize_language(language: str) -> Optional[str]:
    """Map a friendly language label to the value expected by Whisper."""
    mapping = {"english": "en", "en": "en", "hinglish": None, "hindi": "hi", "hi": "hi"}
    return mapping.get(language.lower(), None)


def transcribe_chunk(audio_path: str, language: str = "english") -> str:
    """Transcribe a single WAV chunk and return the text."""
    model = _get_model()
    normalized_language = _normalize_language(language)
    logger.info("Transcribing %s", audio_path)
    segments, info = model.transcribe(
        audio_path,
        beam_size=5,
        vad_filter=True,
        language=normalized_language,
    )
    logger.info("Detected language: %s", info.language)
    transcript = [segment.text.strip() for segment in segments if segment.text and segment.text.strip()]
    return " ".join(transcript)


def transcribe_all(chunks: Sequence[str], language: str = "english") -> str:
    """Transcribe all chunks and merge them into a single transcript."""
    if not chunks:
        raise ValueError("At least one audio chunk is required for transcription.")

    full_transcript: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        logger.info("Transcribing chunk %s/%s", index, len(chunks))
        text = transcribe_chunk(chunk, language=language)
        if text:
            full_transcript.append(text)
    return "\n\n".join(full_transcript)


def transcribe_chunks(chunks: Sequence[str], language: str = "english") -> str:
    """Backward-compatible alias for transcribe_all."""
    return transcribe_all(chunks, language=language)
