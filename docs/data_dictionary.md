# Data Dictionary

## Source registry tables

### `data/real_source_registry.csv`

This table records the real public sources used as the project foundation. It does **not** claim that public sources provide loan-level customer records.

| Field | Meaning |
|---|---|
| `source_id` | Internal short source identifier. |
| `source_name` | Public source name. |
| `indicator_code` | World Bank indicator code where relevant. |
| `indicator_name` | Indicator label. |
| `country` | Country scope. |
| `publisher_or_underlying_source` | Original or underlying data publisher shown on the public data page. |
| `available_period_seen` | Period available on the public data page when checked. |
| `license_seen` | License displayed on the public data page. |
| `source_url` | URL for manual verification. |
| `used_as` | How the source is used in this project. |

### `data/source_seed_malaysia_macro_credit.csv`

Fallback proxy curve used when live API ingestion is not run. Every row is labelled `SIMULATED_PROXY_BASELINE_NOT_OFFICIAL_VALUE` to avoid overclaiming.

## Generated tables

### `data/generated/portfolio_loan_level_sample.csv`

Synthetic loan-level dataset for dashboard demonstration.

| Field | Meaning |
|---|---|
| `as_of_month` | Reporting month. |
| `loan_id` | Synthetic loan identifier. |
| `customer_id` | Synthetic customer identifier. |
| `product_type` | Mortgage, SME Loan, Personal Loan, Credit Card, or Hire Purchase. |
| `customer_segment` | Portfolio segment such as Mass Retail, Micro SME, Small SME, etc. |
| `economic_sector` | Sector proxy, mainly for SME and corporate loans. |
| `region` | Malaysia region proxy. |
| `branch` | Synthetic branch location. |
| `relationship_manager` | Synthetic RM code. |
| `origination_year` | Synthetic loan origination year. |
| `interest_rate_band` | Rate band proxy. |
| `outstanding_balance_myr` | Outstanding balance. |
| `credit_limit_myr` | Credit limit; relevant for revolving facilities such as credit cards. |
| `ead_myr` | Exposure at default. |
| `pd_12m` | 12-month probability of default proxy. |
| `lifetime_pd` | Lifetime probability of default proxy. |
| `lgd` | Loss given default proxy. |
| `ecl_12m_myr` | Simplified 12-month expected credit loss: EAD × PD × LGD. |
| `provision_myr` | Provision proxy based on IFRS 9 stage logic. |
| `days_past_due` | Days past due. |
| `dpd_bucket` | Current, 1-30 DPD, 31-60 DPD, 61-89 DPD, or 90+ DPD / NPL. |
| `ifrs9_stage` | Stage 1, Stage 2, or Stage 3. |
| `risk_grade` | Low, Medium, High, or Watchlist. |
| `npl_flag` | 1 if 90+ DPD / NPL, else 0. |
| `npl_amount_myr` | EAD if NPL, else 0. |
| `collateral_type` | Collateral proxy. |
| `collateral_coverage_ratio` | Collateral coverage proxy. |
| `macro_stress_score_proxy` | Composite stress score derived from proxy macro inputs. |
| `gdp_growth_pct_proxy` | Proxy GDP growth value used for calibration. |
| `unemployment_pct_proxy` | Proxy unemployment value used for calibration. |
| `lending_rate_pct_proxy` | Proxy lending-rate value used for calibration. |
| `risk_appetite_npl_threshold_pct` | Product-level NPL threshold. |
| `data_basis` | Explicit provenance label. |

### `data/generated/monthly_portfolio_kpis.csv`

Monthly KPI table for Power BI executive cards and trend charts.

Important fields:

- `total_exposure_myr`
- `npl_amount_myr`
- `npl_ratio_pct`
- `provision_myr`
- `provision_ratio_pct`
- `coverage_ratio_pct`
- `average_pd_12m`
- `average_lgd`
- `provision_mom_change_myr`
- `npl_ratio_mom_change_bps`

### `data/generated/segment_risk_alerts.csv`

Segment-level alert table for risk appetite monitoring.

Important fields:

- `product_type`
- `customer_segment`
- `region`
- `exposure_myr`
- `npl_ratio_pct`
- `npl_threshold_pct`
- `npl_breach_flag`
- `exposure_share_pct`
- `exposure_concentration_breach_flag`
- `alert_severity`

### `data/generated/forecast_scenarios.csv`

3-6 month forecast scenario table for committee reporting.

Important fields:

- `forecast_month`
- `scenario`
- `forecast_total_exposure_myr`
- `forecast_npl_ratio_pct`
- `forecast_npl_amount_myr`
- `forecast_provision_ratio_pct`
- `forecast_provision_myr`
- `risk_appetite_npl_ratio_pct`
- `risk_appetite_breach_flag`
- `method`
