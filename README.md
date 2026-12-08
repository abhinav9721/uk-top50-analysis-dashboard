# UK Top 50 Playlist - Market Structure, Artist Diversity & Content Localisation

Interactive Streamlit dashboard, analysis pipeline and reports for **Atlantic Recording Corporation** management.

* Data: 555 daily UK Top 50 snapshots, 18 May 2024 - 27 Nov 2025 (27,750 playlist slots after cleaning)
* Questions answered: artist dominance, domestic vs international mix, collaborations, explicit content,
  single vs album structure, track duration, seasonality and chart churn
* Theme: light, with album artwork in the leaderboard and song tables, 3D hover effects and a rotatable 3D explorer
* Access: login page with hashed passwords, admin / viewer roles and lock-out after 5 failed attempts

## Quick start

```bash
git clone <your-repo-url>
cd uk-top50-analysis
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Optional: regenerate cleaned data, KPI JSON, tables and static figures (needs `matplotlib`):

```bash
pip install matplotlib
python scripts/run_pipeline.py
```

Run the tests:

```bash
pip install pytest
python -m pytest -q
```

## Login and user accounts

The app opens on a login page. Without configuration it runs in **demo mode** with the public demo account
`demo` / `atlantic123` (shown on the login page). Because that password is in this repository, **configure real users
before sharing a deployed link**:

1. Create a hash for each user (the password is typed hidden and never stored):
   ```bash
   python scripts/make_password_hash.py --user priya --name "Priya Sharma" --role admin
   ```
2. Paste the printed block into `.streamlit/secrets.toml` locally (git-ignored), or on Streamlit Community Cloud into
   **App settings -> Secrets**. See `.streamlit/secrets.toml.example` for the format.
3. Roles: `admin` can download filtered data; `viewer` is read-only.

Security notes: passwords are stored as salted PBKDF2-SHA256 hashes; five wrong attempts lock the login form for 60 seconds
(per browser session). This is a lightweight gate for a management dashboard, not a replacement for enterprise single sign-on.
Anyone with access to the repository's *private* secrets can see the hashes, so keep the repo's secrets out of git.
On Streamlit Cloud you can additionally restrict who can open the app (App settings -> Sharing).

## Deploy

1. Create a GitHub repository and push this folder (`git init`, `git add .`, `git commit`, `git remote add origin ...`, `git push -u origin main`).
2. Go to <https://share.streamlit.io>, sign in with GitHub, click **New app**.
3. Choose the repository, branch `main` and main file path `app.py`, then **Deploy**.
4. The app needs internet access to display album artwork (Spotify image URLs); the data itself is bundled in `data/raw/`.

## Dashboard

| Tab | Contents |
|---|---|
| Overview | Domestic vs international mix, origin by rank, home countries, concentration and diversity trends |
| Artists | Top-10 artwork cards, full leaderboard with artwork, Lorenz curve, artist timeline |
| Collaboration | Solo vs collab, collab by rank, interactive network, strongest partnerships |
| Explicit | Explicit vs clean share, by rank/position/time, profile table |
| Album & Release | Single/album/compilation, by rank, over time, album-size profile |
| Duration | Distribution, buckets, duration vs popularity, trend |
| Songs | Time machine (Top 10 with artwork on any day), song longevity, daily churn |
| 3D Explorer | Rotatable 3D artist universe, song universe, month x rank surface, 3D collaboration network (drag, zoom, auto-rotate) |
| Methodology | KPI definitions, data-quality log, country mapping |

Sidebar filters: date range, artist, solo vs collaboration, album type, artist origin, explicit/clean, rank cut-off. Filtered data can be downloaded as CSV.

## KPIs

| KPI | Definition |
|---|---|
| Artist Concentration Index | Herfindahl-Hirschman index of artist shares x 10,000 (appearance = one artist credited on one slot) |
| Unique Artist Count | Distinct artists in the selection |
| Collaboration Ratio | Share of slots with 2+ credited artists |
| Explicit Content Share | Share of slots flagged explicit |
| Single vs Album Ratio | Single slots / (album + compilation slots) |
| Content Variety Index | Mean normalised Shannon entropy of artist, release format, explicitness, duration bucket, collaboration type |

## Repository layout

```
app.py                      Streamlit dashboard
src/auth.py                 login page, password hashing, roles
src/charts3d.py             3D figures (Scatter3d / Surface)
src/config.py               paths, buckets, palette
src/data_cleaning.py        validation, artist parsing, origin mapping
src/kpis.py                 all metrics and KPIs
src/charts.py               Plotly figures
src/filters.py              sidebar filter logic
scripts/run_pipeline.py     phases 2-8: cleaned data, tables, figures, KPI JSON
scripts/make_password_hash.py   create hashes for user accounts
tests/test_pipeline.py      unit tests
data/raw/                   source CSV
data/reference/artist_country.csv   manual artist -> home country mapping (EDITABLE)
reports/                    research paper, executive summary (md + docx), figures, tables
docs/PROJECT_PHASES.md      phase tracker
```

## Important notes and assumptions

* **Origin mapping is manual.** `data/reference/artist_country.csv` was compiled from general knowledge for all 356 artists (31 `Unknown`, 13 `Medium` confidence). Please verify it; correcting the CSV updates the dashboard and, after `run_pipeline.py`, the tables.
* **Duplicate snapshot:** 1 March 2025 has two full snapshots; the later one is kept. Four calendar days are missing.
* **Popularity = 0** (136 rows) is treated as missing. **Various Artists** rows are excluded from artist metrics.
* Collaborations are detected by the `&` delimiter; five acts with `&`/`,` in their name are protected (`src/config.py::PROTECTED_ACTS`).
* The dataset is UK-only, so differences between the UK and the US are not tested.
