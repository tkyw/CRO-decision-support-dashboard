#!/usr/bin/env python3
"""Build a public-source-backed synthetic credit-risk portfolio dataset.

This script is intentionally honest about data provenance:
- Public World Bank pages are used as the real source registry for indicator definitions,
  data availability, license, and source URLs.
- Where internet access is available, World Bank API values can be refreshed into
  data/live_worldbank_indicators.csv.
- Customer-level bank loan data is not public, so the loan portfolio is synthetic and
  calibrated to the public-source registry / macro proxy curve.

Run from this project folder:
    python scripts/build_ocbc_credit_risk_data.py --loans-per-month 1200

Outputs:
    data/generated/monthly_macro_proxy.csv
    data/generated/portfolio_loan_level_sample.csv
    data/generated/monthly_portfolio_kpis.csv
    data/generated/segment_risk_alerts.csv
    data/generated/forecast_scenarios.csv
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd

try:
    import requests
except ImportError:  # keep script runnable for pure offline generation
    requests = None

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GENERATED = DATA / "generated"

WORLD_BANK_INDICATORS = {
    "WB_NPL_MYS": "FB.AST.NPER.ZS",
    "WB_GDP_MYS": "NY.GDP.MKTP.KD.ZG",
    "WB_UNEMP_MYS": "SL.UEM.TOTL.ZS",
    "WB_LEND_RATE_MYS": "FR.INR.LEND",
}

PRODUCTS: Dict[str, Dict[str, float | str]] = {
    "Mortgage": {
        "share": 0.38,
        "bal_mean": 420_000,
        "bal_sd": 160_000,
        "pd_base": 0.010,
        "lgd": 0.22,
        "threshold_npl": 1.60,
        "collateral": "Residential property",
    },
    "SME Loan": {
        "share": 0.24,
        "bal_mean": 260_000,
        "bal_sd": 140_000,
        "pd_base": 0.026,
        "lgd": 0.45,
        "threshold_npl": 3.40,
        "collateral": "Mixed business collateral",
    },
    "Personal Loan": {
        "share": 0.16,
        "bal_mean": 52_000,
        "bal_sd": 25_000,
        "pd_base": 0.034,
        "lgd": 0.58,
        "threshold_npl": 4.00,
        "collateral": "Unsecured",
    },
    "Credit Card": {
        "share": 0.12,
        "bal_mean": 9_500,
        "bal_sd": 5_500,
        "pd_base": 0.048,
        "lgd": 0.72,
        "threshold_npl": 5.50,
        "collateral": "Unsecured",
    },
    "Hire Purchase": {
        "share": 0.10,
        "bal_mean": 72_000,
        "bal_sd": 28_000,
        "pd_base": 0.022,
        "lgd": 0.36,
        "threshold_npl": 2.80,
        "collateral": "Vehicle",
    },
}

SEGMENTS = ["Mass Retail", "Affluent Retail", "Micro SME", "Small SME", "Mid-Market Corporate"]
REGIONS = ["Central", "Northern", "Southern", "East Coast", "East Malaysia"]
BRANCHES = {
    "Central": ["KL Main", "PJ", "Cheras", "Shah Alam"],
    "Northern": ["Penang", "Alor Setar", "Ipoh"],
    "Southern": ["Johor Bahru", "Melaka", "Muar"],
    "East Coast": ["Kuantan", "Kota Bharu", "Terengganu"],
    "East Malaysia": ["Kuching", "Kota Kinabalu", "Miri"],
}
SECTORS = ["Household", "Trading", "Manufacturing", "Construction", "Services", "Transport", "Hospitality"]


def fetch_world_bank_indicators() -> pd.DataFrame:
    """Fetch real annual values if requests/internet is available.

    The generated loan-level portfolio still remains synthetic. Live values are stored as a
    separate audit table so the user can show that the pipeline can ingest real public data.
    """
    if requests is None:
        return pd.DataFrame()

    rows: List[dict] = []
    for source_id, indicator in WORLD_BANK_INDICATORS.items():
        url = f"https://api.worldbank.org/v2/country/MYS/indicator/{indicator}?format=json&per_page=100"
        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            payload = response.json()
            if len(payload) < 2:
                continue
            for item in payload[1]:
                if item.get("value") is None:
                    continue
                rows.append(
                    {
                        "source_id": source_id,
                        "indicator_code": indicator,
                        "country": item.get("country", {}).get("value", "Malaysia"),
                        "year": int(item["date"]),
                        "value": float(item["value"]),
                        "data_status": "LIVE_WORLD_BANK_API_VALUE",
                        "api_url": url,
                    }
                )
        except Exception as exc:  # noqa: BLE001 - keep offline fallback robust
            rows.append(
                {
                    "source_id": source_id,
                    "indicator_code": indicator,
                    "country": "Malaysia",
                    "year": None,
                    "value": None,
                    "data_status": f"API_FETCH_FAILED: {type(exc).__name__}",
                    "api_url": url,
                }
            )
    return pd.DataFrame(rows)


def load_macro_seed() -> pd.DataFrame:
    seed_path = DATA / "source_seed_malaysia_macro_credit.csv"
    seed = pd.read_csv(seed_path)
    return seed


def build_monthly_macro_proxy(seed: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    months = pd.date_range(start, end, freq="MS")
    rows = []
    for month in months:
        year = month.year
        if year in set(seed["year"]):
            base = seed.loc[seed["year"] == year].iloc[0]
        else:
            base = seed.iloc[-1]
        season = math.sin((month.month - 1) / 12 * 2 * math.pi)
        rows.append(
            {
                "as_of_month": month.strftime("%Y-%m-%d"),
                "year": year,
                "system_npl_ratio_pct_proxy": round(base["malaysia_banking_npl_ratio_pct_proxy"] + 0.04 * season + 0.015 * ((month.month - 1) / 11), 3),
                "gdp_growth_pct_proxy": round(base["gdp_growth_pct_proxy"] + 0.20 * math.cos((month.month - 1) / 12 * 2 * math.pi), 2),
                "unemployment_pct_proxy": round(base["unemployment_pct_proxy"] + 0.04 * math.sin((month.month + 1) / 12 * 2 * math.pi), 2),
                "lending_rate_pct_proxy": round(base["lending_rate_pct_proxy"] + 0.03 * math.cos((month.month - 1) / 12 * 2 * math.pi), 2),
                "data_status": "SIMULATED_PROXY_BASELINE",
            }
        )
    return pd.DataFrame(rows)


def generate_portfolio(monthly_macro: pd.DataFrame, loans_per_month: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    product_names = list(PRODUCTS.keys())
    product_weights = np.array([PRODUCTS[p]["share"] for p in product_names], dtype=float)
    product_weights = product_weights / product_weights.sum()
    rms = [f"RM_{i:03d}" for i in range(1, 61)]
    rows = []
    loan_counter = 1

    for _, macro in monthly_macro.iterrows():
        month = pd.Timestamp(macro["as_of_month"])
        system_stress = (
            (macro["unemployment_pct_proxy"] - 3.2) * 0.35
            + max(0, 5.0 - macro["gdp_growth_pct_proxy"]) * 0.12
            + (macro["lending_rate_pct_proxy"] - 4.7) * 0.10
        )
        trend = ((month.year - 2023) * 12 + month.month - 1) / max(1, (len(monthly_macro) - 1))

        for _ in range(loans_per_month):
            product = rng.choice(product_names, p=product_weights)
            spec = PRODUCTS[product]
            segment = rng.choice(SEGMENTS, p=[0.28, 0.18, 0.18, 0.22, 0.14])
            region = rng.choice(REGIONS, p=[0.42, 0.16, 0.17, 0.10, 0.15])
            branch = rng.choice(BRANCHES[region])
            sector = "Household" if product in ["Mortgage", "Personal Loan", "Credit Card", "Hire Purchase"] else rng.choice(SECTORS[1:])

            balance = max(1_000, rng.normal(float(spec["bal_mean"]), float(spec["bal_sd"])))
            if product == "Credit Card":
                credit_limit = balance * rng.uniform(1.2, 3.0)
                ead = balance + (credit_limit - balance) * rng.uniform(0.05, 0.25)
            else:
                credit_limit = balance
                ead = balance * rng.uniform(0.96, 1.05)

            segment_factor = {
                "Mass Retail": 1.10,
                "Affluent Retail": 0.75,
                "Micro SME": 1.35,
                "Small SME": 1.20,
                "Mid-Market Corporate": 0.95,
            }[segment]
            sector_factor = {
                "Construction": 1.35,
                "Hospitality": 1.25,
                "Trading": 1.12,
                "Manufacturing": 1.00,
                "Services": 0.92,
                "Transport": 1.05,
                "Household": 1.00,
            }[sector]
            trend_factor = 1 + trend * (0.12 if product in ["SME Loan", "Credit Card", "Personal Loan"] else 0.04)
            pd_12m = float(spec["pd_base"]) * segment_factor * sector_factor * (1 + system_stress) * trend_factor * rng.lognormal(0, 0.22)
            pd_12m = min(max(pd_12m, 0.002), 0.18)
            lifetime_pd = min(pd_12m * rng.uniform(2.0, 3.7), 0.40)
            lgd = min(max(rng.normal(float(spec["lgd"]), 0.04), 0.12), 0.85)

            npl_probability = min(pd_12m * 0.95 + max(0, system_stress) * 0.015, 0.20)
            early_probability = min(pd_12m * 2.2 + 0.03, 0.30)
            draw = rng.random()
            if draw < npl_probability:
                dpd = int(rng.integers(90, 181))
                bucket = "90+ DPD / NPL"
                stage = "Stage 3"
                npl_flag = 1
            elif draw < npl_probability + early_probability * 0.18:
                dpd = int(rng.integers(61, 90))
                bucket = "61-89 DPD"
                stage = "Stage 2"
                npl_flag = 0
            elif draw < npl_probability + early_probability * 0.42:
                dpd = int(rng.integers(31, 61))
                bucket = "31-60 DPD"
                stage = "Stage 2"
                npl_flag = 0
            elif draw < npl_probability + early_probability:
                dpd = int(rng.integers(1, 31))
                bucket = "1-30 DPD"
                stage = "Stage 1"
                npl_flag = 0
            else:
                dpd = 0
                bucket = "Current"
                stage = "Stage 1"
                npl_flag = 0

            if pd_12m > 0.065 or bucket in ["31-60 DPD", "61-89 DPD"]:
                stage = "Stage 2"
            if npl_flag:
                stage = "Stage 3"

            risk_grade = "Low" if pd_12m < 0.018 else "Medium" if pd_12m < 0.04 else "High" if pd_12m < 0.08 else "Watchlist"
            ecl_12m = ead * pd_12m * lgd
            if stage == "Stage 1":
                provision = ecl_12m * rng.uniform(0.95, 1.15)
            elif stage == "Stage 2":
                provision = ead * lifetime_pd * lgd * rng.uniform(0.85, 1.10)
            else:
                provision = ead * lgd * rng.uniform(0.55, 0.85)

            collateral_coverage = 1.30 if product == "Mortgage" else 0.75 if product == "SME Loan" else 0.65 if product == "Hire Purchase" else 0.0
            rows.append(
                {
                    "as_of_month": macro["as_of_month"],
                    "loan_id": f"L{loan_counter:08d}",
                    "customer_id": f"C{rng.integers(10000, 99999)}",
                    "product_type": product,
                    "customer_segment": segment,
                    "economic_sector": sector,
                    "region": region,
                    "branch": branch,
                    "relationship_manager": rng.choice(rms),
                    "origination_year": int(rng.integers(2016, 2026)),
                    "interest_rate_band": rng.choice(["<4%", "4-5%", "5-6%", ">6%"], p=[0.18, 0.42, 0.28, 0.12]),
                    "outstanding_balance_myr": round(balance, 2),
                    "credit_limit_myr": round(credit_limit, 2),
                    "ead_myr": round(ead, 2),
                    "pd_12m": round(pd_12m, 5),
                    "lifetime_pd": round(lifetime_pd, 5),
                    "lgd": round(lgd, 5),
                    "ecl_12m_myr": round(ecl_12m, 2),
                    "provision_myr": round(provision, 2),
                    "days_past_due": dpd,
                    "dpd_bucket": bucket,
                    "ifrs9_stage": stage,
                    "risk_grade": risk_grade,
                    "npl_flag": npl_flag,
                    "npl_amount_myr": round(ead if npl_flag else 0, 2),
                    "collateral_type": spec["collateral"],
                    "collateral_coverage_ratio": collateral_coverage,
                    "macro_stress_score_proxy": round(system_stress, 4),
                    "gdp_growth_pct_proxy": macro["gdp_growth_pct_proxy"],
                    "unemployment_pct_proxy": macro["unemployment_pct_proxy"],
                    "lending_rate_pct_proxy": macro["lending_rate_pct_proxy"],
                    "risk_appetite_npl_threshold_pct": spec["threshold_npl"],
                    "data_basis": "SYNTHETIC_LOAN_LEVEL_CALIBRATED_TO_PUBLIC_SOURCE_REGISTRY",
                }
            )
            loan_counter += 1

    return pd.DataFrame(rows)


def build_monthly_kpis(portfolio: pd.DataFrame) -> pd.DataFrame:
    monthly = portfolio.groupby("as_of_month").agg(
        total_exposure_myr=("ead_myr", "sum"),
        outstanding_balance_myr=("outstanding_balance_myr", "sum"),
        npl_amount_myr=("npl_amount_myr", "sum"),
        provision_myr=("provision_myr", "sum"),
        ecl_12m_myr=("ecl_12m_myr", "sum"),
        average_pd_12m=("pd_12m", "mean"),
        average_lgd=("lgd", "mean"),
        loan_count=("loan_id", "count"),
    ).reset_index()
    monthly["npl_ratio_pct"] = (monthly["npl_amount_myr"] / monthly["total_exposure_myr"] * 100).round(3)
    monthly["provision_ratio_pct"] = (monthly["provision_myr"] / monthly["total_exposure_myr"] * 100).round(3)
    monthly["coverage_ratio_pct"] = np.where(monthly["npl_amount_myr"] > 0, (monthly["provision_myr"] / monthly["npl_amount_myr"] * 100).round(1), np.nan)
    monthly["provision_mom_change_myr"] = monthly["provision_myr"].diff().round(2)
    monthly["npl_ratio_mom_change_bps"] = (monthly["npl_ratio_pct"].diff() * 100).round(1)
    monthly["data_basis"] = "DERIVED_FROM_SYNTHETIC_LOAN_LEVEL_AND_PROXY_MACRO_INPUTS"
    return monthly


def build_segment_alerts(portfolio: pd.DataFrame) -> pd.DataFrame:
    alerts = portfolio.groupby(["as_of_month", "product_type", "customer_segment", "region"]).agg(
        exposure_myr=("ead_myr", "sum"),
        npl_amount_myr=("npl_amount_myr", "sum"),
        provision_myr=("provision_myr", "sum"),
        ecl_12m_myr=("ecl_12m_myr", "sum"),
        avg_pd_12m=("pd_12m", "mean"),
        loans=("loan_id", "count"),
        npl_threshold_pct=("risk_appetite_npl_threshold_pct", "mean"),
    ).reset_index()
    alerts["npl_ratio_pct"] = (alerts["npl_amount_myr"] / alerts["exposure_myr"] * 100).round(3)
    alerts["provision_ratio_pct"] = (alerts["provision_myr"] / alerts["exposure_myr"] * 100).round(3)
    alerts["npl_breach_flag"] = (alerts["npl_ratio_pct"] > alerts["npl_threshold_pct"]).astype(int)
    totals = alerts.groupby("as_of_month")["exposure_myr"].sum().rename("month_exposure_myr")
    alerts = alerts.merge(totals, on="as_of_month")
    alerts["exposure_share_pct"] = (alerts["exposure_myr"] / alerts["month_exposure_myr"] * 100).round(2)
    alerts["exposure_concentration_breach_flag"] = (alerts["exposure_share_pct"] > 10).astype(int)
    alerts["alert_severity"] = np.where(
        (alerts["npl_breach_flag"] == 1) & (alerts["exposure_concentration_breach_flag"] == 1),
        "High",
        np.where((alerts["npl_breach_flag"] == 1) | (alerts["exposure_concentration_breach_flag"] == 1), "Medium", "Low"),
    )
    alerts["data_basis"] = "DERIVED_ALERT_FROM_SYNTHETIC_PORTFOLIO"
    return alerts


def build_forecast(monthly: pd.DataFrame) -> pd.DataFrame:
    last_month = pd.Timestamp(monthly["as_of_month"].max())
    last_exposure = monthly["total_exposure_myr"].iloc[-1]
    last_npl = monthly["npl_ratio_pct"].iloc[-1]
    last_provision_ratio = monthly["provision_ratio_pct"].iloc[-1]
    tail = monthly.tail(6)
    npl_slope = (tail["npl_ratio_pct"].iloc[-1] - tail["npl_ratio_pct"].iloc[0]) / max(len(tail) - 1, 1)
    provision_slope = (tail["provision_ratio_pct"].iloc[-1] - tail["provision_ratio_pct"].iloc[0]) / max(len(tail) - 1, 1)
    rows = []
    for horizon in range(1, 7):
        forecast_month = (last_month + pd.DateOffset(months=horizon)).strftime("%Y-%m-%d")
        for scenario, shock in [("Base", 0.00), ("Downside", 0.20), ("Stress", 0.55)]:
            exposure = last_exposure * (1 + 0.005 * horizon)
            npl_ratio = max(0.2, last_npl + npl_slope * horizon + shock * horizon / 6)
            provision_ratio = max(0.1, last_provision_ratio + provision_slope * horizon + shock * 0.45 * horizon / 6)
            rows.append(
                {
                    "forecast_month": forecast_month,
                    "scenario": scenario,
                    "forecast_total_exposure_myr": round(exposure, 2),
                    "forecast_npl_ratio_pct": round(npl_ratio, 3),
                    "forecast_npl_amount_myr": round(exposure * npl_ratio / 100, 2),
                    "forecast_provision_ratio_pct": round(provision_ratio, 3),
                    "forecast_provision_myr": round(exposure * provision_ratio / 100, 2),
                    "risk_appetite_npl_ratio_pct": 2.50,
                    "risk_appetite_breach_flag": int(npl_ratio > 2.50),
                    "method": "simple linear trend plus scenario overlay",
                    "data_basis": "FORECAST_FROM_SYNTHETIC_PORTFOLIO_AND_PROXY_MACRO_INPUTS",
                }
            )
    return pd.DataFrame(rows)


def write_outputs(loans_per_month: int, seed: int, start: str, end: str, fetch_live: bool) -> None:
    GENERATED.mkdir(parents=True, exist_ok=True)
    if fetch_live:
        live = fetch_world_bank_indicators()
        if not live.empty:
            live.to_csv(DATA / "live_worldbank_indicators.csv", index=False)

    macro_seed = load_macro_seed()
    monthly_macro = build_monthly_macro_proxy(macro_seed, start=start, end=end)
    portfolio = generate_portfolio(monthly_macro, loans_per_month=loans_per_month, seed=seed)
    monthly = build_monthly_kpis(portfolio)
    alerts = build_segment_alerts(portfolio)
    forecast = build_forecast(monthly)

    monthly_macro.to_csv(GENERATED / "monthly_macro_proxy.csv", index=False)
    portfolio.to_csv(GENERATED / "portfolio_loan_level_sample.csv", index=False)
    monthly.to_csv(GENERATED / "monthly_portfolio_kpis.csv", index=False)
    alerts.to_csv(GENERATED / "segment_risk_alerts.csv", index=False)
    forecast.to_csv(GENERATED / "forecast_scenarios.csv", index=False)

    summary = {
        "portfolio_rows": int(len(portfolio)),
        "monthly_kpi_rows": int(len(monthly)),
        "segment_alert_rows": int(len(alerts)),
        "forecast_rows": int(len(forecast)),
        "start": start,
        "end": end,
        "loans_per_month": loans_per_month,
        "seed": seed,
        "data_disclaimer": "Loan-level data is synthetic. Public sources are used for indicator registry and optional live benchmark ingestion.",
    }
    (GENERATED / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--loans-per-month", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start", default="2023-01-01")
    parser.add_argument("--end", default="2025-12-01")
    parser.add_argument("--fetch-live", action="store_true", help="Attempt to fetch live World Bank annual indicator values.")
    args = parser.parse_args()
    write_outputs(
        loans_per_month=args.loans_per_month,
        seed=args.seed,
        start=args.start,
        end=args.end,
        fetch_live=args.fetch_live,
    )


if __name__ == "__main__":
    main()
