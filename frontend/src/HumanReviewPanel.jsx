import React, { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Check,
  CheckCircle2,
  ClipboardCheck,
  Clock3,
  FileCheck2,
  FileText,
  History,
  Info,
  LockKeyhole,
  MessageSquareText,
  RotateCcw,
  Save,
  Send,
  ShieldCheck,
  UserRound,
  XCircle
} from "lucide-react";
import { apiFetch } from "./lib/api";

const CHECKS = [
  {
    key: "identity_verified",
    label: "Claimant identity verified",
    description: "Confirm claimant identity against the submitted records."
  },
  {
    key: "policy_verified",
    label: "Policy and coverage verified",
    description: "Check policy number, validity and applicable coverage."
  },
  {
    key: "incident_date_verified",
    label: "Incident date verified",
    description: "Independently verify the reported date of incident."
  },
  {
    key: "vehicle_details_verified",
    label: "Vehicle details verified",
    description: "Check vehicle ownership and identifying details."
  },
  {
    key: "documents_checked",
    label: "Supporting documents examined",
    description: "Inspect the submitted evidence and supporting documents."
  },
  {
    key: "discrepancies_assessed",
    label: "Discrepancies assessed",
    description: "Record explanations and assess unresolved discrepancies."
  }
];

const ACTIONS = [
  {
    key: "save",
    label: "Save progress",
    description: "Save the current examination without changing its outcome.",
    icon: Save,
    style: "neutral"
  },
  {
    key: "request_information",
    label: "Request information",
    description: "Record that additional information is required.",
    icon: MessageSquareText,
    style: "neutral"
  },
  {
    key: "return_for_verification",
    label: "Return for verification",
    description: "Send the claim back for further verification.",
    icon: RotateCcw,
    style: "neutral"
  },
  {
    key: "escalate",
    label: "Escalate review",
    description: "Escalate the case for senior examination.",
    icon: AlertTriangle,
    style: "warning"
  },
  {
    key: "recommend_approval",
    label: "Recommend approval",
    description: "Record a human recommendation for approval.",
    icon: CheckCircle2,
    style: "positive"
  },
  {
    key: "recommend_rejection",
    label: "Recommend rejection",
    description: "Record a human recommendation for rejection.",
    icon: XCircle,
    style: "danger"
  },
  {
    key: "complete_review",
    label: "Complete review record",
    description: "Close the human review record.",
    icon: FileCheck2,
    style: "primary"
  }
];

const statusLabel = value =>
  String(value || "pending")
    .replaceAll("_", " ")
    .replace(/\b\w/g, character => character.toUpperCase());

const formatDate = value => {
  if (!value) return "Not recorded";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not recorded";
  }

  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });
};

const formatAmount = value => {
  if (value === null || value === undefined || value === "") {
    return "Not provided";
  }

  const amount = Number(value);

  if (!Number.isFinite(amount)) {
    return "Not provided";
  }

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0
  }).format(amount);
};

const displayValue = value =>
  value === null || value === undefined || value === ""
    ? "Not provided"
    : String(value);

export default function HumanReviewPanel({
  claim,
  notify,
  record,
  currentUser
}) {
  const [review, setReview] = useState(null);
  const [checklist, setChecklist] = useState({});
  const [notes, setNotes] = useState("");
  const [evidence, setEvidence] = useState("");
  const [rationale, setRationale] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const claimId = claim?.id;

  const claimNumber =
    claim?.claim_number ||
    claim?.claimNumber ||
    (claimId !== undefined ? `Claim #${claimId}` : "Claim reference unavailable");

  const claimantName =
    claim?.claimant_name ||
    claim?.name ||
    "Claimant not provided";

  const insuranceType =
    claim?.insurance_type ||
    claim?.type ||
    "Not provided";

  const claimAmount =
    claim?.claimed_amount \u00A9
    claim?.amount;

  const claimRisk =
    claim?.risk_level ||
    claim?.risk ||
    "Not assessed";

  const reviewerName =
    review?.reviewer?.name ||
    currentUser ||
    "Not assigned";

  const reviewerRole =
    review?.reviewer?.role
      ? statusLabel(review.reviewer.role)
      : "Not supplied";

  const completedChecks = useMemo(
    () => CHECKS.filter(item => checklist[item.key]).length,
    [checklist]
  );

  const progress = Math.round(
    (completedChecks / CHECKS.length) * 100
  );

  const history = Array.isArray(review?.history)
    ? review.history
    : [];

  useEffect(() => {
    let active = true;

    async function loadReview() {
      setLoading(true);
      setError("");

      setReview(null);
      setChecklist({});
      setNotes("");
      setEvidence("");
      setRationale("");

      try {
        const result = await apiFetch(
          `/api/reviews/claims/${claimId}`
        );

        if (!active) return;

        const data = result?.review || null;

        setReview(data);
        setChecklist(data?.checklist || {});
        setNotes(data?.notes || "");
        setEvidence(
          Array.isArray(data?.evidence_references)
            ? data.evidence_references.join("\n")
            : ""
        );
        setRationale(data?.decision_rationale || "");
      } catch (err) {
        if (active) {
          setError(
            err.message || "Unable to load the human review record."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    if (claimId !== undefined && claimId !== null) {
      loadReview();
    } else {
      setError("A valid claim reference is required.");
      setLoading(false);
    }

    return () => {
      active = false;
    };
  }, [claimId]);

  async function submit(action) {
    if (saving) return;

    const requiresRationale = [
      "recommend_approval",
      "recommend_rejection",
      "complete_review"
    ].includes(action);

    if (requiresRationale && !rationale.trim()) {
      notify?.(
        "Enter a written rationale before recording this action.",
        "error"
      );
      return;
    }

    setSaving(true);

    try {
      const result = await apiFetch(
        `/api/reviews/claims/${claimId}`,
        {
          method: "PUT",
          body: JSON.stringify({
            checklist,
            notes,
            evidence_references: evidence
              .split("\n")
              .map(item => item.trim())
              .filter(Boolean),
            decision_rationale: rationale,
            action
          })
        }
      );

      setReview(result.review || null);

      if (result.review) {
        setChecklist(result.review.checklist || checklist);
      }

      record?.(
        "Human review updated",
        `${claimNumber}: ${statusLabel(action)}`
      );

      notify?.(
        result.message || "Human review successfully saved."
      );
    } catch (err) {
      notify?.(
        err.message || "Unable to save the human review.",
        "error"
      );
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <section className="human-review-panel">
        <div className="review-loading">
          <span className="review-loading-icon">
            <Activity size={21} />
          </span>
          <div>
            <strong>Loading examination workspace</strong>
            <p>Retrieving the review record for this claim.</p>
          </div>
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="human-review-panel">
        <div className="review-error">
          <AlertCircle size={21} />
          <div>
            <strong>Unable to open human review</strong>
            <p>{error}</p>
          </div>
        </div>
      </section>
    );
  }

  const isCompleted = review?.review_status === "completed";

  return (
    <section className="human-review-panel">

      {/* Workspace heading */}
      <div className="review-heading">
        <div className="review-heading-icon">
          <ClipboardCheck size={23} />
        </div>

        <div className="review-heading-copy">
          <span className="review-eyebrow">
            GOVERNANCE / HUMAN EXAMINATION
          </span>
          <h2>Human review</h2>
          <p>
            Independent examination and accountable claim assessment.
          </p>
        </div>

        <span className={`review-state ${isCompleted ? "is-complete" : ""}`}>
          <i />
          {statusLabel(review?.review_status)}
        </span>
      </div>

      {/* Claim overview */}
      <div className="review-claim-card">
        <div className="review-claim-top">
          <div>
            <span className="review-overline">CLAIM UNDER EXAMINATION</span>
            <strong className="review-claim-reference">
              {claimNumber}
            </strong>
          </div>

          <span className="review-type-chip">
            {statusLabel(insuranceType)}
          </span>
        </div>

        <div className="review-claim-details">
          <div>
            <span>Claimant</span>
            <strong>{claimantName}</strong>
          </div>

          <div>
            <span>Claim amount</span>
            <strong>{formatAmount(claimAmount)}</strong>
          </div>

          <div>
            <span>Risk classification</span>
            <strong>{statusLabel(claimRisk)}</strong>
          </div>

          <div>
            <span>Policy reference</span>
            <strong>
              {displayValue(
                claim?.policy_number || claim?.policyNumber
              )}
            </strong>
          </div>
        </div>
      </div>

      {/* Reviewer identity */}
      <div className="review-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">ACCOUNTABILITY</span>
            <h3>Examiner details</h3>
          </div>
          <UserRound size={19} />
        </div>

        <div className="review-reviewer-card">
          <div className="review-reviewer-avatar">
            <UserRound size={21} />
          </div>

          <div className="review-reviewer-info">
            <span>REVIEWER</span>
            <strong>{reviewerName}</strong>
            <small>
              {review?.reviewer?.email || ""}
            </small>
          </div>

          <div className="review-reviewer-role">
            <span>ROLE</span>
            <strong>{reviewerRole}</strong>
          </div>
        </div>

        {!review && (
          <p className="review-inline-info">
            <Info size={14} />
            A review record will be created by the backend when you first save an action.
          </p>
        )}
      </div>

      {/* Verification progress */}
      <div className="review-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">EXAMINATION PROGRESS</span>
            <h3>Verification checklist</h3>
          </div>

          <span className="review-progress-count">
            {completedChecks} / {CHECKS.length}
          </span>
        </div>

        <div className="review-progress-summary">
          <div>
            <strong>{progress}%</strong>
            <span>Verification completed</span>
          </div>
          <span className="review-progress-caption">
            {completedChecks === CHECKS.length
              ? "All checks completed"
              : `${CHECKS.length - completedChecks} checks remaining`}
          </span>
        </div>

        <div
          className="review-progress-track"
          role="progressbar"
          aria-valuenow={progress}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label="Verification completion"
        >
          <span style={{ width: `${progress}%` }} />
        </div>

        <div className="review-checklist">
          {CHECKS.map((item, index) => {
            const checked = !!checklist[item.key];

            return (
              <label
                className={`review-check-item ${checked ? "is-checked" : ""}`}
                key={item.key}
              >
                <input
                  type="checkbox"
                  checked={checked}
                  disabled={isCompleted || saving}
                  onChange={event => {
                    setChecklist(previous => ({
                      ...previous,
                      [item.key]: event.target.checked
                    }));
                  }}
                />

                <span className="review-check-indicator">
                  {checked ? <Check size={15} /> : index + 1}
                </span>

                <span className="review-check-copy">
                  <strong>{item.label}</strong>
                  <small>{item.description}</small>
                </span>

                <span className="review-check-status">
                  {checked ? "Verified" : "Pending"}
                </span>
              </label>
            );
          })}
        </div>
      </div>

      {/* Examiner notes */}
      <div className="review-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">EXAMINER OBSERVATIONS</span>
            <h3>Review notes</h3>
          </div>
          <MessageSquareText size={19} />
        </div>

        <label className="review-input-group">
          <span>Independent examination notes</span>
          <textarea
            rows={5}
            value={notes}
            disabled={isCompleted || saving}
            onChange={event => setNotes(event.target.value)}
            placeholder="Document what you independently examined, your observations, unresolved issues and follow-up requirements."
          />
          <small>
            Record factual observations and distinguish verified information from assumptions.
          </small>
        </label>
      </div>

      {/* Evidence references */}
      <div className="review-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">SUPPORTING MATERIAL</span>
            <h3>Evidence references</h3>
          </div>
          <FileText size={19} />
        </div>

        <label className="review-input-group">
          <span>Documents and evidence examined</span>
          <textarea
            rows={4}
            value={evidence}
            disabled={isCompleted || saving}
            onChange={event => setEvidence(event.target.value)}
            placeholder={"Enter one evidence reference per line.\nUse actual document names or reference identifiers."}
          />
          <small>
            These are examiner-entered references, not automatically verified documents.
          </small>
        </label>
      </div>

      {/* Decision rationale */}
      <div className="review-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">DECISION ACCOUNTABILITY</span>
            <h3>Assessment rationale</h3>
          </div>
          <ShieldCheck size={19} />
        </div>

        <label className="review-input-group">
          <span>Written rationale</span>
          <textarea
            rows={5}
            value={rationale}
            disabled={isCompleted || saving}
            onChange={event => setRationale(event.target.value)}
            placeholder="Explain the evidence considered, the reasoning behind your assessment and any outstanding limitations."
          />
          <small>
            A written rationale is required before recommendations or completion can be recorded.
          </small>
        </label>
      </div>

      {/* AI governance */}
      <div className="review-governance-note">
        <div className="review-governance-icon">
          <ShieldCheck size={19} />
        </div>

        <div>
          <strong>Human judgement remains authoritative</strong>
          <p>
            AI findings, risk scores and similarity results are advisory.
            A discrepancy is a reason to investigate, not proof of fraud.
            Approval and rejection recommendations must be based on
            independently examined evidence and human judgement.
          </p>
        </div>
      </div>

      {/* Review actions */}
      {!isCompleted && (
        <div className="review-section review-actions-section">
          <div className="review-section-heading">
            <div>
              <span className="review-overline">WORKFLOW CONTROLS</span>
              <h3>Review actions</h3>
            </div>
            <LockKeyhole size={19} />
          </div>

          <p className="review-actions-description">
            Select an action to record the current examination state.
            Recommendations remain human-entered decisions.
          </p>

          <div className="review-action-grid">
            {ACTIONS.map(action => {
              const Icon = action.icon;

              return (
                <button
                  type="button"
                  key={action.key}
                  className={`review-action review-action-${action.style}`}
                  disabled={saving}
                  onClick={() => submit(action.key)}
                >
                  <span className="review-action-icon">
                    {saving
                      ? <Activity size={17} />
                      : <Icon size={17} />}
                  </span>

                  <span className="review-action-copy">
                    <strong>
                      {saving ? "Saving…" : action.label}
                    </strong>
                    <small>{action.description}</small>
                  </span>

                  <ArrowRight size={15} className="review-action-arrow" />
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Completed state */}
      {isCompleted && (
        <div className="review-completed-banner">
          <CheckCircle2 size={22} />
          <div>
            <strong>Human review completed</strong>
            <p>
              This review record is closed and displayed in read-only mode.
            </p>
            <small>
              Completed: {formatDate(review?.completed_at)}
            </small>
          </div>
        </div>
      )}

      {/* Review history */}
      <div className="review-section review-history-section">
        <div className="review-section-heading">
          <div>
            <span className="review-overline">AUDIT TRAIL</span>
            <h3>Review history</h3>
          </div>
          <History size={19} />
        </div>

        {history.length > 0 ? (
          <div className="review-timeline">
            {[...history].reverse().map((event, index) => (
              <article
                className="review-timeline-item"
                key={`${event.at || "event"}-${index}`}
              >
                <span className="review-timeline-dot">
                  <Clock3 size={13} />
                </span>

                <div className="review-timeline-content">
                  <div className="review-timeline-top">
                    <strong>
                      {statusLabel(event.action)}
                    </strong>
                    <span>{formatDate(event.at)}</span>
                  </div>

                  <small>
                    Recorded by {event.actor_name || "Reviewer not supplied"}
                  </small>
                </div>
              </article>
            ))}
          </div>
        ) : (
          <div className="review-history-empty">
            <History size={20} />
            <div>
              <strong>No review activity recorded yet</strong>
              <p>
                Actions recorded through this workspace will appear here.
              </p>
            </div>
          </div>
        )}
      </div>

      <div className="review-footer">
        <span>
          <ShieldCheck size={14} />
          Human-led examination
        </span>
        <span>
          {review?.updated_at
            ? `Last updated ${formatDate(review.updated_at)}`
            : "No saved review changes"}
        </span>
      </div>
    </section>
  );
}