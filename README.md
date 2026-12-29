# HR Analytics & Recruitment Dashboard

An interactive recruitment analytics portfolio project built with **Python, Streamlit, Pandas and Plotly**, with starter DAX measures for Power BI.

## Features
- Executive KPIs: requisitions, hires, offers, offer acceptance and average time-to-fill.
- Filters for date range, department, recruiter, location and hiring status.
- Monthly hiring trends, recruitment funnel, source effectiveness and recruiter performance.
- CSV upload for your own ATS export and filtered CSV download.
- Synthetic, fictional sample data. No personal candidate data is included.

## Run locally
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```
Open http://localhost:8501.

## Power BI
1. Open Power BI Desktop and choose **Get data → Text/CSV**.
2. Import `data/recruitment_data.csv`.
3. Set date fields to Date, salary and days to Whole/Decimal Number, and other fields to Text.
4. Open `powerbi/dax_measures.dax` and create the measures in the model.
5. Build visuals using the guidance in `powerbi/data_dictionary.md`.

## Dataset
The included dataset is synthetic and intended for demonstration. Each row represents a recruitment requisition. Candidate counts are aggregated pipeline counts, not individual candidate records. The dataset includes requisition dates, department, role, recruiter, location, source, pipeline counts, status, time-to-fill and salary.

## KPI definitions
- **Hires:** sum of hires across requisitions.
- **Offer acceptance:** accepted offers / offers extended.
- **Interview conversion:** interviews / screened candidates.
- **Average time-to-fill:** average time-to-fill for filled requisitions.
- **Source-to-hire:** hires attributed to a source / candidates sourced through that source.

## Important
This is a portfolio demonstration, not a production ATS or HRIS. The sample data is fictional. For real employee or candidate data, apply access controls, retention rules, consent and your organization's privacy policies.


## GitHub Pages demo

A static browser-based dashboard is in `docs/`. It uses HTML, CSS, JavaScript and Chart.js so it can run on GitHub Pages. The Streamlit/Python app remains available as `app.py` for local execution; GitHub Pages does not run Python server applications.

To publish, open **Settings → Pages** in this repository, choose **Deploy from a branch**, select **main** and the **/docs** folder, then Save. Expected site URL:

`https://rohinivarshney.github.io/hr-analytics-recruitment-dashboard/`

Only this repository is involved. No other repository is changed.
