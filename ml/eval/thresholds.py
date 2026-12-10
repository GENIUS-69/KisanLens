"""Reusable evaluation threshold checks for KisanLens CI."""


def evaluate_thresholds(
    accuracy: float,
    macro_f1: float,
    min_accuracy: float | None = None,
    min_macro_f1: float | None = None,
) -> list[str]:
    """Return threshold failure messages; an empty list means pass."""
    failures = []

    if min_accuracy is not None and accuracy < min_accuracy:
        failures.append(
            f"Accuracy {accuracy:.4f} is below minimum {min_accuracy:.4f}"
        )

    if min_macro_f1 is not None and macro_f1 < min_macro_f1:
        failures.append(
            f"Macro-F1 {macro_f1:.4f} is below minimum {min_macro_f1:.4f}"
        )

    return failures
