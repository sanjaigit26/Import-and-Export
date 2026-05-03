from __future__ import annotations

from pathlib import Path

import pdfplumber
import pytesseract
import requests
from PIL import Image

from ..config import OCR_SPACE_API_KEY


def _ocr_with_api(file_path: Path) -> str:
    if not OCR_SPACE_API_KEY:
        return ""

    with open(file_path, "rb") as f:
        response = requests.post(
            "https://api.ocr.space/parse/image",
            files={"filename": f},
            data={"apikey": OCR_SPACE_API_KEY, "language": "eng", "isOverlayRequired": False},
            timeout=25,
        )

    response.raise_for_status()
    payload = response.json()
    if payload.get("IsErroredOnProcessing"):
        return ""

    parsed = payload.get("ParsedResults") or []
    return "\n".join(chunk.get("ParsedText", "") for chunk in parsed).strip()


def _ocr_pdf(file_path: Path) -> str:
    text_parts: list[str] = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)

    text = "\n".join(text_parts).strip()
    if text:
        return text

    # Fallback to OCR if PDF is scanned.
    images_text: list[str] = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_image = page.to_image(resolution=300).original
            images_text.append(pytesseract.image_to_string(page_image))
    return "\n".join(images_text).strip()


def _ocr_image(file_path: Path) -> str:
    with Image.open(file_path) as img:
        return pytesseract.image_to_string(img).strip()


def extract_text(file_path: Path) -> str:
    api_text = _ocr_with_api(file_path)
    if api_text:
        return api_text

    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return _ocr_pdf(file_path)
    return _ocr_image(file_path)
