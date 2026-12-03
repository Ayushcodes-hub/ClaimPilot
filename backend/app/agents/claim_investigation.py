"""Bounded, evidence-driven agentic investigation for motor claims."""
import json
from typing import Any

from backend.app.core.config import settings

MAX_AGENT_STEPS = 8

SPECIALISTS = [
    "Risk Agent",
    "DL Agent",
    "Similarity Agent",
    "Document Agent",
    "Evidence Agent",
]
REPORT_AGENT = "Groq Investigation Agent"


def _value(obj: Any, key: str, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


def _normalized(value):
    return str(value).strip().casefold() if value is not None else None


def _document_relevance(document, claim):
    """Determine whether a document is eligible for claim-field comparison."""
    extraction = getattr(document, "extraction_result", None) or {}
    classification = extraction.get("classification") or {}

    category = (
        getattr(document, "classification_category", None)
        or classification.get("category")
    )
    classification_status = (
        extraction.get("classification_status")
        or classification.get("classification_status")
    )

    claim_type = str(
        getattr(claim, "insurance_type", "") or ""
    ).strip().casefold()

    category = str(category or "").strip().casefold()

    # Support documents uploaded before relevance metadata existed.
    if not category:
        relevance = "unclassified"
    elif classification_status not in (None, "completed"):
        relevance = (
            "ambiguous"
            if classification_status == "ambiguous"
            else "classification_review"
        )
    elif category != claim_type:
        relevance = "category_mismatch"
    else:
        relevance = "potentially_relevant"

    return {
        "classification_category": category or None,
        "classification_status": classification_status or "legacy_record",
        "relevance_status": relevance,
    }


def correlate_document_evidence(claim, documents):
    """Compare only potentially relevant documents; OCR remains unverified."""
    comparisons = []
    excluded = []

    for document in documents:
        relevance = _document_relevance(document, claim)

        if relevance["relevance_status"] != "potentially_relevant":
            excluded.append({
                "document_id": document.id,
                "filename": document.original_filename,
                **relevance,
                "reason": (
                    "Document was not compared because its classification "
                    "does not establish compatibility with this claim."
                ),
                "human_verification_required": True,
            })
            continue

        extraction = document.extraction_result or {}
        information = extraction.get("insurance_information") or {}

        fields = (
            ("policy_number", claim.policy_number),
            ("claim_number", claim.claim_number),
        )

        rows = []

        for field, claim_value in fields:
            extracted = information.get(field)

            if not extracted or not claim_value:
                status = "not_comparable"
            elif _normalized(extracted) == _normalized(claim_value):
                status = "match"
            else:
                status = "mismatch"

            rows.append({
                "field": field,
                "claim_value": claim_value,
                "extracted_value": extracted,
                "comparison": status,
                "verification_status": "unverified_extraction",
            })

        comparisons.append({
            "document_id": document.id,
            "filename": document.original_filename,
            "comparisons": rows,
            "dates_found": information.get("dates_found", []),
            "amounts_found": information.get("amounts_found", []),
            **relevance,
            "human_verification_required": True,
        })

    return {
        "documents_examined": len(documents),
        "eligible_documents": len(comparisons),
        "excluded_documents": excluded,
        "excluded_document_count": len(excluded),
        "document_evidence": comparisons,
        "warning": (
            "Only potentially relevant documents were compared. "
            "Extracted values remain unverified. A mismatch is a "
            "verification request, not proof of fraud."
        ),
    }


def select_next_agent(state):
    """Deterministic fallback planner and compatibility helper."""
    completed = state["completed"]
    if "Risk Agent" not in completed:
        return "Risk Agent"
    if state["motor_details_available"] and "DL Agent" not in completed:
        return "DL Agent"
    if state["has_description"] and state["has_candidates"] and "Similarity Agent" not in completed:
        return "Similarity Agent"
    if state["has_documents"] and "Document Agent" not in completed:
        return "Document Agent"
    if state["has_documents"] and "Evidence Agent" not in completed:
        return "Evidence Agent"
    if state["groq_enabled"] and REPORT_AGENT not in completed:
        return REPORT_AGENT
    return None


def _available_tools(eligible, executed, groq_enabled):
    """Keep report generation behind all eligible specialist checks."""
    remaining = [name for name in eligible if name not in executed]
    if remaining:
        return remaining
    return [REPORT_AGENT] if groq_enabled and REPORT_AGENT not in executed else []



def _planner_result_summary(results):
    """Give the planner concise outcomes, never raw OCR or full agent payloads."""
    summary = {}

    for name, block in results.items():
        if not isinstance(block, dict):
            continue

        item = {"status": block.get("status")}
        result = block.get("result")

        if name == "Risk Agent" and isinstance(result, dict):
            item["findings"] = {
                key: result.get(key)
                for key in ("risk_score", "risk_level", "recommendation")
                if result.get(key) is not None
            }
            reasons = result.get("risk_reasons", result.get("reasons", []))
            item["reasons"] = [
                str(reason)[:120] for reason in reasons[:3]
            ] if isinstance(reasons, list) else []

        elif name == "DL Agent" and isinstance(result, dict):
            item["findings"] = {
                key: result.get(key)
                for key in (
                    "status", "model_name", "model_score",
                    "signal", "human_review_required"
                )
                if result.get(key) is not None
            }

        elif name == "Similarity Agent" and isinstance(result, list):
            item["matches"] = [
                {
                    "similarity_score": match.get("similarity_score"),
                    "status": match.get("status"),
                }
                for match in result[:3]
                if isinstance(match, dict)
            ]

        elif name == "Document Agent" and isinstance(result, dict):
            docs = result.get("documents", [])
            item["documents_examined"] = len(docs) if isinstance(docs, list) else 0

        elif name == "Evidence Agent" and isinstance(result, dict):
            item["documents_examined"] = result.get("documents_examined", 0)
            item["warning"] = str(result.get("warning", ""))[:160]

        summary[name] = item

    return summary


def _planner_decision(state, available):
    """Ask Groq to choose the next allowlisted investigation tool."""
    if not settings.GROQ_API_KEY:
        return None, "planner_unavailable_no_groq_key"
    if not available:
        return {"action": "finish", "reason": "No eligible tools remain."}, "planner_no_tools"

    from groq import Groq

    observations = {
        "claim_context": state["claim_context"],
        "completed_agents": state["completed"],
        "agent_results": _planner_result_summary(state["results"]),
        "available_tools": available,
        "instruction": (
            "Choose the single most useful next tool based on the evidence and gaps. "
            "Do not repeat completed agents. You may finish if remaining tools add no value. "
            "The final report tool may be selected when ready. Never infer fraud from a score, "
            "similarity or OCR mismatch. Return JSON only: "
            '{"action":"run_agent","agent":"one exact available tool","reason":"..."} '
            'or {"action":"finish","reason":"..."}.'
        ),
    }
    response = Groq(api_key=settings.GROQ_API_KEY).chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": "You are ClaimPilot's bounded investigation planner. Select only from the supplied allowlist. Return valid JSON only."},
            {"role": "user", "content": json.dumps(observations, default=str, ensure_ascii=False)[:6000]},
        ],
        response_format={"type": "json_object"},
        include_reasoning=False,
        reasoning_effort="low",
        max_completion_tokens=180,
        temperature=0.1,
    )
    raw = response.choices[0].message.content or "{}"
    decision = json.loads(raw)
    if not isinstance(decision, dict):
        return None, "planner_invalid_response"
    if decision.get("action") == "finish":
        return decision, "groq_planner"
    if decision.get("action") == "run_agent" and decision.get("agent") in available:
        return decision, "groq_planner"
    return None, "planner_rejected_invalid_tool"


def run_investigation(claim, claim_data, candidates, documents, db, owner_id):
    """Plan, execute, observe and replan using bounded specialist tools."""
    state = {
        "completed": [],
        "results": {},
        "motor_details_available": isinstance(claim.motor_details, dict) and bool(claim.motor_details),
        "has_description": bool((claim.description or "").strip()),
        "has_candidates": bool(candidates),
        "has_documents": bool(documents),
        "groq_enabled": bool(settings.GROQ_API_KEY),
        "claim_context": {
            "claim_id": claim.id,
            "insurance_type": claim.insurance_type,
            "claimed_amount": claim.claimed_amount,
            "description": (claim.description or "")[:500],
            "motor_details_available": isinstance(claim.motor_details, dict) and bool(claim.motor_details),
            "documents_count": len(documents),
            "same_owner_motor_candidates": len(candidates),
        },
    }
    trace, skipped = [], []
    executed = set()

    eligible = ["Risk Agent"]
    if state["motor_details_available"]:
        eligible.append("DL Agent")
    else:
        skipped.append({"agent": "DL Agent", "reason": "Motor details unavailable."})
    if state["has_description"] and state["has_candidates"]:
        eligible.append("Similarity Agent")
    else:
        skipped.append({"agent": "Similarity Agent", "reason": "Description or eligible same-owner motor candidates unavailable."})
    if state["has_documents"]:
        eligible.extend(["Document Agent", "Evidence Agent"])
    else:
        skipped.extend([
            {"agent": "Document Agent", "reason": "No linked documents."},
            {"agent": "Evidence Agent", "reason": "No persisted document evidence."},
        ])

    if not state["groq_enabled"]:
        skipped.append({"agent": REPORT_AGENT, "reason": "GROQ_API_KEY is not configured."})

    def execute(name, operation):
        try:
            output = operation()
            state["results"][name] = {"status": "completed", "result": output}
            trace.append({"agent": name, "status": "completed"})
        except Exception as error:
            error_message = str(error) or "No error message provided."
            if settings.GROQ_API_KEY:
                error_message = error_message.replace(
                    settings.GROQ_API_KEY, "[REDACTED]"
                )
            error_message = error_message[:500]

            state["results"][name] = {
                "status": "unavailable",
                "error": type(error).__name__,
                "message": error_message,
            }
            trace.append({
                "agent": name,
                "status": "unavailable",
                "error": type(error).__name__,
                "message": error_message,
            })
        state["completed"].append(name)
        executed.add(name)

    def run_report():
        from backend.app.intelligence.ai.reviewer import review_claim
        return review_claim(
            claim=claim_data,
            risk_assessment=(state["results"].get("Risk Agent", {}).get("result") or {}),
            similar_claims=(state["results"].get("Similarity Agent", {}).get("result") or []),
            structured_model_analysis=state["results"].get("DL Agent", {}).get("result"),
            investigation_context={
                "document_analysis": state["results"].get("Document Agent", {}),
                "evidence_correlation": state["results"].get("Evidence Agent", {}),
                "planner_trace": trace,
                "planner_observations": state["planner_observations"],
            },
        )

    state["planner_observations"] = []
    termination = "step_limit"
    planner_mode = (
        "groq_dynamic_with_deterministic_fallback"
        if state["groq_enabled"]
        else "deterministic_only_no_groq_key"
    )

    # Risk assessment is mandatory and always runs first.
    from backend.app.intelligence.risk.engine import assess_claim
    execute("Risk Agent", lambda: assess_claim(
        claim_data, db=db, exclude_claim_id=claim.id, owner_id=owner_id
    ))

    while len(trace) < MAX_AGENT_STEPS:
        available = _available_tools(
            eligible, executed, state["groq_enabled"]
        )

        if not available:
            termination = "all_eligible_tools_executed"
            break

        decision = None
        source = "deterministic_fallback"
        if state["groq_enabled"]:
            try:
                decision, source = _planner_decision(state, available)
            except Exception as error:
                source = "planner_fallback_" + type(error).__name__

        if decision is None:
            fallback = select_next_agent({
                **state,
                "completed": state["completed"],
            })
            selected = fallback if fallback in available else (
                available[0] if available else None
            )
            reason = source
        elif decision.get("action") == "finish":
            pending_specialists = [
                name for name in eligible if name not in executed
            ]
            if pending_specialists:
                selected = select_next_agent({
                    **state,
                    "completed": state["completed"],
                })
                if selected not in available:
                    selected = available[0]
                reason = (
                    "Planner finish deferred: eligible specialist checks "
                    "must run before report generation."
                )
                source = "bounded_planner_finish_guard"
            else:
                termination = "planner_finished: " + str(
                    decision.get("reason", "")
                )[:200]
                break
        else:
            selected = decision["agent"]
            reason = str(decision.get("reason", ""))[:300]

        if not selected:
            termination = "no_next_action"
            break

        state["planner_observations"].append({
            "selected_agent": selected,
            "planner_source": source,
            "reason": reason,
            "available_tools": available,
        })

        if selected == "DL Agent":
            from backend.app.intelligence.deep_learning.inference import predict_claim
            execute(selected, lambda: predict_claim(claim.insurance_type, claim.motor_details))
        elif selected == "Similarity Agent":
            from backend.app.intelligence.semantic.engine import find_similar_claims
            execute(selected, lambda: find_similar_claims(
                source_claim=claim, candidate_claims=candidates, top_k=5
            ))
        elif selected == "Document Agent":
            def inspect_documents():
                summaries = []

                for doc in documents:
                    extraction = doc.extraction_result or {}
                    classification = extraction.get("classification") or {}
                    relevance = _document_relevance(doc, claim)

                    summaries.append({
                        "document_id": doc.id,
                        "filename": doc.original_filename,
                        "processing_status": doc.processing_status,
                        "classification_category": (
                            relevance["classification_category"]
                        ),
                        "classification_status": (
                            relevance["classification_status"]
                        ),
                        "relevance_status": relevance["relevance_status"],
                        "category_evidence": (
                            classification.get("category_evidence", [])
                            if isinstance(classification, dict) else []
                        ),
                        "human_verification_required": True,
                    })

                return {
                    "source": "persisted_document_classification",
                    "ocr_reprocessed": False,
                    "documents_examined": len(summaries),
                    "documents": summaries,
                    "warning": (
                        "Document extraction does not establish relevance "
                        "or verify the authenticity of evidence."
                    ),
                }
            execute(selected, inspect_documents)
        elif selected == "Evidence Agent":
            execute(selected, lambda: correlate_document_evidence(claim, documents))
        elif selected == REPORT_AGENT:
            execute(selected, run_report)
            termination = "investigation_report_generated"
            break

    # Always attempt a final report if configured and not already generated.
    if state["groq_enabled"] and REPORT_AGENT not in executed:
        if len(trace) < MAX_AGENT_STEPS:
            execute(REPORT_AGENT, run_report)
            termination = "final_report_generated_after_planning"
        else:
            skipped.append({"agent": REPORT_AGENT, "reason": "Execution step budget exhausted."})

    results = state["results"]
    risk = results.get("Risk Agent", {})
    report_result = results.get(REPORT_AGENT, {})
    workflow_complete = (
        risk.get("status") == "completed"
        and all(item["status"] == "completed" for item in trace)
        and (
            not state["groq_enabled"]
            or report_result.get("status") == "completed"
        )
    )
    return {
        "success": workflow_complete,
        "status": "completed" if workflow_complete else "partial",
        "investigation_type": "agentic_motor_claim_investigation",
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "insurance_type": "motor",
        "orchestration": {
            "planner": "Groq Dynamic Investigation Planner",
            "planner_mode": planner_mode,
            "max_agent_steps": MAX_AGENT_STEPS,
            "steps_executed": len(trace),
            "termination": termination,
            "executed_agents": [item["agent"] for item in trace],
            "skipped_agents": skipped,
            "agent_trace": trace,
            "planning_decisions": state["planner_observations"],
        },
        "rule_based_assessment": risk.get("result"),
        "dl_agent": results.get("DL Agent", {}),
        "semantic_analysis": {
            "result": results.get("Similarity Agent", {}).get("result"),
            "status": results.get("Similarity Agent", {}).get("status", "skipped"),
            "is_fraud_probability": False,
        },
        "document_analysis": results.get("Document Agent", {}),
        "evidence_correlation": results.get("Evidence Agent", {}),
        "groq_investigation": results.get(REPORT_AGENT, {}),
        "decision_boundary": {
            "human_review_required": True,
            "automatic_decision": False,
            "automatic_denial": False,
            "fraud_declaration": False,
            "is_fraud_probability": False,
            "model_score_is_probability": False,
            "risk_score_modified": False,
            "final_decision_authority": "qualified_human_investigator",
        },
    }



