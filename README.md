# Public-Data Credit Risk Portfolio Command Center

## Purpose

This project supports the OCBC Malaysia **Business Analyst - Portfolio Management and Transformation** application by simulating the type of CRO Office workflow described in the job description: portfolio KPI monitoring, data consolidation, report automation, NPL/provisioning forecast support, risk appetite alerts, Power BI dashboarding, and committee-ready reporting.

The project is deliberately structured to be credible:

- Public sources are used for the real source registry, indicator definitions, availability windows, and optional live API ingestion.
- Customer-level bank loan data is not public, so the loan-level portfolio is synthetic.
- The synthetic portfolio is calibrated against a Malaysia banking/macro proxy curve and clearly tagged as synthetic in every generated table.

## Why not use only real data?

Real customer-level loan data contains confidential borrower, repayment, exposure, credit grade, collateral, and provisioning information. It is not publicly available. A fully real loan-level dashboard would be unrealistic and potentially misleading.

The correct portfolio-project architecture is therefore:

```text
Public sources and real indicator registry
        ↓
Python cleaning / standardisation layer
        ↓
Macro and banking risk proxy curve
        ↓
Synthetic loan-level expansion for dashboard demonstration
        ↓
Power BI portfolio KPI dashboard and CRO committee story
```

## Files

```text
streamlit_app.py
    Story-led Streamlit dashboard for CRO decision support.

.streamlit/config.toml
    Streamlit theme and configuration.

requirements.txt
    Python dependencies for local run and Streamlit Community Cloud.

data/real_source_registry.csv
    Real public source registry for World Bank / IMF-linked indicators.

data/source_seed_malaysia_macro_credit.csv
    Clearly labelled fallback proxy inputs used for offline simulation.

scripts/build_ocbc_credit_risk_data.py
    Main Python pipeline. Generates synthetic loan-level data, monthly KPIs,
    risk appetite alerts, and forecast scenarios.

data/generated/
    Output folder created when the pipeline is run.

docs/
    Data dictionary, metric guide, design brief, and Streamlit deployment notes.
```

## Run the data pipeline

From this folder:

```bash
python scripts/build_ocbc_credit_risk_data.py --loans-per-month 1200
```

Optional live public-data refresh:

```bash
python scripts/build_ocbc_credit_risk_data.py --loans-per-month 1200 --fetch-live
```

`--fetch-live` attempts to pull annual Malaysia indicator values from the World Bank API and saves them to `data/live_worldbank_indicators.csv`. If internet access or `requests` is unavailable, the pipeline still works offline using the labelled proxy seed.

## Run the Streamlit dashboard

From this folder:

```bash
streamlit run streamlit_app.py
```

If generated CSV outputs are missing, the app will attempt to generate them on first run.

## Generated outputs

The pipeline creates:

```text
data/generated/monthly_macro_proxy.csv
data/generated/portfolio_loan_level_sample.csv
data/generated/monthly_portfolio_kpis.csv
data/generated/segment_risk_alerts.csv
data/generated/forecast_scenarios.csv
data/generated/build_summary.json
```

## Dashboard objective

The Power BI dashboard should answer five CRO Office questions:

1. Is total portfolio exposure growing or shrinking?
2. Is asset quality deteriorating through NPL ratio, DPD, IFRS 9 stage, and risk grade migration?
3. Which product, segment, region, or sector is driving deterioration?
4. What provisioning / ECL impact could emerge over the next 3-6 months?
5. Which segments breach risk appetite thresholds and need management attention?

## Data disclaimer for portfolio / GitHub

This project does not use confidential OCBC or customer-level bank data. Public sources are used for real indicator context and optional live ingestion. Loan-level records are synthetic and calibrated for demonstration of CRO-style portfolio monitoring, Power BI dashboarding, Python data cleaning, forecasting, and committee reporting.
