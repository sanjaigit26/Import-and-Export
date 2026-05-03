# TradeDoc Automation

A web app that automates import/export documentation using OCR + NLP for Bills of Lading and Commercial Invoices.

## Features

- File upload for PDF/image documents
- OCR pipeline (OCR.space API optional, local OCR fallback)
- NLP-based field extraction:
  - Shipper details
  - Consignee details
  - Product description
  - Quantity and value
  - HS codes
  - Dates and shipment details
- Validation/correction screen for human review
- Country form mapping (IN/US/EU/SG)
- Export outputs in PDF and JSON
- Dashboard with processed document history

## Architecture

- `app/services/ocr_service.py`: OCR stage
- `app/services/nlp_service.py`: field extraction + normalization stage
- `app/services/form_service.py`: customs form mapping + exports
- `app/db.py`: SQLite persistence
- `app/app.py`: Flask routes/UI workflow

## Quick Start

```bash
cd import-export-automation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

Open `http://127.0.0.1:5000`.

## Notes

- For local image OCR fallback, install Tesseract OCR on your machine and ensure `tesseract` is on PATH.
- If `OCR_SPACE_API_KEY` is set, the app first tries OCR.space API.
- Data is stored in `data.db`, uploaded files in `uploads/`, and exports in `exports/`.

## Objective Tracking

To validate the objective in production:
- Compare average manual entry time vs auto-filled time per document
- Measure extraction accuracy (% corrected fields)
- Track customs clearance cycle-time before/after rollout
