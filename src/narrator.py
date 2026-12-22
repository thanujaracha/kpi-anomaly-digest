
import json
import argparse
import os
from pathlib import Path


def load_anomalies(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def mock_narrator(anomalies):

    report = ["# KPI Anomaly Digest\n"]

    report.append(
        f"Total anomalies identified: {len(anomalies)}\n"
    )

    for item in anomalies:
        report.append(
            f"## {item['metric'].title()} {item['type'].title()}\n"
        )

        report.append(f"- Date: {item['date']}\n")
        report.append(f"- Metric: {item['metric']}\n")
        report.append(f"- Anomaly type: {item['type']}\n")
        report.append(f"- Actual: {item['actual']}\n")
        report.append(f"- Baseline: {item['baseline']}\n")
        report.append(
            f"- Percentage change: {item['pct_change']}%\n"
        )
        report.append(f"- Z-score: {item['z_score']}\n")

    report.append(
        "\nNote: These findings are based only on the supplied anomaly records."
    )

    return "\n".join(report)


def gemini_narrator(anomalies):

    from google import genai

    client = genai.Client()

    prompt = f"""
    You are a KPI anomaly reporting assistant.

    Create a clear and professional Markdown digest
    using ONLY the following JSON anomaly records.

    Rules:
    1. Mention the date, metric and anomaly type.
    2. Include actual, baseline, pct_change and z_score
       for EVERY anomaly.
    3. Use only numerical values present in the input JSON.
    4. Do not invent causes or additional facts.
    5. Do not assume business events that are not provided.
    6. Clearly mention when information is insufficient.
    7. Do not omit any supplied anomaly record.

    Anomaly JSON:
    {json.dumps(anomalies, indent=2)}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run without Gemini API"
    )

    parser.add_argument(
        "--input",
        default="eval/planted_anomalies.json"
    )

    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent

    input_path = project_root / args.input
    output_path = project_root / "output" / "digest.md"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    anomalies = load_anomalies(input_path)

    if args.mock:
        digest = mock_narrator(anomalies)
    else:
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError(
                "GEMINI_API_KEY is not set."
            )

        digest = gemini_narrator(anomalies)

    output_path.write_text(digest, encoding="utf-8")

    print("KPI digest generated successfully!")
    print(f"Anomalies processed: {len(anomalies)}")
    print(f"Report saved at: {output_path}")


if __name__ == "__main__":
    main()
