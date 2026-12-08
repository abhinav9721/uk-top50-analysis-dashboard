<div align="center">

# 🎧 UK Top 50 Playlist Intelligence

### Market structure, artist diversity & content localisation - an interactive analytics dashboard

*Built for **Atlantic Recording Corporation** management | by **{{Abhinav Tripathi}}***

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)]({{STREAMLIT_URL}})
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)]({{GITHUB_URL}})
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin&logoColor=white)]({{LINKEDIN_URL}})
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3D%20Charts-3F4F75?logo=plotly&logoColor=white)

[🚀 Open the live dashboard]({{STREAMLIT_URL}})
Connect on LinkedIn ({{LINKEDIN_URL}})**

</div>

---

## ✨ Overview

The UK music market is globally influential but culturally distinct. This project turns **555 daily snapshots of the UK Top 50 playlist** (27,750 playlist slots, 838 songs, 356 artists, 18 May 2024 - 27 Nov 2025) into a decision-ready view of how the market is structured:

* Who dominates the chart, and how concentrated is it?
* Is the UK chart domestic or international?
* How do collaborations, explicit content, single-vs-album releases and track length relate to chart presence?

It ships as a **secure, light-themed Streamlit dashboard with a 3D explorer**, a reproducible analysis pipeline, a **research paper** and an **executive summary**.

## 🔎 Key findings

| | Finding |
|---|---|
| 🏁 **Open but top-heavy** | 356 artists, ~48 different artists per day; HHI = 116. Taylor Swift alone holds 6.1% of credits, the top 10 hold 22.8% |
| 🇬🇧 **UK share is falling** | Domestic share of classified slots fell from ~45% (Q2 2024) to ~15% (Q4 2025); UK acts hold 19% of Top-10 slots vs 28% of positions 26-50 |
| 💿 **Singles lead the top** | Singles are 54% of Top-10 slots and stay about twice as long per song as album tracks (53.8 vs 25.0 days) |
| 🤝 **UK collaborations last** | 23% of UK slots are collaborations (vs 7.5% international), e.g. *Prada*, *Sprinter* |
| 🔞 **Explicit is mainstream** | 32% of slots, 40% of the Top 10; but explicit songs have shorter chart lives (25.7 vs 38.3 days) |
| 🎄 **Seasonality** | Christmas / seasonal catalogue filled ~57% of December 2024 slots |

<p align="center">
  <img src="reports/figures/fig3_origin_trend.png" width="48%" alt="Domestic vs international mix over time">
  <img src="reports/figures/fig1_top_artists.png" width="48%" alt="Top artists by share of credits">
</p>
<p align="center">
  <img src="reports/figures/fig6_network.png" width="70%" alt="Artist collaboration network">
</p>

## 🧩 Dashboard features

| Tab | What you get |
|---|---|
| 📊 **Overview** | Domestic vs international mix, origin by rank, home countries, concentration & diversity trends |
| 👑 **Artists** | Top-10 artwork cards, leaderboard with album art, Lorenz curve, artist timelines |
| 🤝 **Collaboration** | Solo vs collab, collaboration by rank, interactive network, strongest partnerships |
| 🔞 **Explicit** | Explicit vs clean by rank / position / time, profile tables, seasonality note |
| 💿 **Album & Release** | Single / album / compilation, album-size profile, trends |
| ⏱️ **Duration** | Distribution, buckets, duration vs popularity |
| 🎵 **Songs** | **Time machine** (Top 10 with artwork on any day), song longevity, daily churn |
| 🧊 **3D Explorer** | Rotatable 3D artist universe, song universe, month x rank surface and collaboration network |
| 📘 **Methodology** | KPI definitions, data-quality log, artist-country mapping |

**Also included:** 🔐 login page with hashed passwords and admin / viewer roles · sidebar filters (date range, artist, solo vs collaboration, album type, origin, explicit, rank cut-off) · 🎨 light theme with 3D hover effects · ⬇️ CSV export for admins.

## 📐 KPIs

| KPI | Definition |
|---|---|
| **Artist Concentration Index** | Herfindahl-Hirschman Index of artist shares x 10,000 (appearance = one artist credited on one slot) |
| **Unique Artist Count** | Distinct artists in the selection |
| **Collaboration Ratio** | Share of slots with 2+ credited artists |
| **Explicit Content Share** | Share of slots flagged explicit |
| **Single vs Album Ratio** | Single slots / (album + compilation slots) |
| **Content Variety Index** | Mean normalised Shannon entropy of artist, release format, explicitness, duration bucket and collaboration type |

## 🚀 Quick start

```bash
git clone {{GITHUB_URL}}.git
cd uk-top50-analysis
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Regenerate cleaned data, KPI JSON, tables and static figures (needs `matplotlib`), and run the tests:

```bash
pip install matplotlib pytest
python scripts/run_pipeline.py
python -m pytest -q
```

## 🔐 Login and user accounts

The app opens on a login page. With no configuration it runs in **demo mode** using the public demo account
`demo` / `atlantic123`. Because that password is in this repository, **set real users before sharing a deployed link**:

1. Create a hash for each user (password typed hidden, never stored):
   ```bash
   python scripts/make_password_hash.py --user priya --name "Priya Sharma" --role admin
   ```
2. Paste the printed block into `.streamlit/secrets.toml` (git-ignored) or, on Streamlit Community Cloud, into **App settings -> Secrets**. Format: `.streamlit/secrets.toml.example`.
3. Roles: `admin` can download filtered data, `viewer` is read-only.

Passwords are salted PBKDF2-SHA256 hashes; five wrong attempts lock the form for 60 seconds per browser session. This is a lightweight gate, not enterprise single sign-on.

## ☁️ Deploy on Streamlit Community Cloud

1. Push this folder to GitHub (`git init`, `git add .`, `git commit -m "UK Top 50 dashboard"`, `git remote add origin {{GITHUB_URL}}.git`, `git push -u origin main`).
2. Open <https://share.streamlit.io>, sign in with GitHub and click **New app**.
3. Select the repository, branch `main`, main file `app.py`, then **Deploy**.
4. Add your user accounts under **Settings -> Secrets** (see above).
5. Album artwork is loaded from the image URLs in the data, so the app needs internet access.

## 🗂️ Repository layout

```
app.py                          Streamlit dashboard (login gate + 9 tabs)
src/auth.py                     login page, password hashing, roles
src/data_cleaning.py            validation, artist parsing, origin mapping
src/kpis.py                     all metrics and KPIs
src/charts.py                   2D Plotly figures
src/charts3d.py                 3D figures (Scatter3d / Surface)
src/filters.py                  sidebar filter logic
scripts/run_pipeline.py         cleaned data, tables, figures, KPI JSON
scripts/make_password_hash.py   create hashes for user accounts
tests/                          unit tests (cleaning, KPIs, filters, auth, 3D helpers)
data/raw/                       source CSV
data/reference/artist_country.csv   artist -> home country mapping (EDITABLE)
reports/                        research paper, executive summary (md + docx), figures, tables
docs/PROJECT_PHASES.md          11-phase project tracker
```

## 🧪 Method in brief

* **Validation:** dates parsed, one duplicate snapshot (1 Mar 2025) resolved, 4 missing days logged, popularity = 0 treated as missing.
* **Artists:** collaborations split on ` & `; five acts with `&` / `,` in their name are protected; spelling variants merged.
* **Origin (domestic vs international):** manual artist-to-country table (356 artists; 31 unknown, 13 medium confidence). Please verify `data/reference/artist_country.csv` - correcting it updates every origin figure.
* Full details, figures and recommendations: [`reports/research_paper.md`](reports/research_paper.md) and [`reports/executive_summary.md`](reports/executive_summary.md).

## ⚠️ Limitations

* The dataset is UK-only, so differences between the UK and US markets are **not** tested.
* No stream counts: playlist position and a 0-100 popularity score are proxies.
* Collaborations are detected from the artist field only; one December and 18 months of data make trends indicative.

## 👤 Author

**{{Abhinav Tripathi}}**
**{{ BBD University, Lucknow}}**
[![GitHub](https://img.shields.io/badge/GitHub-Profile-181717?logo=github)]({{GITHUB_URL}})
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?logo=linkedin&logoColor=white)]({{LINKEDIN_URL}})
[![Live App](https://img.shields.io/badge/Streamlit-Live%20Demo-FF4B4B?logo=streamlit&logoColor=white)]({{STREAMLIT_URL}})

*If this project helped you, consider giving the repository a ⭐.*
#   u k - t o p 5 0 - a n a l y s i s - d a s h b o a r d  
 