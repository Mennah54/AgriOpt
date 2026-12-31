import pandas as pd
import plotly.express as px
import streamlit as st
from agriopt.farm import CROPS, PLANS, plan, score

st.title("🌾 Multi-crop winter farm")
st.warning("Semi-simulated: every crop number here is illustrative and editable. It is not measured data.")
crops = st.data_editor(CROPS, num_rows="dynamic", width="stretch", key="crops").dropna()
nums = crops.drop(columns="crop")
if crops.empty or (nums < 0).any().any() or (crops[["area_ha", "full_water_m3_ha", "full_yield_t_ha", "value_per_t"]] <= 0).any().any():
    st.error("Add at least one crop. Areas, water, yields and values must be positive; sensitivities zero or more."); st.stop()
full = float((crops.area_ha * crops.full_water_m3_ha).sum())
a, b = st.columns(2)
share = a.slider("Water available (% of full demand)", 60, 100, 80) / 100
late = b.slider("Late-stage delivery limit (% of full late water)", 60, 100, 100) / 100
try:
    lp, uni = (plan(crops, share * full, p, late * full / 2) for p in ("LP", "Uniform"))
except RuntimeError as e:
    st.error(str(e)); st.stop()
x, y = score(crops, lp), score(crops, uni)
a, b, c = st.columns(3)
a.metric("Farm value with LP", f"{x:,.0f}", f"{100*(x/y-1):+.1f}% vs uniform")
b.metric("Water available (m³)", f"{share*full:,.0f}")
c.metric("Scarcity", f"{100*(1-share):.0f}% short")
t = pd.DataFrame({"crop": crops.crop.values, "Early %": 100 * lp @ PLANS[:, 0], "Late %": 100 * lp @ PLANS[:, 1]})
t["Water m³"] = (lp @ PLANS.mean(axis=1)) * (crops.area_ha * crops.full_water_m3_ha).values
left, right = st.columns(2)
left.plotly_chart(px.treemap(t, path=["crop"], values="Water m³", color="Late %", color_continuous_scale="Greens", title="Where the water goes"), width="stretch")
right.plotly_chart(px.bar(t, x="crop", y=["Early %", "Late %"], barmode="group", title="Average irrigation rate by stage"), width="stretch")
st.dataframe(t.round(0), hide_index=True, width="stretch")
