import io
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="HR Analytics | Recruitment Intelligence", page_icon="📊", layout="wide")
ROOT = Path(__file__).parent
DATA = ROOT / "data" / "recruitment_data.csv"

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1500px;}
[data-testid="stMetric"] {background: #ffffff; border: 1px solid #e7ebf2; padding: 16px 18px; border-radius: 13px;}
[data-testid="stMetricLabel"] {color:#65728a;}
h1,h2,h3 {letter-spacing:-.025em;}
div[data-testid="stTabs"] button {font-weight:600;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_default():
    return pd.read_csv(DATA, parse_dates=["opened_date", "closed_date"])

def clean_data(df):
    df = df.copy()
    required = ["requisition_id","opened_date","department","job_title","recruiter","location","source_channel","status","candidates_sourced","screened","interviews","offers","hires","time_to_fill_days","salary_lpa"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    for c in ["opened_date","closed_date"]:
        if c in df: df[c] = pd.to_datetime(df[c], errors="coerce")
    for c in ["candidates_sourced","screened","interviews","offers","hires","time_to_fill_days","salary_lpa"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df

st.title("Recruitment Intelligence")
st.caption("HR analytics workspace  /  Hiring performance, pipeline health and sourcing insights")
try:
    base = load_default()
except Exception as e:
    st.error(f"Could not load sample data: {e}")
    st.stop()

with st.sidebar:
    st.markdown("## Data & filters")
    uploaded = st.file_uploader("Upload recruitment CSV", type=["csv"])
    try:
        raw = clean_data(pd.read_csv(uploaded, parse_dates=["opened_date","closed_date"])) if uploaded else base.copy()
    except Exception as e:
        st.error(f"Upload issue: {e}")
        st.stop()
    min_date, max_date = raw.opened_date.min().date(), raw.opened_date.max().date()
    dates = st.date_input("Requisition opened", value=(min_date,max_date), min_value=min_date, max_value=max_date)
    if isinstance(dates, tuple) and len(dates)==2:
        start, end = dates
    else:
        start, end = min_date, max_date
    def multiselect(label, col):
        vals = sorted(raw[col].dropna().astype(str).unique())
        return st.multiselect(label, vals, default=vals)
    depts = multiselect("Department", "department")
    recruiters = multiselect("Recruiter", "recruiter")
    locations = multiselect("Location", "location")
    statuses = multiselect("Status", "status")
    st.markdown("---")
    st.caption("Sample records are fictional and generated for demonstration.")

df = raw[(raw.opened_date.dt.date >= start) & (raw.opened_date.dt.date <= end)]
df = df[df.department.isin(depts) & df.recruiter.isin(recruiters) & df.location.isin(locations) & df.status.isin(statuses)]
if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

hires = int(df.hires.sum())
offers = int(df.offers.sum())
accepted = int(df.loc[df.hires > 0, "hires"].sum())
avg_ttf = df.loc[df.hires > 0, "time_to_fill_days"].mean()
open_reqs = int((df.status == "Open").sum())
accept_rate = hires/offers*100 if offers else 0
c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Requisitions", f"{len(df):,}")
c2.metric("Total hires", f"{hires:,}")
c3.metric("Offers extended", f"{offers:,}")
c4.metric("Offer-to-hire", f"{accept_rate:.1f}%")
c5.metric("Avg. time-to-fill", f"{avg_ttf:.1f} days" if pd.notna(avg_ttf) else "—")
st.markdown("")

tab1,tab2,tab3 = st.tabs(["Overview","Recruitment funnel","Recruiter & source analysis"])
with tab1:
    left,right = st.columns([1.6,1])
    monthly = df.assign(month=df.opened_date.dt.to_period("M").dt.to_timestamp()).groupby("month",as_index=False).agg(Requisitions=("requisition_id","count"),Hires=("hires","sum"))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=monthly.month,y=monthly.Requisitions,name="Requisitions",marker_color="#b8c8e8"))
    fig.add_trace(go.Scatter(x=monthly.month,y=monthly.Hires,name="Hires",mode="lines+markers",line=dict(color="#315caa",width=3)))
    fig.update_layout(title="Monthly hiring activity", template="plotly_white", height=350, margin=dict(l=10,r=10,t=55,b=10), legend_orientation="h")
    left.plotly_chart(fig,use_container_width=True)
    dept = df.groupby("department",as_index=False).agg(Hires=("hires","sum"),Requisitions=("requisition_id","count")).sort_values("Hires",ascending=False)
    fig2=px.bar(dept,x="department",y="Hires",color="Hires",color_continuous_scale="Blues",title="Hires by department",template="plotly_white")
    fig2.update_layout(height=350,margin=dict(l=10,r=10,t=55,b=10),coloraxis_showscale=False,xaxis_title="",yaxis_title="Hires")
    right.plotly_chart(fig2,use_container_width=True)
    a,b=st.columns(2)
    loc=df.groupby("location",as_index=False).agg(Hires=("hires","sum")).sort_values("Hires",ascending=False)
    a.plotly_chart(px.bar(loc,x="Hires",y="location",orientation="h",title="Hiring by location",template="plotly_white",color="Hires",color_continuous_scale="Teal"),use_container_width=True)
    status=df.status.value_counts().rename_axis("Status").reset_index(name="Requisitions")
    b.plotly_chart(px.pie(status,names="Status",values="Requisitions",hole=.58,title="Requisition status mix",template="plotly_white"),use_container_width=True)
with tab2:
    st.subheader("Pipeline conversion")
    stages = pd.DataFrame({"Stage":["Sourced","Screened","Interviews","Offers","Hires"],"Volume":[df.candidates_sourced.sum(),df.screened.sum(),df.interviews.sum(),df.offers.sum(),df.hires.sum()]})
    fig=px.funnel(stages,x="Volume",y="Stage",title="Recruitment funnel",template="plotly_white",color="Volume",color_continuous_scale="Blues")
    fig.update_layout(height=430,margin=dict(l=10,r=10,t=55,b=10),coloraxis_showscale=False)
    st.plotly_chart(fig,use_container_width=True)
    x,y,z=st.columns(3)
    sourced=df.candidates_sourced.sum()
    x.metric("Screening rate",f"{df.screened.sum()/sourced*100:.1f}%" if sourced else "—")
    y.metric("Interview rate",f"{df.interviews.sum()/df.screened.sum()*100:.1f}%" if df.screened.sum() else "—")
    z.metric("Offer rate",f"{df.offers.sum()/df.interviews.sum()*100:.1f}%" if df.interviews.sum() else "—")
    st.caption("Rates use aggregate pipeline counts and should be interpreted as directional indicators.")
with tab3:
    l,r=st.columns(2)
    src=df.groupby("source_channel",as_index=False).agg(Sourced=("candidates_sourced","sum"),Hires=("hires","sum")).sort_values("Hires",ascending=False)
    l.plotly_chart(px.bar(src,x="source_channel",y=["Sourced","Hires"],barmode="group",title="Source channel performance",template="plotly_white"),use_container_width=True)
    rec=df.groupby("recruiter",as_index=False).agg(Requisitions=("requisition_id","count"),Hires=("hires","sum"),Avg_TTF=("time_to_fill_days","mean")).sort_values("Hires",ascending=False)
    r.plotly_chart(px.bar(rec,x="recruiter",y="Hires",title="Hires by recruiter",template="plotly_white",color="Hires",color_continuous_scale="Blues"),use_container_width=True)
    st.subheader("Recruiter scorecard")
    score=rec.copy()
    score["Avg_TTF"]=score["Avg_TTF"].round(1)
    st.dataframe(score,use_container_width=True,hide_index=True)

st.markdown("---")
st.subheader("Recruitment records")
show_cols=["requisition_id","opened_date","department","job_title","recruiter","location","source_channel","status","candidates_sourced","screened","interviews","offers","hires","time_to_fill_days","salary_lpa"]
st.dataframe(df[show_cols].sort_values("opened_date",ascending=False),use_container_width=True,hide_index=True)
csv=df[show_cols].to_csv(index=False).encode("utf-8")
st.download_button("Download filtered data (CSV)",data=csv,file_name="filtered_recruitment_data.csv",mime="text/csv")
st.caption("Recruitment Intelligence • Portfolio project • Synthetic data only")
