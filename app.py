import os
import pandas as pd
import numpy as np
import streamlit as st

st.set_page_config(page_title="Ziptto Night Owl", page_icon="🌙", layout="wide")

@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    raw_dir = base_dir
    for root, dirs, files in os.walk(base_dir):
        if "orders.zip.zip" in files:
            raw_dir = root
            break
    orders = pd.read_csv(os.path.join(raw_dir, "orders.zip.zip"))
    exp = pd.read_csv(os.path.join(raw_dir, "experiment_assignment.csv"))
    df = orders[orders['is_test'] == False].drop_duplicates(subset=['order_id', 'status']).copy()
    df['created_ist'] = pd.to_datetime(df['created_at'].astype(str).str.slice(0, 19).str.replace('T', ' '))
    city_map = {'bangalore': 'Bengaluru','Hyd':'Hyderabad', 'blr': 'Bengaluru', 'bombay': 'Mumbai', 'gurgaon': 'Gurugram'}
    df['City'] = df['city'].astype(str).str.strip().str.lower().map(city_map).fillna(df['city'].astype(str).str.strip().str.title())
    df['Hour_IST'] = df['created_ist'].dt.hour
    df['Week_Start'] = df['created_ist'].dt.to_period('W-SUN').apply(lambda r: str(r.start_time.date()))
    df['Hour_Band'] = np.where(df['Hour_IST'] < 4, 'Night (00:00-04:00)', 'Day (04:00-24:00)')
    df['Since_Launch'] = df['created_ist'] >= pd.Timestamp("2026-09-28 00:00:00")
    df['On_Time'] = (df['delivered_minutes'] <= df['promised_minutes']).astype(int)
    df = df.merge(exp[['customer_id', 'experiment_group']], on='customer_id', how='left')
    return df

df_all = load_data()
st.sidebar.header("Filters")
sel_city = st.sidebar.multiselect("City", sorted(df_all['City'].unique()), default=sorted(df_all['City'].unique()))
sel_band = st.sidebar.multiselect("Hour Band", sorted(df_all['Hour_Band'].unique()), default=sorted(df_all['Hour_Band'].unique()))
sel_grp = st.sidebar.multiselect("Experiment Group", sorted(df_all['experiment_group'].dropna().unique()), default=sorted(df_all['experiment_group'].dropna().unique()))

df = df_all[(df_all['Since_Launch']) & (df_all['City'].isin(sel_city)) & (df_all['Hour_Band'].isin(sel_band)) & (df_all['experiment_group'].isin(sel_grp))]
deliv = df[df['status'] == 'DELIVERED']
ref = df[df['status'] == 'REFUNDED']

st.title("🦉 Ziptto Night Owl — Live Analytics Dashboard")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Delivered Orders", f"{len(deliv):,}")
k2.metric("Net GMV", f"Rs. {deliv['gmv'].sum() - ref['gmv'].abs().sum():,.0f}")
k3.metric("AOV", f"Rs. {deliv['gmv'].mean():,.1f}" if len(deliv) else "Rs. 0")
k4.metric("On-Time %", f"{deliv['On_Time'].mean()*100:.1f}%" if len(deliv) else "0%")
rep = (deliv.groupby('customer_id').size() >= 2).mean()*100 if len(deliv) else 0
k5.metric("Repeat Rate", f"{rep:.1f}%")

c1, c2 = st.columns(2)
with c1:
    st.subheader("Weekly Orders Trend")
    wk = deliv.groupby(['Week_Start', 'Hour_Band']).size().unstack(fill_value=0)
    st.line_chart(wk)
with c2:
    st.subheader("Gross GMV by City & Daypart")
    ct = deliv.groupby(['City', 'Hour_Band'])['gmv'].sum().unstack(fill_value=0)
    st.bar_chart(ct)
    st.markdown("---")
st.subheader("📊 Detailed Report Pages (Power BI Views)")
t1, t2, t3, t4 = st.tabs(["Executive Summary", "Demand & Hourly", "Unit Economics", "A/B Experiment"])
with t1: st.image("executive.png", use_container_width=True)
with t2: st.image("demand.png", use_container_width=True)
with t3: st.image("economics.png", use_container_width=True)
with t4: st.image("ab_experiment.png", use_container_width=True)

