import json
from groq import Groq

from backend.app.core.config import settings


REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "key_findings": {
            "type": "array",
            "items": {"type": "string"}
        },
        "missing_information": {
            "type": "array",
            "items": {"type": "string"}
        },
        "recommended_actions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "human_review_required": {"type": "boolean"}
    },
    "required": [
        "summary",
        "key_findings",
        "missing_information",
        "recommended_actions",
        "human_review_required"
    ],
    "additionalProperties": False
}


def validate_review(data: dict) -> dict:
    required = {
        "summary",
        "key_findings",
        "missing_information",
        "recommended_actions",
        "human_review_required",
    }

    if not isinstance(data, dict) or set(data) != required:
        raise ValueError("AI response does not match the expected schema.")

    if not isinstance(data["summary"], str):
        raise ValueError("Invalid AI summary.")

    for field in (
        "key_findings",
        "missing_information",
        "recommended_actions",
    ):
        if (
            not isinstance(data[field], list)
            or not all(isinstance(item, str) for item in data[field])
        ):
            raise ValueError(f"Invalid AI field: {field}")

    if not isinstance(data["human_review_required"], bool):
        raise ValueError("Invalid human review flag.")

    return data


def review_claim(
    claim: dict,
    risk_assessment: dict,
    similar_claims: list,
) -> dict:
    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    # Do not send claimant names, policy numbers or uploaded files.
    context = {
        "insurance_type": claim.get("insurance_type"),
        "incident_date": claim.get("incident_date"),
        "claimed_amount": claim.get("claimed_amount"),
        "description": str(claim.get("description") or "")[:5000],
        "rule_based_risk": {
            "score": risk_assessment.get("risk_score"),
            "level": risk_assessment.get("risk_level"),
            "reasons": risk_assessment.get("risk_reasons", []),
            "recommendation": risk_assessment.get("recommendation"),
        },
        "similar_claims": [
            {
                                "insurance_type": item.get("insurance_type"),
                "similarity_score": item.get("similarity_score"),
                "status": item.get("status"),
            }
            for item in similar_claims[:5]
        ],
    }

    client = Groq(api_key=settings.GROQ_API_KEY)

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are ClaimPilot's insurance claims review assistant. Return only one valid JSON object. Do not use Markdown fences or add text outside the JSON object. The JSON must contain exactly these keys: summary, key_findings, missing_information, recommended_actions, human_review_required. "
                        "Analyze the supplied claim information conservatively. "
                        "Use only evidence present in the supplied data. "
                        "Never invent facts, documents, dates or policy conditions. "
                        "Do not declare a claimant fraudulent. "
                        "Do not estimate fraud probability. "
                        "Identify only genuinely missing evidence or documents. "
                        "Do not request claimant names, policy numbers or other "
                        "identifiers that may have been withheld from the AI context "
                        "for privacy; recommend checking those details internally. "
                        "Do not describe withheld information as missing from the "
                        "actual claim record unless the supplied risk assessment "
                        "explicitly identifies it as missing. "
                        "Similarity and duplicate indicators are investigative "
                        "signals, not proof of fraud or wrongdoing. "
                        "Never recommend automatic rejection, denial, cancellation "
                        "or adverse action against a claimant. "
                        "Recommend proportionate verification and escalation to an "
                        "authorized human reviewer where appropriate. "
                        "The deterministic risk score is authoritative for the "
                        "rule-based assessment and must not be changed. "
                        "A qualified human reviewer must make every final claim "
                        "decision."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(context, ensure_ascii=False),
                },
            ],
            response_format={"type": "json_object"},
            max_completion_tokens=900,
            temperature=0.1,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("The AI provider returned an empty response.")

        result = validate_review(json.loads(content))

        return {
            "provider": "Groq",
            "model": settings.GROQ_MODEL,
            "assessment_type": "llm_assisted_claim_review",
            "analysis": result,
            "is_fraud_probability": False,
            "risk_score_modified": False,
        }

    except Exception as error:
        raise RuntimeError(
            f"AI review failed: {type(error).__name__}"
        ) from error