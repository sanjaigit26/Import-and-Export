import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_FOLDER = BASE_DIR / "uploads"
EXPORT_FOLDER = BASE_DIR / "exports"
DATABASE_PATH = BASE_DIR / "data.db"

ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024

# OCR API is optional; local OCR fallback still works.
OCR_SPACE_API_KEY = os.getenv("OCR_SPACE_API_KEY", "")
