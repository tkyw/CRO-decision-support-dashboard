# Dashboard Metric Guide

## Dashboard objective

The dashboard is designed for CRO Office decision support. It should not only show charts; it should tell management whether portfolio credit risk is stable, deteriorating, or breaching appetite.

## Executive metrics

### Total Exposure

Total credit exposure at risk.

```text
Total Exposure = Sum(EAD)
```

Use it to understand portfolio scale. A low NPL ratio on a large exposure book can still create material provision impact.

### NPL Amount

The amount of exposure already classified as non-performing.

```text
NPL Amount = Sum(EAD where NPL Flag = 1)
```

Use it to quantify problem loans in currency terms.

### NPL Ratio

Core asset-quality indicator.

```text
NPL Ratio = NPL Amount / Total Exposure
```

Use it to assess whether portfolio asset quality is improving or deteriorating.

### Expected Credit Loss / ECL

Forward-looking expected loss proxy.

```text
ECL = PD × LGD × EAD
```

Use it to connect credit-risk deterioration to expected financial loss.

### Provision Amount

Allowance proxy for expected credit losses. Stage 1 uses 12-month ECL logic; Stage 2 and Stage 3 use more conservative assumptions.

Use it to assess potential P&L pressure from credit deterioration.

### Provision Coverage Ratio

```text
Provision Coverage = Provision Amount / NPL Amount
```

Use it to assess whether provisions are sufficient relative to problem loans.

## Early warning metrics

### Days Past Due / DPD

Repayment lateness indicator. The dashboard buckets loans into Current, 1-30 DPD, 31-60 DPD, 61-89 DPD, and 90+ DPD / NPL.

Use 30+ DPD as an early warning before accounts become NPL.

### IFRS 9 Stage

- Stage 1: Performing loan; no significant increase in credit risk.
- Stage 2: Significant increase in credit risk; lifetime ECL logic.
- Stage 3: Credit-impaired / NPL.

Use stage migration to show deterioration before NPL materialises.

### Risk Grade

Synthetic borrower/loan risk bucket: Low, Medium, High, Watchlist.

Use migration from Low/Medium to High/Watchlist as a leading signal.

## Risk appetite metrics

### Risk Appetite Threshold

Product-level NPL tolerance, e.g. Mortgage lower than Credit Card because secured mortgage portfolios should usually have lower default rates than unsecured revolving credit.

### NPL Breach Flag

```text
NPL Breach Flag = 1 if Segment NPL Ratio > Product NPL Threshold
```

Use it to flag management attention areas.

### Exposure Concentration Breach

```text
Exposure Share = Segment Exposure / Monthly Total Exposure
```

A segment is flagged if its share exceeds the concentration threshold. This matters because concentration risk can be material even when current asset quality looks acceptable.

## Forecast metrics

### Forecast NPL Ratio

Simple, explainable forecast using recent trend plus scenario overlay.

Scenarios:

- Base: current trend continues.
- Downside: moderate deterioration.
- Stress: sharper deterioration.

### Forecast Provision

Converts forecast NPL / portfolio risk into estimated provision pressure.

```text
Forecast Provision Impact = Forecast Provision - Current Provision
```

Use it to answer: if deterioration continues, how much additional allowance could be needed?

## Recommended Power BI pages

1. Executive CRO Overview
2. Portfolio Quality Trend
3. Product / Segment / Region Drilldown
4. Provisioning and ECL Movement
5. Forecast and Risk Appetite Alerts

## Recommended interview framing

Say:

> Because real customer-level loan data is confidential, I used public banking and macro indicator sources as the real data foundation, then generated a clearly labelled synthetic loan-level layer to demonstrate how CRO-style portfolio monitoring would work in Power BI. The main point is not to pretend I had bank internal data, but to show I can build the data pipeline, clean inputs, define risk KPIs, automate alerts, and translate outputs into committee-ready insight.
