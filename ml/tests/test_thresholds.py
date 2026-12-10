"""Tests for KisanLens evaluation threshold checks."""

from ml.eval.thresholds import evaluate_thresholds


def test_thresholds_pass_when_both_metrics_meet_minimum():
    failures = evaluate_thresholds(
        accuracy=0.97,
        macro_f1=0.9668,
        min_accuracy=0.95,
        min_macro_f1=0.95,
    )

    assert failures == []


def test_thresholds_fail_when_accuracy_is_too_low():
    failures = evaluate_thresholds(
        accuracy=0.94,
        macro_f1=0.97,
        min_accuracy=0.95,
        min_macro_f1=0.95,
    )

    assert len(failures) == 1
    assert "Accuracy" in failures[0]


def test_thresholds_fail_when_macro_f1_is_too_low():
    failures = evaluate_thresholds(
        accuracy=0.97,
        macro_f1=0.94,
        min_accuracy=0.95,
        min_macro_f1=0.95,
    )

    assert len(failures) == 1
    assert "Macro-F1" in failures[0]


def test_thresholds_report_both_failures():
    failures = evaluate_thresholds(
        accuracy=0.90,
        macro_f1=0.91,
        min_accuracy=0.95,
        min_macro_f1=0.95,
    )

    assert len(failures) == 2
    assert "Accuracy" in failures[0]
    assert "Macro-F1" in failures[1]


def test_thresholds_can_be_disabled():
    failures = evaluate_thresholds(
        accuracy=0.50,
        macro_f1=0.40,
    )

    assert failures == []
