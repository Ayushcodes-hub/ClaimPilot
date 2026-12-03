import json
import logging

from groq import Groq

from backend.app.core.config import settings


logger = logging.getLogger(__name__)


REQUIRED_FIELDS = {
    "summary",
    "key_findings",
    "missing_information",
    "recommended_actions",
    "human_review_required",
}


def validate_review(data):
    if not isinstance(data, dict):
        raise ValueError("AI response must be a JSON object.")

    if set(data) != REQUIRED_FIELDS:
        missing = REQUIRED_FIELDS - set(data)
        unexpected = set(data) - REQUIRED_FIELDS

        raise ValueError(
            f"Invalid AI response schema: expected schema. "
            f"Missing fields: {sorted(missing)}. "
            f"Unexpected fields: {sorted(unexpected)}."
        )

    if not isinstance(data["summary"], str):
        raise ValueError("Invalid summary.")

    data["summary"] = data["summary"].strip()

    for field in (
        "key_findings",
        "missing_information",
        "recommended_actions",
    ):
        value = data[field]

        if isinstance(value, str):
            value = value.strip()
            value = [value] if value else []

        if not isinstance(value, list):
            raise ValueError(f"Invalid field: {field}")

        if not all(isinstance(item, str) for item in value):
            raise ValueError(f"Invalid field values: {field}")

        data[field] = [
            item.strip()
            for item in value
            if item.strip()
        ]

    if not isinstance(data["human_review_required"], bool):
        raise ValueError("Invalid human review flag.")

    # AI cannot waive mandatory human review.
    data["human_review_required"] = True

    return data


def parse_json_response(content):
    if not content or not content.strip():
        raise ValueError("Groq returned an empty response.")

    content = content.strip()

    # Handle Markdown JSON fences.
    if content.startswith("```"):
        lines = content.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        content = "\n".join(lines).strip()

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        # Recover a JSON object if the provider adds surrounding text.
        start = content.find("{")

        if start < 0:
            raise ValueError(
                "Groq response did not contain a JSON object."
            )

        parsed, _ = json.JSONDecoder().raw_decode(content[start:])

    if not isinstance(parsed, dict):
        raise ValueError("Groq response must contain a JSON object.")

    return parsed



def _short_text(value, limit=200):
    if value is None:
        return None
    return str(value).strip()[:limit]


def _short_list(value, limit=5, text_limit=200):
    if not isinstance(value, list):
        return []
    return [
        _short_text(item, text_limit)
        for item in value[:limit]
        if item is not None
    ]


def _compact_investigation_context(context):
    """Keep decision-relevant findings; exclude raw OCR and verbose traces."""
    if not isinstance(context, dict):
        return {}

    compact = {}

    document_block = context.get("document_analysis") or {}
    document_result = (
        document_block.get("result", {})
        if isinstance(document_block, dict) else {}
    )
    documents = (
        document_result.get("documents", [])
        if isinstance(document_result, dict) else []
    )

    compact_documents = []
    for doc in documents[:5]:
        if not isinstance(doc, dict):
            continue

        extraction = doc.get("extraction_result") or {}
        information = (
            extraction.get("insurance_information") or {}
            if isinstance(extraction, dict) else {}
        )

        compact_documents.append({
            "processing_status": _short_text(doc.get("processing_status"), 40),
            "classification": _short_text(doc.get("classification_category"), 60),
            "extracted_fields": {
                key: _short_text(information.get(key), 80)
                for key in (
                    "insurance_type", "claim_number",
                    "policy_number", "incident_date", "claimed_amount"
                )
                if information.get(key) is not None
            },
            "human_verification_required": True,
        })

    compact["document_analysis"] = {
        "status": _short_text(document_block.get("status"), 30)
        if isinstance(document_block, dict) else "unavailable",
        "documents_examined": len(documents),
        "documents": compact_documents,
        "raw_ocr_included": False,
    }

    evidence_block = context.get("evidence_correlation") or {}
    evidence_result = (
        evidence_block.get("result", {})
        if isinstance(evidence_block, dict) else {}
    )
    evidence_rows = (
        evidence_result.get("document_evidence", [])
        if isinstance(evidence_result, dict) else []
    )

    compact_evidence = []
    for document in evidence_rows[:5]:
        if not isinstance(document, dict):
            continue
        comparisons = document.get("comparisons", [])
        compact_evidence.append({
            "comparisons": [
                {
                    "field": _short_text(row.get("field"), 40),
                    "comparison": _short_text(row.get("comparison"), 30),
                    "verification_status": _short_text(
                        row.get("verification_status"), 40
                    ),
                }
                for row in comparisons[:5]
                if isinstance(row, dict)
            ],
            "human_verification_required": True,
        })

    compact["evidence_correlation"] = {
        "documents_examined": (
            evidence_result.get("documents_examined", 0)
            if isinstance(evidence_result, dict) else 0
        ),
        "document_evidence": compact_evidence,
        "warning": "Extracted values are unverified; mismatches require human verification.",
    }

    trace = context.get("planner_trace", [])
    compact["planner_trace"] = [
        {
            "agent": _short_text(item.get("agent"), 50),
            "status": _short_text(item.get("status"), 30),
        }
        for item in trace[-5:]
        if isinstance(item, dict)
    ] if isinstance(trace, list) else []

    observations = context.get("planner_observations", [])
    compact["planner_observations"] = [
        {
            "selected_agent": _short_text(item.get("selected_agent"), 50),
            "planner_source": _short_text(item.get("planner_source"), 50),
            "reason": _short_text(item.get("reason"), 120),
        }
        for item in observations[-4:]
        if isinstance(item, dict)
    ] if isinstance(observations, list) else []

    return compact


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

    if isinstance(structured_model_analysis, dict):
        structured_signal = {
            key: structured_model_analysis.get(key)
            for key in (
                "status",
                "model_name",
                "model_scope",
                "model_score",
                "decision_threshold",
                "threshold_exceeded",
                "signal",
                "score_interpretation",
                "is_fraud_probability",
                "human_review_required",
            )
        }

    risk_reasons = risk_assessment.get(
        "risk_reasons",
        risk_assessment.get("reasons", [])
    )

    context = {
        "insurance_type": claim.get("insurance_type"),
        "incident_date": claim.get("incident_date"),
        "claimed_amount": claim.get("claimed_amount"),
        "description": str(claim.get("description") or "")[:1200],
        "rule_based_risk": {
            "score": risk_assessment.get("risk_score"),
            "level": risk_assessment.get("risk_level"),
            "reasons": _short_list(risk_reasons, limit=8, text_limit=180),
            "recommendation": _short_text(
                risk_assessment.get("recommendation"), 250
            ),
        },
        "structured_model_signal": structured_signal,
        "investigation_context": _compact_investigation_context(
            investigation_context
        ),
        "similar_claims": [
            {
                "insurance_type": item.get("insurance_type"),
                "similarity_score": item.get("similarity_score"),
                "status": item.get("status"),
            }
            for item in (similar_claims or [])[:3]
            if isinstance(item, dict)
        ],
    }

    system_prompt = (
        "You are ClaimPilot's insurance claims review assistant. "
        "Return only a valid JSON object with exactly these keys: "
        "summary, key_findings, missing_information, "
        "recommended_actions, human_review_required. "

        "The summary must be a concise explanation of the available "
        "evidence. The three list fields must always be JSON arrays "
        "of strings. human_review_required must be true. "

        "Use only supplied evidence. Never invent facts. "
        "Never declare a claimant fraudulent or estimate fraud "
        "probability. "

        "The FT-Transformer output is an uncalibrated model score, "
        "not a probability or proof of fraud. A threshold-exceeded "
        "result is only an investigation signal. "

        "Similarity and duplicate indicators are not proof of "
        "wrongdoing. Missing information is a verification gap, "
        "not evidence of fraud. "

        "Never recommend automatic rejection or denial. "
        "The deterministic risk score must not be modified. "
        "A qualified human reviewer makes every final decision."
    )

    client = Groq(
        api_key=settings.GROQ_API_KEY
    )

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        context,
                        ensure_ascii=False,
                        default=str,
                    ),
                },
            ],

            response_format={
                "type": "json_object"
            },

            # Required for the configured GPT-OSS model's
            # compatible JSON response configuration.
            include_reasoning=False,
            reasoning_effort="low",

            max_completion_tokens=1200,
            temperature=0.1,
        )

        if not response.choices:
            raise ValueError("Groq returned no completion choices.")

        choice = response.choices[0]
        message = choice.message

        content = message.content

        if not content:
            raise ValueError(
                "Groq returned an empty review. "
                f"Finish reason: {choice.finish_reason}"
            )

        parsed = parse_json_response(content)

        # Only accept the fields belonging to our defined schema.
        sanitized = {
            key: parsed[key]
            for key in (
                "summary",
                "key_findings",
                "missing_information",
                "recommended_actions",
            )
            if key in parsed
        }

        # The model cannot override the human-review requirement.
        sanitized["human_review_required"] = True

        result = validate_review(sanitized)

        return {
            "provider": "Groq",
            "model": settings.GROQ_MODEL,
            "assessment_type": "llm_assisted_claim_review",
            "analysis": result,
            "is_fraud_probability": False,
            "risk_score_modified": False,
            "human_review_required": True,
        }

    except Exception as error:
        status_code = getattr(error, "status_code", None)

        provider_message = getattr(error, "message", None)

        if not isinstance(provider_message, str):
            provider_message = str(error)

        # Never expose the API credential in error messages.
        if settings.GROQ_API_KEY:
            provider_message = provider_message.replace(
                settings.GROQ_API_KEY,
                "[REDACTED]"
            )

        provider_message = provider_message[:500]

        error_description = (
            f"AI review failed: {type(error).__name__}"
        )

        if status_code:
            error_description += f" (HTTP {status_code})"

        if provider_message:
            error_description += f": {provider_message}"

        logger.error(
            "ClaimPilot Groq review failed: %s",
            error_description,
        )

        raise RuntimeError(error_description) from error


