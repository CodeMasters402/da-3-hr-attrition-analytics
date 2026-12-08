"""KPI recomputation: results.json must match an independent recompute
from the raw CSV (same helpers as src/analyze.py, re-derived here)."""
import json
import os
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
RES = os.path.join(HERE, "analysis", "results.json")


def test_headline_kpis():
    df = pd.read_csv(DATA)
    r = json.load(open(RES))
    assert r["n_employees"] == len(df) == 1470
    assert r["n_leavers"] == int((df["Attrition"] == "Yes").sum()) == 237
    assert abs(r["attrition_rate"] - 237 / 1470) < 1e-4
    assert abs(r["avg_monthly_income"] - df["MonthlyIncome"].mean()) < 0.01
    assert abs(r["avg_income_leavers"]
               - df[df["Attrition"] == "Yes"]["MonthlyIncome"].mean()) < 0.01


def test_overtime_effect():
    df = pd.read_csv(DATA)
    r = json.load(open(RES))
    ot = df[df["OverTime"] == "Yes"]
    assert abs(r["overtime_attrition_rate"]
               - (ot["Attrition"] == "Yes").mean()) < 1e-4
    assert r["overtime_attrition_rate"] > 0.30
    assert r["by_overtime"][1]["attrition_rate"] < 0.11  # no-overtime group


def test_worst_role_and_department():
    r = json.load(open(RES))
    assert r["by_role"][0]["group"] == "Sales Representative"
    assert abs(r["by_role"][0]["attrition_rate"] - 0.3976) < 1e-4
    assert r["by_department"][0]["group"] == "Sales"
    assert abs(r["by_department"][0]["attrition_rate"] - 0.2063) < 1e-4


def test_group_rates_recompute():
    df = pd.read_csv(DATA)
    r = json.load(open(RES))
    for row in r["by_department"]:
        sub = df[df["Department"] == row["group"]]
        assert abs(row["attrition_rate"]
                   - (sub["Attrition"] == "Yes").mean()) < 1e-4
        assert row["n"] == len(sub)
        assert row["leavers"] == int((sub["Attrition"] == "Yes").sum())


def test_replacement_cost_maths():
    r = json.load(open(RES))
    assert abs(r["estimated_replacement_cost"]
               - 0.5 * r["leavers_annual_payroll"]) < 0.01
    assert r["leavers_annual_payroll"] > 13_000_000
