
import re
from datetime import datetime


PATTERNS = {
    "policy_number": [
        r"(?:policy\s*(?:no|number|#))\s*[:\-]?\s*([A-Z0-9/-]{5,30})"
    ],
    "claim_number": [
        r"(?:claim\s*(?:no|number|#))\s*[:\-]?\s*([A-Z0-9/-]{5,30})"
    ],
    "date": [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b"
    ],
    "amount": [
        r"(?:₹|INR|Rs\.?)\s*[\d,]+(?:\.\d{1,2})?",
        r"\b(?:claimed amount|claim amount|total amount)\s*[:\-]?\s*(?:₹|INR|Rs\.?)?\s*[\d,]+(?:\.\d{1,2})?"
    ]
}


def find_first(patterns, text):
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1) if match.lastindex else match.group(0)

    return None


def extract_insurance_information(text: str) -> dict:
    normalized_text = re.sub(r"[ \t]+", " ", text)

    policy_number = find_first(
        PATTERNS["policy_number"], normalized_text
    )

    claim_number = find_first(
        PATTERNS["claim_number"], normalized_text
    )

    dates = []

    for pattern in PATTERNS["date"]:
        dates.extend(re.findall(pattern, normalized_text))

    amounts = []

    for pattern in PATTERNS["amount"]:
        amounts.extend(re.findall(pattern, normalized_text, re.IGNORECASE))

    return {
        "policy_number": policy_number,
        "claim_number": claim_number,
        "dates_found": list(dict.fromkeys(dates)),
        "amounts_found": list(dict.fromkeys(amounts)),
        "extraction_status": "completed",
        "requires_human_verification": True
    }
