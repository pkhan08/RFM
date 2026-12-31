"""Data preparation and RFM analytics for the RFM dashboard."""
from __future__ import annotations
import pandas as pd
import numpy as np

REQUIRED_COLUMNS = {"CustomerID", "PurchaseDate", "TransactionAmount", "OrderID"}
COLUMN_ALIASES = {
    "customer_id": "CustomerID", "customerid": "CustomerID", "customer": "CustomerID",
    "purchase_date": "PurchaseDate", "date": "PurchaseDate", "order_date": "PurchaseDate",
    "transaction_amount": "TransactionAmount", "amount": "TransactionAmount", "revenue": "TransactionAmount", "sales": "TransactionAmount",
    "order_id": "OrderID", "orderid": "OrderID", "product": "ProductInformation", "location": "Location",
}

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    rename = {}
    for col in out.columns:
        key = str(col).strip().lower().replace(" ", "_")
        compact = key.replace("_", "")
        if key in COLUMN_ALIASES: rename[col] = COLUMN_ALIASES[key]
        elif compact in COLUMN_ALIASES: rename[col] = COLUMN_ALIASES[compact]
    return out.rename(columns=rename)

def prepare_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    data = normalize_columns(df)
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    warnings = []
    data["CustomerID"] = data["CustomerID"].astype("string").str.strip()
    data["PurchaseDate"] = pd.to_datetime(data["PurchaseDate"], errors="coerce", utc=True).dt.tz_convert(None)
    data["TransactionAmount"] = pd.to_numeric(data["TransactionAmount"], errors="coerce")
    before = len(data)
    data = data.dropna(subset=["CustomerID", "PurchaseDate", "TransactionAmount", "OrderID"])
    data = data[data["CustomerID"].ne("") & data["TransactionAmount"].ge(0)]
    if len(data) != before:
        warnings.append(f"Removed {before-len(data):,} invalid or incomplete rows.")
    if data.empty:
        raise ValueError("No valid transaction rows remain after cleaning.")
    for col in ("ProductInformation", "Location"):
        if col not in data: data[col] = "Unknown"
        data[col] = data[col].fillna("Unknown").astype(str)
    data["OrderID"] = data["OrderID"].astype(str)
    return data.sort_values("PurchaseDate"), warnings

def build_rfm(transactions: pd.DataFrame) -> pd.DataFrame:
    snapshot = transactions["PurchaseDate"].max() + pd.Timedelta(days=1)
    rfm = transactions.groupby("CustomerID").agg(
        Recency=("PurchaseDate", lambda x: (snapshot-x.max()).days),
        Frequency=("OrderID", "nunique"),
        Monetary=("TransactionAmount", "sum"),
        LastPurchase=("PurchaseDate", "max"),
        FirstPurchase=("PurchaseDate", "min"),
    ).reset_index()
    # Percentile ranks handle small datasets and tied values without qcut edge failures.
    n = max(len(rfm), 1)
    recency_pct = rfm["Recency"].rank(method="first", ascending=False, pct=True)
    rfm["R"] = np.ceil((1 - recency_pct + 1 / n) * 5).clip(1, 5).astype(int)
    for metric, score in (("Frequency", "F"), ("Monetary", "M")):
        pct = rfm[metric].rank(method="first", ascending=True, pct=True)
        rfm[score] = np.ceil(pct * 5).clip(1, 5).astype(int)
    rfm["RFM_Score"] = rfm[["R", "F", "M"]].sum(axis=1)
    rfm["RFM_Code"] = rfm[["R", "F", "M"]].astype(str).agg("".join, axis=1)
    def segment(row):
        r, f, m = row["R"], row["F"], row["M"]
        if r >= 4 and f >= 4 and m >= 4: return "Champions"
        if r >= 3 and f >= 4: return "Loyal Customers"
        if r >= 4 and f >= 2: return "Potential Loyalists"
        if r >= 4 and f == 1: return "New Customers"
        if r <= 2 and m >= 4: return "Cannot Lose Them"
        if r <= 2 and f >= 3: return "At Risk"
        if r == 1 and f <= 2: return "Lost Customers"
        return "Need Attention"
    rfm["Segment"] = rfm.apply(segment, axis=1)
    return rfm.sort_values(["RFM_Score", "Monetary"], ascending=False)
