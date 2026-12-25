import pandas as pd, plotly.express as px, streamlit as st
st.set_page_config(page_title="Zippto Night Owl", page_icon="🦉", layout="wide")
@st.cache_data
def load(): return pd.read_parquet("data/orders_dash.parquet")
d = load()
st.title("🦉 Does Zippto make money after midnight?")
s = st.sidebar
since = s.checkbox("Since night launch only", True)
if since: d = d[d.launched]
for col, label in [("city","City"),("band","Hour band (IST)"),("week","Week starting"),("grp","Experiment group")]:
    opts = sorted(d[col].dropna().unique())
    pick = s.multiselect(label, opts, format_func=lambda v: str(v)[:10])
    if pick: d = d[d[col].isin(pick)]
if d.empty: st.info("No orders match these filters."); st.stop()

def kpis(x):
    per_cust = x.groupby("customer_id").size()
    return pd.Series({"orders":len(x), "GMV (₹ lakh)":x.gmv.sum()/1e5, "AOV (₹)":x.gmv.mean(), "margin/order (₹)":x.cm.mean(),
        "repeat rate (%)":100*(per_cust>=2).mean(), "on-time (%)":100*x.ontime.mean()})
for c,(name,v) in zip(st.columns(6), kpis(d).items()):
    c.metric(name, f"{v:,.0f}" if name=="orders" else f"{v:,.2f}")

def show(f): st.plotly_chart(f, width="stretch")
t1,t2,t3,t4 = st.tabs(["Drill-down","Trends","Free delivery test","Forecast"])
with t1:
    level = st.radio("Break down by", ["city","store_id","band","grp"], horizontal=True)
    g = pd.DataFrame({k: kpis(x) for k,x in d.groupby(level)}).T.rename_axis(level).reset_index()
    show(px.bar(g, x=level, y="margin/order (₹)", color="margin/order (₹)", color_continuous_scale="RdYlGn", color_continuous_midpoint=0).update_xaxes(type='category'))
    st.dataframe(g.round(2), hide_index=True, width="stretch")
    city = st.selectbox("Drill into a city", sorted(d.city.unique()))
    c = d[d.city==city]
    st.dataframe(c.pivot_table(index="store_id", columns="band", values="cm", aggfunc="mean").round(1), width="stretch")
with t2:
    w = d.assign(period=d.night.map({True:"Night",False:"Day"})).groupby(["week","period"]).agg(orders=("gmv","size"), GMV=("gmv","sum"), AOV=("gmv","mean"), margin=("cm","mean"), ontime=("ontime","mean")).reset_index()
    metric = st.selectbox("Metric", ["orders","GMV","AOV","margin","ontime"])
    show(px.line(w, x="week", y=metric, color="period", markers=True))
with t3:
    text = open("results.md", encoding="utf-8").read()
    st.markdown(text[text.index("## M4a"):text.index("## Bonus")])
with t4:
    show(px.line(pd.read_csv("data/forecast.csv"), x="date", y="orders", title="Night orders, next 28 days"))
    st.caption("Linear trend plus weekday pattern. All cities; sidebar filters do not apply.")
