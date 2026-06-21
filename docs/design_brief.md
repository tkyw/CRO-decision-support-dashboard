# Streamlit Dashboard Design Brief

## Purpose

Build a portfolio-ready Streamlit dashboard for the OCBC Malaysia Business Analyst - Portfolio Management and Transformation application. The dashboard should demonstrate CRO Office decision support: asset-quality monitoring, provisioning pressure, risk appetite escalation, and committee-ready storytelling.

## Audience

- Hiring manager in CRO Office / Portfolio Management and Transformation
- Risk Management stakeholders
- Recruiter reviewing whether the candidate can translate finance automation experience into banking risk transformation

## Tone

Formal, institutional, and analytical. The interface should feel like a light-theme banking management dashboard rather than a generic AI or technology dashboard.

## Design references and takeaways

- Dashboard design-pattern research emphasizes that dashboards can be narrative, analytical, or embedded rather than only collections of charts. This app uses a narrative-first structure: executive read-out, what changed, source of deterioration, forecast, risk appetite, and data provenance.
- Swiss modernist influence: strong grid, controlled hierarchy, restrained palette, and high information density.
- Financial committee pack influence: memo cards, management language, risk thresholds, and clear escalation framing.
- Data provenance research direction: source context and data basis should be visible, because dashboard users need to understand whether figures are official, proxy, or synthetic.

## Chosen visual system

- Palette: white and light grey banking surfaces, sharp OCBC-style red accents, black text, grey dividers, amber/red risk signals, muted blue/green status signals.
- Typography: system sans-serif with tight executive headings and compact operational text.
- Layout: narrative sections separated by horizontal rules; square KPI cards and memo cards before charts.
- Memorable device: a large low-opacity `CRO OFFICE` watermark behind the hero panel.
- Motion: intentionally minimal for performance and seriousness.

## Story structure

1. Executive read-out: one-sentence CRO conclusion and four KPI cards.
2. What changed: asset quality, provisioning, and management action memos.
3. Where deterioration came from: product risk map, IFRS 9 stage mix, deterioration bars, segment table.
4. What could happen next: NPL and provision forecasts by scenario.
5. Risk appetite watchlist: segment-level escalation table.
6. Data provenance: transparent explanation of public-source registry plus synthetic calibrated loan-level data.

## Constraints

- Streamlit Community Cloud deployment.
- Must run from CSV outputs already generated or auto-generate on first run if outputs are missing.
- Must avoid claiming confidential OCBC or customer-level data.
- Must remain readable on laptop screens.
