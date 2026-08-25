# German AI Job Market Intelligence

An interactive Streamlit portfolio application for analysing Germany's AI and data job market. It helps candidates explore demand by city and role, salary ranges, language requirements, technical skills, and personal job compatibility.

## Features

- Market KPIs for job volume, salaries, English-only roles, and recent postings
- Filters for city, role, seniority, language, work mode, and keywords
- Interactive Plotly charts for locations, languages, posting trends, skills, and salaries
- Personal job-fit scorer that identifies matched skills and development gaps
- Ranked job recommendations based on a candidate's skill profile
- CSV upload for real datasets and download of filtered results
- Live German job ingestion from the public Arbeitnow API
- Full job-description cleaning and keyword-based role, level, skill, and language analysis
- Direct application links and hourly data caching
- Reproducible built-in demo dataset as a resilient fallback

## Run locally

```bash
git clone https://github.com/lipsapriyadarsinee101-oss/german-ai-job-market-intelligence.git
cd german-ai-job-market-intelligence
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in with GitHub and select **Create app**.
3. Choose this repository and the **main** branch.
4. Set the main file path to `app.py`.
5. Select **Deploy**.

No API key or secrets are required.

## CSV schema

To replace the built-in demo data, upload a CSV containing these columns:

`Job Title`, `Company`, `City`, `Work Mode`, `Level`, `Language`, `Salary Min (€)`, `Salary Max (€)`, `Skills`, `Posted`

The `Skills` field should contain comma-separated values. The `Posted` field should use a standard date format such as `2026-08-25`.

## Data note

The default mode requests current public listings through the [Arbeitnow Job Board API](https://www.arbeitnow.com/blog/job-board-api) and preserves links to the original listings. It is not a complete census of every German vacancy: coverage depends on the source and jobs change continuously. Extracted skills, seniority, and language requirements are keyword-based inferences and should be verified against the original description. Synthetic records are clearly labelled and used only if the live source is unavailable or the user selects demo mode.

## Technology

Python · Streamlit · pandas · NumPy · Plotly · responsive custom CSS

## Portfolio talking point

> I designed an end-to-end analytics product that turns German AI job listings into actionable market and candidate insights. I implemented reusable filters, skill-demand analysis, salary segmentation, language analysis, candidate-job matching, CSV ingestion, and an interactive Streamlit interface.
