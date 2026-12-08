"""DA-3 risk model: logistic regression on the IBM HR data.
Trains on all employees, reports test ROC-AUC, then scores the CURRENT
(staying) employees so HR can see who is most likely to leave next.
Outputs analysis/risk.json. The 50% replacement-cost figure is the same
stated planning assumption as in analyze.py, not a measured fact."""
import json
import os
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
OUT = os.path.join(HERE, "analysis", "risk.json")

NUM = ["Age", "MonthlyIncome", "YearsAtCompany", "YearsInCurrentRole",
       "YearsSinceLastPromotion", "TotalWorkingYears", "DistanceFromHome",
       "NumCompaniesWorked", "JobSatisfaction", "WorkLifeBalance",
       "EnvironmentSatisfaction", "JobInvolvement", "JobLevel",
       "TrainingTimesLastYear", "PercentSalaryHike", "StockOptionLevel"]
CAT = ["OverTime", "BusinessTravel", "Department", "JobRole",
       "MaritalStatus", "Gender"]


def main():
    df = pd.read_csv(DATA)
    y = (df["Attrition"] == "Yes").astype(int)
    X = df[NUM + CAT]
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    model = Pipeline([("pre", pre),
                      ("clf", LogisticRegression(max_iter=1000,
                                                 class_weight="balanced"))])
    model.fit(Xtr, ytr)
    auc = float(roc_auc_score(yte, model.predict_proba(Xte)[:, 1]))
    # Refit on all data for the final scoring of current employees.
    model.fit(X, y)
    current = df[y == 0].copy()
    current["risk"] = model.predict_proba(current[NUM + CAT])[:, 1]
    current["replacement_cost"] = 0.5 * current["MonthlyIncome"] * 12
    high = current[current["risk"] >= 0.6]
    med = current[(current["risk"] >= 0.4) & (current["risk"] < 0.6)]
    top = current.sort_values("risk", ascending=False).head(25)
    res = {
        "model": "logistic regression (balanced class weight), numeric scaled, categoricals one-hot",
        "test_roc_auc": round(auc, 4),
        "test_n": int(len(yte)),
        "n_current_employees": int(len(current)),
        "n_high_risk": int(len(high)),
        "n_medium_risk": int(len(med)),
        "high_risk_share": round(len(high) / len(current), 4),
        "high_risk_replacement_cost": round(float(high["replacement_cost"].sum()), 2),
        "high_risk_avg_monthly_income": round(float(high["MonthlyIncome"].mean()), 2) if len(high) else None,
        "top_risk": [
            {"employee_number": int(r.EmployeeNumber), "job_role": r.JobRole,
             "department": r.Department, "age": int(r.Age),
             "monthly_income": int(r.MonthlyIncome),
             "years_at_company": int(r.YearsAtCompany),
             "overtime": r.OverTime, "risk": round(float(r.risk), 3),
             "replacement_cost": round(float(r.replacement_cost), 2)}
            for r in top.itertuples()],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("test ROC-AUC: %.4f (n=%d)" % (auc, len(yte)))
    print("current=%d high-risk(>=0.6)=%d medium=%d" % (len(current), len(high), len(med)))
    print("high-risk replacement cost: $%.0f" % res["high_risk_replacement_cost"])
    print("top risk:", res["top_risk"][0])


if __name__ == "__main__":
    main()
