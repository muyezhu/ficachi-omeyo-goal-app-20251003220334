"""Utility helpers for generating images with Google's Imagen models."""

from __future__ import annotations

import asyncio
import base64
import os
from typing import Any, Dict, Optional

import google.generativeai as genai
from dotenv import load_dotenv
from google.ai.generativelanguage import HarmCategory, SafetyRating

load_dotenv()

_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
if not _api_key:
    print("Warning: No Google API key found. Set GOOGLE_API_KEY or GEMINI_API_KEY in the environment.")
else:
    genai.configure(api_key=_api_key)

_IMAGEN_MODEL_NAME = "imagen-3.0-generate"

try:
    _imagen_model = genai.GenerativeModel(_IMAGEN_MODEL_NAME)
except Exception as exc:  # pragma: no cover - initialization failure logged for visibility
    print(f"Error initializing Imagen model '{_IMAGEN_MODEL_NAME}': {exc}")
    _imagen_model = None


class ImagenNotConfigured(RuntimeError):
    """Raised when the Imagen model is unavailable or not configured."""


def _harm_category_name(value: int) -> str:
    try:
        return HarmCategory(value).name
    except Exception:
        return str(value)


def _harm_probability_name(value: int) -> str:
    try:
        return SafetyRating.HarmProbability(value).name
    except Exception:
        return str(value)


def _extract_image_payload(response: Any) -> Dict[str, Any]:
    """Extracts the first inline image payload from a Gemini response."""

    if not getattr(response, "candidates", None):
        raise RuntimeError("Imagen model returned no candidates")

    for candidate in response.candidates:
        content = getattr(candidate, "content", None)
        if not content:
            continue
        for part in getattr(content, "parts", []):
            inline_data = getattr(part, "inline_data", None)
            if inline_data and getattr(inline_data, "data", None):
                encoded = base64.b64encode(inline_data.data).decode("utf-8")
                return {
                    "image_base64": encoded,
                    "mime_type": getattr(inline_data, "mime_type", "image/png"),
                    "safety_ratings": [
                        {
                            "category": _harm_category_name(rating.category),
                            "probability": _harm_probability_name(rating.probability),
                            "blocked": bool(rating.blocked),
                        }
                        for rating in getattr(candidate, "safety_ratings", [])
                    ],
                }

    raise RuntimeError("Imagen model response did not contain an image payload")


def _build_prompt(user_prompt: str, style_preset: Optional[str]) -> str:
    base_prompt = user_prompt.strip()
    forward_view_instruction = (
        "Create an inspiring, forward-looking scene that represents the user's future self. "
        "Show the subject gazing toward an uplifting horizon with cinematic lighting. "
        "Avoid any text, typography, logos, or watermarks."
    )
    style_hint = style_preset.strip() if style_preset else ""
    return " ".join(filter(None, [base_prompt, forward_view_instruction, style_hint]))


async def generate_forward_view_image(
    prompt: str,
    *,
    style_preset: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a forward-looking illustration of the requesting user.

    Args:
        prompt: The main idea or description provided by the user.
        style_preset: Optional additional art direction or mood.

    Returns:
        Dictionary containing base64-encoded image data and metadata.
    """

    if not prompt or not prompt.strip():
        raise ValueError("Prompt must not be empty")

    if _imagen_model is None:
        raise ImagenNotConfigured(
            "Imagen model is not configured. Ensure GOOGLE_API_KEY or GEMINI_API_KEY is set."
        )

    final_prompt = _build_prompt(prompt, style_preset)

    def _invoke_model() -> Dict[str, Any]:
        response = _imagen_model.generate_content(
            [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": final_prompt,
                        }
                    ],
                }
            ],
            generation_config={
                "temperature": 0.7,
            },
        )

        payload = _extract_image_payload(response)
        payload.update({
            "model": _IMAGEN_MODEL_NAME,
            "prompt": final_prompt,
        })
        return payload

    return await asyncio.to_thread(_invoke_model)
