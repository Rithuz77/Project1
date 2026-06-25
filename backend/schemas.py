# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class UploadResponse(BaseModel):
    """Response after uploading audio and converting to WAV (base64)."""
    wav_base64: str = Field(..., description="Base64‑encoded WAV audio bytes")

class TranscribeResponse(BaseModel):
    """Response containing the raw transcript."""
    transcript: str

class AnalysisResult(BaseModel):
    """Full analysis result matching the required JSON schema."""
    sentiment: str
    confidence: float
    booking_interest: bool
    interest_level: str
    conversion_probability: int
    positive_responses: int
    negative_responses: int
    neutral_responses: int
    booking_signals: List[str]
    objections: List[str]
    room_discussion_minutes: float
    total_call_minutes: float
    room_discussion_percentage: float
    timeline_analysis: Dict[str, Any]
    summary: str
    transcript: str
