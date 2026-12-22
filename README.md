# 📊 KPI Anomaly Digest
### AI-Powered KPI Monitoring, Anomaly Detection & Business Insights

[![Live Demo](https://img.shields.io/badge/Live-Demo-brightgreen?style=for-the-badge)](https://kpi-anomaly-digest-5ft3wxe2qgzevb95m3bd5b.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

**KPI Anomaly Digest** is an interactive analytics dashboard designed to identify unusual patterns in Key Performance Indicators (KPIs), analyze significant changes, and generate AI-assisted explanations to support data-driven decision-making.

The project combines statistical anomaly detection with Generative AI to transform raw KPI data into meaningful insights.

## Live Demo

**Try the application here:**

https://kpi-anomaly-digest-5ft3wxe2qgzevb95m3bd5b.streamlit.app/

## Project Overview

Businesses depend on KPIs such as revenue, signups and refund rates to monitor performance. However, identifying unusual changes manually can be time-consuming.

KPI Anomaly Digest addresses this problem by:

- Analyzing historical KPI data.
- Calculating rolling statistical baselines.
- Detecting unusual spikes and drops.
- Filtering low-magnitude outliers.
- Classifying anomalies based on severity.
- Generating AI-assisted explanations.
- Presenting business insights through interactive visualizations.

## Key Features

### 1. Statistical Anomaly Detection
- Rolling mean and standard deviation.
- Z-score-based anomaly identification.
- Percentage-change analysis.
- Configurable detection thresholds.

### 2. Interactive KPI Dashboard
- Actual KPI values versus rolling baselines.
- Interactive Plotly charts.
- KPI selection and analysis controls.
- Light and dark appearance options.

### 3. Anomaly Analysis
- Identification of significant spikes and drops.
- Severity classification: Low, Moderate, High and Critical.
- Filtering by KPI, anomaly type, severity and date.
- Downloadable anomaly reports.

### 4. Audit Log
- Tracks low-magnitude statistical outliers.
- Separates filtered observations from significant anomalies.
- Provides downloadable audit records.

### 5. AI-Powered Explanations
- Gemini API integration.
- AI-assisted anomaly reporting.
- Structured explanations using detected anomaly records.
- Mock mode for testing without an API connection.

### 6. Business Insights
- Most affected KPIs.
- Largest percentage increase and decrease.
- Spike versus drop analysis.
- Severity distribution.
- Interactive business insight charts.

### 7. Data Upload and Export
- Upload custom KPI datasets in CSV format.
- Data validation and analysis.
- Download analyzed data and reports in CSV and JSON formats.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly, Matplotlib |
| Dashboard | Streamlit |
| Generative AI | Google Gemini API |
| Data Validation | Pydantic |
| Testing | Pytest |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud |

##  Project Structure

```text
kpi-anomaly-digest/
│
├── data/
│   └── sample/
│       └── unknown_kpis.csv
│
├── eval/
│   └── planted_anomalies.json
│
├── scripts/
│   └── make_sample_data.py
│
├── src/
│   ├── __init__.py
│   ├── detector.py
│   ├── charts.py
│   ├── main.py
│   └── narrator.py
│
├── tests/
│   └── test_detector.py
│
├── app.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/thanujaracha/kpi-anomaly-digest.git
```

### 2. Navigate to the project directory

```bash
cd kpi-anomaly-digest
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Gemini API

Create a `.env` file or configure the `GEMINI_API_KEY` environment variable with your own Gemini API key.

Never upload your actual API key to GitHub.

### 7. Run the dashboard

```bash
python -m streamlit run app.py
```

The dashboard will open in your browser.

##  Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Spike detection.
- Flat KPI series.
- Empty datasets.
- Low-magnitude outlier filtering.
- Expected anomaly detection on an unknown dataset.
## 📸 Dashboard Screenshots

### Dashboard Overview
![Overview](screenshots/overview1.png)
![Overview](screenshots/overview2.png)

### Anomaly Analysis
![Anomalies](screenshots/anomolies.png)

### Business Insights
![Business Insights](screenshots/business_insights.png)

### AI Explanation
![AI Explanation](screenshots/AI-explanation.png)
##  Future Improvements

- Advanced anomaly detection algorithms.
- Automated scheduled KPI monitoring.
- More AI-powered analytical insights.
- Additional data source integrations.
- Historical anomaly comparison.
- Enhanced reporting and visualization.

##  Developer

**Laxmi Thanuja**

Computer Science Engineering Student | Aspiring Data Analyst (Gen AI)

Interested in Data Science, Artificial Intelligence, analytics and building practical technology solutions.

## Project Links

- **Live Application:** https://kpi-anomaly-digest-5ft3wxe2qgzevb95m3bd5b.streamlit.app/
- **GitHub Repository:** https://github.com/thanujaracha/kpi-anomaly-digest

---

*Built with Python, statistical analysis, Streamlit, Plotly and Generative AI.*
