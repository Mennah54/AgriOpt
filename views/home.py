import streamlit as st

st.markdown('<div class="hero"><h1>🌱 AgriOpt</h1>When does optimization really save a harvest under water scarcity, and when is the gain an illusion?</div>', unsafe_allow_html=True)
st.write("")
for col, (k, v) in zip(st.columns(4), [("Real field plots", "192"), ("Seasons measured", "3"), ("Bootstrap resamples", "600"), ("Policies compared on cotton", "6")]):
    col.metric(k, v)
st.subheader("The research journey")
st.graphviz_chart('''digraph{rankdir=LR;node[shape=box,style="rounded,filled",fillcolor="#E4EDE0",color="#1F7A4D"]
"Field trials\n(measured)"->"One activity LP"; "Farm scenario\n(illustrative)"->"One activity LP";
"One activity LP"->"Baselines"->"New-season test"->"Bootstrap"; "One activity LP"->"Trust lab\n(simulation)"}''')
a, b, c = st.columns(3)
a.info("**Cotton field.** Measured data. Does a learned plan hold up in a new season?")
b.info("**Winter farm.** Illustrative data. How should water be shared across crops and stages?")
c.info("**Trust lab.** Known truth. How much data does a plan need?")
st.subheader("The model, in both studies")
st.latex(r"\max\sum_{c,k}V_{ck}\lambda_{ck}\quad\text{s.t.}\quad\sum_k\lambda_{ck}=1,\ \sum_{c,k}w_{ck}\lambda_{ck}\leq W,\ \lambda\geq0")
