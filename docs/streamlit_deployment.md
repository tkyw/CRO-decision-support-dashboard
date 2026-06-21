# Streamlit Community Cloud Deployment Guide

## Local run

From this folder:

```bash
streamlit run streamlit_app.py
```

If generated CSVs are missing, the app will run `scripts/build_ocbc_credit_risk_data.py` automatically on first load.

## Recommended GitHub layout

Keep the following files committed inside this project folder:

```text
streamlit_app.py
requirements.txt
.streamlit/config.toml
scripts/build_ocbc_credit_risk_data.py
data/real_source_registry.csv
data/source_seed_malaysia_macro_credit.csv
data/generated/*.csv
```

The generated CSVs can be committed for faster Streamlit Cloud startup. The app also has an auto-generation fallback if the CSVs are absent.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to Streamlit Community Cloud.
3. Create a new app from the GitHub repository.
4. Set the main file path to:

```text
projects/ocbc-business-analyst-portfolio-management-transformation/credit-risk-portfolio-command-center/streamlit_app.py
```

5. Confirm the branch and deploy.

## Requirements

The app uses:

```text
streamlit
pandas
numpy
plotly
requests
```

No secrets are required. If future versions pull private APIs, put credentials in Streamlit secrets instead of committing them.

## Portfolio positioning note

Use this wording when sharing the app:

> This dashboard does not use confidential OCBC or customer-level banking data. It combines public-source banking/macro indicator context with a clearly labelled synthetic loan-level portfolio to demonstrate CRO-style portfolio monitoring, provisioning/NPL forecast support, risk appetite alerts, and committee-ready reporting.
