import base64
import json
import re
import os
from typing import Dict, Any

# pyrefly: ignore [missing-import]
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types

from .config import model
from .utils import convert_to_wav


def _extract_json(text: str) -> Dict[str, Any]:
    try:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {}


def transcribe_audio(audio_bytes: bytes) -> str:
    """
    Transcribe audio using Gemini 2.5 Flash.
    Returns raw transcript string.
    """

    try:
        client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                "Transcribe this hotel call word-for-word. Return ONLY the transcript. Do not add explanations or formatting.",
                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type="audio/mpeg"
                )
            ]
        )

        return response.text.strip()

    except Exception as e:
        print(f"Transcription Error: {e}")
        return ""


def analyze_transcript(transcript: str) -> Dict[str, Any]:
    """
    Send transcript to Gemini with a strict JSON schema prompt.
    Returns a dict matching the AnalysisResult model fields.
    """

    analysis_prompt = """
You are an AI analyst.

Given the hotel call transcript, return ONLY valid JSON.

{
  "sentiment": "Positive|Neutral|Negative",
  "confidence": 0.0,
  "booking_interest": true,
  "interest_level": "High|Medium|Low|Not Interested",
  "conversion_probability": 0,
  "positive_responses": 0,
  "negative_responses": 0,
  "neutral_responses": 0,
  "booking_signals": [],
  "objections": [],
  "room_discussion_minutes": 0,
  "total_call_minutes": 0,
  "room_discussion_percentage": 0,
  "timeline_analysis": {
    "beginning": {"sentiment": "", "interest": ""},
    "middle": {"sentiment": "", "interest": ""},
    "end": {"sentiment": "", "interest": ""}
  },
  "summary": "",
  "transcript": ""
}

Rules:
1. Return ONLY JSON.
2. No markdown.
3. No explanations.
4. JSON must be syntactically valid.
5. Populate all fields based on the transcript.

Transcript:
"""

    try:
        response = model.generate_content(
            [analysis_prompt, transcript]
        )

        if hasattr(response, "text"):
            return _extract_json(response.text)

    except Exception as e:
        print(f"Analysis Error: {e}")

    return {}