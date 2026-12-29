# Delivery Logistics Multi-Partner Dataset Analysis

> **The Manhattan Project · Data Science & EDA Portfolio — EDA Project 13**

Multi-carrier 3PL performance benchmarking across **3,600 parcel deliveries** and 5 courier partners, comparing cost-vs-OTIF efficiency, `Metro` vs. `Rural` zone SLA degradation, sorting hub-hop damage escalation, and customer ratings.

## Verified Key Findings & Metrics

| Metric | Value |
|---|---|
| Rows | `3600` |
| Columns | `15` |
| Missing Values | `0` |
| Overall Otif Pct | `77.08` |
| Top Otif Partner | `BlueDart Express` |
| Top Otif Pct | `83.82` |
| Lowest Cost Partner | `Shadowfax LastMile` |
| Lowest Cost Inr | `110.48` |
| Metro Avg Otif Pct | `84.98` |
| Rural Avg Otif Pct | `60.87` |
| Partner Chi2 P | `1.12e-08` |
| Zone Chi2 P | `1.20e-30` |

## Visualizations

![Partner Otif Cost Quadrant](outputs/partner_otif_cost_quadrant.png)

![Partner Zone Sla Heatmap](outputs/partner_zone_sla_heatmap.png)

![Partner Delay Hub Hops](outputs/partner_delay_hub_hops.png)

## Project Structure

```text
├── data/delivery_logistics_multi_partner.csv
├── notebooks/delivery_logistics_multi_partner_eda.ipynb
├── outputs/
│   ├── hub_hops_sla_impact.csv
│   ├── partner_delay_hub_hops.png
│   ├── partner_otif_cost_quadrant.png
│   ├── partner_sla_scorecard.csv
│   ├── partner_zone_otif_matrix.csv
│   ├── partner_zone_sla_heatmap.png
│   └── summary.json
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   └── analyze.py
├── tests/test_eda.py
├── requirements.txt
└── README.md
```

## Quickstart

```bash
pip install -r requirements.txt
python -m src.generate_data
python -m src.analyze
python -m pytest -v
```
---

## My GitHub Profile

GitHub: https://github.com/diptidas-2004
