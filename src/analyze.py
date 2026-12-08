"""DA-3 analysis: compute every KPI from the raw CSV and dump verified
numbers to analysis/results.json. Single source of truth for the app,
the Excel workbook, the README and the tests. Run: python -m src.analyze
(or: python src/analyze.py from the project root)."""
import json
import os
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
OUT = os.path.join(HERE, "analysis", "results.json")


def rate(df):
    return float((df["Attrition"] == "Yes").mean())


def by(df, col):
    """Attrition rate + counts per value of col, sorted by rate desc."""
    g = df.groupby(col)["Attrition"].apply(lambda s: (s == "Yes").mean())
    n = df.groupby(col).size()
    leavers = df[df["Attrition"] == "Yes"].groupby(col).size()
    out = []
    for k in g.sort_values(ascending=False).index:
        out.append({"group": str(k), "n": int(n.get(k, 0)),
                    "leavers": int(leavers.get(k, 0)),
                    "attrition_rate": round(float(g[k]), 4)})
    return out


def banded(df, col, bins, labels):
    b = pd.cut(df[col], bins=bins, labels=labels, include_lowest=True)
    tmp = df.assign(_band=b)
    return by(tmp, "_band")


def main():
    df = pd.read_csv(DATA)
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)
    df["AnnualIncome"] = df["MonthlyIncome"] * 12
    n = len(df)
    leavers = int(df["AttritionFlag"].sum())
    stayers = n - leavers
    res = {
        "n_employees": n,
        "n_leavers": leavers,
        "n_stayers": stayers,
        "attrition_rate": round(leavers / n, 4),
        "avg_monthly_income": round(float(df["MonthlyIncome"].mean()), 2),
        "avg_income_leavers": round(float(df[df["AttritionFlag"] == 1]["MonthlyIncome"].mean()), 2),
        "avg_income_stayers": round(float(df[df["AttritionFlag"] == 0]["MonthlyIncome"].mean()), 2),
        "avg_age": round(float(df["Age"].mean()), 2),
        "avg_age_leavers": round(float(df[df["AttritionFlag"] == 1]["Age"].mean()), 2),
        "avg_tenure": round(float(df["YearsAtCompany"].mean()), 2),
        "avg_tenure_leavers": round(float(df[df["AttritionFlag"] == 1]["YearsAtCompany"].mean()), 2),
        "by_department": by(df, "Department"),
        "by_role": by(df, "JobRole"),
        "by_overtime": by(df, "OverTime"),
        "by_job_satisfaction": by(df, "JobSatisfaction"),
        "by_work_life_balance": by(df, "WorkLifeBalance"),
        "by_environment_satisfaction": by(df, "EnvironmentSatisfaction"),
        "by_marital_status": by(df, "MaritalStatus"),
        "by_business_travel": by(df, "BusinessTravel"),
        "by_gender": by(df, "Gender"),
        "by_job_level": by(df, "JobLevel"),
        "by_age_band": banded(df, "Age", [17, 25, 35, 45, 55, 61],
                              ["18-25", "26-35", "36-45", "46-55", "56-60"]),
        "by_tenure_band": banded(df, "YearsAtCompany", [-1, 2, 5, 10, 40],
                                 ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"]),
        "by_income_band": banded(df, "MonthlyIncome", [0, 3000, 5000, 8000, 12000, 20000],
                                 ["<$3k", "$3-5k", "$5-8k", "$8-12k", "$12k+"]),
        "by_distance_band": banded(df, "DistanceFromHome", [0, 5, 10, 20, 30],
                                   ["1-5 km", "6-10 km", "11-20 km", "21-29 km"]),
        "by_promotion_gap": banded(df, "YearsSinceLastPromotion", [-1, 1, 3, 5, 16],
                                   ["0-1 yr", "2-3 yrs", "4-5 yrs", "6+ yrs"]),
        "by_num_companies": by(df, "NumCompaniesWorked"),
    }
    # Overtime vs income: leavers who did overtime
    ot = df[df["OverTime"] == "Yes"]
    res["overtime_n"] = int(len(ot))
    res["overtime_attrition_rate"] = round(rate(ot), 4)
    res["overtime_share_of_leavers"] = round(float(((df["AttritionFlag"] == 1) & (df["OverTime"] == "Yes")).sum() / leavers), 4)
    # Retention value: annual payroll of leavers + replacement-cost estimate.
    # Replacement cost uses the widely cited SHRM-style assumption of 50%
    # of annual salary per replacement — stated as an assumption, not a fact.
    res["leavers_annual_payroll"] = round(float(df[df["AttritionFlag"] == 1]["AnnualIncome"].sum()), 2)
    res["replacement_cost_assumption"] = "50% of annual salary per leaver (SHRM-style planning assumption)"
    res["estimated_replacement_cost"] = round(0.5 * res["leavers_annual_payroll"], 2)
    res["avg_tenure_stayers"] = round(float(df[df["AttritionFlag"] == 0]["YearsAtCompany"].mean()), 2)
    res["median_income"] = round(float(df["MonthlyIncome"].median()), 2)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("wrote", OUT)
    print("n=%d leavers=%d rate=%.1f%%" % (n, leavers, 100 * leavers / n))
    print("replacement cost est: $%.0f" % res["estimated_replacement_cost"])
    for key in ["by_department", "by_role", "by_overtime"]:
        print(key, res[key])


if __name__ == "__main__":
    main()
