import os
import tempfile
from io import BytesIO
from pathlib import Path
from typing import Optional

try:
    # pyrefly: ignore [missing-import]
    from pydub import AudioSegment
except ImportError:
    AudioSegment = None
    raise ImportError("pydub is required for audio conversion. Install it via requirements.")

def convert_to_wav(file_bytes: bytes, original_name: str) -> bytes:
    """Convert uploaded audio (MP3, M4A, etc.) to WAV format.
    Returns original bytes if conversion fails or format already WAV.
    """
    ext = Path(original_name).suffix.lower()
    if ext == ".wav":
        return file_bytes
    if AudioSegment is None:
        return file_bytes
    try:
        audio = AudioSegment.from_file(BytesIO(file_bytes), format=ext.replace(".", ""))
        wav_io = BytesIO()
        audio.export(wav_io, format="wav")
        return wav_io.getvalue()
    except Exception:
        return file_bytes
