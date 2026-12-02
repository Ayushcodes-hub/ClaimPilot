import json

from groq import Groq

from backend.app.core.config import settings


def validate_review(data):
    required = {
        "summary",
        "key_findings",
        "missing_information",
        "recommended_actions",
        "human_review_required",
    }

    if not isinstance(data, dict) or set(data) != required:
        raise ValueError(
            "AI response does not match the expected schema."
        )

    if not isinstance(data["summary"], str):
        raise ValueError("Invalid summary.")

    for field in (
        "key_findings",
        "missing_information",
        "recommended_actions",
    ):
        # Models occasionally return a singleton string instead of an array.
        # Normalize only strings; retain strict validation for other types.
        if isinstance(data[field], str):
            value = data[field].strip()
            data[field] = [value] if value else []

        if not isinstance(data[field], list):
            raise ValueError(f"Invalid field: {field}")

        if not all(isinstance(item, str) for item in data[field]):
            raise ValueError(f"Invalid field values: {field}")

    if not isinstance(data["human_review_required"], bool):
        raise ValueError("Invalid human review flag.")

    data["human_review_required"] = True
    return data


def review_claim(
    claim,
    risk_assessment,
    similar_claims,
    structured_model_analysis=None,
    investigation_context=None
):

    if not settings.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    structured_signal = None

    if structured_model_analysis:

        structured_signal = {
            key: structured_model_analysis.get(key)
            for key in [
                "status",
                "model_name",
                "model_scope",
                "model_score",
                "decision_threshold",
                "threshold_exceeded",
                "signal",
                "score_interpretation",
                "is_fraud_probability"
            ]
        }

    context = {

        "insurance_type": claim.get("insurance_type"),

        "incident_date": claim.get("incident_date"),

        "claimed_amount": claim.get("claimed_amount"),

        "description": str(
            claim.get("description") or ""
        )[:5000],

        "rule_based_risk": {
            "score": risk_assessment.get("risk_score"),
            "level": risk_assessment.get("risk_level"),
            "reasons": risk_assessment.get("risk_reasons", risk_assessment.get("reasons", [])),
            "recommendation": risk_assessment.get("recommendation")
        },

        "structured_model_signal": structured_signal,

        "investigation_context": investigation_context or {},

        "similar_claims": [
            {
                "insurance_type": item.get("insurance_type"),
                "similarity_score": item.get("similarity_score"),
                "status": item.get("status")
            }
            for item in similar_claims[:5]
        ]
    }

    client = Groq(
        api_key=settings.GROQ_API_KEY
    )

    try:

        response = client.chat.completions.create(

            model=settings.GROQ_MODEL,

            messages=[

                {
                    "role": "system",

                    "content": (
                        "You are ClaimPilot's insurance claims review assistant. "
                        "Return only a valid JSON object with exactly these keys: "
                        "summary, key_findings, missing_information, "
                        "recommended_actions, human_review_required. "
                        "Use only supplied evidence. Never invent facts. "
                        "Never declare a claimant fraudulent or estimate "
                        "fraud probability. The FT-Transformer output is an "
                        "uncalibrated model score, not a probability or proof "
                        "of fraud. A threshold-exceeded result is only an "
                        "investigation signal. Similarity and duplicate "
                        "indicators are not proof of wrongdoing. Never "
                        "recommend automatic rejection or denial. The "
                        "deterministic risk score must not be modified. "
                        "A qualified human reviewer makes every final decision."
                    )
                },

                {
                    "role": "user",
                    "content": json.dumps(
                        context,
                        ensure_ascii=False
                    )
                }

            ],

            response_format={
                "type": "json_object"
            },

            max_completion_tokens=900,
            temperature=0.1
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Empty AI response.")

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            # Some providers wrap otherwise valid JSON in explanatory text.
            start = content.find("{")
            if start < 0:
                raise ValueError("AI response did not contain a JSON object.")
            parsed, _ = json.JSONDecoder().raw_decode(content[start:])

        if not isinstance(parsed, dict):
            raise ValueError("AI response must be a JSON object.")

        # Remove provider-added fields before strict schema validation.
        allowed = {
            "summary",
            "key_findings",
            "missing_information",
            "recommended_actions",
        }

        sanitized = {
            key: parsed[key]
            for key in allowed
            if key in parsed
        }

        # The AI reviewer cannot waive mandatory human review.
        sanitized["human_review_required"] = True

        result = validate_review(sanitized)

        return {

            "provider": "Groq",

            "model": settings.GROQ_MODEL,

            "assessment_type": "llm_assisted_claim_review",

            "analysis": result,

            "is_fraud_probability": False,

            "risk_score_modified": False
        }

    except Exception as error:

        raise RuntimeError(
            f"AI review failed: {type(error).__name__}"
        ) from error
