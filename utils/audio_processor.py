import logging
import os
from pathlib import Path
from typing import List, Optional

import yt_dlp
from pydub import AudioSegment

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

BASE_DIR = Path(__file__).resolve().parent.parent
DOWNLOAD_DIR = BASE_DIR / "downloads"
WAV_DIR = DOWNLOAD_DIR / "wav"
CHUNK_DIR = DOWNLOAD_DIR / "chunks"

for directory in (DOWNLOAD_DIR, WAV_DIR, CHUNK_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def _is_youtube_url(source: str) -> bool:
    """Return True when the source looks like a YouTube URL."""
    lowered = source.lower().strip()
    return (lowered.startswith("http://") or lowered.startswith("https://")) and ("youtube.com" in lowered or "youtu.be" in lowered)


def download_youtube_audio(source: str, output_dir: Optional[Path] = None) -> str:
    """Download audio from a YouTube URL and return the file path."""
    if not source.strip():
        raise ValueError("A YouTube URL or file path is required.")

    target_dir = output_dir or DOWNLOAD_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    output_template = str(target_dir / "%(title)s.%(ext)s")
    ydl_opts: dict[str, object] = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "noplaylist": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "m4a",
                "preferredquality": "0",
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as downloader:
        info = downloader.extract_info(source, download=True)
        filename = downloader.prepare_filename(info)
        m4a_filename = Path(filename).with_suffix(".m4a")
        if m4a_filename.exists():
            logger.info("Downloaded audio to %s", m4a_filename)
            return str(m4a_filename)

    downloaded_files = list(target_dir.glob("*.m4a"))
    if not downloaded_files:
        raise RuntimeError("YouTube download completed but no audio file was found.")

    downloaded_file = sorted(downloaded_files, key=lambda path: path.stat().st_mtime)[-1]
    logger.info("Downloaded audio to %s", downloaded_file)
    return str(downloaded_file)


def convert_to_wav(input_path: str, output_path: Optional[str] = None) -> str:
    """Convert an audio/video file to a mono 16kHz WAV file."""
    source_path = Path(input_path)
    if not source_path.exists():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    target_path = Path(output_path) if output_path else WAV_DIR / f"{source_path.stem}.wav"
    target_path.parent.mkdir(parents=True, exist_ok=True)

    audio = AudioSegment.from_file(str(source_path))
    audio = audio.set_channels(1).set_frame_rate(16000)
    audio.export(str(target_path), format="wav")
    logger.info("Converted audio to %s", target_path)
    return str(target_path)


def chunk_audio(audio_path: str, chunk_duration_minutes: int = 10) -> List[str]:
    """Split a long audio file into several WAV chunks."""
    source_path = Path(audio_path)
    if not source_path.exists():
        raise FileNotFoundError(f"Audio file not found: {source_path}")

    audio = AudioSegment.from_file(str(source_path))
    chunk_length_ms = chunk_duration_minutes * 60 * 1000
    chunks: List[str] = []

    for index, start_ms in enumerate(range(0, len(audio), chunk_length_ms), start=1):
        end_ms = min(start_ms + chunk_length_ms, len(audio))
        chunk_audio_segment = audio[start_ms:end_ms]
        chunk_path = CHUNK_DIR / f"chunk_{index:03d}.wav"
        chunk_audio_segment.export(str(chunk_path), format="wav")
        chunks.append(str(chunk_path))

    logger.info("Created %s audio chunks", len(chunks))
    return chunks


def process_input(source: str) -> List[str]:
    """Accept a YouTube URL or local file path and return chunked WAV files."""
    if not source or not source.strip():
        raise ValueError("A valid source URL or file path is required.")

    if _is_youtube_url(source):
        downloaded_file = download_youtube_audio(source)
        wav_path = convert_to_wav(downloaded_file)
    else:
        input_path = Path(source).expanduser()
        if not input_path.exists():
            raise FileNotFoundError(f"Input path does not exist: {input_path}")
        wav_path = convert_to_wav(str(input_path))

    return chunk_audio(wav_path)
