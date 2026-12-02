
from datetime import date, datetime
import math
from typing import Any


def _parse_date(value: Any):
    if not value:
        return None

    # datetime subclasses date, so normalize it before the date check.
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    text = str(value).strip()

    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue

    return None


def assess_claim(data: dict, db=None, exclude_claim_id=None, owner_id=None) -> dict:
    """
    Explainable preliminary claim-risk assessment.
    This is a deterministic rules engine, not a trained ML/DL model.
    A risk score is an investigation-priority indicator, not a fraud probability.
    """

    score = 0
    reasons = []
    flags = []

    claimant = str(data.get("claimant_name") or "").strip()
    policy = str(data.get("policy_number") or "").strip()
    claim_number = str(data.get("claim_number") or "").strip()
    insurance_type = str(data.get("insurance_type") or "").strip().lower()
    description = str(data.get("description") or "").strip()
    amount = data.get("claimed_amount")
    incident_date = _parse_date(data.get("incident_date"))

    # Required information checks
    required_fields = {
        "claimant_name": claimant,
        "insurance_type": insurance_type,
        "policy_number": policy,
        "incident_date": data.get("incident_date"),
        "claimed_amount": amount,
        "description": description,
    }

    missing = [name for name, value in required_fields.items()
               if value is None or str(value).strip() == ""]

    if missing:
        score += min(30, len(missing) * 6)
        flags.append("missing_information")
        reasons.append({
            "code": "MISSING_FIELDS",
            "severity": "medium",
            "message": "Required information is missing: " + ", ".join(missing),
            "evidence": missing,
        })

    # Amount checks
    try:
        numeric_amount = float(amount) if amount is not None else 0.0
    except (TypeError, ValueError):
        numeric_amount = -1

    if not math.isfinite(numeric_amount) or numeric_amount < 0:
        score += 25
        flags.append("invalid_amount")
        reasons.append({
            "code": "INVALID_AMOUNT",
            "severity": "high",
            "message": "Claim amount is not a valid non-negative number.",
            "evidence": str(amount),
        })
    elif numeric_amount == 0:
        score += 8
        flags.append("zero_amount")
        reasons.append({
            "code": "ZERO_AMOUNT",
            "severity": "low",
            "message": "Claim amount is zero or was not supplied.",
            "evidence": numeric_amount,
        })
    elif numeric_amount >= 1000000:
        score += 15
        flags.append("large_claim_amount")
        reasons.append({
            "code": "LARGE_AMOUNT",
            "severity": "medium",
            "message": "Claim amount is at least INR 10,00,000 and may need additional review.",
            "evidence": numeric_amount,
        })
    elif numeric_amount >= 500000:
        score += 8
        flags.append("elevated_claim_amount")
        reasons.append({
            "code": "ELEVATED_AMOUNT",
            "severity": "low",
            "message": "Claim amount is at least INR 5,00,000.",
            "evidence": numeric_amount,
        })

    # Date checks
    raw_date = data.get("incident_date")

    if raw_date and incident_date is None:
        score += 15
        flags.append("unrecognized_date")
        reasons.append({
            "code": "INVALID_DATE",
            "severity": "medium",
            "message": "Incident date could not be interpreted.",
            "evidence": str(raw_date),
        })
    elif incident_date and incident_date > date.today():
        score += 25
        flags.append("future_incident_date")
        reasons.append({
            "code": "FUTURE_DATE",
            "severity": "high",
            "message": "Incident date is in the future.",
            "evidence": incident_date.isoformat(),
        })

    # Description checks
    if description and len(description) < 20:
        score += 8
        flags.append("short_description")
        reasons.append({
            "code": "SHORT_DESCRIPTION",
            "severity": "low",
            "message": "Incident description is unusually short.",
            "evidence": description,
        })

    # Duplicate-pattern checks against existing claims
    if db is not None and policy and incident_date and numeric_amount >= 0:
        from sqlalchemy import func
        from backend.app.models.claim import Claim

        query = db.query(Claim).filter(
            Claim.policy_number == policy,
            func.lower(Claim.insurance_type) == insurance_type,
        )

        # In authenticated requests, duplicate checks must never compare
        # claims belonging to another Supabase user.
        if owner_id is not None:
            query = query.filter(Claim.owner_id == owner_id)

        if exclude_claim_id is not None:
            query = query.filter(Claim.id != exclude_claim_id)

        candidates = query.all()

        duplicate = next(
            (
                item for item in candidates
                if _parse_date(item.incident_date) == incident_date
                and math.isclose(
                    float(item.claimed_amount or 0),
                    numeric_amount,
                    rel_tol=1e-9,
                    abs_tol=0.01,
                )
            ),
            None,
        )

        if duplicate:
            score += 35
            flags.append("possible_duplicate")
            reasons.append({
                "code": "POSSIBLE_DUPLICATE",
                "severity": "high",
                "message": "An existing claim has the same policy number, incident date and claimed amount.",
                "evidence": {
                    "existing_claim_id": duplicate.id,
                    "existing_claim_number": duplicate.claim_number,
                },
            })

    score = min(100, score)

    if score >= 70:
        level = "critical"
        recommendation = "Escalate for mandatory human investigation."
        status = "pending_review"
    elif score >= 45:
        level = "high"
        recommendation = "Require detailed human review before processing."
        status = "pending_review"
    elif score >= 20:
        level = "medium"
        recommendation = "Request verification of the identified information."
        status = "pending_review"
    else:
        level = "low"
        recommendation = "No significant rule-based indicators found. Continue normal verification."
        status = "submitted"

    return {
        "risk_score": float(score),
        "risk_level": level,
        "risk_reasons": reasons,
        "flags": flags,
        "missing_fields": missing,
        "recommendation": recommendation,
        "review_required": status == "pending_review",
        "assessment_type": "explainable_rules_based",
        "is_fraud_probability": False,
    }
