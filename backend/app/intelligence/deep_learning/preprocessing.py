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

    missing = [
        key for key in required
        if key not in metadata
    ]

    if missing:
        raise FeatureValidationError(
            f"Missing metadata keys: {missing}"
        )

    numeric = metadata["numeric_columns"]
    categorical = metadata["categorical_columns"]

    if len(metadata["category_cardinalities"]) != len(categorical):
        raise FeatureValidationError(
            "Categorical cardinality mismatch."
        )

    if set(metadata["input_features"]) != set(numeric + categorical):
        raise FeatureValidationError(
            "Input feature metadata mismatch."
        )

    for name, cardinality in zip(
        categorical,
        metadata["category_cardinalities"]
    ):
        mapping = metadata["category_mappings"].get(name)

        if mapping is None:
            raise FeatureValidationError(
                f"Missing mapping: {name}"
            )

        for index in mapping.values():
            if not isinstance(index, int):
                raise FeatureValidationError(
                    f"Invalid category index: {name}"
                )

            if index < 0 or index >= cardinality:
                raise FeatureValidationError(
                    f"Category index out of range: {name}"
                )

    threshold = float(metadata["decision_threshold"])

    if not 0 <= threshold <= 1:
        raise FeatureValidationError(
            "Invalid decision threshold."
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
