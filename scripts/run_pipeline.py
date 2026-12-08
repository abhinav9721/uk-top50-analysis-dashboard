"""Run phases 2-8 end to end and write all derived artefacts.

    python scripts/run_pipeline.py

Outputs
-------
data/processed/uk_top50_clean.csv     cleaned slot-level data
reports/kpi_summary.json              headline KPIs + supporting numbers
reports/data_quality_report.md        what was found / fixed during validation
reports/tables/*.csv                  tables quoted in the research paper
reports/figures/*.png                 static figures for the paper (needs matplotlib)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from src import config, kpis as K
from src.data_cleaning import load_clean_data

TABLES = config.REPORTS_DIR / "tables"


def _jsonable(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (pd.Timestamp,)):
        return o.isoformat()
    raise TypeError(type(o))


def write_quality_report(rep: dict) -> None:
    lines = [
        "# Data quality report",
        "",
        f"* Raw rows: **{rep['raw_rows']:,}**; clean rows: **{rep['clean_rows']:,}**",
        f"* Coverage: {rep['date_min']} to {rep['date_max']} ({rep['days_expected']} calendar days, {rep['days_present']} present)",
        f"* Missing days: {', '.join(rep['missing_dates']) or 'none'}",
        f"* Duplicate snapshot dates: {', '.join(rep['duplicate_snapshot_dates']) or 'none'} "
        f"(removed {rep['duplicate_snapshot_rows_removed'] + rep['exact_duplicate_rows_removed']} rows, kept the latest snapshot)",
        f"* Days without exactly 50 entries after cleaning: {rep['days_not_50_entries']}",
        f"* Popularity = 0 (treated as missing): {rep['popularity_zero_rows']:,} rows",
        f"* 'Various Artists' rows (excluded from artist metrics): {rep['various_artists_rows']}",
        f"* Slots labelled 'single' whose parent release has >1 tracks: {rep['single_with_multiple_tracks_rows']:,}",
        f"* Unique songs (song + credited artist): {rep['unique_songs']:,}",
    ]
    (config.REPORTS_DIR / "data_quality_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def save_tables(df: pd.DataFrame) -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    K.artist_leaderboard(df).drop(columns=["artwork"]).head(30).to_csv(TABLES / "top_artists.csv", index=False)
    K.collab_by_rank_group(df).to_csv(TABLES / "collab_by_rank.csv", index=False)
    K.collab_edges(df).head(30).to_csv(TABLES / "top_partnerships.csv", index=False)
    K.explicit_by_rank_group(df).to_csv(TABLES / "explicit_by_rank.csv", index=False)
    K.explicit_vs_clean_profile(df).to_csv(TABLES / "explicit_profile.csv", index=False)
    K.size_bucket_profile(df).to_csv(TABLES / "album_size_profile.csv", index=False)
    K.duration_bucket_profile(df).to_csv(TABLES / "duration_profile.csv", index=False)
    K.origin_profile(df).to_csv(TABLES / "origin_profile.csv", index=False)
    K.country_breakdown(df).to_csv(TABLES / "country_breakdown.csv", index=False)
    K.origin_by_rank_group(df).to_csv(TABLES / "origin_by_rank.csv", index=False)
    K.format_by_rank_group(df).to_csv(TABLES / "format_by_rank.csv", index=False)
    K.song_longevity(df).drop(columns=["artwork"]).head(30).to_csv(TABLES / "song_longevity.csv", index=False)


def save_figures(df: pd.DataFrame) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import networkx as nx
    except ImportError:
        print("matplotlib not installed - skipping static figures")
        return

    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#C5CCD8", "axes.labelcolor": config.NAVY, "text.color": config.NAVY,
                         "xtick.color": config.NAVY, "ytick.color": config.NAVY})

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(config.FIGURES_DIR / name, dpi=160, facecolor="white")
        plt.close(fig)

    # 1 top artists
    lb = K.artist_leaderboard(df).head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.5, 5))
    colors = [config.NAVY if c == "UK" else config.CORAL for c in lb["country"]]
    ax.barh(lb["artist"], lb["share_pct"], color=colors)
    for y, v in enumerate(lb["share_pct"]):
        ax.text(v + 0.05, y, f"{v:.1f}%", va="center", fontsize=8)
    ax.set_xlabel("Share of all artist credits (%)")
    ax.set_title("Fig. 1  Top 15 artists (navy = UK, coral = international)", loc="left", fontsize=11)
    save(fig, "fig1_top_artists.png")

    # 2 lorenz
    lz = K.lorenz_curve(df)
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    ax.plot(lz["artist_pct"], lz["appearance_pct"], color=config.CORAL, lw=2.5, label="Actual")
    ax.plot([0, 1], [0, 1], "--", color=config.SLATE, label="Equality")
    ax.fill_between(lz["artist_pct"], lz["appearance_pct"], color=config.CORAL, alpha=0.1)
    ax.set_xlabel("Cumulative share of artists")
    ax.set_ylabel("Cumulative share of appearances")
    ax.set_title(f"Fig. 2  Lorenz curve (Gini = {K.gini(df):.2f})", loc="left", fontsize=11)
    ax.legend(frameon=False)
    save(fig, "fig2_lorenz.png")

    # 3 origin over time + donut
    t = K.origin_over_time(df).pivot(index="date", columns="origin", values="share").fillna(0)
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    order = [c for c in ["Domestic (UK)", "Mixed (UK x Intl)", "International"] if c in t]
    ax.stackplot(t.index, [t[c] for c in order], labels=order, colors=[config.ORIGIN_COLORS[c] for c in order], alpha=0.95)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Share of classified slots")
    ax.legend(loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.12))
    ax.set_title("Fig. 3  Domestic vs international mix, monthly", loc="left", fontsize=11)
    save(fig, "fig3_origin_trend.png")

    # 4 origin by rank group
    o = K.origin_by_rank_group(df).set_index("rank_group")
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    bottom = np.zeros(len(o))
    for c in [x for x in ["Domestic (UK)", "Mixed (UK x Intl)", "International"] if x in o]:
        ax.bar(o.index.astype(str), o[c], bottom=bottom, label=c, color=config.ORIGIN_COLORS[c])
        for i, v in enumerate(o[c]):
            ax.text(i, bottom[i] + v / 2, f"{v:.0%}", ha="center", va="center", color="white", fontsize=9)
        bottom += o[c].to_numpy()
    ax.set_ylabel("Share of slots")
    ax.legend(frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.1), fontsize=8)
    ax.set_title("Fig. 4  Origin mix by rank group", loc="left", fontsize=11)
    save(fig, "fig4_origin_by_rank.png")

    # 5 collab by rank
    c = K.collab_by_rank_group(df)
    fig, ax = plt.subplots(figsize=(5.2, 3.8))
    ax.bar(c["rank_group"], c["collab_ratio"], color=[config.NAVY] * (len(c) - 1) + [config.CORAL])
    for i, v in enumerate(c["collab_ratio"]):
        ax.text(i, v + 0.004, f"{v:.1%}", ha="center", fontsize=9)
    ax.set_ylabel("Collaboration share of slots")
    ax.set_title("Fig. 5  Collaboration frequency by rank group", loc="left", fontsize=11)
    save(fig, "fig5_collab_rank.png")

    # 6 network
    e = K.collab_edges(df)
    G = nx.Graph()
    for r in e.itertuples():
        G.add_edge(r.source, r.target, weight=r.songs)
    big = max(nx.connected_components(G), key=len)
    keep = set(n for comp in nx.connected_components(G) if len(comp) >= 3 for n in comp)
    H = G.subgraph(keep)
    pos = K.layout_components(H)
    lbk = K.artist_leaderboard(df).set_index("artist")
    fig, ax = plt.subplots(figsize=(9, 6.6))
    nx.draw_networkx_edges(H, pos, ax=ax, edge_color="#9AA5B8", width=1.2)
    cols = [config.NAVY if lbk["country"].get(n) == "UK" else config.CORAL for n in H]
    sizes = [40 + 14 * H.degree(n) + min(lbk["appearances"].get(n, 0) / 10, 110) for n in H]
    nx.draw_networkx_nodes(H, pos, ax=ax, node_color=cols, node_size=sizes, alpha=0.92, linewidths=0.8, edgecolors="white")
    hubs = {n: n for n in H if H.degree(n) >= 2 or lbk["appearances"].get(n, 0) > 450}
    label_pos = {n: (x, y + 0.13) for n, (x, y) in pos.items()}
    nx.draw_networkx_labels(H, label_pos, labels=hubs, font_size=7, ax=ax, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
    ax.set_axis_off()
    ax.set_title(f"Fig. 6  Collaboration network - clusters of 3+ artists ({len(H)} artists; navy = UK)", loc="left", fontsize=11)
    save(fig, "fig6_network.png")

    # 7 explicit by rank + position
    ep = K.explicit_by_position(df)
    er = K.explicit_by_rank_group(df)
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.7), gridspec_kw={"width_ratios": [1, 1.7]})
    axs[0].bar(er["rank_group"].astype(str), er["explicit_share"], color=config.CORAL)
    for i, v in enumerate(er["explicit_share"]):
        axs[0].text(i, v + 0.005, f"{v:.1%}", ha="center", fontsize=9)
    axs[0].set_ylabel("Explicit share")
    axs[0].set_title("By rank group", fontsize=10)
    axs[1].bar(ep["position"], ep["explicit_share"], color=config.CORAL, alpha=0.35)
    axs[1].plot(ep["position"], ep["explicit_share"].rolling(5, center=True, min_periods=1).mean(), color=config.NAVY, lw=2.2)
    axs[1].set_xlabel("Playlist position")
    axs[1].set_title("By position (line = 5-position average)", fontsize=10)
    fig.suptitle("Fig. 7  Explicit content across the playlist", x=0.02, ha="left", fontsize=11)
    save(fig, "fig7_explicit.png")

    # 8 format + size
    sz = K.size_bucket_profile(df)
    fmt = df["format"].value_counts(normalize=True)
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8), gridspec_kw={"width_ratios": [1, 1.6]})
    axs[0].pie(fmt.values, labels=fmt.index, autopct="%1.0f%%", colors=[config.NAVY, config.CORAL, config.GOLD][: len(fmt)],
               wedgeprops=dict(width=0.45, edgecolor="white"), textprops=dict(fontsize=9))
    axs[0].set_title("Release format (slots)", fontsize=10)
    axs[1].bar(sz["album_size_bucket"].astype(str), sz["slot_share"], color=config.NAVY)
    for i, v in enumerate(sz["slot_share"]):
        axs[1].text(i, v + 0.005, f"{v:.0%}", ha="center", fontsize=9)
    axs[1].set_ylabel("Share of slots")
    axs[1].tick_params(axis="x", labelsize=8)
    axs[1].set_title("Parent release size (tracks)", fontsize=10)
    fig.suptitle("Fig. 8  Single vs album and album size", x=0.02, ha="left", fontsize=11)
    save(fig, "fig8_format.png")

    # 9 duration
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.7))
    axs[0].hist(df["duration_min"], bins=45, color=config.NAVY)
    axs[0].axvline(df["duration_min"].median(), color=config.CORAL, ls="--")
    axs[0].set_xlabel("Minutes")
    axs[0].set_ylabel("Slots")
    axs[0].set_title("Duration distribution (dashed = median)", fontsize=10)
    d = K.duration_bucket_profile(df)
    axs[1].bar(d["duration_bucket"].astype(str), d["slot_share"], color=config.TEAL)
    for i, v in enumerate(d["slot_share"]):
        axs[1].text(i, v + 0.008, f"{v:.0%}", ha="center", fontsize=9)
    axs[1].tick_params(axis="x", labelsize=8)
    axs[1].set_title("Share of slots by duration bucket", fontsize=10)
    fig.suptitle("Fig. 9  Track duration", x=0.02, ha="left", fontsize=11)
    save(fig, "fig9_duration.png")

    # 10 concentration trend
    h = K.daily_hhi(df).set_index("date").resample("W").mean()
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.plot(h.index, h["cr5"] * 100, color=config.GOLD, lw=2.2)
    ax.set_ylabel("Top-5 artists' share of credits (%)")
    ax.set_title("Fig. 10  Daily Top-5 concentration (weekly average)", loc="left", fontsize=11)
    save(fig, "fig10_concentration.png")
    print("figures written to", config.FIGURES_DIR)


def main() -> None:
    config.REPORTS_DIR.mkdir(exist_ok=True)
    df, rep = load_clean_data()

    out = df.copy()
    out["artists"] = out["artists"].map(" | ".join)
    out["artist_countries"] = out["artist_countries"].map(" | ".join)
    config.PROCESSED_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(config.PROCESSED_CSV, index=False)

    kp = K.compute_kpis(df)
    kp["network"] = K.network_stats(df)
    kp["origin_profile"] = K.origin_profile(df).to_dict("records")
    kp["quality"] = rep
    (config.REPORTS_DIR / "kpi_summary.json").write_text(json.dumps(kp, indent=2, default=_jsonable), encoding="utf-8")

    write_quality_report(rep)
    save_tables(df)
    save_figures(df)
    print(f"clean rows: {len(df):,}  |  KPI file: reports/kpi_summary.json")


if __name__ == "__main__":
    main()
