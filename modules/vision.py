"""Image-based crop health screening using Google's Gemini vision API."""
from __future__ import annotations
import base64
import os
import requests

class VisionError(Exception):
    pass

def diagnose_crop_image(image_bytes: bytes, mime_type: str, crop: str, location: str) -> str:
    """Return a cautious AI screening report. Never represents a confirmed diagnosis."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key and os.getenv("AI_PROVIDER", "gemini").strip().lower() == "gemini":
        key = os.getenv("AI_API_KEY", "").strip()
    if not key:
        raise VisionError("Image diagnosis is not configured. Add GEMINI_API_KEY to your .env file. Your text assistant may still work separately.")
    if not image_bytes:
        raise VisionError("Please capture or upload a crop photo first.")
    if len(image_bytes) > 12 * 1024 * 1024:
        raise VisionError("Please use an image smaller than 12 MB.")
    model = os.getenv("GEMINI_VISION_MODEL", "gemini-2.5-flash").strip()
    prompt = f"""
You are a cautious crop-health screening assistant supporting Ghanaian smallholder farmers.
Review this image. Farmer-selected crop: {crop or 'not specified'}. Location: {location or 'Ghana'}.
Return a clear report with these headings:
1. What I can see (only visible observations)
2. Possible crop / problem (give up to 2 possibilities; say when uncertain)
3. Visible symptoms
4. Possible contributing causes (do not claim certainty)
5. Immediate low-risk steps
6. Prevention and when to contact a MOFA extension officer
7. Confidence: Low, Medium, or High, with one sentence explaining why.
If the photo is unclear, not a plant, or insufficient for diagnosis, say so and request a clearer photo.
Do not invent pesticide products, exact chemical doses, or guaranteed cures. Tell the farmer to follow Ghana's approved product label and extension advice.
Make clear that this is an AI screening, not a laboratory-confirmed diagnosis.
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {"contents":[{"parts":[{"text":prompt},{"inline_data":{"mime_type":mime_type,"data":base64.b64encode(image_bytes).decode("ascii")}}]}],
               "generationConfig":{"temperature":0.2,"maxOutputTokens":1200}}
    try:
        response = requests.post(url, params={"key":key}, json=payload, timeout=90)
    except requests.RequestException as exc:
        raise VisionError("Could not reach the image-analysis service. Check your internet connection.") from exc
    if response.status_code in (401,403):
        raise VisionError("The image-analysis API key was rejected. Check GEMINI_API_KEY.")
    if response.status_code == 429:
        raise VisionError("The image-analysis free limit is busy or exhausted. Try again later.")
    if not response.ok:
        raise VisionError(f"Image analysis service returned error {response.status_code}. Check your vision model setting.")
    try:
        return response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise VisionError("The image-analysis service returned no usable result. Try another photo.") from exc
