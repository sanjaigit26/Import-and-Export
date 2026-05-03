from __future__ import annotations

import json
import uuid
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, send_file, url_for
from werkzeug.utils import secure_filename

from .config import ALLOWED_EXTENSIONS, EXPORT_FOLDER, MAX_CONTENT_LENGTH, UPLOAD_FOLDER
from .db import get_document, init_db, insert_document, list_documents, update_extracted_json
from .services.form_service import export_json, export_pdf, map_to_country_form
from .services.nlp_service import extract_key_fields, validate_fields
from .services.ocr_service import extract_text


app = Flask(__name__)
app.secret_key = "dev-secret-change-me"
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.before_request
def setup() -> None:
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    EXPORT_FOLDER.mkdir(parents=True, exist_ok=True)
    init_db()


@app.route("/")
def index():
    documents = list_documents()
    return render_template("index.html", documents=documents)


@app.route("/upload", methods=["POST"])
def upload_document():
    country = request.form.get("country", "IN")
    file = request.files.get("document")

    if not file or not file.filename:
        flash("Please select a document file.", "error")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Unsupported file type. Use PDF/JPG/PNG.", "error")
        return redirect(url_for("index"))

    safe_name = secure_filename(file.filename)
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    file_path = UPLOAD_FOLDER / stored_name
    file.save(file_path)

    raw_text = extract_text(file_path)
    extracted = validate_fields(extract_key_fields(raw_text))
    mapped = map_to_country_form(country, extracted)

    doc_id = insert_document(
        original_filename=safe_name,
        stored_filename=stored_name,
        text_excerpt=(raw_text[:400] if raw_text else ""),
        extracted_json=json.dumps(mapped),
        country=country,
    )

    return redirect(url_for("review_document", doc_id=doc_id))


@app.route("/document/<int:doc_id>", methods=["GET", "POST"])
def review_document(doc_id: int):
    doc = get_document(doc_id)
    if not doc:
        flash("Document not found.", "error")
        return redirect(url_for("index"))

    data = json.loads(doc["extracted_json"])
    if request.method == "POST":
        country = request.form.get("country", doc["country"])
        updated = {
            "shipper_details": request.form.get("shipper_details", ""),
            "consignee_details": request.form.get("consignee_details", ""),
            "product_description": request.form.get("product_description", ""),
            "quantity_and_value": request.form.get("quantity_and_value", ""),
            "hs_codes": request.form.get("hs_codes", ""),
            "dates_and_shipment_details": request.form.get("dates_and_shipment_details", ""),
        }
        mapped = map_to_country_form(country, validate_fields(updated))
        update_extracted_json(doc_id, json.dumps(mapped), country)
        flash("Extracted data updated.", "success")
        return redirect(url_for("review_document", doc_id=doc_id))

    return render_template("review.html", doc=doc, data=data)


@app.route("/export/<int:doc_id>/<fmt>")
def export_document(doc_id: int, fmt: str):
    doc = get_document(doc_id)
    if not doc:
        return jsonify({"error": "Document not found"}), 404

    payload = json.loads(doc["extracted_json"])
    base_name = Path(doc["original_filename"]).stem

    if fmt == "json":
        output = export_json(payload, EXPORT_FOLDER / f"{base_name}_{doc_id}.json")
        return send_file(output, as_attachment=True)

    if fmt == "pdf":
        output = export_pdf(payload, EXPORT_FOLDER / f"{base_name}_{doc_id}.pdf")
        return send_file(output, as_attachment=True)

    return jsonify({"error": "Unsupported format"}), 400


@app.route("/dashboard")
def dashboard():
    docs = list_documents()
    total = len(docs)
    by_country: dict[str, int] = {}
    for row in docs:
        by_country[row["country"]] = by_country.get(row["country"], 0) + 1

    return render_template("dashboard.html", documents=docs, total=total, by_country=by_country)


if __name__ == "__main__":
    app.run(debug=True)
