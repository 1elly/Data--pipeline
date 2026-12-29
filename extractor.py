import re
from typing import Dict, Any
from models import ExtractedInvoice, ExtractedContact, GenericExtraction

def extract_invoice_rules(text: str) -> Dict[str, Any]:
    result = {
        "invoice_number": None,
        "date": None,
        "vendor": None,
        "total_amount": None,
        "currency": "USD",
        "line_items": []
    }

    inv_match = re.search(r'(?:invoice\s*(?:#|number|no\.?)[:\s]*)([A-Z0-9\-]+)', text, re.I)
    if inv_match:
        result["invoice_number"] = inv_match.group(1)

    date_match = re.search(r'(?:date[:\s]*)(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})', text, re.I)
    if date_match:
        result["date"] = date_match.group(1)

    total_matches = re.findall(
        r'(?:total amount due|grand total|amount due|total)[:\s]*\$?([\d,]+\.?\d*)',
        text, re.I
    )
    if total_matches:
        try:
            result["total_amount"] = float(total_matches[-1].replace(",", ""))
        except ValueError:
            pass

    vendor_match = re.search(r'(?:from|vendor|bill\s*from)[:\s]*(.+)', text, re.I)
    if vendor_match:
        result["vendor"] = vendor_match.group(1).strip().split("\n")[0][:100]

    return result


def extract_contact_rules(text: str) -> Dict[str, Any]:
    result = {
        "name": None,
        "email": None,
        "phone": None,
        "company": None,
        "address": None
    }

    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    if email_match:
        result["email"] = email_match.group(0)

    phone_match = re.search(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    if phone_match:
        result["phone"] = phone_match.group(0)

    for line in text.splitlines():
        line = line.strip()
        lower = line.lower()
        if lower.startswith("name:"):
            result["name"] = line.split(":", 1)[1].strip()
        elif lower.startswith("company:"):
            result["company"] = line.split(":", 1)[1].strip()
        elif lower.startswith("address:"):
            result["address"] = line.split(":", 1)[1].strip()

    return result


def extract_from_text(text: str, schema: str = "invoice") -> Dict[str, Any]:
    text = text.strip()
    if not text:
        return {"error": "Empty input"}

    if schema == "invoice":
        data = extract_invoice_rules(text)
        return ExtractedInvoice(**data).model_dump()
    elif schema == "contact":
        data = extract_contact_rules(text)
        return ExtractedContact(**data).model_dump()
    else:
        return GenericExtraction(
            source="text",
            data={"raw_text_preview": text[:500], "note": "Use LLM for better extraction"}
        ).model_dump()
