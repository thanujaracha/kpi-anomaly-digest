
import pandas as pd
import numpy as np
import json
from pathlib import Path

np.random.seed(42)

project_root = Path(__file__).resolve().parent.parent

data_dir = project_root / "data" / "sample"
eval_dir = project_root / "eval"

data_dir.mkdir(parents=True, exist_ok=True)
eval_dir.mkdir(parents=True, exist_ok=True)

dates = pd.date_range(start="2026-01-01", periods=60)

df = pd.DataFrame({
    "date": dates.strftime("%Y-%m-%d"),
    "revenue": np.random.normal(50000, 5000, 60).round(2),
    "signups": np.random.normal(120, 12, 60).round().astype(int),
    "refund_rate": np.random.normal(2.0, 0.3, 60).round(2)
})

anomalies = []

# Anomaly 1: Revenue spike
df.loc[14, "revenue"] = 150000
anomalies.append({
    "date": df.loc[14, "date"],
    "metric": "revenue",
    "type": "spike"
})

# Anomaly 2: Signups drop
df.loc[27, "signups"] = 20
anomalies.append({
    "date": df.loc[27, "date"],
    "metric": "signups",
    "type": "drop"
})

# Anomaly 3: Refund rate spike
df.loc[41, "refund_rate"] = 12.0
anomalies.append({
    "date": df.loc[41, "date"],
    "metric": "refund_rate",
    "type": "spike"
})

# Anomaly 4: Revenue drop
df.loc[52, "revenue"] = 10000
anomalies.append({
    "date": df.loc[52, "date"],
    "metric": "revenue",
    "type": "drop"
})

csv_path = data_dir / "daily_kpis.csv"
json_path = eval_dir / "planted_anomalies.json"

df.to_csv(csv_path, index=False)

with open(json_path, "w") as file:
    json.dump(anomalies, file, indent=4)

print("Sample data generated successfully!")
print(f"CSV saved at: {csv_path}")
print(f"Ground truth saved at: {json_path}")
print(f"Total records: {len(df)}")
print(f"Total planted anomalies: {len(anomalies)}")
