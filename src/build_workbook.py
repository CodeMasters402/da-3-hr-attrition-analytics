"""DA-3 Excel workbook (openpyxl). The Power Query / pivot deliverable.
Sheets: README, Raw_Data, Clean_Data, KPI_Summary (live formulas),
Pivot_Department, Pivot_Role, Pivot_Overtime, Pivot_Age_Tenure.
All summary numbers are real Excel formulas over Clean_Data, plus
native bar charts. Output: excel/HR_Attrition_Analysis.xlsx"""
import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
OUT = os.path.join(HERE, "excel", "HR_Attrition_Analysis.xlsx")

TITLE_FILL = PatternFill("solid", fgColor="1F3864")
TITLE_FONT = Font(bold=True, color="FFFFFF", size=12)
HDR_FILL = PatternFill("solid", fgColor="D9E1F2")
HDR_FONT = Font(bold=True)
KPI_FILL = PatternFill("solid", fgColor="FFF2CC")


def title_row(ws, text, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(row=1, column=1, value=text)
    c.fill = TITLE_FILL
    c.font = TITLE_FONT
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 24


def header_row(ws, row, headers):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.fill = HDR_FILL
        c.font = HDR_FONT


def style_data(ws, nrows, ncols, widths=None):
    for j in range(1, ncols + 1):
        w = (widths or {}).get(j, 14)
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A3"
    ws.auto_filter.ref = ws.dimensions


def main():
    df = pd.read_csv(DATA)
    clean = df.drop(columns=["EmployeeCount", "Over18", "StandardHours"]).copy()
    clean["AttritionFlag"] = (clean["Attrition"] == "Yes").astype(int)
    clean["AnnualIncome"] = clean["MonthlyIncome"] * 12
    clean["AgeBand"] = pd.cut(clean["Age"], [17, 25, 35, 45, 55, 61],
                              labels=["18-25", "26-35", "36-45", "46-55", "56-60"])
    clean["TenureBand"] = pd.cut(clean["YearsAtCompany"], [-1, 2, 5, 10, 40],
                                 labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"])
    clean["IncomeBand"] = pd.cut(clean["MonthlyIncome"], [0, 3000, 5000, 8000, 12000, 20000],
                                 labels=["<$3k", "$3-5k", "$5-8k", "$8-12k", "$12k+"])
    n = len(clean)
    last = n + 2  # Clean_Data rows: 1 title, 2 header, 3..n+2 data
    flag_col = list(clean.columns).index("AttritionFlag") + 1
    flag_letter = get_column_letter(flag_col)
    inc_col = list(clean.columns).index("MonthlyIncome") + 1
    inc_letter = get_column_letter(inc_col)

    wb = Workbook()

    # ---- README ----
    ws = wb.active
    ws.title = "README"
    ws["A1"] = "HR Attrition & Workforce Analytics — Workbook Guide"
    ws["A1"].font = Font(bold=True, size=14)
    lines = [
        "Dataset: IBM HR Analytics Employee Attrition (Kaggle), 1,470 employees.",
        "Raw_Data: the source file exactly as downloaded (35 columns).",
        "Clean_Data: constant columns removed (EmployeeCount, Over18, StandardHours);",
        "  added AttritionFlag (1 = left), AnnualIncome, AgeBand, TenureBand, IncomeBand.",
        "KPI_Summary: headline KPIs as live formulas over Clean_Data.",
        "Pivot_* sheets: attrition breakdowns built with COUNTIFS / AVERAGEIFS formulas",
        "  (the pivot-table equivalent) — change Clean_Data and the numbers update.",
        "Charts: native Excel bar charts on the pivot sheets.",
        "Replacement cost uses a 50%-of-annual-salary planning assumption (SHRM-style),",
        "  stated on KPI_Summary — it is an assumption, not a measured fact.",
    ]
    for i, t in enumerate(lines, start=3):
        ws.cell(row=i, column=1, value=t)
    ws.column_dimensions["A"].width = 110

    # ---- Raw_Data ----
    ws = wb.create_sheet("Raw_Data")
    title_row(ws, "Raw data — IBM HR Analytics Employee Attrition (1,470 rows, as downloaded)", len(df.columns))
    header_row(ws, 2, list(df.columns))
    for i, row in enumerate(df.itertuples(index=False), start=3):
        for j, v in enumerate(row, start=1):
            ws.cell(row=i, column=j, value=v)
    style_data(ws, n, len(df.columns))

    # ---- Clean_Data ----
    ws = wb.create_sheet("Clean_Data")
    title_row(ws, "Cleaned data — constants removed, flags & bands added", len(clean.columns))
    header_row(ws, 2, list(clean.columns))
    for i, row in enumerate(clean.itertuples(index=False), start=3):
        for j, v in enumerate(row, start=1):
            ws.cell(row=i, column=j, value=(str(v) if hasattr(v, "dtype") else v))
    style_data(ws, n, len(clean.columns))

    # ---- KPI_Summary (live formulas over Clean_Data) ----
    ws = wb.create_sheet("KPI_Summary")
    title_row(ws, "Headline KPIs — live formulas over Clean_Data", 3)
    header_row(ws, 2, ["KPI", "Value", "How it is calculated"])
    R = "Clean_Data!"
    kpis = [
        ("Total employees", f"=ROWS({R}A3:A{last})", "Row count of Clean_Data"),
        ("Employees who left", f"=SUM({R}{flag_letter}3:{flag_letter}{last})", "SUM of AttritionFlag"),
        ("Attrition rate", f"=B4/B3", "Leavers / total employees"),
        ("Avg monthly income (all)", f"=AVERAGE({R}{inc_letter}3:{inc_letter}{last})", "AVERAGE of MonthlyIncome"),
        ("Avg monthly income (leavers)", f"=AVERAGEIF({R}{flag_letter}3:{flag_letter}{last},1,{R}{inc_letter}3:{inc_letter}{last})", "AVERAGEIF AttritionFlag = 1"),
        ("Avg monthly income (stayers)", f"=AVERAGEIF({R}{flag_letter}3:{flag_letter}{last},0,{R}{inc_letter}3:{inc_letter}{last})", "AVERAGEIF AttritionFlag = 0"),
        ("Leavers' annual payroll", f"=SUMIF({R}{flag_letter}3:{flag_letter}{last},1,{R}{get_column_letter(list(clean.columns).index('AnnualIncome')+1)}3:{get_column_letter(list(clean.columns).index('AnnualIncome')+1)}{last})", "SUMIF of AnnualIncome for leavers"),
        ("Est. replacement cost (50% assumption)", "=B9*0.5", "50% of leavers' annual payroll — planning assumption, not a fact"),
    ]
    for i, (k, f, how) in enumerate(kpis, start=3):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True)
        c = ws.cell(row=i, column=2, value=f)
        c.fill = KPI_FILL
        ws.cell(row=i, column=3, value=how)
    ws["B5"].number_format = "0.0%"
    for r in (6, 7, 8, 9, 10):
        ws.cell(row=r, column=2).number_format = '"$"#,##0'
    ws.cell(row=10, column=2).number_format = '"$"#,##0'
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 52
    ws["A12"] = "DAX-equivalent measures (as Excel formulas): Attrition Rate = DIVIDE(SUM(AttritionFlag), COUNTROWS()) ; Avg Income Leavers = AVERAGEIF(AttritionFlag=1) ; Replacement Cost = 0.5 * SUMIF(AttritionFlag=1, AnnualIncome)."
    ws.merge_cells("A12:C12")
    ws["A12"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[12].height = 30

    def pivot_sheet(name, col, title):
        ws = wb.create_sheet(name)
        cidx = list(clean.columns).index(col) + 1
        letter = get_column_letter(cidx)
        cats = [str(v) for v in sorted(clean[col].dropna().unique())]
        title_row(ws, title, 4)
        header_row(ws, 2, [col, "Employees", "Leavers", "Attrition rate"])
        for i, cat in enumerate(cats, start=3):
            ws.cell(row=i, column=1, value=cat)
            ws.cell(row=i, column=2, value=f'=COUNTIF({R}{letter}3:{letter}{last},A{i})')
            ws.cell(row=i, column=3, value=f'=COUNTIFS({R}{letter}3:{letter}{last},A{i},{R}{flag_letter}3:{flag_letter}{last},1)')
            d = ws.cell(row=i, column=4, value=f"=IF(B{i}=0,0,C{i}/B{i})")
            d.number_format = "0.0%"
        for j, w in enumerate([28, 12, 12, 16], start=1):
            ws.column_dimensions[get_column_letter(j)].width = w
        ch = BarChart()
        ch.type = "col"
        ch.title = "Attrition rate by " + col
        ch.y_axis.title = "Attrition rate"
        ch.style = 10
        data = Reference(ws, min_col=4, min_row=2, max_row=2 + len(cats))
        cats_ref = Reference(ws, min_col=1, min_row=3, max_row=2 + len(cats))
        ch.add_data(data, titles_from_data=True)
        ch.set_categories(cats_ref)
        ch.shape = 4
        ch.height = 7.5
        ch.width = 14
        ws.add_chart(ch, "F2")
        return ws

    pivot_sheet("Pivot_Department", "Department", "Attrition by department")
    pivot_sheet("Pivot_Role", "JobRole", "Attrition by job role")
    pivot_sheet("Pivot_Overtime", "OverTime", "Attrition by overtime")
    pivot_sheet("Pivot_Age_Tenure", "AgeBand", "Attrition by age band")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("saved", OUT, "sheets:", wb.sheetnames)


if __name__ == "__main__":
    main()
