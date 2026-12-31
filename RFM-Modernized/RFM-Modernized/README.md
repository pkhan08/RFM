# RFM Intelligence Dashboard

A refreshed customer analytics application built with Streamlit. It transforms transaction-level CSV data into Recency, Frequency and Monetary (RFM) scores, business segments, revenue analysis and exploratory K-Means clusters.

## Features

- Executive KPIs and monthly revenue overview
- RFM scoring (1–5) and customer segments
- Customer search, profiles and downloadable RFM reports
- Revenue analysis by month, product and location
- Optional K-Means customer clustering with scaled features
- CSV upload, validation, cleaning and data-quality inspection
- CSV exports for RFM results, clusters and cleaned transactions
- Dark responsive dashboard layout

## Project structure

```text
RFM-Modernized/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── rfm_data.csv
├── rfm_app/
│   ├── __init__.py
│   └── analytics.py
└── tests/
    └── test_analytics.py
```

## Requirements

- Python 3.10 or newer
- pip

## Run locally

```bash
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Install and launch
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## CSV format

Required columns (case/spacing variations are normalized):

| Column | Meaning |
|---|---|
| `CustomerID` | Customer identifier |
| `PurchaseDate` | Transaction date |
| `TransactionAmount` | Transaction value; non-negative numeric value |
| `OrderID` | Order identifier |

Optional columns: `ProductInformation`, `Location`. Missing optional columns are filled with `Unknown`.

## RFM methodology

- **Recency:** days since the customer's latest purchase, measured relative to one day after the latest transaction in the selected data.
- **Frequency:** number of distinct orders.
- **Monetary:** sum of transaction amounts.
- Scores are assigned from 1 to 5 using quintile ranking. Recency is reverse-scored, so more recent customers receive higher R scores.
- Business segments are rule-based labels; K-Means clusters are separate exploratory groups.

The sample data is illustrative. Replace it with your own properly formatted transaction export for business use. Currency is displayed with `$` as a presentation default; change the symbol in `app.py` if your source data uses another currency.

## Tests

```bash
pytest -q
```

## Notes

This dashboard is an analytics aid, not a substitute for validating source transaction data or reviewing marketing decisions. Prophet and other unused dependencies from the older project have been removed to keep installation leaner.
