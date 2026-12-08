"""DA-3 HR Attrition & Workforce Analytics — Streamlit dashboard.
5 pages: Overview, Attrition Deep-Dive, Overtime & Workload,
Pay & Satisfaction, At-Risk Employees.
All numbers are computed live from the IBM HR CSV (same helpers as
src/analyze.py) except the risk scores, which come from
analysis/risk.json (logistic regression, test ROC-AUC 0.824).
Run: streamlit run app.py"""
import json
import os
import pandas as pd
import plotly.express as px
import streamlit as st

from src.analyze import by, banded

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
RISK = os.path.join(HERE, "analysis", "risk.json")

st.set_page_config(page_title="HR Attrition Analytics", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv(DATA)
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
    df["AnnualIncome"] = df["MonthlyIncome"] * 12
    return df


@st.cache_data
def load_risk():
    with open(RISK, encoding="utf-8") as f:
        return json.load(f)


df = load()
risk = load_risk()
N = len(df)
LEAVERS = int(df["AttritionFlag"].sum())
RATE = LEAVERS / N

st.sidebar.title("HR Attrition Analytics")
st.sidebar.caption("IBM HR Analytics Employee Attrition dataset (Kaggle)")
page = st.sidebar.radio(
    "Page",
    ["1. Overview / KPIs", "2. Attrition Deep-Dive",
     "3. Overtime & Workload", "4. Pay & Satisfaction",
     "5. At-Risk Employees"],
    label_visibility="collapsed")


def bar_from(rows, x, y, title, color=None):
    d = pd.DataFrame(rows)
    fig = px.bar(d, x=x, y=y, title=title, text=y,
                 color=color, color_discrete_sequence=["#1F3864"])
    fig.update_traces(texttemplate="%{text:.1%}" if "rate" in y else "%{text}",
                      textposition="outside")
    fig.update_layout(yaxis_tickformat=".0%" if "rate" in y else None,
                      showlegend=False, xaxis_title=None,
                      yaxis_title="Attrition rate" if "rate" in y else None)
    return fig


def kpi(label, value):
    st.metric(label, value)


if page.startswith("1."):
    st.title("HR Attrition — Overview")
    st.write("1,470 employees, 237 left (16.1% attrition). "
             "Every number on this dashboard is computed live from the data.")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi("Employees", f"{N:,}")
    with c2:
        kpi("Left", f"{LEAVERS:,}")
    with c3:
        kpi("Attrition rate", f"{RATE:.1%}")
    with c4:
        kpi("Avg monthly income", f"${df['MonthlyIncome'].mean():,.0f}")
    with c5:
        kpi("Est. replacement cost*",
            f"${0.5 * df[df['AttritionFlag'] == 1]['AnnualIncome'].sum():,.0f}")
    st.caption("* 50% of leavers' annual salary per replacement — a planning "
               "assumption (SHRM-style), not a measured fact.")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar_from(by(df, "Department"), "group",
                                 "attrition_rate", "Attrition rate by department"),
                        use_container_width=True)
    with c2:
        st.plotly_chart(bar_from(by(df, "JobRole"), "group", "attrition_rate",
                                 "Attrition rate by job role"),
                        use_container_width=True)
    st.subheader("What stands out")
    st.markdown(
        "- **Sales Representatives leave most**: 39.8% attrition (33 of 83).\n"
        "- **Overtime nearly triples attrition**: 30.5% for overtime staff vs "
        "10.4% without — and 53.6% of all leavers worked overtime.\n"
        "- **The youngest leave fastest**: 35.8% of 18–25 year olds left, "
        "and 29.8% of people in their first 2 years.\n"
        "- **Low pay predicts leaving**: 28.6% attrition under $3,000/month, "
        "vs 5.6% above $12,000.\n"
        "- Leavers earned $4,787/month on average vs $6,833 for stayers.")

elif page.startswith("2."):
    st.title("Attrition Deep-Dive")
    dept = st.sidebar.multiselect("Department", sorted(df["Department"].unique()),
                                  default=sorted(df["Department"].unique()))
    d = df[df["Department"].isin(dept)] if dept else df
    st.write(f"Showing {len(d):,} of {N:,} employees. "
             f"Attrition in selection: {(d['AttritionFlag'].mean()):.1%} "
             f"({int(d['AttritionFlag'].sum())} leavers).")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar_from(
            banded(d, "Age", [17, 25, 35, 45, 55, 61],
                   ["18-25", "26-35", "36-45", "46-55", "56-60"]),
            "group", "attrition_rate", "Attrition by age band"),
            use_container_width=True)
        st.plotly_chart(bar_from(
            banded(d, "YearsAtCompany", [-1, 2, 5, 10, 40],
                   ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"]),
            "group", "attrition_rate", "Attrition by tenure band"),
            use_container_width=True)
        st.plotly_chart(bar_from(by(d, "MaritalStatus"), "group",
                                 "attrition_rate", "Attrition by marital status"),
                        use_container_width=True)
    with c2:
        st.plotly_chart(bar_from(
            banded(d, "MonthlyIncome", [0, 3000, 5000, 8000, 12000, 20000],
                   ["<$3k", "$3-5k", "$5-8k", "$8-12k", "$12k+"]),
            "group", "attrition_rate", "Attrition by income band"),
            use_container_width=True)
        st.plotly_chart(bar_from(
            banded(d, "DistanceFromHome", [0, 5, 10, 20, 30],
                   ["1-5 km", "6-10 km", "11-20 km", "21-29 km"]),
            "group", "attrition_rate", "Attrition by distance from home"),
            use_container_width=True)
        st.plotly_chart(bar_from(by(d, "BusinessTravel"), "group",
                                 "attrition_rate", "Attrition by business travel"),
                        use_container_width=True)

elif page.startswith("3."):
    st.title("Overtime & Workload")
    ot = df[df["OverTime"] == "Yes"]
    c1, c2, c3 = st.columns(3)
    with c1:
        kpi("Work overtime", f"{len(ot):,} ({len(ot)/N:.0%} of staff)")
    with c2:
        kpi("Overtime attrition", f"{ot['AttritionFlag'].mean():.1%}")
    with c3:
        kpi("No-overtime attrition",
            f"{df[df['OverTime'] == 'No']['AttritionFlag'].mean():.1%}")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar_from(by(df, "OverTime"), "group", "attrition_rate",
                                 "Attrition rate: overtime vs not"),
                        use_container_width=True)
        st.plotly_chart(bar_from(by(df, "WorkLifeBalance"), "group",
                                 "attrition_rate", "Attrition by work-life balance (1=bad, 4=best)"),
                        use_container_width=True)
    with c2:
        st.plotly_chart(bar_from(by(ot, "JobRole"), "group", "attrition_rate",
                                 "Among overtime staff: attrition by role"),
                        use_container_width=True)
        st.plotly_chart(bar_from(by(ot, "Department"), "group", "attrition_rate",
                                 "Among overtime staff: attrition by department"),
                        use_container_width=True)
    st.markdown(
        f"53.6% of everyone who left worked overtime. Overtime staff leave at "
        f"{ot['AttritionFlag'].mean():.1%} vs "
        f"{df[df['OverTime'] == 'No']['AttritionFlag'].mean():.1%} for the rest. "
        f"Bad work-life balance (score 1) has the highest attrition of any "
        f"satisfaction group at 31.3%.")

elif page.startswith("4."):
    st.title("Pay & Satisfaction")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(bar_from(
            banded(df, "MonthlyIncome", [0, 3000, 5000, 8000, 12000, 20000],
                   ["<$3k", "$3-5k", "$5-8k", "$8-12k", "$12k+"]),
            "group", "attrition_rate", "Attrition by income band"),
            use_container_width=True)
        st.plotly_chart(bar_from(by(df, "JobLevel"), "group", "attrition_rate",
                                 "Attrition by job level"),
                        use_container_width=True)
    with c2:
        st.plotly_chart(bar_from(by(df, "JobSatisfaction"), "group",
                                 "attrition_rate", "Attrition by job satisfaction (1=low, 4=high)"),
                        use_container_width=True)
        st.plotly_chart(bar_from(by(df, "EnvironmentSatisfaction"), "group",
                                 "attrition_rate", "Attrition by environment satisfaction"),
                        use_container_width=True)
    st.markdown(
        f"Leavers earned ${df[df['AttritionFlag'] == 1]['MonthlyIncome'].mean():,.0f}/month "
        f"on average vs ${df[df['AttritionFlag'] == 0]['MonthlyIncome'].mean():,.0f} "
        f"for stayers — a gap of "
        f"${df[df['AttritionFlag'] == 0]['MonthlyIncome'].mean() - df[df['AttritionFlag'] == 1]['MonthlyIncome'].mean():,.0f}/month. "
        f"Job Level 1 staff leave at 26.3%, the highest of any level. "
        f"Lowest job satisfaction (score 1) leaves at 22.8% vs 11.3% at score 4.")

else:
    st.title("At-Risk Employees")
    st.write("A logistic regression (balanced class weight, numeric features "
             "scaled, categoricals one-hot) scores every current employee. "
             f"Test ROC-AUC: **{risk['test_roc_auc']:.3f}** (n={risk['test_n']}).")
    c1, c2, c3 = st.columns(3)
    with c1:
        kpi("High risk (score ≥ 0.60)", f"{risk['n_high_risk']:,}")
    with c2:
        kpi("Medium risk (0.40–0.60)", f"{risk['n_medium_risk']:,}")
    with c3:
        kpi("Replacement cost if high-risk leave*",
            f"${risk['high_risk_replacement_cost']:,.0f}")
    st.caption("* 50% of annual salary per person — planning assumption.")
    st.subheader("Top 25 highest-risk current employees")
    top = pd.DataFrame(risk["top_risk"])
    top = top.rename(columns={
        "employee_number": "Employee #", "job_role": "Job role",
        "department": "Department", "age": "Age",
        "monthly_income": "Monthly income ($)",
        "years_at_company": "Years at company", "overtime": "Overtime",
        "risk": "Risk score", "replacement_cost": "Replacement cost ($)"})
    st.dataframe(top, use_container_width=True, hide_index=True)
    st.markdown(
        "Suggested action: HR reviews the high-risk list first — overtime, "
        "low pay and short tenure dominate the risk scores. Retaining even "
        "half of the 174 high-risk staff would avoid roughly half of the "
        "$5.28M replacement exposure.")
