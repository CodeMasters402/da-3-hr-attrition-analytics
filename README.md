# HR Attrition & Workforce Analytics (DA-3)

Why do employees leave — and who is likely to leave next? This project
answers that with the IBM HR Analytics Employee Attrition dataset:
**1,470 employees, 237 leavers, 16.1% attrition.**

Repo: https://github.com/CodeMasters402/da-3-hr-attrition-analytics

## Business problem

Attrition is expensive and uneven: some roles and groups leave at 3–4x
the company average. HR needs to know *where* attrition concentrates,
*what* drives it, and *who* is at risk now — so retention effort (and
money) goes to the right people instead of everyone at once.

## What is in this repo

| Piece | Description |
|---|---|
| `data/` | IBM HR Analytics Employee Attrition CSV (Kaggle), 1,470 rows × 35 columns |
| `src/analyze.py` | Pandas analysis — every KPI, dumped to `analysis/results.json` |
| `src/risk_model.py` | Logistic-regression attrition-risk model, scores current staff → `analysis/risk.json` |
| `src/build_workbook.py` | Excel workbook builder (openpyxl) |
| `excel/HR_Attrition_Analysis.xlsx` | 8-sheet workbook: README, Raw_Data, Clean_Data, KPI_Summary (live formulas), 4 pivot sheets with charts |
| `app.py` | 5-page Streamlit dashboard |
| `tests/` | 14 pytest tests (data validation + KPI recomputation + model + workbook) |
| `docs/screenshots/` | Screenshots of all 5 dashboard pages |

## Architecture

```
Kaggle CSV ──► pandas analysis (src/analyze.py) ──► analysis/results.json
                │                                        │
                ├──► Excel workbook (openpyxl, live formulas + charts)
                │
                └──► Streamlit dashboard (app.py, 5 pages, Plotly)
Kaggle CSV ──► logistic regression (src/risk_model.py) ──► analysis/risk.json
                                                              └─► dashboard page 5
```

Power BI was swapped for Streamlit (same purpose, deployable on
Streamlit Cloud). The Excel workbook is still built with real formulas
and pivot-style sheets.

## Setup

```bash
python -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python src/analyze.py      # recompute KPIs
venv/bin/python src/risk_model.py   # retrain risk model
venv/bin/python src/build_workbook.py
venv/bin/python -m pytest tests/ -q
venv/bin/streamlit run app.py
```

To re-download the data: `venv/bin/kaggle datasets download -d
pavansubhasht/ibm-hr-analytics-attrition-dataset -p data --unzip`
(Kaggle API token in `~/.kaggle/kaggle.json`.)

## Dashboard pages

1. **Overview / KPIs** — headcount, leavers, attrition rate, avg income,
   estimated replacement cost; attrition by department and role.
2. **Attrition Deep-Dive** — department filter; attrition by age, tenure,
   income, distance, marital status, business travel.
3. **Overtime & Workload** — overtime vs not, work-life balance, overtime
   attrition by role and department.
4. **Pay & Satisfaction** — income bands, job level, job and environment
   satisfaction.
5. **At-Risk Employees** — logistic-regression risk scores for current
   staff, top-25 list, replacement-cost exposure.

## Key results (all measured from the data)

- **16.1% attrition** — 237 of 1,470 employees left.
- **Sales loses the most people**: 20.6% attrition; HR 19.1%, R&D 13.8%.
- **Sales Representatives are the worst role**: 39.8% left (33 of 83).
  Laboratory Technicians 23.9%, HR staff 23.1%. Research Directors
  leave least at 2.5%.
- **Overtime nearly triples attrition**: 30.5% for the 416 staff who work
  overtime vs 10.4% for the rest — and 53.6% of all leavers worked
  overtime. Among overtime staff, Sales Reps leave at 66.7%.
- **The youngest leave fastest**: 35.8% of 18–25 year olds left;
  29.8% of people in their first 2 years.
- **Low pay predicts leaving**: 28.6% attrition under $3,000/month vs
  5.6% above $12,000. Leavers earned $4,787/month on average vs $6,833
  for stayers.
- **Also high**: single employees 25.5%, frequent travellers 24.9%,
  Job Level 1 staff 26.3%, worst work-life balance (score 1) 31.3%,
  living 21–29 km away 22.1%.
- **Cost**: leavers' annual payroll was $13,614,492. At a 50%-of-salary
  replacement assumption, replacing them costs an estimated **$6,807,246**.
- **Risk model** (logistic regression, test ROC-AUC **0.824**, n=368):
  **174 current employees score high-risk (≥0.60)** and 242 medium-risk.
  If the 174 high-risk staff left, the replacement exposure is
  **$5,277,576**. Highest-risk: employee #1539, Research Director,
  risk score 0.939.

The 50% replacement-cost figure is a widely used planning assumption
(SHRM-style), stated as an assumption — not a measured fact.

## Tests

```bash
venv/bin/python -m pytest tests/ -q   # 14 passed
```

Tests re-derive the headline KPIs from the raw CSV, check the risk
model's metrics and ranking, and verify the workbook's sheets, formulas
and charts.

## What I would improve next

- Add SHAP values to the risk model so each at-risk employee gets a
  plain-English reason (e.g. "overtime + low pay + short tenure").
- Track attrition quarterly instead of a single snapshot, to show trends.
- Add a retention-intervention simulator: pick a lever (cut overtime,
  raise Level-1 pay) and see the predicted attrition change.
- Deploy the dashboard on Streamlit Cloud (the data is a static CSV,
  so it deploys as-is).

## Tech stack

Python 3.12, pandas, scikit-learn, Streamlit, Plotly, openpyxl, pytest.
Dataset: IBM HR Analytics Employee Attrition (Kaggle, DbCL-1.0).
