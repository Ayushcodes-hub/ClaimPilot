import json
import threading
from pathlib import Path

import torch

from backend.app.models.ft_transformer import FTTransformer

from backend.app.intelligence.deep_learning.preprocessing import (
    FeatureValidationError,
    preprocess_features,
    validate_metadata
)


PROJECT_ROOT = Path(__file__).resolve().parents[4]

ARTIFACT_DIR = (
    PROJECT_ROOT
    / "backend"
    / "app"
    / "models"
    / "artifacts"
)

CHECKPOINT_PATH = (
    ARTIFACT_DIR
    / "claimpilot_ft_transformer.pt"
)

METADATA_PATH = (
    ARTIFACT_DIR
    / "claimpilot_model_metadata.json"
)

_model = None
_metadata = None
_model_lock = threading.Lock()
_load_error = None


def _load_model():

    global _model, _metadata, _load_error

    if _model is not None and _metadata is not None:
        return _model, _metadata

    with _model_lock:

        if _model is not None and _metadata is not None:
            return _model, _metadata

        if not CHECKPOINT_PATH.is_file():
            raise RuntimeError("Model checkpoint is missing.")

        if not METADATA_PATH.is_file():
            raise RuntimeError("Model metadata is missing.")

        try:

            metadata = json.loads(
                METADATA_PATH.read_text(encoding="utf-8-sig")
            )

            validate_metadata(metadata)

            if metadata.get("scope") != "motor_insurance_claims_only":
                raise RuntimeError(
                    "Unexpected model scope."
                )

            config = metadata["model_config"]

            model = FTTransformer(
                n_num=len(metadata["numeric_columns"]),
                category_cardinalities=metadata[
                    "category_cardinalities"
                ],
                d_model=int(config["d_model"]),
                n_heads=int(config["n_heads"]),
                n_layers=int(config["n_layers"]),
                dropout=float(config["dropout"])
            )

            state_dict = torch.load(
                CHECKPOINT_PATH,
                map_location="cpu",
                weights_only=True
            )

            # Strict loading prevents silent architecture mismatches.
            model.load_state_dict(
                state_dict,
                strict=True
            )

            model.eval()

            _model = model
            _metadata = metadata
            _load_error = None

            return _model, _metadata

        except Exception as exc:

            _load_error = type(exc).__name__

            raise RuntimeError(
                f"FT-Transformer loading failed: {_load_error}"
            ) from exc


def get_model_status():

    return {
        "model_name": "ClaimPilot FT-Transformer",
        "scope": "motor_insurance_claims_only",
        "artifacts_present": (
            CHECKPOINT_PATH.is_file()
            and METADATA_PATH.is_file()
        ),
        "loaded": _model is not None,
        "load_error": _load_error,
        "device": "cpu",
        "score_interpretation": (
            "uncalibrated_model_score_not_probability"
        )
    }


def predict_claim(insurance_type, motor_details=None):

    insurance_type = str(
        insurance_type or ""
    ).strip().lower()

    # Health insurance is deliberately excluded.
    if insurance_type == "health":

        return {
            "status": "not_applicable",
            "reason": (
                "The trained model supports motor insurance claims only."
            ),
            "model_scope": "motor_insurance_claims_only",
            "human_review_required": True,
            "is_fraud_probability": False
        }

    if insurance_type != "motor":

        return {
            "status": "not_applicable",
            "reason": "Unsupported insurance type.",
            "human_review_required": True,
            "is_fraud_probability": False
        }

    if not isinstance(motor_details, dict):

        return {
            "status": "insufficient_data",
            "reason": (
                "Structured motor-claim details have not been supplied."
            ),
            "human_review_required": True,
            "is_fraud_probability": False
        }

    try:

        model, metadata = _load_model()

        numerical, categorical, unknown = preprocess_features(
            motor_details,
            metadata
        )

        numerical_tensor = torch.tensor(
            [numerical],
            dtype=torch.float32
        )

        categorical_tensor = torch.tensor(
            [categorical],
            dtype=torch.long
        )

        with torch.inference_mode():

            logits = model(
                numerical_tensor,
                categorical_tensor
            )

            score = float(
                torch.sigmoid(logits).item()
            )

        threshold = float(
            metadata["decision_threshold"]
        )

        exceeded = score >= threshold

        return {
            "status": "completed",
            "model_name": "ClaimPilot FT-Transformer",
            "model_scope": metadata["scope"],
            "model_score": round(score, 6),
            "decision_threshold": threshold,
            "threshold_exceeded": exceeded,
            "signal": (
                "elevated_review_signal"
                if exceeded
                else "below_model_threshold"
            ),
            "unknown_category_features": unknown,
            "score_interpretation": (
                "uncalibrated_model_score_not_probability"
            ),
            "is_fraud_probability": False,
            "human_review_required": True,
            "model_metrics": metadata.get("test_metrics", {})
        }

    except FeatureValidationError as exc:

        return {
            "status": "insufficient_data",
            "reason": str(exc),
            "human_review_required": True,
            "is_fraud_probability": False
        }

    except Exception as exc:

        return {
            "status": "model_unavailable",
            "reason": str(exc),
            "human_review_required": True,
            "is_fraud_probability": False
        }
