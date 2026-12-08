# DA-3 HR Attrition & Workforce Analytics — Build Log

Built 2026-12-08 (evening, PKT). Repo created first by the parent agent:
https://github.com/CodeMasters402/da-3-hr-attrition-analytics
(local build only — nothing pushed to GitHub by this agent).

## Steps

1. **Scaffold** — project dir `da-3-hr-attrition-analytics`, `git init`,
   venv with kaggle, pandas 3.1.2, openpyxl 3.1.5, streamlit 1.68.0,
   plotly 7.2.0, scikit-learn 1.9.1, pytest 9.2.0.
2. **Dataset** — `kaggle datasets download -d
   pavansubhasht/ibm-hr-analytics-attrition-dataset`. First attempt
   failed: kaggle package needs `six` (ModuleNotFoundError) — installed
   `six==1.17.0` and the download worked (50.1 KB zip).
   Verified: `WA_Fn-UseC_-HR-Employee-Attrition.csv`, 1,470 rows × 35
   columns, 0 nulls, 0 duplicates.
3. **Analysis** (`src/analyze.py`) — KPIs by department, role, overtime,
   age/tenure/income/distance bands, satisfaction, marital status,
   travel, job level → `analysis/results.json`.
   Commit `9d1253c`.
4. **Risk model** (`src/risk_model.py`) — logistic regression, balanced
   class weight, 75/25 stratified split. Test ROC-AUC 0.8241 (n=368).
   Scores 1,233 current employees: 174 high-risk (≥0.60), 242
   medium-risk. High-risk replacement exposure $5,277,576.
   Commit `98f3635`.
5. **Excel workbook** (`src/build_workbook.py`) — 8 sheets, live
   COUNTIFS/AVERAGEIFS formulas over Clean_Data, 4 native bar charts.
   Verified by re-reading with openpyxl (formulas point at A3:A1472,
   flag column AG, income column R).
6. **Streamlit app** (`app.py`, 5 pages) — Plotly charts, live
   computation from the CSV, department filter on page 2, top-25
   at-risk table on page 5. Fixed axis titles after first screenshots
   (raw "group"/"attrition_rate" labels showing).
   Commit: tests + app.
7. **Tests** (`tests/`, 14 tests) — data validation, KPI recomputation
   vs results.json, risk-model metrics/ranking, workbook sheets and
   formulas. **14 passed in 5.65s.**
8. **Screenshots** — headless Streamlit on port 8507 + Playwright
   (cached Chromium). First overview shot was blank (taken before first
   render) — re-shot after waiting for the page title. All 5 pages
   verified visually in `docs/screenshots/`.

## Verified numbers (from the data, not assumed)

- Attrition 16.1% (237/1,470). Sales dept 20.6%, Sales Rep role 39.8%.
- Overtime 30.5% vs 10.4%; 53.6% of leavers worked overtime.
- Age 18–25: 35.8%. Tenure 0–2 yrs: 29.8%. Income <$3k: 28.6%.
- Leavers $4,787/mo vs stayers $6,833/mo. Leavers' payroll $13,614,492.
- Replacement cost $6,807,246 = 50% × payroll (stated assumption).

## Notes / caveats

- The 50% replacement-cost figure is a planning assumption, flagged as
  such in the app, workbook, README and results.json.
- `venv/` is gitignored (large); `requirements.txt` is pinned.
- Streamlit was run locally only (port 8507); no Streamlit Cloud deploy
  in this build — the CSV is static, so it can deploy as-is later.
- LinkedIn post is a draft file only, never posted.
