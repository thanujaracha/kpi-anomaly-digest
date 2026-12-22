
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from src.detector import detect_anomalies


def plot_metric_charts(df, metrics, output_dir, z_threshold=2.5):

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    saved_files = []

    for metric in metrics:

        baseline = df[f"{metric}_rolling_mean"]
        z_score = df[f"{metric}_z_score"]

        flag_column = f"{metric}_is_anomaly"

        if flag_column in df.columns:
            flagged = df[flag_column]
        else:
            flagged = z_score.abs() >= z_threshold

        fig, ax = plt.subplots(figsize=(12, 5))

        fig.patch.set_facecolor("white")
        ax.set_facecolor("white")

        ax.plot(
            df["date"],
            df[metric],
            label="Actual",
            color="blue",
            linewidth=1.8
        )

        ax.plot(
            df["date"],
            baseline,
            label="Rolling Baseline",
            color="orange",
            linestyle="--",
            linewidth=1.8
        )

        ax.scatter(
            df.loc[flagged, "date"],
            df.loc[flagged, metric],
            color="red",
            marker="o",
            s=65,
            label="Significant Anomaly",
            zorder=5
        )

        ax.set_title(f"{metric.replace('_', ' ').title()} Anomaly Evidence")
        ax.set_xlabel("Date")
        ax.set_ylabel(metric.replace("_", " ").title())

        ax.legend()
        ax.grid(True, alpha=0.25)

        fig.autofmt_xdate()
        fig.tight_layout()

        file_path = output_dir / f"{metric}_chart.png"

        fig.savefig(
            file_path,
            dpi=150,
            facecolor="white"
        )

        plt.close(fig)

        saved_files.append(file_path)

    return saved_files


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    csv_path = project_root / "data" / "sample" / "daily_kpis.csv"
    output_dir = project_root / "output" / "charts"

    df = pd.read_csv(csv_path)

    metrics = ["revenue", "signups", "refund_rate"]

    df = detect_anomalies(
        df,
        metrics,
        window=7,
        z_threshold=2.5,
        pct_threshold=20.0
    )

    files = plot_metric_charts(
        df,
        metrics,
        output_dir
    )

    print("Evidence charts generated successfully!")

    for file in files:
        print(file)
