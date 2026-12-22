
import os
import json
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

from src.detector import detect_anomalies
from src.narrator import mock_narrator, gemini_narrator


st.set_page_config(
    page_title="KPI Anomaly Digest",
    page_icon="📊",
    layout="wide"
)


st.title("📊 KPI Anomaly Digest")
st.caption(
    "Interactive KPI monitoring, anomaly detection and AI-powered insights."
)


# THEME SETTINGS

theme = st.sidebar.selectbox(
    "Dashboard appearance",
    ["Light", "Dark"]
)

plotly_template = (
    "plotly_white" if theme == "Light" else "plotly_dark"
)


if theme == "Dark":
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #111827;
            color: #f9fafb;
        }

        [data-testid="stSidebar"] {
            background-color: #1f2937;
        }

        [data-testid="stMetric"] {
            background-color: #1f2937;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #374151;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

else:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #f5f7fb;
            color: #172033;
        }

        [data-testid="stSidebar"] {
            background-color: #eaf0f8;
        }

        [data-testid="stMetric"] {
            background-color: #ffffff;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #dce3ed;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


# DETECTION SETTINGS

st.sidebar.header("⚙️ Detection Settings")

window = st.sidebar.slider(
    "Rolling window",
    min_value=3,
    max_value=30,
    value=7
)

z_threshold = st.sidebar.slider(
    "Z-score threshold",
    min_value=1.0,
    max_value=5.0,
    value=2.5,
    step=0.1
)

pct_threshold = st.sidebar.slider(
    "Percentage change threshold",
    min_value=5.0,
    max_value=100.0,
    value=20.0,
    step=5.0
)

st.sidebar.divider()

st.sidebar.info(
    "Upload a CSV containing a date column and numeric KPI columns."
)


# CSV UPLOAD

uploaded_file = st.file_uploader(
    "Upload your KPI dataset (CSV)",
    type=["csv"]
)


if uploaded_file is None:

    st.info("Upload a CSV file to start analyzing your KPIs.")

    st.markdown("### Expected CSV format")

    sample = pd.DataFrame({
        "date": [
            "2026-01-01",
            "2026-01-02",
            "2026-01-03"
        ],
        "revenue": [50000, 52000, 48000],
        "signups": [120, 135, 128],
        "refund_rate": [2.1, 2.3, 2.0]
    })

    st.dataframe(sample, use_container_width=True)

    st.stop()


# DATA VALIDATION

try:

    df = pd.read_csv(uploaded_file)

    if df.empty:
        st.error("The uploaded CSV file is empty.")
        st.stop()

    if "date" not in df.columns:
        st.error("Your CSV must contain a column named 'date'.")
        st.stop()

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    if df["date"].isna().any():
        st.error(
            "Some dates are missing or invalid. "
            "Please correct your CSV."
        )
        st.stop()

    if df["date"].duplicated().any():
        st.error(
            "Duplicate dates found. Please keep one row per date."
        )
        st.stop()

    df = df.sort_values("date").reset_index(drop=True)

    available_metrics = [
        column
        for column in df.columns
        if column != "date"
        and pd.api.types.is_numeric_dtype(df[column])
    ]

    if not available_metrics:
        st.error("No numeric KPI columns were found in your CSV.")
        st.stop()

    selected_metrics = st.sidebar.multiselect(
        "Select KPIs to analyze",
        available_metrics,
        default=available_metrics
    )

    if not selected_metrics:
        st.warning("Select at least one KPI from the sidebar.")
        st.stop()

    if df[selected_metrics].isna().any().any():
        st.error(
            "Selected KPI columns contain missing or non-numeric values. "
            "Please clean your CSV and upload it again."
        )
        st.stop()

    if len(df) <= window:
        st.error(
            f"Your dataset needs more than {window} rows "
            "for the selected rolling window."
        )
        st.stop()

except Exception as error:

    st.error(f"Could not read the CSV file: {error}")
    st.stop()


# ANOMALY DETECTION

try:

    result = detect_anomalies(
        df,
        selected_metrics,
        window=window,
        z_threshold=z_threshold,
        pct_threshold=pct_threshold
    )

except Exception as error:

    st.error(f"Anomaly detection failed: {error}")
    st.stop()


# SEVERITY CLASSIFICATION

def classify_severity(z_score):

    score = abs(z_score)

    if score >= 10:
        return "Critical"

    elif score >= 5:
        return "High"

    elif score >= 3.5:
        return "Moderate"

    else:
        return "Low"


# PREPARE ANOMALY RECORDS

anomalies = []
filtered_anomalies = []


for metric in selected_metrics:

    z_column = f"{metric}_z_score"
    flag_column = f"{metric}_is_anomaly"
    low_column = f"{metric}_low_magnitude_outlier"

    significant = result[result[flag_column]]

    for _, row in significant.iterrows():

        z_score = float(row[z_column])

        anomalies.append({
            "date": str(row["date"].date()),
            "metric": metric,
            "type": "spike" if z_score > 0 else "drop",
            "actual": round(float(row[metric]), 2),
            "baseline": round(
                float(row[f"{metric}_rolling_mean"]), 2
            ),
            "pct_change": round(
                float(row[f"{metric}_pct_change"]), 2
            ),
            "z_score": round(z_score, 2),
            "severity": classify_severity(z_score)
        })

    low_magnitude = result[result[low_column]]

    for _, row in low_magnitude.iterrows():

        z_score = float(row[z_column])

        filtered_anomalies.append({
            "date": str(row["date"].date()),
            "metric": metric,
            "actual": round(float(row[metric]), 2),
            "baseline": round(
                float(row[f"{metric}_rolling_mean"]), 2
            ),
            "pct_change": round(
                float(row[f"{metric}_pct_change"]), 2
            ),
            "z_score": round(z_score, 2),
            "severity": classify_severity(z_score),
            "status": "low_magnitude"
        })


# KPI OVERVIEW

st.divider()

st.subheader("📌 KPI Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", len(result))

col2.metric("KPIs Selected", len(selected_metrics))

col3.metric("Anomalies Detected", len(anomalies))

col4.metric("Filtered Outliers", len(filtered_anomalies))


# DASHBOARD TABS

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 Overview",
    "🚨 Anomalies",
    "🔍 Audit Log",
    "🤖 AI Explanation",
    "📋 Raw Data",
    "💡 Business Insights"
])


# OVERVIEW TAB

with tab1:

    st.subheader("KPI Trend Analysis")

    for metric in selected_metrics:

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=result["date"],
            y=result[metric],
            mode="lines+markers",
            name="Actual",
            line=dict(width=2)
        ))

        fig.add_trace(go.Scatter(
            x=result["date"],
            y=result[f"{metric}_rolling_mean"],
            mode="lines",
            name="Rolling Baseline",
            line=dict(dash="dash")
        ))

        flagged = result[result[f"{metric}_is_anomaly"]]

        fig.add_trace(go.Scatter(
            x=flagged["date"],
            y=flagged[metric],
            mode="markers",
            name="Significant Anomaly",
            marker=dict(
                color="red",
                size=11,
                symbol="x"
            )
        ))

        fig.update_layout(
            title=f"{metric.replace('_', ' ').title()} Trend",
            xaxis_title="Date",
            yaxis_title=metric.replace("_", " ").title(),
            template=plotly_template,
            hovermode="x unified",
            height=420
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ADVANCED ANOMALY EXPLORER

with tab2:

    st.subheader("🚨 Advanced Anomaly Explorer")

    if anomalies:

        anomaly_df = pd.DataFrame(anomalies)

        # KPI FILTER

        col1, col2 = st.columns(2)

        with col1:

            metric_filter = st.multiselect(
                "Filter by KPI",
                selected_metrics,
                default=selected_metrics,
                key="anomaly_metric_filter"
            )

        # SPIKE AND DROP FILTER

        with col2:

            type_filter = st.multiselect(
                "Anomaly type",
                ["spike", "drop"],
                default=["spike", "drop"],
                key="anomaly_type_filter"
            )

        # SEVERITY FILTER

        severity_filter = st.multiselect(
            "Filter by severity",
            ["Critical", "High", "Moderate", "Low"],
            default=["Critical", "High", "Moderate", "Low"],
            key="anomaly_severity_filter"
        )

        # DATE FILTER

        st.write("**Filter by date range**")

        anomaly_dates = pd.to_datetime(anomaly_df["date"])

        date_range = st.date_input(
            "Select date range",
            value=(
                anomaly_dates.min().date(),
                anomaly_dates.max().date()
            ),
            min_value=result["date"].min().date(),
            max_value=result["date"].max().date(),
            key="anomaly_date_filter"
        )

        # APPLY FILTERS

        filtered_df = anomaly_df[
            (anomaly_df["metric"].isin(metric_filter))
            & (anomaly_df["type"].isin(type_filter))
            & (anomaly_df["severity"].isin(severity_filter))
        ].copy()

        if isinstance(date_range, (tuple, list)):

            if len(date_range) == 2:

                start_date, end_date = date_range

                filtered_df = filtered_df[
                    (
                        pd.to_datetime(filtered_df["date"]).dt.date
                        >= start_date
                    )
                    &
                    (
                        pd.to_datetime(filtered_df["date"]).dt.date
                        <= end_date
                    )
                ]

            elif len(date_range) == 1:

                selected_date = date_range[0]

                filtered_df = filtered_df[
                    pd.to_datetime(
                        filtered_df["date"]
                    ).dt.date == selected_date
                ]

        else:

            filtered_df = filtered_df[
                pd.to_datetime(
                    filtered_df["date"]
                ).dt.date == date_range
            ]

        st.divider()

        # FILTER RESULTS

        st.write(
            f"Matching anomalies: **{len(filtered_df)}**"
        )

        if not filtered_df.empty:

            # SEVERITY SUMMARY

            st.markdown("### Severity Summary")

            severity_counts = (
                filtered_df["severity"]
                .value_counts()
            )

            severity_columns = st.columns(4)

            severity_names = [
                "Critical",
                "High",
                "Moderate",
                "Low"
            ]

            for index, severity in enumerate(severity_names):

                severity_columns[index].metric(
                    severity,
                    int(severity_counts.get(severity, 0))
                )

            st.divider()

            # ANOMALY TABLE

            st.markdown("### Filtered Anomaly Records")

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            # DOWNLOAD FILTERED CSV

            st.download_button(
                "Download Filtered Anomalies CSV",
                filtered_df.to_csv(index=False),
                file_name="filtered_anomalies.csv",
                mime="text/csv"
            )

            # DOWNLOAD FILTERED JSON

            st.download_button(
                "Download Filtered Anomalies JSON",
                json.dumps(
                    filtered_df.to_dict(orient="records"),
                    indent=4
                ),
                file_name="filtered_anomalies.json",
                mime="application/json"
            )

        else:

            st.info(
                "No anomalies match your selected filters."
            )

    else:

        st.success(
            "No significant anomalies detected with the current settings."
        )


# AUDIT LOG TAB

with tab3:

    st.subheader("🔍 Low-Magnitude Outlier Audit")

    st.write(
        "These observations have unusual Z-scores but do not meet "
        "the percentage-change threshold for significant anomalies."
    )

    if filtered_anomalies:

        audit_df = pd.DataFrame(filtered_anomalies)

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Audit Log",
            json.dumps(
                filtered_anomalies,
                indent=4
            ),
            file_name="anomaly_audit_log.json",
            mime="application/json"
        )

    else:

        st.info("No filtered outliers found.")


# AI EXPLANATION TAB

with tab4:

    st.subheader("🤖 AI-Powered Anomaly Explanation")

    st.write(
        "Generate a professional explanation of the detected anomalies "
        "using Gemini or the offline mock narrator."
    )

    use_gemini = st.checkbox(
        "Use Gemini AI when API key is available",
        value=True
    )

    if st.button(
        "Generate AI Explanation",
        type="primary"
    ):

        if not anomalies:

            st.warning(
                "No significant anomalies are available to explain."
            )

        else:

            try:

                with st.spinner(
                    "Generating your KPI digest..."
                ):

                    if (
                        use_gemini
                        and os.getenv("GEMINI_API_KEY")
                    ):

                        report = gemini_narrator(anomalies)
                        report_type = "Gemini AI"

                    else:

                        report = mock_narrator(anomalies)
                        report_type = "Mock Narrator"

                    if not report:

                        raise ValueError(
                            "The narrator returned an empty report."
                        )

                    st.session_state["ai_report"] = report
                    st.session_state["report_type"] = report_type

            except Exception as error:

                st.error(
                    f"Could not generate the report: {error}"
                )

    if st.session_state.get("ai_report"):

        st.success(
            f"Report generated using "
            f"{st.session_state['report_type']}."
        )

        st.markdown(
            st.session_state["ai_report"]
        )

        st.download_button(
            "Download AI Digest",
            st.session_state["ai_report"],
            file_name="kpi_anomaly_digest.md",
            mime="text/markdown"
        )


# RAW DATA TAB

with tab5:

    st.subheader("📋 Uploaded Dataset")

    st.dataframe(
        result,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Analyzed Dataset",
        result.to_csv(index=False),
        file_name="analyzed_kpi_data.csv",
        mime="text/csv"
    )


# BUSINESS INSIGHTS TAB

with tab6:

    st.subheader("💡 Business Insights")

    if anomalies:

        insight_df = pd.DataFrame(anomalies)

        # MOST AFFECTED KPI

        metric_counts = insight_df["metric"].value_counts()

        highest_count = metric_counts.max()

        most_affected = metric_counts[
            metric_counts == highest_count
        ].index.tolist()


        # LARGEST INCREASE

        largest_increase = (
            insight_df
           .sort_values(
               by="pct_change",
               ascending=False,
               na_position="last"
            )
           .iloc[0]
        )

        # LARGEST DECREASE

        largest_decrease = (
            insight_df
            .sort_values(
                by="pct_change",
                ascending=True,
                na_position="last"
            ) 
            .iloc[0]
        )


        # SPIKE AND DROP COUNTS

        type_counts = insight_df["type"].value_counts()

        spike_count = int(type_counts.get("spike", 0))
        drop_count = int(type_counts.get("drop", 0))

        # KEY FINDINGS

        st.markdown("### 📌 Key Findings")

        col1, col2, col3 = st.columns(3)

        affected_names = ", ".join(
            metric.replace("_", " ").title()
            for metric in most_affected
        )

        col1.metric(
             "Most Affected KPI",
              affected_names
        )
        col1.caption(f"{int(highest_count)} anomalies each")

        col2.metric(
             "Largest Increase",
             f"+{largest_increase['pct_change']:.2f}%"
        )
        col2.caption(
             f"{largest_increase['metric'].title()} | "
             f"{largest_increase['date']}"
        )

        col3.metric(
             "Largest Decrease",
             f"{largest_decrease['pct_change']:.2f}%"
        )
        col3.caption(
            f"{largest_decrease['metric'].title()} | "
            f"{largest_decrease['date']}"
        )

        st.divider()

        # ANOMALY DISTRIBUTION

        st.markdown("### 📊 Anomaly Distribution")

        col1, col2 = st.columns(2)

        with col1:

            type_fig = go.Figure(
                data=[
                    go.Pie(
                        labels=["Spikes", "Drops"],
                        values=[spike_count, drop_count],
                        hole=0.55
                    )
                ]
            )

            type_fig.update_layout(
                title="Spike vs Drop Distribution",
                template=plotly_template,
                height=350
            )

            st.plotly_chart(
                type_fig,
                use_container_width=True
            )

        with col2:

            metric_fig = go.Figure(
                data=[
                    go.Bar(
                        x=metric_counts.index,
                        y=metric_counts.values,
                        text=metric_counts.values,
                        textposition="auto"
                    )
                ]
            )

            metric_fig.update_layout(
                title="Anomalies by KPI",
                xaxis_title="KPI",
                yaxis_title="Number of Anomalies",
                template=plotly_template,
                height=350
            )

            st.plotly_chart(
                metric_fig,
                use_container_width=True
            )

        st.divider()

        # SEVERITY DISTRIBUTION

        st.markdown("### 🚨 Severity Distribution")

        severity_counts = (
            insight_df["severity"]
            .value_counts()
            .reindex(
                ["Critical", "High", "Moderate", "Low"],
                fill_value=0
            )
        )

        severity_fig = go.Figure(
            data=[
                go.Bar(
                    x=severity_counts.index,
                    y=severity_counts.values,
                    text=severity_counts.values,
                    textposition="auto"
                )
            ]
        )

        severity_fig.update_layout(
            title="Anomalies by Severity",
            xaxis_title="Severity",
            yaxis_title="Number of anomalies",
            template=plotly_template,
            height=350
        )

        st.plotly_chart(
            severity_fig,
            use_container_width=True
        )

        st.divider()

        # BUSINESS INTERPRETATION

        st.markdown("### 🧠 Business Interpretation")

        st.write(
            f"**1. Most affected KPI:** {affected_names} "
            f"recorded the highest number of anomalies "
            f"({int(highest_count)} each)."
        )

        st.write(
            f"**2. Largest positive deviation:** "
            f"{largest_increase['metric'].title()} recorded "
            f"a {largest_increase['pct_change']:.2f}% increase "
            f"on {largest_increase['date']}."
        )

        st.write(
            f"**3. Largest negative deviation:** "
            f"{largest_decrease['metric'].title()} recorded "
            f"a {largest_decrease['pct_change']:.2f}% decrease "
            f"on {largest_decrease['date']}."
        )

        st.write(
            f"**4. Anomaly pattern:** "
            f"The dataset contains {spike_count} spikes "
            f"and {drop_count} drops."
        )

        st.warning(
            "These findings describe statistical patterns only. "
            "They do not establish the business causes behind "
            "the detected anomalies."
        )

        # DOWNLOAD INSIGHTS

        st.download_button(
            "Download Business Insights CSV",
            insight_df.to_csv(index=False),
            file_name="business_insights.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Business insights will appear when significant "
            "anomalies are detected."
        )

# FOOTER

st.divider()

st.caption(
    "KPI Anomaly Digest | Statistical Detection | "
    "Advanced Analytics | AI Narration"
)
