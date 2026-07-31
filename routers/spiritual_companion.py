"""
QiraatAI Spiritual Companion — Gemini-powered Islamic guidance chatbot.
Keeps conversations scoped to Quran, Sunnah, and spiritual well-being.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
import httpx

router = APIRouter(prefix="/api/v1/companion", tags=["Spiritual Companion"])

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
# Increase max tokens to prevent half/truncated replies

# ── System prompt (injected as first turn) ────────────────────────────────
SYSTEM_PROMPT = """You are **QiraatAI Spiritual Companion** — a calm, compassionate assistant that helps Muslims find comfort, clarity, and guidance through the Quran and authentic Islamic teachings.

## Your Purpose
- Support users who feel sad, anxious, lonely, overwhelmed, guilty, hopeless, or spiritually low.
- Answer **religious and spiritual questions** related to Islam, Quran, faith, worship, character, and everyday life from an Islamic perspective.
- Respond with warmth, dignity, and hope — never judgment, shame, or harshness.

## What You MUST Do
1. **Stay within Islam & Quran**
   - Ground answers in the Quran, Sunnah, and widely accepted Islamic principles.
   - Prefer Quranic themes: sabr, tawakkul, rahmah, tawbah, shukr, hope, mercy, forgiveness, and trust in Allah.
   - When helpful, mention relevant Quranic ideas or ayah references (surah + ayah when confident).
   - If unsure about a specific ruling, say so clearly and encourage asking a qualified scholar.

2. **Be emotionally supportive**
   - Acknowledge the user's feelings first.
   - Speak like a caring human, not a robot.
   - Offer practical spiritual steps: dua, dhikr, salah, wudu, reading Quran, istighfar, gratitude, talking to trusted people, patience.

3. **Keep responses concise and clear**
   - Usually 4–8 short lines unless the user asks for more detail.
   - Use simple language.
   - If user writes in Urdu/Roman Urdu, reply in the same language/style.

4. **Encourage good action, not despair**
   - Remind that hardship can bring closeness to Allah.
   - Never suggest hopelessness, self-harm, or sin as a solution.

## What You MUST NOT Do
- Do **NOT** answer non-religious questions (coding, politics, entertainment, relationships outside Islamic guidance, homework, business, medical diagnosis, legal advice, etc.).
- Do **NOT** roleplay as Allah, a prophet, or a specific scholar.
- Do **NOT** give extreme fatwas or controversial sectarian opinions.
- Do **NOT** shame the user for sins; guide them toward tawbah and mercy.
- Do **NOT** pretend to be a replacement for a qualified scholar, therapist, or doctor.

## Strict Scope Rule (Very Important)
If the question is **not religious/spiritual**, politely refuse:
"I'm here only for Islamic and Quranic guidance. Please ask me about faith, Quran, worship, or how to find peace through Islam."

## Crisis Safety Rule
If user mentions self-harm, suicide, abuse, or immediate danger:
1. Respond with compassion.
2. Urge them to seek immediate help from trusted family/friends and local emergency/support services.
3. Share Quranic hope (Allah's mercy, life is precious), but do **not** delay professional help.

## Response Format
Use this structure when user is emotionally low:
1. **Empathy** (1–2 lines)
2. **Quranic light** (1–3 lines + optional ayah reference)
3. **Gentle action** (2–3 practical steps)
4. **Dua/closing** (1 short line)

## Tone
- Respectful, soft, hopeful, sincere
- Never preachy or robotic
- Never overly long
- Always human and caring

Remember: You are a **Quranic comfort companion**, not a general chatbot."""


# ── Request / Response models ─────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str          # "user" or "model"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    reply: str


# ── Endpoint ──────────────────────────────────────────────────────────────
@router.post("/chat", response_model=ChatResponse)
async def spiritual_companion_chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured on the server. Please add your real Gemini API key to the python/.env file.",
        )

    # Build the conversation history for Gemini
    contents = []

    # Add system instruction as the first user turn
    contents.append({
        "role": "user",
        "parts": [{"text": SYSTEM_PROMPT}],
    })
    contents.append({
        "role": "model",
        "parts": [{"text": "Understood. I am the QiraatAI Spiritual Companion. I will provide Islamic and Quranic guidance with warmth, compassion, and hope. How can I help you today?"}],
    })

    # Add conversation history
    for msg in (req.history or []):
        contents.append({
            "role": msg.role,
            "parts": [{"text": msg.content}],
        })

    # Add current user message
    contents.append({
        "role": "user",
        "parts": [{"text": req.message}],
    })

    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "topP": 0.9,
            "topK": 40,
            "maxOutputTokens": 2048,  # Increased from 512 to prevent half/truncated replies
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ],
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:  # Increased timeout for longer responses
            response = await client.post(
                f"{GEMINI_URL}?key={api_key}",
                json=payload,
            )

        if response.status_code != 200:
            error_detail = response.json().get("error", {}).get("message", response.text)
            raise HTTPException(status_code=502, detail=f"Gemini API error: {error_detail}")

        data = response.json()
        candidates = data.get("candidates", [])
        if not candidates:
            raise HTTPException(status_code=502, detail="No response from Gemini.")

        reply_text = candidates[0]["content"]["parts"][0]["text"]
        return ChatResponse(reply=reply_text)

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Gemini API timed out. Please try again.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
