from types import SimpleNamespace

from backend.app.agents.claim_investigation import (
    correlate_document_evidence,
    select_next_agent,
)


def test_planner_selects_risk_agent_first():
    state = {
        "completed": [],
        "motor_details_available": True,
        "has_description": True,
        "has_candidates": True,
        "has_documents": True,
        "groq_enabled": True,
    }
    assert select_next_agent(state) == "Risk Agent"


def test_planner_selects_dl_agent_after_risk():
    state = {
        "completed": ["Risk Agent"],
        "motor_details_available": True,
        "has_description": True,
        "has_candidates": True,
        "has_documents": True,
        "groq_enabled": True,
    }
    assert select_next_agent(state) == "DL Agent"


def test_planner_stops_when_no_actions_are_eligible():
    state = {
        "completed": [
            "Risk Agent",
            "DL Agent",
            "Similarity Agent",
            "Document Agent",
            "Evidence Agent",
            "Groq Investigation Agent",
        ],
        "motor_details_available": True,
        "has_description": True,
        "has_candidates": True,
        "has_documents": True,
        "groq_enabled": True,
    }
    assert select_next_agent(state) is None


def test_document_evidence_marks_policy_mismatch_unverified():
    claim = SimpleNamespace(
        policy_number="POLICY-12345",
        claim_number="CP-1234567890",
    )
    document = SimpleNamespace(
        id="document-1",
        original_filename="policy.pdf",
        extraction_result={
            "insurance_information": {
                "policy_number": "POLICY-99999",
                "claim_number": "CP-1234567890",
                "dates_found": [],
                "amounts_found": [],
            }
        },
    )

    result = correlate_document_evidence(claim, [document])
    comparisons = result["document_evidence"][0]["comparisons"]

    assert comparisons[0]["comparison"] == "mismatch"
    assert comparisons[0]["verification_status"] == "unverified_extraction"
    assert comparisons[1]["comparison"] == "match"

def test_report_agent_waits_until_eligible_specialists_finish():
    from backend.app.agents.claim_investigation import (
        _available_tools,
        REPORT_AGENT,
    )

    eligible = ["Risk Agent", "DL Agent", "Document Agent"]
    executed = {"Risk Agent"}

    assert _available_tools(eligible, executed, True) == [
        "DL Agent", "Document Agent"
    ]

    executed.update({"DL Agent", "Document Agent"})
    assert _available_tools(eligible, executed, True) == [REPORT_AGENT]
    assert _available_tools(eligible, executed, False) == []
