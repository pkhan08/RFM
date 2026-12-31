from pathlib import Path
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from rfm_app.analytics import prepare_transactions, build_rfm

ROOT = Path(__file__).parent
st.set_page_config(page_title="RFM Intelligence | Customer Analytics", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#08131f 0%,#0c1c2b 55%,#102536 100%); color:#edf5f7;}
[data-testid="stSidebar"] {background:#091723;border-right:1px solid #20394a;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#142b3b,#102332);border:1px solid #294658;padding:18px 20px;border-radius:16px;}
[data-testid="stMetricLabel"] {color:#9eb6c2!important;} [data-testid="stMetricValue"] {color:#f2fbfc!important;font-family:'Manrope',sans-serif;}
.block-container {padding-top:2rem;padding-bottom:3rem;max-width:1500px;}
h1,h2,h3 {font-family:'Manrope',sans-serif;color:#f2fbfc;}
.hero {padding:26px 30px;border:1px solid #294658;border-radius:20px;background:linear-gradient(110deg,rgba(22,66,78,.85),rgba(16,36,54,.9));margin-bottom:22px;}
.hero p {color:#b7cbd3;margin-bottom:0;} .eyebrow {color:#5ee0bd;text-transform:uppercase;letter-spacing:2px;font-size:11px;font-weight:700;}
div[data-testid="stDataFrame"] {border:1px solid #294658;border-radius:12px;overflow:hidden;}
.stTabs [data-baseweb="tab"] {color:#b7cbd3;} .stTabs [aria-selected="true"] {color:#5ee0bd!important;}
.stButton>button,.stDownloadButton>button {border-radius:10px;border:1px solid #3b897d;background:#13594f;color:white;font-weight:600;}
.small-note {color:#9eb6c2;font-size:13px;}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_default():
    return pd.read_csv(ROOT / "data" / "rfm_data.csv")

st.sidebar.markdown("# 📊 RFM Intelligence")
st.sidebar.caption("Customer analytics workspace")
source = st.sidebar.radio("Data source", ["Sample dataset", "Upload CSV"], index=0)
raw = load_default()
if source == "Upload CSV":
    file = st.sidebar.file_uploader("Upload transaction data", type=["csv"])
    if file is not None:
        try: raw = pd.read_csv(file)
        except Exception as exc: st.error(f"Could not read the CSV: {exc}"); st.stop()
try:
    tx, warnings = prepare_transactions(raw)
    rfm = build_rfm(tx)
except Exception as exc:
    st.error(f"Data validation failed: {exc}")
    st.info("Required columns: CustomerID, PurchaseDate, TransactionAmount and OrderID. ProductInformation and Location are optional.")
    st.stop()
for warning in warnings: st.warning(warning)

st.sidebar.divider()
st.sidebar.markdown("### Filters")
min_date, max_date = tx.PurchaseDate.min().date(), tx.PurchaseDate.max().date()
date_range = st.sidebar.date_input("Purchase date range", value=(min_date,max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range)==2:
    filtered_tx = tx[tx.PurchaseDate.dt.date.between(date_range[0],date_range[1])]
else: filtered_tx = tx
if filtered_tx.empty: st.warning("No transactions in this date range. Showing all transactions."); filtered_tx=tx
rfm = build_rfm(filtered_tx)
segments = ["All"] + sorted(rfm.Segment.unique().tolist())
selected_segment = st.sidebar.selectbox("Customer segment", segments)
if selected_segment != "All": rfm = rfm[rfm.Segment == selected_segment]

st.markdown('<div class="hero"><div class="eyebrow">CUSTOMER INTELLIGENCE • RFM ANALYTICS</div><h1 style="margin:8px 0 5px">Understand customers. Grow smarter.</h1><p>Turn transaction history into actionable customer segments, revenue insights and retention opportunities.</p></div>', unsafe_allow_html=True)

page = st.sidebar.radio("Workspace", ["Executive Overview", "RFM Segmentation", "Customer Explorer", "Revenue Analytics", "ML Clustering", "Data Quality"])

# Shared filtered transactions and matching customer cohort
cohort_ids = set(rfm.CustomerID)
view_tx = filtered_tx[filtered_tx.CustomerID.isin(cohort_ids)]
revenue = view_tx.TransactionAmount.sum()
orders = view_tx.OrderID.nunique()
customers = rfm.CustomerID.nunique()
aov = revenue/orders if orders else 0

if page == "Executive Overview":
    st.subheader("Executive overview")
    c1,c2,c3,c4,c5=st.columns(5)
    c1.metric("Customers",f"{customers:,}")
    c2.metric("Revenue",f"${revenue:,.0f}")
    c3.metric("Orders",f"{orders:,}")
    c4.metric("Average order value",f"${aov:,.2f}")
    c5.metric("Revenue / customer",f"${(revenue/customers if customers else 0):,.2f}")
    left,right=st.columns([1.5,1])
    with left:
        st.markdown("### Revenue over time")
        daily=view_tx.assign(Period=view_tx.PurchaseDate.dt.to_period("M").dt.to_timestamp()).groupby("Period",as_index=False).TransactionAmount.sum()
        fig=px.area(daily,x="Period",y="TransactionAmount",template="plotly_dark",color_discrete_sequence=["#55d6be"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",margin=dict(l=10,r=10,t=15,b=10),yaxis_title="Revenue",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("### Customer segments")
        seg=rfm.groupby("Segment",as_index=False).CustomerID.count().rename(columns={"CustomerID":"Customers"})
        fig=px.pie(seg,names="Segment",values="Customers",hole=.62,template="plotly_dark",color_discrete_sequence=px.colors.qualitative.Safe)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",margin=dict(l=0,r=0,t=10,b=10),legend_title="")
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("### Priority customer groups")
    summary=rfm.groupby("Segment").agg(Customers=("CustomerID","count"),Revenue=("Monetary","sum"),Avg_Recency=("Recency","mean")).sort_values("Revenue",ascending=False).reset_index()
    st.dataframe(summary.style.format({"Revenue":"${:,.2f}","Avg_Recency":"{:.0f} days"}),use_container_width=True,hide_index=True)

elif page == "RFM Segmentation":
    st.subheader("RFM segmentation")
    a,b,c=st.columns(3); a.metric("Average recency",f"{rfm.Recency.mean():.1f} days"); b.metric("Avg. frequency",f"{rfm.Frequency.mean():.2f}"); c.metric("Avg. monetary",f"${rfm.Monetary.mean():,.2f}")
    left,right=st.columns(2)
    with left:
        st.markdown("### Segment size")
        seg=rfm.Segment.value_counts().rename_axis("Segment").reset_index(name="Customers")
        fig=px.bar(seg,x="Segment",y="Customers",color="Customers",template="plotly_dark",color_continuous_scale="Tealgrn")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",showlegend=False,margin=dict(l=5,r=5,t=15,b=5))
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("### Monetary value by segment")
        fig=px.treemap(rfm,path=["Segment"],values="Monetary",color="Monetary",template="plotly_dark",color_continuous_scale="Tealgrn")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",margin=dict(l=5,r=5,t=15,b=5))
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("### RFM score distribution")
    fig=px.scatter(rfm,x="Frequency",y="Monetary",color="Segment",size="RFM_Score",hover_data=["CustomerID","Recency","RFM_Code"],template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Scores range from 1 (lower) to 5 (higher). Recency is reverse-scored: a more recent purchase receives a higher score.")

elif page == "Customer Explorer":
    st.subheader("Customer explorer")
    q=st.text_input("Search customer ID")
    table=rfm.copy()
    if q: table=table[table.CustomerID.str.contains(q,case=False,na=False)]
    cols=["CustomerID","Segment","Recency","Frequency","Monetary","R","F","M","RFM_Score","LastPurchase"]
    st.dataframe(table[cols],use_container_width=True,hide_index=True)
    st.download_button("Download customer RFM report",table[cols].to_csv(index=False).encode(),"customer_rfm_report.csv","text/csv")
    if not table.empty:
        chosen=st.selectbox("View customer profile",table.CustomerID.tolist())
        row=table[table.CustomerID==chosen].iloc[0]
        x1,x2,x3,x4=st.columns(4); x1.metric("Segment",row.Segment); x2.metric("Recency",f"{row.Recency} days"); x3.metric("Orders",int(row.Frequency)); x4.metric("Lifetime spend",f"${row.Monetary:,.2f}")

elif page == "Revenue Analytics":
    st.subheader("Revenue analytics")
    daily=view_tx.assign(Month=view_tx.PurchaseDate.dt.to_period("M").dt.to_timestamp()).groupby("Month",as_index=False).agg(Revenue=("TransactionAmount","sum"),Orders=("OrderID","nunique"))
    l,r=st.columns(2)
    with l:
        st.markdown("### Monthly revenue")
        fig=px.line(daily,x="Month",y="Revenue",markers=True,template="plotly_dark",color_discrete_sequence=["#55d6be"]); fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    with r:
        st.markdown("### Monthly orders")
        fig=px.bar(daily,x="Month",y="Orders",template="plotly_dark",color_discrete_sequence=["#4b9ec5"]); fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    l,r=st.columns(2)
    with l:
        product=view_tx.groupby("ProductInformation",as_index=False).TransactionAmount.sum().sort_values("TransactionAmount",ascending=False)
        st.markdown("### Revenue by product")
        fig=px.bar(product,x="TransactionAmount",y="ProductInformation",orientation="h",template="plotly_dark",color="TransactionAmount",color_continuous_scale="Tealgrn"); fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    with r:
        loc=view_tx.groupby("Location",as_index=False).TransactionAmount.sum().sort_values("TransactionAmount",ascending=False)
        st.markdown("### Revenue by location")
        fig=px.bar(loc,x="Location",y="TransactionAmount",template="plotly_dark",color_discrete_sequence=["#55d6be"]); fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
    st.download_button("Download monthly revenue",daily.to_csv(index=False).encode(),"monthly_revenue.csv","text/csv")

elif page == "ML Clustering":
    st.subheader("Customer clustering")
    st.write("K-Means groups customers using scaled Recency, Frequency and Monetary values. Cluster labels are data-driven and are not the same as business RFM segments.")
    max_k=min(8,len(rfm)-1)
    if max_k < 2: st.info("At least three customers are required for clustering.")
    else:
        k=st.slider("Number of clusters",2,max_k, min(4,max_k))
        features=rfm[["Recency","Frequency","Monetary"]].copy()
        scaled=StandardScaler().fit_transform(np.log1p(features.clip(lower=0)))
        model=KMeans(n_clusters=k,random_state=42,n_init=10)
        result=rfm.copy(); result["Cluster"]=model.fit_predict(scaled).astype(str)
        fig=px.scatter(result,x="Frequency",y="Monetary",color="Cluster",size="RFM_Score",hover_data=["CustomerID","Recency","Segment"],template="plotly_dark",log_y=True)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig,use_container_width=True)
        profile=result.groupby("Cluster").agg(Customers=("CustomerID","count"),Avg_Recency=("Recency","mean"),Avg_Frequency=("Frequency","mean"),Avg_Monetary=("Monetary","mean")).reset_index()
        st.dataframe(profile.style.format({"Avg_Recency":"{:.1f}","Avg_Frequency":"{:.2f}","Avg_Monetary":"${:,.2f}"}),use_container_width=True,hide_index=True)
        st.download_button("Download cluster assignments",result.to_csv(index=False).encode(),"customer_clusters.csv","text/csv")

elif page == "Data Quality":
    st.subheader("Data quality & dataset")
    a,b,c=st.columns(3); a.metric("Valid transactions",f"{len(tx):,}"); b.metric("Unique customers",f"{tx.CustomerID.nunique():,}"); c.metric("Date coverage",f"{(tx.PurchaseDate.max()-tx.PurchaseDate.min()).days:,} days")
    quality=pd.DataFrame({"Column":tx.columns,"Data type":[str(x) for x in tx.dtypes],"Missing values":[int(tx[x].isna().sum()) for x in tx.columns],"Unique values":[int(tx[x].nunique()) for x in tx.columns]})
    st.dataframe(quality,use_container_width=True,hide_index=True)
    st.markdown("### Transaction preview")
    st.dataframe(tx.head(100),use_container_width=True,hide_index=True)
    st.download_button("Download cleaned transactions",tx.to_csv(index=False).encode(),"cleaned_transactions.csv","text/csv")

st.sidebar.divider()
st.sidebar.caption("RFM Intelligence • Built with Streamlit & Python")
