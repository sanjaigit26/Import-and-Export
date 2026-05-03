from __future__ import annotations

import re
from dataclasses import dataclass, asdict


@dataclass
class ExtractedFields:
    shipper_details: str = ""
    consignee_details: str = ""
    product_description: str = ""
    quantity_and_value: str = ""
    hs_codes: str = ""
    dates_and_shipment_details: str = ""


def _match(pattern: str, text: str, flags: int = re.IGNORECASE) -> str:
    m = re.search(pattern, text, flags)
    return m.group(1).strip() if m else ""


def extract_key_fields(raw_text: str) -> dict[str, str]:
    compact = re.sub(r"\r", "", raw_text)

    shipper = _match(r"shipper\s*[:\-]\s*(.+)", compact)
    consignee = _match(r"consignee\s*[:\-]\s*(.+)", compact)
    product = _match(r"(?:goods|product description|description)\s*[:\-]\s*(.+)", compact)
    quantity = _match(r"(?:quantity|qty|total quantity)\s*[:\-]\s*(.+)", compact)
    value = _match(r"(?:invoice value|total value|value)\s*[:\-]\s*(.+)", compact)
    hs_codes = ", ".join(sorted(set(re.findall(r"\b\d{6,10}\b", compact))))

    date_chunks = re.findall(r"\b\d{1,2}[\-/]\d{1,2}[\-/]\d{2,4}\b", compact)
    shipment_mode = _match(r"(?:shipment mode|mode)\s*[:\-]\s*(.+)", compact)
    bol_no = _match(r"(?:bill of lading|b\/l no\.?|bl no\.?)\s*[:\-]\s*(.+)", compact)

    fields = ExtractedFields(
        shipper_details=shipper,
        consignee_details=consignee,
        product_description=product,
        quantity_and_value=f"Quantity: {quantity} | Value: {value}".strip(" |"),
        hs_codes=hs_codes,
        dates_and_shipment_details=f"Dates: {', '.join(date_chunks)} | Shipment: {shipment_mode} | BL: {bol_no}".strip(" |"),
    )

    return asdict(fields)


def validate_fields(data: dict[str, str]) -> dict[str, str]:
    # Basic normalization and light validation hints.
    cleaned: dict[str, str] = {}
    for key, value in data.items():
        normalized = " ".join(value.split()).strip()
        cleaned[key] = normalized
    return cleaned
