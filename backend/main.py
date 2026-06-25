import base64
import os
from fastapi import FastAPI, File, UploadFile, HTTPException
# pyrefly: ignore [missing-import]
from fastapi.responses import JSONResponse
# pyrefly: ignore [missing-import]
from pydantic import BaseModel
from backend.schemas import UploadResponse, TranscribeResponse, AnalysisResult
from backend.utils import convert_to_wav
from backend.services import transcribe_audio, analyze_transcript

app = FastAPI(title="Hotel Call Analysis API")

@app.post("/upload-audio", response_model=UploadResponse)
async def upload_audio(file: UploadFile = File(...)):
    allowed = {"audio/mpeg", "audio/wav", "audio/mp4", "audio/x-m4a", "audio/m4a"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Unsupported audio format")
    content = await file.read()
    wav_bytes = convert_to_wav(content, file.filename)
    b64 = base64.b64encode(wav_bytes).decode()
    return UploadResponse(wav_base64=b64)

@app.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_endpoint(payload: UploadResponse):
    wav_bytes = base64.b64decode(payload.wav_base64)
    transcript = transcribe_audio(wav_bytes)
    if not transcript:
        raise HTTPException(status_code=500, detail="Transcription failed")
    return TranscribeResponse(transcript=transcript)

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_endpoint(payload: TranscribeResponse):
    result = analyze_transcript(payload.transcript)
    if not result:
        raise HTTPException(status_code=500, detail="Analysis failed")
    return AnalysisResult(**result)
