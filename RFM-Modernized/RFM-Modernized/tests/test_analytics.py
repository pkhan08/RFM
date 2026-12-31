import pandas as pd
from rfm_app.analytics import prepare_transactions, build_rfm

def sample():
    return pd.DataFrame({
        "CustomerID": ["A", "A", "B", "C", "D", "E"],
        "PurchaseDate": ["2024-01-01", "2024-01-03", "2024-01-02", "2024-01-04", "2024-01-05", "2024-01-06"],
        "TransactionAmount": [10, 20, 15, 25, 30, 35],
        "OrderID": [1, 2, 3, 4, 5, 6],
    })

def test_prepare_and_rfm_shape():
    tx, warnings = prepare_transactions(sample())
    rfm = build_rfm(tx)
    assert len(tx) == 6
    assert len(rfm) == 5
    assert {"Recency", "Frequency", "Monetary", "Segment", "RFM_Score"}.issubset(rfm.columns)
    assert rfm[["R", "F", "M"]].isin([1,2,3,4,5]).all().all()

def test_invalid_rows_are_removed():
    df = sample()
    df["TransactionAmount"] = df["TransactionAmount"].astype(object)
    df.loc[0, "TransactionAmount"] = "not-a-number"
    tx, warnings = prepare_transactions(df)
    assert len(tx) == 5
    assert warnings


def test_rfm_handles_single_customer():
    df = sample().iloc[:1]
    tx, _ = prepare_transactions(df)
    rfm = build_rfm(tx)
    assert len(rfm) == 1
    assert rfm.iloc[0][["R", "F", "M"]].between(1, 5).all()
