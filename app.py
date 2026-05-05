import streamlit as st
from model import calculate_unit_costs, disease_cost, projection, policy_adjusted_projection
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

# =========================
# TITLE
# =========================
st.title("WHO-CHOICE Disease Cost Dashboard")

st.info("""
WHO-CHOICE-based cost model

• Includes hospital 'hotel' costs  
• Excludes medicines & diagnostics  
• Uses calibrated national benchmarks  
• Models cost reduction through efficiency & prevention
""")

# =========================
# SIDEBAR
# =========================
st.sidebar.header("Global Parameters")

E = st.sidebar.number_input("Total Health Expenditure", value=448180000)
s = st.sidebar.selectbox("Scenario (Hospital Share)", [0.45, 0.55, 0.65], index=1)
D = st.sidebar.number_input("Patient-days", value=393030)
V = st.sidebar.number_input("Outpatient Visits", value=793213)

growth = st.sidebar.slider("Natural Cost Growth (%)", 0.0, 0.1, 0.03)
investment = st.sidebar.slider("Investment Effect (%)", 0.0, 0.2, 0.05)

Cout, Cin = calculate_unit_costs(E, s, D, V)

st.sidebar.subheader("Unit Costs")
st.sidebar.write(f"Outpatient: {Cout:.2f} BND")
st.sidebar.write(f"Inpatient: {Cin:.2f} BND")

# =========================
# EXPORT
# =========================
def export(df, name):
    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=name
    )

# =========================
# DASHBOARD FUNCTION
# =========================
def render_dashboard(title, protocol):

    st.markdown(f"## {title}")
    st.subheader("Clinical Protocol Inputs")

    total_op = 0
    total_bed = 0

    for item in protocol:
        col1, col2 = st.columns(2)

        with col1:
            val = st.number_input(
                item["label"],
                min_value=0,
                value=item["default"],
                step=1,
                key=item["key"]
            )

        with col2:
            st.write(item["type"])

        if item["type"] == "OP":
            total_op += val
        else:
            total_bed += val

    st.divider()

    st.write(f"Total OP Visits: {total_op}")
    st.write(f"Total Bed-days: {total_bed}")

    cost = disease_cost(total_op, total_bed, Cout, Cin)
    st.metric("Current Cost", f"BND {cost:,.2f}")

    # =====================
    # SCENARIO ANALYSIS
    # =====================
    st.subheader("Scenario Analysis")

    scenarios = {"Low":0.45, "Base":0.55, "High":0.65}
    results = {}

    for name, s_val in scenarios.items():
        Cout_s, Cin_s = calculate_unit_costs(E, s_val, D, V)
        results[name] = disease_cost(total_op, total_bed, Cout_s, Cin_s)

    df = pd.DataFrame(list(results.items()), columns=["Scenario","Cost"])
    st.dataframe(df)

    fig = px.bar(df, x="Scenario", y="Cost", text_auto=True)
    st.plotly_chart(fig, use_container_width=True)

    # =====================
    # BREAKDOWN
    # =====================
    st.subheader("Cost Breakdown")

    breakdown = pd.DataFrame({
        "Component":["Outpatient","Inpatient"],
        "Cost":[total_op*Cout, total_bed*Cin]
    })

    fig2 = px.pie(breakdown, names="Component", values="Cost", hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

    # =====================
    # PROJECTION COMPARISON
    # =====================
    st.subheader("5-Year Cost Projection")

    baseline = projection(cost, 5, growth)
    policy = policy_adjusted_projection(cost, 5, growth, investment)

    proj_df = pd.DataFrame({
        "Year":[1,2,3,4,5],
        "Baseline":baseline,
        "With Investment":policy
    })

    fig3 = px.line(
        proj_df,
        x="Year",
        y=["Baseline","With Investment"],
        markers=True
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Highlight savings
    savings = baseline[-1] - policy[-1]

    st.success(f"Projected Savings after 5 years: BND {savings:,.2f}")

    # =====================
    # EXPORT
    # =====================
    export(df, f"{title}_scenario.csv")

# =========================
# PROTOCOLS
# =========================
diabetes = [
    {"label":"Routine Visits","type":"OP","default":5,"key":"d1"},
    {"label":"Complication Visits","type":"OP","default":1,"key":"d2"}
]

ckd = [
    {"label":"Monitoring Visits","type":"OP","default":6,"key":"c1"},
    {"label":"Hospital Stay","type":"IP","default":2,"key":"c2"}
]

breast = [
    {"label":"Consultations","type":"OP","default":5,"key":"b1"},
    {"label":"Treatment Visits","type":"OP","default":5,"key":"b2"},
    {"label":"Hospital Stay","type":"IP","default":5,"key":"b3"}
]

colorectal = [
    {"label":"Consultations","type":"OP","default":6,"key":"cr1"},
    {"label":"Follow-ups","type":"OP","default":6,"key":"cr2"},
    {"label":"Surgery Stay","type":"IP","default":8,"key":"cr3"}
]

# =========================
# TABS
# =========================
tab1, tab2, tab3, tab4 = st.tabs([
    "Diabetes",
    "CKD",
    "Breast Cancer",
    "Colorectal Cancer"
])

with tab1:
    render_dashboard("Diabetes", diabetes)

with tab2:
    render_dashboard("CKD", ckd)

with tab3:
    render_dashboard("Breast Cancer", breast)

with tab4:
    render_dashboard("Colorectal Cancer", colorectal)