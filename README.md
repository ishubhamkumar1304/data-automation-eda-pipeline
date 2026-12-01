# Data Automation & EDA Pipeline

A reproducible Python workflow for cleaning retail transactions, recording rejected rows, calculating sales KPIs and generating exploratory charts.

## Run

```bash
python -m pip install -r requirements.txt
python pipeline.py --input data/transactions.csv --output outputs
```

## Data and workflow

The included CSV is synthetic. Each row represents an order with ID, date, region, product, quantity and unit price in INR. The pipeline checks required columns, trims text, normalizes categories, parses dates and numeric values, rejects invalid or incomplete records, and keeps the first valid row per order ID. The assumed schema has one row per order. Revenue = quantity × unit price.

| Output | Description |
|---|---|
| clean_transactions.csv | Valid rows with calculated revenue and month |
| rejected_rows.csv | Original excluded rows and reasons |
| region_kpis.csv | Orders and revenue per region |
| monthly_kpis.csv | Orders and revenue per month |
| summary.json | Row counts, duplicate count and total revenue |
| dashboard.png | Revenue by region and month |

## Verified sample results

14 input rows; 10 accepted; 4 rejected (including one duplicate); INR 47,050 revenue. These are demonstration results on the supplied fixture.

![Sample reporting dashboard](outputs/dashboard.png)

## Interview explanation

Describe how the validation rules prevent missing, negative and duplicate values from distorting business KPIs. Explain why retaining rejected rows supports auditability, and how the CSV reports could be refreshed on a schedule. The pipeline processes files on demand; it has not been deployed or measured against production workloads.
