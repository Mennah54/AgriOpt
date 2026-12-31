import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from agriopt.data import load, CSV
from agriopt.model import POLICIES, tables, solve

st.markdown("""<style>
.hero{background:linear-gradient(120deg,#0F3D27,#1F7A4D 65%,#8DBB57);color:#fff;padding:28px 32px;border-radius:18px}
.hero h1{color:#fff;margin:0;padding:0}
[data-testid=stMetric]{background:#fff;border-left:5px solid #1F7A4D;border-radius:10px;padding:12px 16px}
.field{display:flex;height:110px;border-radius:14px;overflow:hidden;border:4px solid #6B4F32}
.field div{display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;text-align:center;background-image:repeating-linear-gradient(90deg,transparent 0 14px,rgba(255,255,255,.14) 14px 18px)}
</style><div class="hero"><h1>Cotton field: real trial data</h1>Split scarce water between two cotton growth stages, using field trials from Maricopa, Arizona.</div>""", unsafe_allow_html=True)
df, R, RATES = load(), CSV.parents[1] / "results", [60, 80, 100, 120]
S = st.session_state
S.setdefault("version", 0)
side = st.sidebar
side.header("Your farm")
area = side.number_input("Field area (hectares)", 0.1, 10000.0, 10.0, 1.0)
years = side.multiselect("Seasons to learn from", [2016, 2017, 2018], [2016, 2017, 2018]) or [2016, 2017, 2018]
Y, W = tables(df, years)
full = df[df.year.isin(years) & (df.r1 == 100) & (df.r2 == 100)][["w1", "w2"]].sum(axis=1).mean() * 10
water = side.number_input("In-season water available (m³ per hectare)", 4000, 11000, 7500, 100)
late = side.slider("Late-stage delivery limit (% of full late water)", 65, 120, 120)
side.subheader("Prices (your assumptions)")
p_lint = side.number_input("Lint price ($ per kg)", 0.0, 20.0, 1.6, 0.1)
p_water = side.number_input("Water price ($ per m³)", 0.0, 2.0, 0.05, 0.01)
base = (Y.mean(axis=1) * df[df.year.isin(years)].lint.mean()).unstack().round(0)
base.index.name, base.columns = "Early rate %", [f"Late {r}%" for r in base.columns]
tabs = st.tabs(["🎯 Best plan", "🧪 Try your own", "📈 What if?", "✏️ Edit the data", "🔬 Is it reliable?"])
with tabs[3]:
    st.write("Change any lint yield (kg/ha). Every other tab updates. Edited values are hypothetical.")
    if st.button("Restore measured values"):
        S.version += 1
    grid = st.data_editor(base, key=f"g{S.version}-{years}", width="stretch", column_config={c: st.column_config.NumberColumn(min_value=0, required=True) for c in base})
if grid.isna().any().any():
    st.error("A yield cell is empty. Fill it in or restore the measured values."); st.stop()
edited = not (grid.values == base.values).all()
grid2 = grid.copy(); grid2.columns = RATES
values = grid2.stack().reindex(W.index).to_frame("y")
if edited:
    side.warning("Using edited, hypothetical yields.")
def plan(budget, policy):
    return solve(values, W, budget, cap2=late / 100 * W.loc[(100, 100), "w2"], allowed=POLICIES[policy])
budget = water / full
try:
    best, uni = plan(budget, "LP (stage-aware)"), plan(budget, "Uniform deficit")
except RuntimeError:
    st.error("No tested strategy fits. Add water or raise the late-stage limit."); st.stop()
def money(yield_ha, share):
    return area * (yield_ha * p_lint - share * full * p_water)
with tabs[0]:
    a, b, c, d = st.columns(4)
    a.metric("Lint harvest (tonnes)", f"{best['objective'] * area / 1000:,.2f}", f"{(best['objective'] - uni['objective']) * area / 1000:+,.2f} vs uniform")
    b.metric("Water used (m³)", f"{best['water'] * full * area:,.0f}")
    c.metric("Lint value minus water ($)", f"{money(best['objective'], best['water']):,.0f}")
    d.metric("Value of 100 more m³/ha", f"{best['water_price'] * 100 / full:,.0f} kg/ha")
    st.subheader("Your field, divided by strategy")
    lam = best["lam"][best["lam"] > 0]
    colors = ["#1F7A4D", "#B7872F", "#3E7C91", "#7A5230"]
    st.markdown('<div class="field">' + "".join(f'<div style="width:{100*v:.2f}%;background-color:{colors[i%4]}">{v*area:.1f} ha<br>{k[0]}→{k[1]}</div>' for i, (k, v) in enumerate(lam.items())) + "</div>", unsafe_allow_html=True)
    st.caption("Label: early-stage rate → late-stage rate, as % of the trial's recommended irrigation.")
    stage = pd.DataFrame({"Stage": ["Early", "Late"] * 2, "Plan": ["Best plan"] * 2 + ["Uniform"] * 2, "m³": [float(r["lam"] @ W[col]) * full * area for r in (best, uni) for col in ("w1", "w2")]})
    st.plotly_chart(px.bar(stage, x="Stage", y="m³", color="Plan", barmode="group", color_discrete_sequence=["#1F7A4D", "#C9B458"]), width="stretch")
    st.info("The plan maximizes yield, then saves water. Prices only affect the money figure.")
with tabs[1]:
    a, b = st.columns(2)
    r1 = a.select_slider("Early-stage irrigation rate %", RATES, 100)
    r2 = b.select_slider("Late-stage irrigation rate %", RATES, 100)
    y, share = float(values.loc[(r1, r2), "y"]), float(W.loc[(r1, r2)].sum())
    a, b, c = st.columns(3)
    a.metric("Your harvest (tonnes)", f"{y*area/1000:,.2f}", f"{(y-best['objective'])*area/1000:+,.2f} vs best")
    b.metric("Your water (m³)", f"{share*full*area:,.0f}", f"{(share-budget)*full*area:+,.0f} vs available", delta_color="inverse")
    c.metric("Your value ($)", f"{money(y, share):,.0f}")
    if share > budget + 1e-6: st.error("This choice needs more water than you have.")
    elif r2 / 100 * W.loc[(100, 100), "w2"] > late / 100 * W.loc[(100, 100), "w2"] + 1e-6: st.error("This exceeds the late-stage limit.")
    else: st.success("This choice fits your limits.")
    fig = px.imshow(grid, text_auto=".0f", color_continuous_scale="Greens", labels=dict(color="kg/ha"))
    fig.add_trace(go.Scatter(x=[grid.columns[RATES.index(r2)]], y=[r1], mode="markers", showlegend=False, marker=dict(symbol="star", size=28, color="#E4572E")))
    st.plotly_chart(fig, width="stretch")
with tabs[2]:
    rows = []
    for w in range(5000, 11001, 250):
        for name in POLICIES:
            try: rows.append((w, name, plan(w / full, name)["objective"] * area / 1000))
            except RuntimeError: pass
    fig = px.line(pd.DataFrame(rows, columns=["Water m³/ha", "Policy", "Lint tonnes"]), x="Water m³/ha", y="Lint tonnes", color="Policy")
    fig.add_vline(x=water, line_dash="dot", annotation_text="You are here")
    st.plotly_chart(fig, width="stretch")
    st.caption("These curves use the selected seasons (or your edits). They are not a test on a new season.")
with tabs[4]:
    st.warning("Fixed research result from measured data: plans learned from two seasons did not reliably beat uniform deficit on the third. It does not change with your inputs.")
    mean = pd.read_csv(R / "cross_year_mean.csv", index_col=0)
    st.plotly_chart(px.line(mean, markers=True, labels={"budget": "Water budget (share of full)", "value": "Lint kg/ha, held-out season"}), width="stretch")
