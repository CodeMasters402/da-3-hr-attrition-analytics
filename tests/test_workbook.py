"""Workbook checks: sheets, live formulas, charts present."""
import os
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(HERE, "excel", "HR_Attrition_Analysis.xlsx")


def test_workbook_sheets():
    wb = load_workbook(XLSX)
    assert wb.sheetnames == ["README", "Raw_Data", "Clean_Data", "KPI_Summary",
                             "Pivot_Department", "Pivot_Role", "Pivot_Overtime",
                             "Pivot_Age_Tenure"]


def test_kpi_formulas_live():
    wb = load_workbook(XLSX)
    ws = wb["KPI_Summary"]
    assert ws["B3"].value == "=ROWS(Clean_Data!A3:A1472)"
    assert ws["B5"].value == "=B4/B3"
    assert ws["B10"].value == "=B9*0.5"


def test_pivot_formulas_and_charts():
    wb = load_workbook(XLSX)
    ws = wb["Pivot_Department"]
    assert "COUNTIF" in str(ws["B3"].value)
    assert "COUNTIFS" in str(ws["C3"].value)
    assert len(ws._charts) == 1
    assert wb["Raw_Data"].max_row == 1472  # title + header + 1470 rows
    assert wb["Clean_Data"].max_row == 1472
