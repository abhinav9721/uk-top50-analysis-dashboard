"""UK Top 50 Playlist - Market Structure, Artist Diversity & Content Localisation.

Streamlit dashboard for Atlantic Recording Corporation (management view).
Run locally:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import auth, charts, charts3d, config, kpis as K
from src.data_cleaning import load_clean_data
from src.filters import apply_filters

st.set_page_config(
    page_title="UK Top 50 | Market Structure Dashboard",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- #
# login gate - nothing below runs until the user has signed in
# --------------------------------------------------------------------------- #
current_user = auth.require_login()
if current_user is None:
    st.stop()

# --------------------------------------------------------------------------- #
# styling (light theme)
# --------------------------------------------------------------------------- #
st.markdown(
    f"""
<style>
.block-container {{ padding-top: 1.4rem; max-width: 1280px; }}
.hero {{ background: linear-gradient(120deg, {config.NAVY} 0%, #2C4170 100%); color: #fff;
        padding: 22px 28px; border-radius: 16px; margin-bottom: 18px; }}
.hero h1 {{ color:#fff; font-size: 1.7rem; margin: 0 0 4px 0; }}
.hero p {{ color:#D7DEEE; margin:0; font-size: .95rem; }}
.kpi {{ background:#fff; border:1px solid #E6E9F0; border-left:5px solid {config.CORAL};
        border-radius:12px; padding:14px 16px; height:118px; box-shadow:0 1px 3px rgba(27,42,73,.06); }}
.kpi .label {{ font-size:.74rem; text-transform:uppercase; letter-spacing:.05em; color:{config.SLATE}; font-weight:600; }}
.kpi .value {{ font-size:1.75rem; font-weight:700; color:{config.NAVY}; line-height:1.25; }}
.kpi .sub {{ font-size:.76rem; color:{config.SLATE}; }}
.insight {{ background:#FFF6F1; border:1px solid #FAD9CB; border-radius:12px; padding:12px 16px; margin:8px 0 14px 0;
           color:{config.NAVY}; font-size:.95rem; }}
.artist-card {{ text-align:center; font-size:.85rem; line-height:1.25; }}
.artist-card b {{ color:{config.NAVY}; }}
.kpi, .insight {{ transition: transform .28s ease, box-shadow .28s ease; transform-style: preserve-3d; }}
.kpi:hover {{ transform: perspective(700px) rotateX(7deg) rotateY(-7deg) translateY(-5px) scale(1.03);
             box-shadow: 14px 20px 32px rgba(27,42,73,.22); border-left-color:{config.GOLD}; }}
.hero {{ position:relative; overflow:hidden; box-shadow: 0 14px 30px rgba(27,42,73,.25); }}
.hero::after {{ content:""; position:absolute; right:-40px; top:-30px; width:190px; height:190px; border-radius:50%;
               background: radial-gradient(circle, {config.CORAL} 0 12%, #0c0c0c 13% 16%, transparent 17%),
                           repeating-radial-gradient(circle, #151515 0 2px, #262626 3px 4px);
               transform: perspective(500px) rotateX(58deg); animation: heroSpin 8s linear infinite; opacity:.9; }}
@keyframes heroSpin {{ from {{ transform: perspective(500px) rotateX(58deg) rotateZ(0deg);}} to {{ transform: perspective(500px) rotateX(58deg) rotateZ(360deg);}} }}
[data-testid="stImage"] img {{ border-radius: 12px; box-shadow: 0 6px 14px rgba(0,0,0,.18);
        transition: transform .3s ease, box-shadow .3s ease; }}
[data-testid="stImage"] img:hover {{ transform: perspective(600px) rotateY(-14deg) rotateX(4deg) scale(1.07);
        box-shadow: 16px 18px 28px rgba(0,0,0,.32); z-index: 5; position: relative; }}
button[data-baseweb="tab"] {{ transition: transform .2s ease; }}
button[data-baseweb="tab"]:hover {{ transform: translateY(-2px); }}
.rank-pill {{ display:inline-block; background:{config.NAVY}; color:#fff; border-radius:20px; padding:0 9px;
             font-size:.72rem; margin-bottom:4px; }}
</style>
""",
    unsafe_allow_html=True,
)


def plot(fig) -> None:
    st.plotly_chart(fig, use_container_width=True)


def kpi_card(col, label: str, value: str, sub: str = "") -> None:
    col.markdown(
        f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div>'
        f'<div class="sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def insight(text: str) -> None:
    st.markdown(f'<div class="insight">💡 {text}</div>', unsafe_allow_html=True)


def pct(x: float, d: int = 1) -> str:
    return "n/a" if pd.isna(x) else f"{x * 100:.{d}f}%"


# --------------------------------------------------------------------------- #
# data
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner="Loading and cleaning data ...")
def get_data():
    df, report = load_clean_data()
    return df, report


df_all, quality = get_data()

# --------------------------------------------------------------------------- #
# sidebar filters
# --------------------------------------------------------------------------- #
auth.sidebar_account(current_user)
st.sidebar.title("🎛️ Filters")
dmin, dmax = df_all["date"].min().date(), df_all["date"].max().date()
date_sel = st.sidebar.date_input("Date range", value=(dmin, dmax), min_value=dmin, max_value=dmax)
if isinstance(date_sel, (list, tuple)) and len(date_sel) == 2:
    date_range = date_sel
else:
    date_range = (dmin, dmax)  # user is mid-selection

lb_all = K.artist_leaderboard(df_all)
artist_options = lb_all["artist"].tolist()
artist_sel = st.sidebar.multiselect("Artist (matches any credited artist)", artist_options, placeholder="All artists")
collab_sel = st.sidebar.radio("Solo vs collaboration", ["All", "Solo", "Collaboration"], horizontal=True)
album_sel = st.sidebar.multiselect(
    "Album type", ["Single", "Album", "Compilation"], default=["Single", "Album", "Compilation"]
)
origin_sel = st.sidebar.multiselect(
    "Artist origin",
    ["Domestic (UK)", "International", "Mixed (UK x Intl)", "Unclassified"],
    default=["Domestic (UK)", "International", "Mixed (UK x Intl)", "Unclassified"],
)
explicit_sel = st.sidebar.radio("Content", ["All", "Explicit", "Clean"], horizontal=True)
rank_sel = st.sidebar.select_slider("Rank cut-off", options=[10, 25, 50], value=50, format_func=lambda x: f"Top {x}")

df = apply_filters(
    df_all,
    date_range=date_range,
    artists=artist_sel,
    collab_mode=collab_sel,
    album_types=album_sel,
    origins=origin_sel,
    explicit_mode=explicit_sel,
    max_rank=rank_sel,
)

st.sidebar.markdown("---")
st.sidebar.caption(f"**{len(df):,}** playlist slots selected of {len(df_all):,}")
if not df.empty:
    if current_user["role"] == "admin":
        st.sidebar.download_button(
            "⬇️ Download filtered data (CSV)",
            df.drop(columns=["artists", "artist_countries"]).to_csv(index=False).encode("utf-8"),
            file_name="uk_top50_filtered.csv",
            mime="text/csv",
        )
    else:
        st.sidebar.caption("🔒 Data download is available to admin accounts.")

# --------------------------------------------------------------------------- #
# header
# --------------------------------------------------------------------------- #
st.markdown(
    """
<div class="hero">
  <h1>🎧 UK Top 50 Playlist - Market Structure & Localisation</h1>
  <p>Artist dominance, domestic vs international mix, collaborations, explicit content, release format and track length
  - built for Atlantic Recording Corporation management.</p>
</div>
""",
    unsafe_allow_html=True,
)

if df.empty:
    st.warning("No playlist slots match the current filters. Widen the filters in the sidebar.")
    st.stop()

k = K.compute_kpis(df)

# --------------------------------------------------------------------------- #
# KPI row
# --------------------------------------------------------------------------- #
c = st.columns(6)
kpi_card(c[0], "Artist Concentration (HHI)", f"{k['artist_concentration_index']:,.0f}",
         f"Top artist: {k['top_artist']} ({pct(k['cr1'])})")
kpi_card(c[1], "Unique Artists", f"{k['unique_artist_count']:,}",
         f"{k['avg_unique_artists_per_day']:.1f} per day on average")
kpi_card(c[2], "Collaboration Ratio", pct(k["collaboration_ratio"]), f"{k['collab_avg_artists_per_collab']:.1f} artists per collab")
kpi_card(c[3], "Explicit Content Share", pct(k["explicit_content_share"]), "of playlist slots")
kpi_card(c[4], "Single : Album Ratio", f"{k['single_vs_album_ratio']:.2f}", f"singles are {pct(k['fmt_single_share_slots'], 0)} of slots")
kpi_card(c[5], "Content Variety Index", f"{k['content_variety_index']:.2f}", "0 = uniform, 1 = max variety")

st.write("")
tabs = st.tabs(
    ["📊 Overview", "👑 Artists", "🤝 Collaboration", "🔞 Explicit", "💿 Album & Release", "⏱️ Duration", "🎵 Songs", "🧊 3D Explorer", "📘 Methodology"]
)

# ======================================================================== #
# Overview
# ======================================================================== #
with tabs[0]:
    st.subheader("Is the UK chart a domestic or an international market?")
    cov = k["origin_classified_coverage"]
    insight(
        f"UK artists hold **{pct(k['origin_domestic_share'])}** of classified slots, international artists "
        f"**{pct(k['origin_international_share'])}** and UK x international collaborations **{pct(k['origin_mixed_share'])}** "
        f"(origin known for {pct(cov, 0)} of slots). The Top-5 artists take **{pct(k['cr5'])}** of all artist credits; "
        f"on an average day {k['avg_unique_artists_per_day']:.0f} different artists share the 50 places."
    )
    a, b = st.columns(2)
    with a:
        plot(charts.origin_donut(df))
    with b:
        plot(charts.origin_trend(df))
    a, b = st.columns(2)
    with a:
        plot(charts.origin_by_rank(df))
    with b:
        plot(charts.country_bar(df))
    st.markdown("**Origin profile - how do UK and international slots differ?**")
    st.dataframe(K.origin_profile(df), hide_index=True, use_container_width=True)
    a, b = st.columns(2)
    with a:
        plot(charts.concentration_trend(df))
    with b:
        plot(charts.unique_artists_trend(df))

# ======================================================================== #
# Artists
# ======================================================================== #
with tabs[1]:
    lb = K.artist_leaderboard(df)
    st.subheader("Artist dominance leaderboard")
    insight(
        f"**{lb.loc[0, 'artist']}** leads with **{lb.loc[0, 'share_pct']:.1f}%** of all artist credits. "
        f"The Top-10 artists hold **{pct(k['cr10'])}**; inequality across artists (Gini) is **{k['gini']:.2f}**. "
        f"Period HHI = {k['artist_concentration_index']:,.0f}; average daily HHI = {k['avg_daily_hhi']:,.0f} "
        f"(a perfectly even 50-artist day would be 200)."
    )
    top = lb.head(10)
    for row_start in (0, 5):
        cols = st.columns(5)
        for col, (i, r) in zip(cols, top.iloc[row_start : row_start + 5].iterrows()):
            with col:
                if isinstance(r["artwork"], str) and r["artwork"].startswith("http"):
                    st.image(r["artwork"])
                st.markdown(
                    f'<div class="artist-card"><span class="rank-pill">#{i + 1}</span><br><b>{r["artist"]}</b><br>'
                    f'{int(r["appearances"]):,} slots - {r["share_pct"]:.1f}%<br>{int(r["days_on_chart"])} days - {r["country"]}</div>',
                    unsafe_allow_html=True,
                )
    st.write("")
    a, b = st.columns([3, 2])
    with a:
        plot(charts.artist_bar(lb, top_n=15))
    with b:
        plot(charts.lorenz_chart(df))
    st.markdown("**Full leaderboard**")
    show = lb[["artwork", "artist", "country", "appearances", "share_pct", "cumulative_share_pct", "days_on_chart",
               "unique_songs", "best_position", "avg_position", "top10_appearances", "collab_share"]].copy()
    show["collab_share"] = show["collab_share"] * 100
    st.dataframe(
        show.head(100),
        hide_index=True,
        use_container_width=True,
        height=420,
        column_config={
            "artwork": st.column_config.ImageColumn("Artwork", width="small"),
            "artist": "Artist",
            "country": "Home",
            "appearances": st.column_config.NumberColumn("Slots", format="%d"),
            "share_pct": st.column_config.NumberColumn("Share %", format="%.2f"),
            "cumulative_share_pct": st.column_config.NumberColumn("Cum. share %", format="%.1f"),
            "days_on_chart": "Days",
            "unique_songs": "Songs",
            "best_position": "Best pos.",
            "avg_position": "Avg pos.",
            "top10_appearances": "Top-10 slots",
            "collab_share": st.column_config.NumberColumn("Collab %", format="%.0f"),
        },
    )
    st.markdown("**Compare artists over time**")
    default_artists = lb["artist"].head(4).tolist()
    pick = st.multiselect("Artists", lb["artist"].tolist(), default=default_artists, key="timeline_pick")
    if pick:
        plot(charts.artist_timeline(df, pick))

# ======================================================================== #
# Collaboration
# ======================================================================== #
with tabs[2]:
    st.subheader("Collaboration structure")
    cm = K.collaboration_metrics(df)
    cr = K.collab_by_rank_group(df).set_index("rank_group")["collab_ratio"]
    insight(
        f"**{pct(cm['collab_ratio_slots'])}** of slots are collaborations (**{pct(cm['collab_ratio_songs'])}** of distinct songs). "
        f"Collaboration share is {pct(cr.get('Top 10', float('nan')))} in the Top 10 versus "
        f"{pct(cr.get('26-50', float('nan')))} in positions 26-50. Average credited artists per track: {cm['avg_artists_per_slot']:.2f}."
    )
    m = st.columns(4)
    kpi_card(m[0], "Collab ratio (slots)", pct(cm["collab_ratio_slots"]))
    kpi_card(m[1], "Collab ratio (songs)", pct(cm["collab_ratio_songs"]))
    kpi_card(m[2], "Avg artists / track", f"{cm['avg_artists_per_slot']:.2f}")
    kpi_card(m[3], "Max artists on a track", f"{cm['max_artists_on_track']}")
    st.write("")
    a, b = st.columns(2)
    with a:
        plot(charts.collab_rank_chart(df))
    with b:
        plot(charts.collab_size_chart(df))
    plot(charts.collab_trend(df))

    st.markdown("### Artist collaboration network")
    ns = K.network_stats(df)
    if ns["nodes"]:
        hubs = ", ".join(f"{n} ({d})" for n, d in ns["hubs"][:5])
        st.caption(
            f"{ns['nodes']} artists, {ns['edges']} collaboration links, {ns['components']} separate clusters "
            f"(largest = {ns['largest_component']} artists). Most connected: {hubs}."
        )
    n1, n2 = st.columns(2)
    min_songs = n1.slider("Minimum shared songs per link", 1, 5, 1)
    max_nodes = n2.slider("Maximum artists drawn", 20, 120, 60, step=10)
    plot(charts.collab_network(df, min_songs=min_songs, max_nodes=max_nodes))
    st.markdown("**Strongest partnerships**")
    edges = K.collab_edges(df).head(25).rename(
        columns={"source": "Artist A", "target": "Artist B", "songs": "Shared songs", "days": "Slot-days"}
    )
    st.dataframe(edges, hide_index=True, use_container_width=True)

# ======================================================================== #
# Explicit
# ======================================================================== #
with tabs[3]:
    st.subheader("Explicit vs clean content")
    er = K.explicit_by_rank_group(df).set_index("rank_group")["explicit_share"]
    insight(
        f"**{pct(k['explicit_content_share'])}** of slots are explicit (**{pct(k['expl_explicit_share_songs'])}** of distinct songs). "
        f"Explicit share is {pct(er.get('Top 10', float('nan')))} in the Top 10, {pct(er.get('11-25', float('nan')))} in positions 11-25 "
        f"and {pct(er.get('26-50', float('nan')))} in positions 26-50."
    )
    a, b = st.columns(2)
    with a:
        plot(charts.explicit_donut(df))
    with b:
        plot(charts.explicit_rank_chart(df))
    plot(charts.explicit_position_chart(df))
    plot(charts.explicit_trend(df))
    st.markdown("**Explicit vs clean profile**")
    st.dataframe(K.explicit_vs_clean_profile(df), hide_index=True, use_container_width=True)
    st.markdown("**Explicit share by origin**")
    st.dataframe(K.origin_profile(df)[["origin", "slots", "explicit_share"]], hide_index=True, use_container_width=True)
    st.caption(
        "Seasonality warning: in this dataset December 2024 explicit share is about 15% versus 26-44% in other months, because "
        "Christmas catalogue fills more than half of the slots. Avoid judging explicit performance from December alone."
    )
    st.info(
        "Cultural-sensitivity note: UK radio and retail apply 'clean version' rules (e.g. daytime airplay, supermarket and "
        "kids' playlists). A high explicit share is therefore a streaming-led behaviour; clean edits remain important for "
        "radio plugging and brand-safe campaigns."
    )

# ======================================================================== #
# Album & release
# ======================================================================== #
with tabs[4]:
    st.subheader("Album structure and release strategy")
    stay = "singles stay on the playlist longer per song" if k["fmt_single_share_slots"] > k["fmt_single_share_songs"] else "album tracks stay on the playlist longer per song"
    insight(
        f"Singles take **{pct(k['fmt_single_share_slots'])}** of slots but **{pct(k['fmt_single_share_songs'])}** of distinct songs, "
        f"so {stay}. Single : album slot ratio = **{k['single_vs_album_ratio']:.2f}**. "
        f"Median parent-release size is {k['fmt_median_album_size']:.0f} tracks."
    )
    a, b = st.columns(2)
    with a:
        plot(charts.format_donut(df))
    with b:
        plot(charts.format_rank_chart(df))
    plot(charts.format_trend(df))
    plot(charts.album_size_chart(df))
    st.markdown("**Album-size profile**")
    st.dataframe(K.size_bucket_profile(df), hide_index=True, use_container_width=True)
    n_ep = int(df["is_ep_style_single"].sum())
    st.caption(
        f"{n_ep:,} slots are labelled 'single' by the source although the parent release has more than one track "
        "(EP-style or deluxe singles); they are kept as 'single' to respect the source label."
    )

# ======================================================================== #
# Duration
# ======================================================================== #
with tabs[5]:
    st.subheader("Track duration and format")
    insight(
        f"Average track length is **{k['dur_mean_min']:.2f} min** (median {k['dur_median_min']:.2f}). Short-form tracks "
        f"(< 2:30) are **{pct(k['dur_short_form_share'])}** of slots; extended tracks (> 4:30) only **{pct(k['dur_long_form_share'])}**."
    )
    a, b = st.columns(2)
    with a:
        plot(charts.duration_hist(df))
    with b:
        plot(charts.duration_bucket_chart(df))
    a, b = st.columns(2)
    with a:
        plot(charts.duration_popularity_heatmap(df))
    with b:
        plot(charts.duration_trend(df))
    plot(charts.duration_position_scatter(df))
    st.markdown("**Duration bucket profile**")
    st.dataframe(K.duration_bucket_profile(df), hide_index=True, use_container_width=True)

# ======================================================================== #
# Songs
# ======================================================================== #
with tabs[6]:
    st.subheader("🎞️ Time machine - the Top 10 on any day")
    avail = sorted(df_all["date"].dt.date.unique())
    chosen = st.slider("Pick a day", min_value=avail[0], max_value=avail[-1], value=avail[-1], format="DD MMM YYYY", key="tm_day")
    earlier = [d for d in avail if d <= chosen]
    day = earlier[-1] if earlier else avail[0]
    if day != chosen:
        st.caption(f"No snapshot for {chosen:%d %b %Y} in the data - showing the previous available day, {day:%d %b %Y}.")
    snap = df_all[df_all["date"].dt.date == day].sort_values("position").head(10)
    for row_start in (0, 5):
        cols = st.columns(5)
        for col, (_, r) in zip(cols, snap.iloc[row_start : row_start + 5].iterrows()):
            with col:
                if isinstance(r["album_cover_url"], str) and r["album_cover_url"].startswith("http"):
                    st.image(r["album_cover_url"])
                st.markdown(
                    f'<div class="artist-card"><span class="rank-pill">#{int(r["position"])}</span><br><b>{r["song"]}</b><br>'
                    f'{r["artist"]}<br>{r["explicit_label"]} - {r["format"]}</div>',
                    unsafe_allow_html=True,
                )
    st.write("")
    st.subheader("Song longevity")
    ch = K.daily_churn(df)
    if not ch.empty:
        insight(
            f"On an average day only **{pct(ch['new_entry_share'].mean())}** of the Top 50 (about "
            f"{ch['new_entry_share'].mean() * 50:.0f} songs) were not in yesterday's list - the UK chart moves slowly from day to day."
        )
    lg = K.song_longevity(df).head(50)
    st.dataframe(
        lg[["artwork", "song", "artist", "days_on_chart", "best_position", "avg_position", "album_type", "is_explicit", "first_seen"]],
        hide_index=True,
        use_container_width=True,
        height=520,
        column_config={
            "artwork": st.column_config.ImageColumn("Artwork", width="small"),
            "days_on_chart": "Days on chart",
            "best_position": "Best pos.",
            "avg_position": "Avg pos.",
            "album_type": "Type",
            "is_explicit": "Explicit",
            "first_seen": st.column_config.DateColumn("First seen"),
        },
    )

# ======================================================================== #
# 3D explorer
# ======================================================================== #
with tabs[7]:
    st.subheader("🧊 3D explorer")
    st.caption("Drag to rotate, scroll to zoom, hover for details, press ▶ Rotate for an automatic orbit. All views follow the sidebar filters.")
    view = st.radio(
        "View",
        ["Artist universe", "Song universe", "Month x rank surface", "Collaboration network"],
        horizontal=True,
        key="view3d",
    )
    if view == "Artist universe":
        st.markdown("**How to read:** left = better average position, higher = more days on the chart, deeper = more distinct songs, bigger bubble = more playlist slots.")
        top_n = st.slider("Artists shown", 20, 100, 60, step=10, key="n_artist3d")
        plot(charts3d.artist_universe(df, top_n=top_n))
    elif view == "Song universe":
        st.markdown("**How to read:** each point is a song. Horizontal = length, depth = popularity score, height = days on the chart; diamonds are explicit, bigger points sit higher on average.")
        plot(charts3d.song_universe(df))
    elif view == "Month x rank surface":
        metric = st.selectbox("Surface shows", K.MATRIX_METRICS, key="metric3d")
        st.markdown("**How to read:** the surface height is the share of slots with the chosen property, for each month (one axis) and each block of five chart positions (other axis).")
        plot(charts3d.time_rank_surface(df, metric))
    else:
        c1, c2 = st.columns(2)
        ms3 = c1.slider("Minimum shared songs per link", 1, 5, 1, key="ms3d")
        mn3 = c2.slider("Maximum artists drawn", 20, 120, 80, step=10, key="mn3d")
        plot(charts3d.collab_network_3d(df, min_songs=ms3, max_nodes=mn3))

# ======================================================================== #
# Methodology
# ======================================================================== #
with tabs[8]:
    st.subheader("KPI definitions")
    st.markdown(
        """
| KPI | Definition |
|---|---|
| **Artist Concentration Index** | Herfindahl-Hirschman Index of artist shares x 10,000. An *appearance* is one artist credited on one playlist slot (collaborations credit every artist). 0 = spread evenly, 10,000 = one artist. |
| **Unique Artist Count** | Distinct artists in the selection (after splitting collaborations on " & "). |
| **Collaboration Ratio** | Share of playlist slots with 2 or more credited artists. |
| **Explicit Content Share** | Share of playlist slots flagged explicit. |
| **Single vs Album Ratio** | Single slots divided by album + compilation slots. |
| **Content Variety Index** | Mean of normalised Shannon entropy (0-1) across artist, release format, explicitness, duration bucket and collaboration type. |
| **Top-5 / Top-10 share (CR5 / CR10)** | Combined share of the largest 5 / 10 artists. |
| **Diversity score** | Mean over days of unique artists / artist credits that day. |
        """
    )
    st.subheader("Data quality log")
    q = quality
    st.markdown(
        f"""
- Raw rows: **{q['raw_rows']:,}** -> clean rows: **{q['clean_rows']:,}** ({q['date_min']} to {q['date_max']}).
- Duplicate snapshot on **{', '.join(q['duplicate_snapshot_dates']) or 'none'}** (100 rows for one day): kept the latest snapshot; removed {q['duplicate_snapshot_rows_removed'] + q['exact_duplicate_rows_removed']} rows.
- Missing calendar days: **{len(q['missing_dates'])}** ({', '.join(q['missing_dates'])}).
- Popularity = 0 in **{q['popularity_zero_rows']}** rows treated as missing (API gap), excluded from popularity averages.
- 'Various Artists' compilations ({q['various_artists_rows']} rows) are kept as tracks but excluded from artist metrics.
- Acts whose names contain '&' or ',' are protected from splitting: {', '.join(config.PROTECTED_ACTS)}.
- Artist origin comes from `data/reference/artist_country.csv` (manual mapping, editable). Unknown origin -> 'Unclassified'.
        """
    )
    cmap = pd.read_csv(config.COUNTRY_CSV)
    st.caption(
        f"Country mapping: {len(cmap)} artists, {(cmap['country'] != 'Unknown').sum()} mapped "
        f"({(cmap['confidence'] == 'Medium').sum()} flagged medium confidence)."
    )
    with st.expander("View / check artist-country mapping"):
        st.dataframe(cmap, hide_index=True, use_container_width=True)
