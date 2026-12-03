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


def correlate_document_evidence(claim, documents):
    """Correlate persisted extracted values; OCR remains unverified."""
    comparisons = []
    for document in documents:
        extraction = document.extraction_result or {}
        information = extraction.get("insurance_information") or {}
        fields = (("policy_number", claim.policy_number),
                  ("claim_number", claim.claim_number))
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
            "classification": getattr(document, "classification_category", None),
            "human_verification_required": True,
        })
    return {
        "documents_examined": len(documents),
        "document_evidence": comparisons,
        "warning": "Extracted values are unverified. A mismatch is a verification request, not proof of fraud.",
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
        "agent_results": state["results"],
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
            {"role": "user", "content": json.dumps(observations, default=str, ensure_ascii=False)[:18000]},
        ],
        response_format={"type": "json_object"},
        include_reasoning=False,
        reasoning_effort="low",
        max_completion_tokens=1000,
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
            "description": (claim.description or "")[:2000],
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
            state["results"][name] = {"status": "unavailable", "error": type(error).__name__}
            trace.append({"agent": name, "status": "unavailable", "error": type(error).__name__})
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
    planner_mode = "groq_dynamic_with_deterministic_fallback"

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
                return {
                    "source": "persisted_document_extraction",
                    "ocr_reprocessed": False,
                    "documents": [{
                        "document_id": doc.id,
                        "filename": doc.original_filename,
                        "processing_status": doc.processing_status,
                        "classification_category": getattr(doc, "classification_category", None),
                        "extraction_result": doc.extraction_result or {},
                        "human_verification_required": True,
                    } for doc in documents],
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
    return {
        "success": risk.get("status") == "completed",
        "status": "completed" if risk.get("status") == "completed" and all(
            item["status"] == "completed" for item in trace
        ) else "partial",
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



