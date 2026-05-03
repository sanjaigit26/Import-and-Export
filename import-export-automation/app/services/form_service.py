from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


COUNTRY_FORM_LABELS = {
    "IN": "India Customs Declaration",
    "US": "United States Customs Entry Summary",
    "EU": "EU Single Administrative Document",
    "SG": "Singapore TradeNet Declaration",
}


def map_to_country_form(country_code: str, extracted_data: dict[str, str]) -> dict[str, str]:
    label = COUNTRY_FORM_LABELS.get(country_code, "Generic Customs Form")
    return {
        "form_name": label,
        "country_code": country_code,
        **extracted_data,
    }


def export_json(payload: dict[str, str], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def export_pdf(payload: dict[str, str], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, h = A4

    y = h - 50
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, payload.get("form_name", "Customs Form"))
    y -= 30

    c.setFont("Helvetica", 11)
    for key, value in payload.items():
        if key == "form_name":
            continue
        line = f"{key.replace('_', ' ').title()}: {value}"
        c.drawString(50, y, line[:140])
        y -= 20
        if y < 60:
            c.showPage()
            y = h - 50
            c.setFont("Helvetica", 11)

    c.save()
    return output_path
