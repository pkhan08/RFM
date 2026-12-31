# RFM Intelligence Dashboard

A Streamlit customer analytics dashboard for Recency, Frequency and Monetary (RFM) scoring, customer segmentation, revenue analysis and exploratory K-Means clustering.

## Features

- Executive KPIs and monthly revenue overview
- RFM scoring (1–5) and rule-based customer segments
- Customer search, profiles and downloadable RFM reports
- Revenue analysis by month, product and location
- K-Means clustering using scaled RFM features
- CSV upload, validation, cleaning and data-quality inspection
- CSV exports and responsive dark dashboard

## Repository layout

The deployable Streamlit application is at the repository root:

```text
.
├── app.py
├── requirements.txt
├── .python-version
├── data/
│   └── rfm_data.csv
├── rfm_app/
│   ├── __init__.py
│   └── analytics.py
└── tests/
    └── test_analytics.py
```

The older `RFM-Modernized/RFM-Modernized/` directory is retained as the original project copy. Render should deploy the root-level app, not that nested directory.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the URL printed by Streamlit (normally http://localhost:8501).

## Deploy on Render

Create a **Web Service** connected to this repository and configure:

| Setting | Value |
|---|---|
| Branch | `main` |
| Root Directory | leave blank (repository root) |
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT` |

The `.python-version` file pins Python to 3.11.11. Do not use `gunicorn app:app`: this is a Streamlit application, not a Flask/Django WSGI application.

## CSV format

Required columns (case/spacing variations are normalized):

| Column | Meaning |
|---|---|
| `CustomerID` | Customer identifier |
| `PurchaseDate` | Transaction date |
| `TransactionAmount` | Non-negative transaction value |
| `OrderID` | Order identifier |

Optional columns: `ProductInformation`, `Location`. Missing optional columns are filled with `Unknown`.

## RFM methodology

- **Recency:** days since the customer's latest purchase, measured relative to one day after the latest transaction in the selected data.
- **Frequency:** number of distinct orders.
- **Monetary:** sum of transaction amounts.
- Scores are assigned from 1 to 5 using percentile ranks. Recency is reverse-scored, so more recent customers receive higher R scores.
- Business segments are rule-based labels; K-Means clusters are separate exploratory groups.

The sample data is illustrative. Replace it with validated transaction exports for business use. Currency is displayed with `$` as a presentation default; change the symbol in `app.py` if your data uses another currency.

## Tests

```powershell
pytest -q
```

## Notes

This dashboard is an analytics aid, not a substitute for validating source transaction data or reviewing marketing decisions.
