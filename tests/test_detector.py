
import pandas as pd
from pathlib import Path

from src.detector import detect_anomalies


def test_detector_catches_spike():
    df = pd.DataFrame({
        "revenue": [
            100, 105, 98, 103, 101, 99, 102,
            500
        ]
    })

    result = detect_anomalies(
        df,
        metrics=["revenue"],
        window=7
    )

    assert result["revenue_z_score"].iloc[-1] > 3


def test_detector_handles_flat_series():
    df = pd.DataFrame({
        "revenue": [100, 100, 100, 100, 100, 100, 100, 100]
    })

    result = detect_anomalies(
        df,
        metrics=["revenue"],
        window=7
    )

    assert len(result) == 8
    assert result["revenue_z_score"].isna().all()


def test_detector_handles_empty_series():
    df = pd.DataFrame({
        "revenue": pd.Series(dtype=float)
    })

    result = detect_anomalies(
        df,
        metrics=["revenue"],
        window=7
    )

    assert result.empty
    assert "revenue_z_score" in result.columns


def test_detector_filters_low_magnitude_outlier():
    df = pd.DataFrame({
        "revenue": [
            100, 105, 98, 103, 101, 99, 102,
            112
        ]
    })

    result = detect_anomalies(
        df,
        metrics=["revenue"],
        window=7,
        z_threshold=2.5,
        pct_threshold=20.0
    )

    assert result["revenue_low_magnitude_outlier"].iloc[-1]
    assert not result["revenue_is_anomaly"].iloc[-1]


def test_unknown_dataset_detects_exact_anomalies():
    project_root = Path(__file__).resolve().parents[1]

    csv_path = (
        project_root
        / "data"
        / "sample"
        / "unknown_kpis.csv"
    )

    df = pd.read_csv(csv_path)

    metrics = ["revenue", "signups", "refund_rate"]

    result = detect_anomalies(
        df,
        metrics=metrics,
        window=7,
        z_threshold=2.5,
        pct_threshold=20.0
    )

    detected = set()

    for metric in metrics:
        flagged = result[result[f"{metric}_is_anomaly"]]

        for _, row in flagged.iterrows():
            detected.add((str(row["date"]), metric))

    expected = {
        ("2026-03-13", "revenue"),
        ("2026-04-16", "revenue"),
        ("2026-03-24", "signups"),
        ("2026-04-24", "signups"),
        ("2026-04-04", "refund_rate")
    }

    assert detected == expected
    assert len(detected) == 5

