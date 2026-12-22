
import argparse
import json
from pathlib import Path

import pandas as pd

from src.detector import detect_anomalies
from src.charts import plot_metric_charts
from src.narrator import mock_narrator, gemini_narrator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent

    csv_path = project_root / "data" / "sample" / "unknown_kpis.csv"
    charts_dir = project_root / "output" / "charts"
    output_path = project_root / "output" / "latest_digest.md"
    filtered_path = project_root / "output" / "anomalies_filtered.json"

    metrics = ["revenue", "signups", "refund_rate"]

    df = pd.read_csv(csv_path)

    detected_df = detect_anomalies(
        df,
        metrics,
        window=7,
        z_threshold=2.5,
        pct_threshold=20.0
    )

    anomalies = []
    filtered_anomalies = []

    for metric in metrics:
        z_column = f"{metric}_z_score"

        flagged = detected_df[f"{metric}_is_anomaly"]

        for _, row in detected_df[flagged].iterrows():
            anomaly_type = "spike" if row[z_column] > 0 else "drop"

            anomalies.append({
                "date": str(row["date"]),
                "metric": metric,
                "type": anomaly_type,
                "actual": round(float(row[metric]), 2),
                "baseline": round(float(row[f"{metric}_rolling_mean"]), 2),
                "pct_change": round(float(row[f"{metric}_pct_change"]), 2),
                "z_score": round(float(row[z_column]), 2)
            })

        low_magnitude = detected_df[
            detected_df[f"{metric}_low_magnitude_outlier"]
        ]

        for _, row in low_magnitude.iterrows():
            filtered_anomalies.append({
                "date": str(row["date"]),
                "metric": metric,
                "actual": round(float(row[metric]), 2),
                "baseline": round(float(row[f"{metric}_rolling_mean"]), 2),
                "pct_change": round(float(row[f"{metric}_pct_change"]), 2),
                "z_score": round(float(row[z_column]), 2),
                "status": "low_magnitude"
            })

    plot_metric_charts(
        detected_df,
        metrics,
        charts_dir,
        z_threshold=2.5
    )

    if args.mock:
        digest = mock_narrator(anomalies)
    else:
        digest = gemini_narrator(anomalies)

    if digest is None:
        raise ValueError("Narrator did not return a digest.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        digest,
        encoding="utf-8"
    )

    filtered_path.write_text(
        json.dumps(filtered_anomalies, indent=4),
        encoding="utf-8"
    )

    print("\nKPI Anomaly Digest completed!")
    print(f"Records processed: {len(df)}")
    print(f"Anomalies detected: {len(anomalies)}")
    print(f"Filtered observations saved: {len(filtered_anomalies)}")
    print(f"Charts saved in: {charts_dir}")
    print(f"Digest saved at: {output_path}")
    print(f"Audit log saved at: {filtered_path}")


if __name__ == "__main__":
    main()

