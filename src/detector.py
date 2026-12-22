

import pandas as pd
import numpy as np


def detect_anomalies(
    df,
    metrics,
    window=7,
    z_threshold=2.5,
    pct_threshold=20.0
):
    result = df.copy()

    for metric in metrics:
        actual = result[metric]

        rolling_mean = actual.shift(1).rolling(
            window=window,
            min_periods=window
        ).mean()

        rolling_std = actual.shift(1).rolling(
            window=window,
            min_periods=window
        ).std()

        z_score = pd.Series(np.nan, index=result.index)

        valid_std = rolling_std.notna() & (rolling_std > 0)

        z_score.loc[valid_std] = (
            (actual[valid_std] - rolling_mean[valid_std])
            / rolling_std[valid_std]
        )

        pct_change = pd.Series(np.nan, index=result.index)

        valid_mean = rolling_mean.notna() & (rolling_mean != 0)

        pct_change.loc[valid_mean] = (
            (actual[valid_mean] - rolling_mean[valid_mean])
            / rolling_mean[valid_mean].abs()
        ) * 100

        is_anomaly = (
            (z_score.abs() >= z_threshold)
            & (pct_change.abs() >= pct_threshold)
        )

        low_magnitude_outlier = (
            (z_score.abs() >= z_threshold)
            & (pct_change.abs() < pct_threshold)
        )

        result[f"{metric}_rolling_mean"] = rolling_mean
        result[f"{metric}_rolling_std"] = rolling_std
        result[f"{metric}_z_score"] = z_score
        result[f"{metric}_pct_change"] = pct_change
        result[f"{metric}_is_anomaly"] = is_anomaly
        result[f"{metric}_low_magnitude_outlier"] = (
            low_magnitude_outlier
        )

    return result

