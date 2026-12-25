import pandas as pd, plotly.express as px, streamlit as st
st.set_page_config(page_title="Zippto Night Owl", page_icon="🦉", layout="wide")
d = pd.read_csv("data/summary.csv"); d = d[d.launched]
stores = pd.read_csv("data/stores.csv"); stores = stores[stores.night_enabled]
NIGHTS, COST = 56, 2300
C = {"Night": "#F5B841", "Day": "#6FA8FF"}
d["period"] = d.night.map({True: "Night", False: "Day"})

st.title("🦉 Does Zippto make money after midnight?")
cities = st.multiselect("Cities", sorted(d.city.unique()), default=sorted(d.city.unique()))
if not cities: st.info("Pick at least one city."); st.stop()
d = d[d.city.isin(cities)]; stores = stores[stores.city.isin(cities)]
n, day = d[d.night], d[~d.night]
store_cost = len(stores) * NIGHTS * COST
cm = (n.margin.sum() - store_cost) / n.orders.sum()
(st.error if cm < 0 else st.success)(f"Night orders {'lose' if cm<0 else 'make'} ₹{abs(cm):.2f} each. Total: ₹{(n.margin.sum()-store_cost)/1e5:,.2f} lakh since 28 Sep.")
k = st.columns(4)
k[0].metric("Night margin per order", f"₹{cm:.2f}", f"Day ₹{day.margin.sum()/day.orders.sum():.2f}", delta_arrow='off', delta_color="off")
k[1].metric("Night share of orders", f"{100*n.orders.sum()/d.orders.sum():.1f}%")
k[2].metric("Night on-time", f"{100*n.ontime.sum()/n.orders.sum():.1f}%", f"Day {100*day.ontime.sum()/day.orders.sum():.1f}%", delta_arrow='off', delta_color="off")
k[3].metric("Night order value", f"₹{n.gmv.sum()/n.orders.sum():.0f}", f"Day ₹{day.gmv.sum()/day.orders.sum():.0f}", delta_arrow='off', delta_color="off")

t1, t2, t3, t4 = st.tabs(["Cities and stores", "Trend and hours", "Free delivery test", "Break-even simulator"])
def show(f): st.plotly_chart(f.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"), width='stretch')
with t1:
    g = n.groupby(["city","store_id"])[["margin","orders"]].sum().reset_index()
    g["profit"] = g.margin - NIGHTS*COST
    c = g.groupby("city")[["profit","orders"]].sum().reset_index(); c["per_order"] = c.profit/c.orders
    show(px.bar(c.sort_values("per_order"), x="city", y="per_order", title="Night margin per order (₹)", color_discrete_sequence=[C["Night"]]))
    show(px.bar(g.sort_values("profit"), x="store_id", y="profit", color="city", title="Night profit by store (₹)"))
with t2:
    w = d.groupby(["week","period"]).orders.sum().reset_index()
    show(px.line(w, x="week", y="orders", color="period", facet_row="period", color_discrete_map=C, title="Weekly orders").update_yaxes(matches=None))
    h = d.groupby(["hour","period"])[["margin","orders"]].sum().reset_index(); h["per_order"] = h.margin/h.orders
    show(px.bar(h, x="hour", y="per_order", color="period", color_discrete_map=C, title="Margin per order before store cost (₹)"))
with t3:
    e = pd.read_csv("data/experiment.csv").set_index("experiment_group")
    f, ctl = e.loc["free_delivery"], e.loc["control"]
    a, b = st.columns(2)
    a.metric("Night orders per user, free delivery", f"{f.night_per_user:.3f}", f"{100*(f.night_per_user/ctl.night_per_user-1):+.1f}% vs control")
    b.metric("Margin per user, free delivery", f"₹{f.cm_before_store_per_user:.2f}", f"{f.cm_before_store_per_user-ctl.cm_before_store_per_user:+.2f} ₹ vs control")
    st.caption("All cities. Day and night orders, before night store cost. More orders did not mean more money.")
with t4:
    growth = st.slider("More night orders (%)", 0, 100, 0, 5)
    extra = st.slider("Extra delivery fee per night order (₹)", 0, 30, 0, 1)
    cut = st.slider("Stores closed at night, weakest first", 0, max(len(g)-1,0), 0) if len(g) > 1 else 0
    keep = g.sort_values("profit").iloc[cut:]
    orders = keep.orders.sum()*(1+growth/100)
    profit = keep.margin.sum()*(1+growth/100) + extra*orders - len(keep)*NIGHTS*COST
    st.metric("Simulated night margin per order", f"₹{profit/orders:.2f}", f"₹{profit/1e5:.2f} lakh total", delta_arrow='off', delta_color="off")
    st.caption("Assumes no customer is lost to the fee or to store closures, so treat it as a best case.")
