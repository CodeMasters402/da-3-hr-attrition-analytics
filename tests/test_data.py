"""Data validation: the IBM HR CSV must be exactly what we claim."""
import os
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")


def test_file_exists_and_shape():
    assert os.path.exists(DATA)
    df = pd.read_csv(DATA)
    assert df.shape == (1470, 35)


def test_no_nulls_no_duplicates():
    df = pd.read_csv(DATA)
    assert int(df.isna().sum().sum()) == 0
    assert int(df.duplicated().sum()) == 0


def test_attrition_counts():
    df = pd.read_csv(DATA)
    assert int((df["Attrition"] == "Yes").sum()) == 237
    assert int((df["Attrition"] == "No").sum()) == 1233


def test_expected_columns_present():
    df = pd.read_csv(DATA)
    for col in ["Age", "Attrition", "Department", "JobRole", "OverTime",
                "MonthlyIncome", "YearsAtCompany", "JobSatisfaction",
                "WorkLifeBalance", "DistanceFromHome"]:
        assert col in df.columns
