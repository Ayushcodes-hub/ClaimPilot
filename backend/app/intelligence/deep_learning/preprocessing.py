import math


class FeatureValidationError(ValueError):
    pass


def validate_metadata(metadata):
    required = [
        "model_config",
        "numeric_columns",
        "categorical_columns",
        "input_features",
        "category_cardinalities",
        "category_mappings",
        "numeric_means",
        "numeric_stds",
        "numeric_medians",
        "decision_threshold",
        "scope",
    ]

    if not isinstance(metadata, dict):
        raise FeatureValidationError("Model metadata must be an object.")

    missing = [key for key in required if key not in metadata]
    if missing:
        raise FeatureValidationError(
            "Missing metadata keys: " + ", ".join(missing)
        )

    numeric = metadata["numeric_columns"]
    categorical = metadata["categorical_columns"]

    if not isinstance(numeric, list) or not isinstance(categorical, list):
        raise FeatureValidationError("Feature columns must be lists.")

    if len(set(numeric + categorical)) != len(numeric + categorical):
        raise FeatureValidationError("Duplicate model feature names.")

    # Feature order matters to the trained model.
    # Original dataset order differs from model preprocessing order.
    input_features = metadata["input_features"]

    if not isinstance(input_features, list):
        raise FeatureValidationError("input_features must be a list.")

    if any(not isinstance(name, str) for name in input_features):
        raise FeatureValidationError("Invalid input feature names.")

    if len(set(input_features)) != len(input_features):
        raise FeatureValidationError("Duplicate input feature names.")

    if set(input_features) != set(numeric + categorical):
        raise FeatureValidationError("Input feature set mismatch.")

    cardinalities = metadata["category_cardinalities"]
    mappings = metadata["category_mappings"]

    if len(cardinalities) != len(categorical):
        raise FeatureValidationError("Categorical cardinality mismatch.")

    for name, cardinality in zip(categorical, cardinalities):
        if not isinstance(cardinality, int) or cardinality < 2:
            raise FeatureValidationError(
                f"Invalid category cardinality: {name}"
            )

        mapping = mappings.get(name)
        if not isinstance(mapping, dict):
            raise FeatureValidationError(f"Missing category mapping: {name}")

        for index in mapping.values():
            if isinstance(index, bool) or not isinstance(index, int):
                raise FeatureValidationError(
                    f"Invalid category index: {name}"
                )
            if index < 0 or index >= cardinality:
                raise FeatureValidationError(
                    f"Category index out of range: {name}"
                )

    for field in ("numeric_means", "numeric_stds", "numeric_medians"):
        values = metadata[field]
        if not isinstance(values, dict):
            raise FeatureValidationError(f"Invalid metadata: {field}")

        for name in numeric:
            value = values.get(name)
            if value is None:
                raise FeatureValidationError(
                    f"Missing normalization value: {field}.{name}"
                )
            try:
                number = float(value)
            except (TypeError, ValueError):
                raise FeatureValidationError(
                    f"Invalid normalization value: {field}.{name}"
                )
            if not math.isfinite(number):
                raise FeatureValidationError(
                    f"Non-finite normalization value: {field}.{name}"
                )

    threshold = float(metadata["decision_threshold"])
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise FeatureValidationError("Invalid decision threshold.")

    config = metadata["model_config"]
    for key in ("d_model", "n_heads", "n_layers", "dropout"):
        if key not in config:
            raise FeatureValidationError(
                f"Missing model configuration: {key}"
            )


def preprocess_features(features, metadata):

    validate_metadata(metadata)

    numeric_values = []
    categorical_values = []
    unknown_categories = []

    numeric_columns = metadata["numeric_columns"]
    categorical_columns = metadata["categorical_columns"]

    required_features = set(
        numeric_columns + categorical_columns
    )

    missing = sorted(
        required_features - set(features)
    )

    if missing:
        raise FeatureValidationError(
            "Missing required motor features: "
            + ", ".join(missing)
        )

    # Numerical features
    for name in numeric_columns:

        value = features.get(name)

        if value is None or isinstance(value, bool):
            raise FeatureValidationError(
                f"Missing or invalid numeric feature: {name}"
            )

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise FeatureValidationError(
                f"Invalid numeric feature: {name}"
            )

        if not math.isfinite(value):
            raise FeatureValidationError(
                f"Non-finite numeric feature: {name}"
            )

        mean = float(metadata["numeric_means"][name])
        std = float(metadata["numeric_stds"][name])

        if std == 0:
            std = 1.0

        numeric_values.append(
            (value - mean) / std
        )

    # Categorical features
    mappings = metadata["category_mappings"]

    for name in categorical_columns:

        value = features.get(name)

        if value is None or str(value).strip() == "":
            raise FeatureValidationError(
                f"Missing categorical feature: {name}"
            )

        value = str(value).strip()

        mapping = mappings[name]

        if value in mapping:
            categorical_values.append(
                int(mapping[value])
            )
        else:
            # Training-time reserved unknown category.
            categorical_values.append(0)
            unknown_categories.append(name)

    return (
        numeric_values,
        categorical_values,
        unknown_categories
    )
