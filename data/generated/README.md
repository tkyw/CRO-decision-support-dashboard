# Generated data folder

Run the Python pipeline to create the generated CSV outputs:

```bash
python scripts/build_ocbc_credit_risk_data.py --loans-per-month 1200
```

Expected files:

- `monthly_macro_proxy.csv`
- `portfolio_loan_level_sample.csv`
- `monthly_portfolio_kpis.csv`
- `segment_risk_alerts.csv`
- `forecast_scenarios.csv`
- `build_summary.json`

The generated loan-level portfolio is synthetic. Public sources are used for the source registry and optional live World Bank API ingestion.
