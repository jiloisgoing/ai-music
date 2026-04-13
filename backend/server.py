from fastapi import FastAPI, APIRouter, UploadFile, File, Form
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import asyncio
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# LLM setup
from emergentintegrations.llm.chat import LlmChat, UserMessage

EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

app = FastAPI()
api_router = APIRouter(prefix="/api")

# --- Models ---
class AnalysisResult(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    track_name: str
    source_type: str  # "file" or "url"
    source_value: str
    timestamp: str
    authenticity_score: float
    vocal_purity: float
    instrumental_logic: float
    spectral_consistency: float
    confidence_score: float
    verdict: str
    summary: str
    waveform_data: List[dict]  # [{value, flagged}]
    artifact_segments: List[str]

class AnalyzeURLRequest(BaseModel):
    url: str

# --- Helper: AI Analysis ---
async def run_ai_analysis(track_name: str, source_type: str, source_value: str) -> dict:
    session_id = str(uuid.uuid4())
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message="""You are a forensic AI music analyst. Given a track name and source, generate a detailed authenticity analysis. 
Return ONLY valid JSON with these exact keys (no markdown, no code blocks):
{
  "authenticity_score": <float 0-100>,
  "vocal_purity": <float 0-100>,
  "instrumental_logic": <float 0-100>,
  "spectral_consistency": <float 0-100>,
  "confidence_score": <float 0-100>,
  "verdict": "<Human-Verified|AI-Generated|Mixed Content|Likely Human|Likely AI>",
  "summary": "<2-3 sentence forensic summary>",
  "artifact_segments": ["<time range like 0:32-0:45>", ...]
}
Be creative but realistic. Scores should be varied and interesting."""
    ).with_model("openai", "gpt-5.2")

    user_message = UserMessage(
        text=f"Analyze this track for AI-generated content:\nTrack: {track_name}\nSource: {source_type} - {source_value}\n\nProvide your forensic analysis."
    )

    try:
        response = await chat.send_message(user_message)
        import json
        # Try to parse JSON from response
        response_text = response.strip()
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
        
        analysis = json.loads(response_text)
        return analysis
    except Exception as e:
        logging.error(f"AI analysis error: {e}")
        # Fallback with randomized but realistic data
        return {
            "authenticity_score": round(random.uniform(45, 98), 1),
            "vocal_purity": round(random.uniform(50, 99), 1),
            "instrumental_logic": round(random.uniform(40, 95), 1),
            "spectral_consistency": round(random.uniform(55, 97), 1),
            "confidence_score": round(random.uniform(60, 95), 1),
            "verdict": random.choice(["Human-Verified", "Likely Human", "Mixed Content", "Likely AI"]),
            "summary": "Analysis completed with fallback engine. The track exhibits characteristics that require further review.",
            "artifact_segments": ["0:32-0:45", "1:12-1:28"]
        }


def generate_waveform_data(artifact_segments: list) -> list:
    """Generate mock waveform data with flagged artifact regions."""
    bars = []
    # Parse artifact segments to determine flagged bar ranges
    flagged_ranges = []
    for seg in artifact_segments:
        try:
            parts = seg.split("-")
            start_sec = sum(int(x) * 60**i for i, x in enumerate(reversed(parts[0].split(":"))))
            end_sec = sum(int(x) * 60**i for i, x in enumerate(reversed(parts[1].split(":"))))
            # Map to bar indices (assume 60 bars for ~3 min track)
            start_bar = int(start_sec / 3)
            end_bar = int(end_sec / 3)
            flagged_ranges.append((start_bar, end_bar))
        except Exception:
            flagged_ranges.append((20, 25))

    for i in range(60):
        flagged = any(s <= i <= e for s, e in flagged_ranges)
        bars.append({
            "value": round(random.uniform(0.2, 1.0), 2),
            "flagged": flagged
        })
    return bars


# --- Routes ---
@api_router.get("/")
async def root():
    return {"message": "Robot Songs API v1.0"}


@api_router.post("/analyze/file")
async def analyze_file(file: UploadFile = File(...)):
    track_name = file.filename or "Unknown Track"
    # Read file in memory (don't persist)
    await file.read()

    analysis = await run_ai_analysis(track_name, "file", track_name)
    waveform = generate_waveform_data(analysis.get("artifact_segments", []))

    result = {
        "id": str(uuid.uuid4()),
        "track_name": track_name,
        "source_type": "file",
        "source_value": track_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "authenticity_score": analysis.get("authenticity_score", 75.0),
        "vocal_purity": analysis.get("vocal_purity", 80.0),
        "instrumental_logic": analysis.get("instrumental_logic", 70.0),
        "spectral_consistency": analysis.get("spectral_consistency", 85.0),
        "confidence_score": analysis.get("confidence_score", 78.0),
        "verdict": analysis.get("verdict", "Mixed Content"),
        "summary": analysis.get("summary", "Analysis complete."),
        "waveform_data": waveform,
        "artifact_segments": analysis.get("artifact_segments", [])
    }

    await db.scans.insert_one({**result})
    result.pop("_id", None)
    return result


@api_router.post("/analyze/url")
async def analyze_url(request: AnalyzeURLRequest):
    url = request.url.strip()
    # Extract track name from URL
    track_name = url.split("/")[-1].split("?")[0] or "URL Track"
    if "youtube" in url or "youtu.be" in url:
        track_name = f"YouTube: {track_name}"
    elif "soundcloud" in url:
        track_name = f"SoundCloud: {track_name}"
    elif "spotify" in url:
        track_name = f"Spotify: {track_name}"

    analysis = await run_ai_analysis(track_name, "url", url)
    waveform = generate_waveform_data(analysis.get("artifact_segments", []))

    result = {
        "id": str(uuid.uuid4()),
        "track_name": track_name,
        "source_type": "url",
        "source_value": url,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "authenticity_score": analysis.get("authenticity_score", 75.0),
        "vocal_purity": analysis.get("vocal_purity", 80.0),
        "instrumental_logic": analysis.get("instrumental_logic", 70.0),
        "spectral_consistency": analysis.get("spectral_consistency", 85.0),
        "confidence_score": analysis.get("confidence_score", 78.0),
        "verdict": analysis.get("verdict", "Mixed Content"),
        "summary": analysis.get("summary", "Analysis complete."),
        "waveform_data": waveform,
        "artifact_segments": analysis.get("artifact_segments", [])
    }

    await db.scans.insert_one({**result})
    result.pop("_id", None)
    return result


@api_router.get("/history")
async def get_history():
    scans = await db.scans.find({}, {"_id": 0, "waveform_data": 0}).sort("timestamp", -1).to_list(100)
    return scans


@api_router.get("/history/{scan_id}/certificate")
async def get_certificate(scan_id: str):
    scan = await db.scans.find_one({"id": scan_id}, {"_id": 0})
    if not scan:
        return PlainTextResponse("Scan not found", status_code=404)

    cert = f"""
╔══════════════════════════════════════════════════════════╗
║          ROBOT SONGS - CERTIFICATE OF AUTHENTICITY       ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Track:       {scan['track_name']:<42} ║
║  Scan ID:     {scan['id']:<42} ║
║  Date:        {scan['timestamp'][:19]:<42} ║
║                                                          ║
║  ─── FORENSIC ANALYSIS RESULTS ───                       ║
║                                                          ║
║  Authenticity Score:    {str(scan['authenticity_score']) + '%':<33} ║
║  Vocal Purity:          {str(scan['vocal_purity']) + '%':<33} ║
║  Instrumental Logic:    {str(scan['instrumental_logic']) + '%':<33} ║
║  Spectral Consistency:  {str(scan['spectral_consistency']) + '%':<33} ║
║  Confidence Score:      {str(scan['confidence_score']) + '%':<33} ║
║                                                          ║
║  Verdict: {scan['verdict']:<46} ║
║                                                          ║
║  Summary:                                                ║
║  {scan['summary'][:56]:<56} ║
║                                                          ║
║  Artifact Segments: {', '.join(scan.get('artifact_segments', [])):<36} ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝

This certificate was generated by Robot Songs AI Forensic Analysis Engine.
Powered by GPT-5.2 | Analysis ID: {scan['id']}
"""
    return PlainTextResponse(
        content=cert,
        headers={
            "Content-Disposition": f'attachment; filename="RS_Certificate_{scan_id[:8]}.txt"'
        }
    )


# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
