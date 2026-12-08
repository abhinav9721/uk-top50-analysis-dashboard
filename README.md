# 🎧 UK Top 50 Playlist Intelligence

### Market Structure, Artist Diversity & Content Localisation Analysis

An interactive music analytics project exploring the UK Top 50 playlist through market structure, artist dominance, collaboration patterns, content characteristics and geographical representation.

**Developed by:** Abhinav Tripathi  
**Institution:** Babu Banarasi Das (BBD) University, Lucknow  
**Project Focus:** Data Analytics | Music Industry Intelligence | Business Insights  
**Prepared for:** Atlantic Recording Corporation

---

## 🚀 Project Overview

The UK music market is one of the most influential music markets in the world, with a unique combination of domestic talent and international artists.

This project analyses daily snapshots of the UK Top 50 playlist to understand how artists, songs and different types of music content perform over time.

Using Python, data analytics, statistical techniques and interactive visualisations, the project transforms raw playlist data into meaningful business insights.

The analysis focuses on questions such as:

- Which artists dominate the UK Top 50 playlist?
- How concentrated or diverse is the music market?
- What proportion of the chart is occupied by UK and international artists?
- How do solo performances compare with collaborations?
- What is the relationship between explicit content and chart performance?
- How do singles and album tracks differ in chart presence?
- Which songs and artists maintain their positions for longer periods?

The final solution includes a reproducible data analysis pipeline, an interactive Streamlit dashboard, a research paper and an executive summary.

---

## 📊 Dataset Overview

The project uses the UK Top 50 playlist dataset containing daily chart snapshots.

| Dataset Information | Details |
|---|---|
| Total Raw Records | 27,800 |
| Cleaned Playlist Records | 27,750 |
| Unique Songs | 838 |
| Unique Artists | 356 |
| Daily Snapshots | 555 |
| Data Start Date | 18 May 2024 |
| Data End Date | 27 November 2025 |
| Total Dataset Columns | 10 |

**Dataset attributes include:**

`date`, `position`, `song`, `artist`, `popularity`, `duration_ms`, `album_type`, `total_tracks`, `is_explicit`, `album_cover_url`.

---

## 🔍 Key Business Findings

The analysis identifies several important patterns in the UK music market.

| Area | Key Finding |
|---|---|
| Artist Diversity | 356 unique artists appear across the analysed period. |
| Market Concentration | Period-level Artist HHI is approximately 116. |
| Artist Dominance | Taylor Swift accounts for approximately 6.1% of artist credits. |
| UK Representation | Domestic artist share shows a declining trend during the analysed period. |
| Collaboration | Approximately 17.7% of playlist slots feature collaborations. |
| Explicit Content | Around 32% of playlist slots contain explicit content. |
| Release Format | Singles account for approximately 54% of Top 10 playlist slots. |
| Seasonality | Christmas and seasonal catalogue occupies a significant share of December 2024 playlist slots. |

*Note: These findings are based on the analysed dataset and the methodology documented in the research paper.*

---

## 📈 Dashboard Features

The project provides an interactive Streamlit dashboard with dedicated analytical sections.

| Dashboard Section | Features |
|---|---|
| Overview | Market overview, artist distribution, domestic and international representation. |
| Artists | Top artists, artist leaderboard, concentration analysis and artist timelines. |
| Collaboration | Solo vs collaboration comparison, collaboration trends and artist network. |
| Explicit Content | Explicit vs clean content distribution and chart-position analysis. |
| Album & Release | Single, album and compilation analysis. |
| Duration | Track duration distribution and popularity comparison. |
| Songs | Daily Top 10 time machine, song longevity and chart movement. |
| 3D Explorer | Interactive 3D artist and song visualisations. |
| Methodology | KPI definitions, data quality information and artist-country mapping. |

### Interactive Dashboard Capabilities

- Date range filtering
- Artist selection
- Solo and collaboration filtering
- Album type filtering
- Domestic and international filtering
- Explicit and clean content filtering
- Chart rank filtering
- Interactive charts and visualisations
- CSV export for authorised administrators

---

## 📐 Key Performance Indicators (KPIs)

The project uses analytical KPIs to measure artist diversity, content distribution and market structure.

| KPI | Description |
|---|---|
| Artist Concentration Index | Measures the concentration of artist appearances using the Herfindahl-Hirschman Index (HHI). |
| Unique Artist Count | Measures the number of distinct artists in the selected dataset. |
| Collaboration Ratio | Measures the percentage of playlist slots containing multiple credited artists. |
| Explicit Content Share | Measures the proportion of playlist slots marked as explicit. |
| Single vs Album Ratio | Compares single releases with album and compilation tracks. |
| Content Variety Index | Measures content diversity using normalised Shannon entropy across selected characteristics. |

These KPIs help understand the balance between popular artists, emerging talent and different content formats.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical computations |
| Matplotlib | Static data visualisations |
| Plotly | Interactive charts and 3D visualisations |
| Streamlit | Interactive dashboard development |
| NetworkX | Artist collaboration network analysis |
| SQLite | Local data storage and related application functionality |
| Pytest | Automated testing |
| Git & GitHub | Version control and project hosting |

---

## ⚙️ Project Workflow

The project follows a structured data analytics workflow.

1. **Data Collection:** Load the UK Top 50 playlist dataset.
2. **Data Validation:** Identify missing values, duplicates and inconsistent records.
3. **Data Cleaning:** Standardise dates, artist names and data formats.
4. **Exploratory Data Analysis:** Understand playlist patterns and distributions.
5. **Artist Analysis:** Measure artist dominance and diversity.
6. **Collaboration Analysis:** Identify solo and multi-artist performances.
7. **Content Analysis:** Examine explicit content, album types and track duration.
8. **KPI Calculation:** Generate important market performance indicators.
9. **Visualisation:** Build interactive charts and analytical views.
10. **Dashboard Development:** Integrate analytical outputs into Streamlit.
11. **Reporting:** Prepare research findings and executive recommendations.

---

## 📁 Project Structure

```text
uk-top50-analysis-dashboard/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   ├── auth.py
│   ├── config.py
│   ├── data_cleaning.py
│   ├── kpis.py
│   ├── charts.py
│   ├── charts3d.py
│   └── filters.py
│
├── scripts/
│   ├── run_pipeline.py
│   └── make_password_hash.py
│
├── data/
│   ├── raw/
│   └── reference/
│       └── artist_country.csv
│
├── reports/
│   ├── research_paper.md
│   ├── executive_summary.md
│   ├── figures/
│   └── tables/
│
├── tests/
│
├── docs/
│   └── PROJECT_PHASES.md
│
└── .streamlit/
    └── config.toml
```

---

## 💻 Installation & Local Setup

Follow these steps to run the project on your local machine.

### 1. Clone the repository

```bash
git clone https://github.com/abhinav9721/uk-top50-analysis-dashboard.git
```

### 2. Open the project directory

```bash
cd uk-top50-analysis-dashboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Run the data analysis pipeline

```bash
python scripts/run_pipeline.py
```

### 7. Run automated tests

```bash
python -m pytest -q
```

### 8. Launch the Streamlit dashboard

```bash
streamlit run app.py
```

The dashboard will normally open at:

`http://localhost:8501`

---

## ☁️ Streamlit Cloud Deployment

The dashboard can be deployed using Streamlit Community Cloud.

1. Upload the complete project repository to GitHub.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Sign in using your GitHub account.
4. Select **Create App**.
5. Choose the repository `uk-top50-analysis-dashboard`.
6. Select the `main` branch.
7. Set the main file path to `app.py`.
8. Click **Deploy**.

After successful deployment, the dashboard will be accessible through its public Streamlit URL.

---

## 🔐 Authentication & Security

The dashboard includes a lightweight login system with administrator and viewer roles.

- Passwords are stored as salted PBKDF2-SHA256 hashes.
- Administrator users can access authorised CSV export functionality.
- Viewer users have read-only dashboard access.
- Failed login attempts are temporarily restricted.
- Sensitive configuration and user credentials should be stored in Streamlit Secrets.

**Important:** The repository's demo credentials are intended only for testing. Configure private user credentials before sharing a deployed application. Never upload `.streamlit/secrets.toml` or real passwords to GitHub.

---

## 📚 Research & Documentation

The project also includes supporting documentation:

- **Research Paper:** Detailed explanation of the analytical approach, methodology, findings and limitations.
- **Executive Summary:** Important findings and business insights in a concise format.
- **Data Quality Report:** Information about missing dates, duplicate records and cleaning decisions.
- **Project Phase Tracker:** Development progress and implementation details.
- **Visualisation Reports:** Static charts and analytical figures generated through the pipeline.

---

## ⚠️ Limitations

- The analysis is based on UK playlist data only; direct comparison with the US market is not established.
- Streaming counts are not available, so playlist positions and popularity scores are used as performance indicators.
- Artist-country classification depends on a manually maintained reference mapping.
- Collaboration detection depends on the credited artist field.
- The analysed period is limited to the available dataset.

These limitations are considered when interpreting the findings.

---

## 🎯 Project Outcomes

This project demonstrates how data analytics can be applied to music industry data to generate meaningful insights.

The final outcome is a reproducible analytical solution that combines:

- Data cleaning and preprocessing
- Exploratory data analysis
- Statistical KPI development
- Artist and collaboration analysis
- Interactive data visualisation
- Streamlit dashboard development
- Research documentation and business reporting

---

## 👨‍💻 Author

**Abhinav Tripathi**

B.Tech – Computer Science & Engineering (Artificial Intelligence)  
Babu Banarasi Das (BBD) University, Lucknow

**Areas of Interest:** Data Analytics | Data Science | Machine Learning | Python | Business Intelligence

- GitHub: [abhinav9721](https://github.com/abhinav9721)
- Project Repository: [UK Top 50 Analysis Dashboard](https://github.com/abhinav9721/uk-top50-analysis-dashboard)
- LinkedIn: [https://www.linkedin.com/in/abhinav-tripathi97?utm_source=share_via&utm_content=profile&utm_medium=member_android]
- Live Dashboard: [https://uk-top50-analysis-dashboard-nedomnhdesasavmzytphka.streamlit.app/]

---

⭐ If you find this project interesting, consider giving the repository a star!

**Thank you for visiting this project.**
