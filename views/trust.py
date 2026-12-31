import pandas as pd
import plotly.express as px
import streamlit as st
from agriopt.farm import CROPS, trust

st.title("🧠 Trust lab: when does optimization really help?")
st.write("A simulation with a known truth. The planner sees a few noisy seasons, then is scored on a new one.")
a, b, c = st.columns(3)
share = a.slider("Water available (% of full)", 65, 95, 80) / 100
noise = b.slider("Season-to-season variability", 0.0, 1.0, 0.4, 0.1)
scope = c.radio("Farm", ["Four different crops", "One crop (wheat)"])
crops = CROPS if scope.startswith("Four") else CROPS.iloc[:1]

@st.cache_data(show_spinner="Simulating seasons…")
def run(crops, share, noise):
    return pd.DataFrame([(n, *trust(crops, share, n, noise)) for n in (1, 2, 3, 5, 10, 20)],
                        columns=["Seasons of data", "Expected gain %", "Real gain %", "Wins %"])

t = run(crops, share, noise)
st.plotly_chart(px.line(t, x="Seasons of data", y=["Expected gain %", "Real gain %"], markers=True,
                        color_discrete_sequence=["#C9B458", "#1F7A4D"]), width="stretch")
st.dataframe(t.round(2), hide_index=True)
st.caption("150 simulated trials per point. Results depend on the illustrative crop values.")
