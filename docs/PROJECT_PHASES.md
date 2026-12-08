# Project phases

| Phase | Task | Status | Where |
|---|---|---|---|
| 1 | Project setup | Done | repository layout, `requirements.txt`, `.streamlit/config.toml`, `src/config.py` |
| 2 | Data understanding | Done | `reports/data_quality_report.md`, `src/data_cleaning.py::clean` (report dict) |
| 3 | Data cleaning | Done | `src/data_cleaning.py` (dates, duplicate snapshot, artist split/normalise, popularity gaps, origin) |
| 4 | EDA | Done | `scripts/run_pipeline.py`, `reports/tables/`, `reports/figures/` |
| 5 | Artist & collaboration analysis | Done | `src/kpis.py` (leaderboard, HHI/CR5/Gini, collaboration, network) |
| 6 | Content & album analysis | Done | `src/kpis.py` (explicit, format, album size, duration, origin) |
| 7 | KPI calculations | Done | `src/kpis.py::compute_kpis`, `reports/kpi_summary.json` |
| 8 | Visualisation | Done | `src/charts.py` (Plotly, dashboard), `reports/figures/` (static) |
| 9 | Streamlit dashboard | Done | `app.py` |
| 10 | Testing & deployment | Done (see notes) | `tests/test_pipeline.py`; deployment steps in `README.md` |
| 11 | Research paper | Done | `reports/research_paper.md` / `.docx`, `reports/executive_summary.md` / `.docx` |

Notes
* Phase 10: unit tests cover cleaning, KPI definitions and filters. The Streamlit UI itself must be checked after the
  first real deployment (open every tab and try each filter).
* Added after phase 11: login page (`src/auth.py`), 3D explorer (`src/charts3d.py`), 3D hover styling and the 'Time machine' on the Songs tab.
