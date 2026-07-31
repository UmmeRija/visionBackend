"""
Tajweed Router — POST /tajweed/analyze
Accepts base64-encoded audio, transcribes with Whisper, returns structured feedback.
"""
from __future__ import annotations
import base64
import os
import uuid
from dataclasses import asdict

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from services.asr_service import transcribe_audio
from services.tajweed_service import analyze_tajweed

router = APIRouter(prefix="/tajweed", tags=["Tajweed"])


# ── Request / Response schemas ─────────────────────────────────────────────────
class TajweedAnalyzeRequest(BaseModel):
    lesson_id: str
    reference_text: str
    tajweed_rule: str
    audio_base64: Optional[str] = None   # base64-encoded WAV/M4A
    audio_path: Optional[str] = None     # server-side path (dev only)


class WordResultOut(BaseModel):
    word_position: int
    word_index: int
    arabic_word: str
    is_correct: bool
    error_type: Optional[str] = None
    tip_urdu: Optional[str] = None
    tip_english: Optional[str] = None


class TajweedAnalyzeResponse(BaseModel):
    score: int
    passed: bool
    stars: int
    word_results: list[WordResultOut]
    overall_tip_urdu: Optional[str] = None
    overall_tip_english: Optional[str] = None
    encouragement_urdu: Optional[str] = None


# ── Endpoint ──────────────────────────────────────────────────────────────────
@router.post("/analyze", response_model=TajweedAnalyzeResponse)
async def analyze_tajweed_recitation(req: TajweedAnalyzeRequest):
    """
    Analyze a Tajweed lesson attempt.
    Audio can be sent as base64 string OR a server file path (dev mode).
    """
    temp_path: Optional[str] = None

    try:
        # ── 1. Decode audio ────────────────────────────────────────────────
        if req.audio_base64:
            audio_bytes = base64.b64decode(req.audio_base64)
            temp_path = f"temp_tajweed_{uuid.uuid4().hex}.wav"
            with open(temp_path, "wb") as f:
                f.write(audio_bytes)
            audio_file = temp_path
        elif req.audio_path and os.path.exists(req.audio_path):
            audio_file = req.audio_path
        else:
            raise HTTPException(status_code=400, detail="Provide audio_base64 or a valid audio_path")

        # ── 2. Transcribe with Whisper ─────────────────────────────────────
        print(f"[Tajweed] Transcribing lesson={req.lesson_id}, rule={req.tajweed_rule}")
        transcribed = transcribe_audio(audio_file)
        print(f"[Tajweed] Transcription: '{transcribed[:80]}'")

        if not transcribed:
            # Return zero-score result when nothing was heard
            return TajweedAnalyzeResponse(
                score=0, passed=False, stars=1,
                word_results=[WordResultOut(word_index=i, arabic_word=w, is_correct=False, error_type="no_audio", tip_urdu="کچھ سنائی نہیں دیا — دوبارہ ریکارڈ کریں", tip_english="Nothing was heard — please record again")
                              for i, w in enumerate(req.reference_text.split())],
                encouragement_urdu="ہمت نہ ہاریں، دوبارہ کوشش کریں",
            )

        # ── 3. Analyze ─────────────────────────────────────────────────────
        result = analyze_tajweed(
            reference_text=req.reference_text,
            transcribed_text=transcribed,
            tajweed_rule=req.tajweed_rule,
            lesson_id=req.lesson_id,
        )

        return TajweedAnalyzeResponse(
            score=result.score,
            passed=result.passed,
            stars=result.stars,
            word_results=[WordResultOut(**asdict(w)) for w in result.word_results],
            overall_tip_urdu=result.overall_tip_urdu,
            overall_tip_english=result.overall_tip_english,
            encouragement_urdu=result.encouragement_urdu,
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[Tajweed] Error: {e}")
        import traceback; traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
