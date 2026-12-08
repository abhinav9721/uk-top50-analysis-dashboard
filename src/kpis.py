"""Phases 4-7: artist, collaboration, content, format and market-structure metrics.

All functions take the cleaned slot-level DataFrame (or a filtered subset of it).

Definitions
-----------
Appearance        one artist credited on one playlist slot (date x position).
                  A collaboration credits every artist on it.
Artist share      artist appearances / total appearances in the selection.
Concentration     Herfindahl-Hirschman Index of artist shares x 10,000
Index (HHI)       (0 = perfectly spread, 10,000 = one artist owns everything).
CR5               combined share of the 5 largest artists.
Diversity score   mean over days of (unique artists that day / artist credits that day).
Content Variety   mean of normalised Shannon entropies (0-1) of: artist, release format,
Index (CVI)       explicitness, duration bucket, collaboration type.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .data_cleaning import explode_artists


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _entropy_norm(counts: pd.Series) -> float:
    counts = counts[counts > 0]
    if len(counts) <= 1:
        return 0.0
    p = counts / counts.sum()
    return float(-(p * np.log(p)).sum() / np.log(len(p)))


def _safe_div(a, b):
    return float(a / b) if b else float("nan")


# --------------------------------------------------------------------------- #
# artist dominance
# --------------------------------------------------------------------------- #
def artist_leaderboard(df: pd.DataFrame) -> pd.DataFrame:
    ex = explode_artists(df)
    if ex.empty:
        return pd.DataFrame()
    total = len(ex)
    latest = ex.sort_values("date").groupby("artist_name").tail(1).set_index("artist_name")
    g = ex.groupby("artist_name")
    lb = pd.DataFrame(
        {
            "appearances": g.size(),
            "days_on_chart": g["date"].nunique(),
            "unique_songs": g["song_key"].nunique(),
            "best_position": g["position"].min(),
            "avg_position": g["position"].mean().round(1),
            "top10_appearances": g["is_top10"].sum(),
            "collab_share": g["is_collab"].mean(),
            "country": g["artist_country"].agg(lambda s: s.iloc[0]),
        }
    )
    lb["share_pct"] = lb["appearances"] / total * 100
    lb["artwork"] = latest["album_cover_url"]
    lb["latest_song"] = latest["song"]
    lb = lb.sort_values("appearances", ascending=False)
    lb["cumulative_share_pct"] = lb["share_pct"].cumsum()
    lb.index.name = "artist"
    return lb.reset_index()


def concentration_metrics(df: pd.DataFrame) -> dict:
    lb = artist_leaderboard(df)
    if lb.empty:
        return {"hhi": np.nan, "cr1": np.nan, "cr5": np.nan, "cr10": np.nan, "unique_artists": 0}
    shares = lb["appearances"] / lb["appearances"].sum()
    return {
        "hhi": float((shares**2).sum() * 10_000),
        "cr1": float(shares.iloc[0]),
        "cr5": float(shares.iloc[:5].sum()),
        "cr10": float(shares.iloc[:10].sum()),
        "unique_artists": int(len(lb)),
        "top_artist": lb.loc[0, "artist"],
    }


def daily_artist_diversity(df: pd.DataFrame) -> pd.DataFrame:
    ex = explode_artists(df)
    g = ex.groupby("date")
    out = pd.DataFrame({"unique_artists": g["artist_name"].nunique(), "credits": g.size()})
    out["diversity_score"] = out["unique_artists"] / out["credits"]
    return out.reset_index()


def daily_hhi(df: pd.DataFrame) -> pd.DataFrame:
    ex = explode_artists(df)
    rows = []
    for d, grp in ex.groupby("date"):
        s = grp["artist_name"].value_counts(normalize=True)
        rows.append((d, float((s**2).sum() * 10_000), float(s.iloc[:5].sum())))
    return pd.DataFrame(rows, columns=["date", "hhi", "cr5"])


def lorenz_curve(df: pd.DataFrame) -> pd.DataFrame:
    """Cumulative share of appearances vs cumulative share of artists (Lorenz) + Gini."""
    lb = artist_leaderboard(df)
    if lb.empty:
        return pd.DataFrame(columns=["artist_pct", "appearance_pct"])
    x = np.sort(lb["appearances"].to_numpy())
    cum = np.insert(np.cumsum(x) / x.sum(), 0, 0)
    pct = np.linspace(0, 1, len(cum))
    return pd.DataFrame({"artist_pct": pct, "appearance_pct": cum})


def gini(df: pd.DataFrame) -> float:
    lz = lorenz_curve(df)
    if lz.empty:
        return float("nan")
    y = lz["appearance_pct"].to_numpy()
    x = lz["artist_pct"].to_numpy()
    area = float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))
    return float(1 - 2 * area)


# --------------------------------------------------------------------------- #
# collaboration
# --------------------------------------------------------------------------- #
def collaboration_metrics(df: pd.DataFrame) -> dict:
    songs = df.drop_duplicates("song_key")
    credited = df[df["n_artists"] > 0]
    return {
        "collab_ratio_slots": float(df["is_collab"].mean()) if len(df) else float("nan"),
        "collab_ratio_songs": float(songs["is_collab"].mean()) if len(songs) else float("nan"),
        "avg_artists_per_slot": float(credited["n_artists"].mean()) if len(credited) else float("nan"),
        "avg_artists_per_collab": float(df.loc[df["is_collab"], "n_artists"].mean()) if df["is_collab"].any() else float("nan"),
        "max_artists_on_track": int(df["n_artists"].max()) if len(df) else 0,
    }


def collab_by_rank_group(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("rank_group", observed=True)
    out = pd.DataFrame({"slots": g.size(), "collab_ratio": g["is_collab"].mean(), "avg_artists": g["n_artists"].mean()})
    all_row = pd.DataFrame(
        {"slots": [len(df)], "collab_ratio": [df["is_collab"].mean()], "avg_artists": [df["n_artists"].mean()]},
        index=["Top 50 (all)"],
    )
    return pd.concat([out, all_row]).rename_axis("rank_group").reset_index()


def collab_over_time(df: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    s = df.set_index("date")["is_collab"].resample(freq).mean().rename("collab_ratio")
    return s.reset_index()


def collab_edges(df: pd.DataFrame) -> pd.DataFrame:
    """Undirected artist-artist edges. weight = distinct songs they share; days = slot-days."""
    songs = df[df["n_artists"] > 1]
    rows = []
    for key, grp in songs.groupby("song_key"):
        arts = grp["artists"].iloc[0]
        n_days = len(grp)
        for i in range(len(arts)):
            for j in range(i + 1, len(arts)):
                a, b = sorted((arts[i], arts[j]))
                rows.append((a, b, key, n_days))
    if not rows:
        return pd.DataFrame(columns=["source", "target", "songs", "days"])
    e = pd.DataFrame(rows, columns=["source", "target", "song_key", "days"])
    out = e.groupby(["source", "target"]).agg(songs=("song_key", "nunique"), days=("days", "sum")).reset_index()
    return out.sort_values(["songs", "days"], ascending=False).reset_index(drop=True)


def network_stats(df: pd.DataFrame) -> dict:
    import networkx as nx

    e = collab_edges(df)
    if e.empty:
        return {"nodes": 0, "edges": 0, "components": 0, "hubs": []}
    G = nx.Graph()
    G.add_weighted_edges_from(zip(e["source"], e["target"], e["songs"]))
    deg = sorted(G.degree(), key=lambda t: t[1], reverse=True)[:5]
    return {
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "components": nx.number_connected_components(G),
        "largest_component": max(len(c) for c in nx.connected_components(G)),
        "hubs": deg,
    }


# --------------------------------------------------------------------------- #
# explicit content
# --------------------------------------------------------------------------- #
def explicit_metrics(df: pd.DataFrame) -> dict:
    return {
        "explicit_share_slots": float(df["is_explicit"].mean()) if len(df) else float("nan"),
        "explicit_share_songs": float(df.drop_duplicates("song_key")["is_explicit"].mean()) if len(df) else float("nan"),
    }


def explicit_by_rank_group(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("rank_group", observed=True)["is_explicit"].agg(["mean", "size"]).reset_index()
    return g.rename(columns={"mean": "explicit_share", "size": "slots"})


def explicit_by_position(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("position")["is_explicit"].mean().rename("explicit_share").reset_index()


def explicit_vs_clean_profile(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("explicit_label")
    return pd.DataFrame(
        {
            "slots": g.size(),
            "avg_position": g["position"].mean(),
            "avg_popularity": g["popularity_clean"].mean(),
            "avg_duration_min": g["duration_min"].mean(),
            "collab_ratio": g["is_collab"].mean(),
            "single_share": g["album_type"].apply(lambda s: (s == "single").mean()),
        }
    ).round(3).reset_index()


def explicit_over_time(df: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    return df.set_index("date")["is_explicit"].resample(freq).mean().rename("explicit_share").reset_index()


# --------------------------------------------------------------------------- #
# album / release format
# --------------------------------------------------------------------------- #
def format_metrics(df: pd.DataFrame) -> dict:
    n_single = int((df["album_type"] == "single").sum())
    n_other = int(len(df) - n_single)
    songs = df.drop_duplicates("song_key")
    return {
        "single_share_slots": _safe_div(n_single, len(df)),
        "single_share_songs": float((songs["album_type"] == "single").mean()) if len(songs) else float("nan"),
        "single_to_album_ratio": _safe_div(n_single, n_other),
        "median_album_size": float(df["total_tracks"].median()) if len(df) else float("nan"),
    }


def format_by_rank_group(df: pd.DataFrame) -> pd.DataFrame:
    t = pd.crosstab(df["rank_group"], df["format"], normalize="index").reset_index()
    return t


def format_over_time(df: pd.DataFrame, freq: str = "MS") -> pd.DataFrame:
    t = (
        df.set_index("date")
        .groupby([pd.Grouper(freq=freq), "format"])
        .size()
        .unstack(fill_value=0)
    )
    t = t.div(t.sum(axis=1), axis=0).reset_index()
    return t.melt(id_vars="date", var_name="format", value_name="share")


def size_bucket_profile(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("album_size_bucket", observed=True)
    out = pd.DataFrame(
        {
            "slots": g.size(),
            "unique_songs": g["song_key"].nunique(),
            "avg_position": g["position"].mean(),
            "avg_popularity": g["popularity_clean"].mean(),
            "top10_share": g["is_top10"].mean(),
        }
    )
    out["slot_share"] = out["slots"] / out["slots"].sum()
    return out.round(3).reset_index()


# --------------------------------------------------------------------------- #
# duration
# --------------------------------------------------------------------------- #
def duration_metrics(df: pd.DataFrame) -> dict:
    d = df["duration_min"]
    return {
        "mean_min": float(d.mean()) if len(d) else float("nan"),
        "median_min": float(d.median()) if len(d) else float("nan"),
        "short_form_share": float((df["duration_ms"] < 150_000).mean()) if len(df) else float("nan"),
        "long_form_share": float((df["duration_ms"] >= 270_000).mean()) if len(df) else float("nan"),
    }


def duration_bucket_profile(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("duration_bucket", observed=True)
    out = pd.DataFrame(
        {
            "slots": g.size(),
            "avg_position": g["position"].mean(),
            "avg_popularity": g["popularity_clean"].mean(),
            "top10_share": g["is_top10"].mean(),
            "explicit_share": g["is_explicit"].mean(),
        }
    )
    out["slot_share"] = out["slots"] / out["slots"].sum()
    return out.round(3).reset_index()


def duration_vs_popularity(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.dropna(subset=["popularity_bucket"])
        .groupby(["popularity_bucket", "duration_bucket"], observed=True)
        .size()
        .rename("slots")
        .reset_index()
    )


def duration_over_time(df: pd.DataFrame, freq: str = "MS") -> pd.DataFrame:
    return df.set_index("date")["duration_min"].resample(freq).mean().rename("avg_duration_min").reset_index()


# --------------------------------------------------------------------------- #
# origin
# --------------------------------------------------------------------------- #
def origin_metrics(df: pd.DataFrame) -> dict:
    classified = df[df["origin"] != "Unclassified"]
    n = len(classified)
    return {
        "domestic_share": _safe_div((classified["origin"] == "Domestic (UK)").sum(), n),
        "international_share": _safe_div((classified["origin"] == "International").sum(), n),
        "mixed_share": _safe_div((classified["origin"] == "Mixed (UK x Intl)").sum(), n),
        "classified_coverage": _safe_div(n, len(df)),
    }


def origin_over_time(df: pd.DataFrame, freq: str = "MS") -> pd.DataFrame:
    c = df[df["origin"] != "Unclassified"]
    t = c.set_index("date").groupby([pd.Grouper(freq=freq), "origin"]).size().unstack(fill_value=0)
    t = t.div(t.sum(axis=1), axis=0).reset_index()
    return t.melt(id_vars="date", var_name="origin", value_name="share")


def origin_by_rank_group(df: pd.DataFrame) -> pd.DataFrame:
    c = df[df["origin"] != "Unclassified"]
    return pd.crosstab(c["rank_group"], c["origin"], normalize="index").reset_index()


def country_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    ex = explode_artists(df)
    ex = ex[ex["artist_country"] != "Unknown"]
    t = ex.groupby("artist_country").agg(appearances=("artist_name", "size"), artists=("artist_name", "nunique")).reset_index()
    t["share_pct"] = t["appearances"] / t["appearances"].sum() * 100
    return t.sort_values("appearances", ascending=False).reset_index(drop=True)


def origin_profile(df: pd.DataFrame) -> pd.DataFrame:
    c = df[df["origin"] != "Unclassified"]
    g = c.groupby("origin")
    return pd.DataFrame(
        {
            "slots": g.size(),
            "avg_position": g["position"].mean(),
            "avg_popularity": g["popularity_clean"].mean(),
            "explicit_share": g["is_explicit"].mean(),
            "collab_ratio": g["is_collab"].mean(),
            "single_share": g["album_type"].apply(lambda s: (s == "single").mean()),
        }
    ).round(3).reset_index()


# --------------------------------------------------------------------------- #
# market structure + KPI bundle
# --------------------------------------------------------------------------- #
def content_variety_index(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"cvi": float("nan"), "components": {}}
    ex = explode_artists(df)
    comp = {
        "Artist": _entropy_norm(ex["artist_name"].value_counts()),
        "Release format": _entropy_norm(df["format"].value_counts()),
        "Explicitness": _entropy_norm(df["explicit_label"].value_counts()),
        "Duration": _entropy_norm(df["duration_bucket"].value_counts()),
        "Collaboration": _entropy_norm(df["collab_type"].value_counts()),
    }
    return {"cvi": float(np.mean(list(comp.values()))), "components": comp}


def compute_kpis(df: pd.DataFrame) -> dict:
    """The six headline KPIs + supporting numbers."""
    if df.empty:
        return {}
    conc = concentration_metrics(df)
    div = daily_artist_diversity(df)
    collab = collaboration_metrics(df)
    expl = explicit_metrics(df)
    fmt = format_metrics(df)
    dur = duration_metrics(df)
    org = origin_metrics(df)
    cvi = content_variety_index(df)
    dh = daily_hhi(df)
    return {
        "days": int(df["date"].nunique()),
        "slots": int(len(df)),
        "unique_songs": int(df["song_key"].nunique()),
        # headline KPIs
        "artist_concentration_index": conc["hhi"],
        "unique_artist_count": conc["unique_artists"],
        "collaboration_ratio": collab["collab_ratio_slots"],
        "explicit_content_share": expl["explicit_share_slots"],
        "single_vs_album_ratio": fmt["single_to_album_ratio"],
        "content_variety_index": cvi["cvi"],
        # supporting
        "cr1": conc["cr1"],
        "cr5": conc["cr5"],
        "cr10": conc["cr10"],
        "top_artist": conc.get("top_artist"),
        "gini": gini(df),
        "avg_daily_hhi": float(dh["hhi"].mean()),
        "avg_daily_cr5": float(dh["cr5"].mean()),
        "diversity_score": float(div["diversity_score"].mean()),
        "avg_unique_artists_per_day": float(div["unique_artists"].mean()),
        "cvi_components": cvi["components"],
        **{f"collab_{k}": v for k, v in collab.items()},
        **{f"fmt_{k}": v for k, v in fmt.items()},
        **{f"dur_{k}": v for k, v in dur.items()},
        **{f"expl_{k}": v for k, v in expl.items()},
        **{f"origin_{k}": v for k, v in org.items()},
        "avg_popularity": float(df["popularity_clean"].mean()),
    }


# --------------------------------------------------------------------------- #
# song-level churn (extra insight)
# --------------------------------------------------------------------------- #
def song_longevity(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["song", "artist"])
    out = pd.DataFrame(
        {
            "days_on_chart": g["date"].nunique(),
            "best_position": g["position"].min(),
            "avg_position": g["position"].mean().round(1),
            "first_seen": g["date"].min(),
            "last_seen": g["date"].max(),
            "album_type": g["album_type"].first(),
            "is_explicit": g["is_explicit"].first(),
            "artwork": g["album_cover_url"].last(),
        }
    ).sort_values("days_on_chart", ascending=False)
    return out.reset_index()


def daily_churn(df: pd.DataFrame) -> pd.DataFrame:
    """Share of today's Top 50 songs that were not in yesterday's Top 50."""
    days = sorted(df["date"].unique())
    sets = {d: set(df.loc[df["date"] == d, "song_key"]) for d in days}
    rows = []
    for prev, cur in zip(days[:-1], days[1:]):
        if (pd.Timestamp(cur) - pd.Timestamp(prev)).days != 1:
            continue  # skip gaps in coverage
        rows.append((cur, len(sets[cur] - sets[prev]) / max(len(sets[cur]), 1)))
    return pd.DataFrame(rows, columns=["date", "new_entry_share"])


def layout_components(G, seed: int = 7) -> dict:
    """Lay out each connected component separately and tile them on a grid (readable network picture)."""
    import math
    import networkx as nx

    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    ncols = max(1, math.ceil(math.sqrt(len(comps) * 1.4)))
    cell = 3.4
    pos: dict = {}
    for i, comp in enumerate(comps):
        sub = G.subgraph(comp)
        n = len(sub)
        if n == 1:
            local = {v: np.array([0.0, 0.0]) for v in sub}
        elif n == 2:
            a, b = list(sub)
            local = {a: np.array([-0.35, 0.0]), b: np.array([0.35, 0.0])}
        else:
            raw = nx.spring_layout(sub, seed=seed, k=1.8 / math.sqrt(n), iterations=150)
            span = max(max(abs(v[0]) for v in raw.values()), max(abs(v[1]) for v in raw.values())) or 1.0
            r = min(1.55, 0.4 + 0.085 * n)
            local = {v: np.array(xy) / span * r for v, xy in raw.items()}
        row, col = divmod(i, ncols)
        for v, xy in local.items():
            pos[v] = (col * cell + xy[0], -row * cell + xy[1])
    return pos


# --------------------------------------------------------------------------- #
# data prep for the 3D explorer
# --------------------------------------------------------------------------- #
MATRIX_METRICS = ["Explicit share", "Collaboration share", "Single share", "UK (domestic) share"]


def song_universe(df: pd.DataFrame) -> pd.DataFrame:
    """One row per song with the dimensions used in the 3D song scatter."""
    g = df.groupby("song_key")
    out = pd.DataFrame(
        {
            "song": g["song"].first(),
            "artist": g["artist"].first(),
            "days_on_chart": g["date"].nunique(),
            "avg_position": g["position"].mean(),
            "best_position": g["position"].min(),
            "avg_popularity": g["popularity_clean"].mean(),
            "duration_min": g["duration_min"].first(),
            "origin": g["origin"].first(),
            "is_explicit": g["is_explicit"].first(),
            "format": g["format"].first(),
        }
    )
    return out.dropna(subset=["avg_popularity"]).reset_index(drop=True)


def month_position_matrix(df: pd.DataFrame, metric: str = "Explicit share", band: int = 5) -> pd.DataFrame:
    """Rows = position bands (1-5, 6-10, ...), columns = months, values = share (0-1)."""
    d = df
    if metric == "UK (domestic) share":
        d = d[d["origin"] != "Unclassified"]
        val = d["origin"].eq("Domestic (UK)")
    elif metric == "Collaboration share":
        val = d["is_collab"]
    elif metric == "Single share":
        val = d["album_type"].eq("single")
    else:
        val = d["is_explicit"]
    t = pd.DataFrame(
        {
            "month": d["date"].dt.to_period("M").dt.to_timestamp(),
            "band": (d["position"] - 1) // band,
            "v": val.astype(float),
        }
    )
    m = t.pivot_table(index="band", columns="month", values="v", aggfunc="mean")
    m.index = [f"{int(b) * band + 1}-{(int(b) + 1) * band}" for b in m.index]
    return m


def layout_components_3d(G, seed: int = 7) -> dict:
    """3D layout: each connected component laid out in 3D, components tiled on a grid."""
    import math
    import networkx as nx

    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    ncols = max(1, math.ceil(math.sqrt(len(comps) * 1.3)))
    cell = 3.6
    pos: dict = {}
    for i, comp in enumerate(comps):
        sub = G.subgraph(comp)
        n = len(sub)
        if n == 1:
            local = {v: np.zeros(3) for v in sub}
        elif n == 2:
            a, b = list(sub)
            local = {a: np.array([-0.35, 0.0, 0.0]), b: np.array([0.35, 0.0, 0.0])}
        else:
            raw = nx.spring_layout(sub, dim=3, seed=seed, k=1.8 / math.sqrt(n), iterations=150)
            span = max(max(abs(c) for c in v) for v in raw.values()) or 1.0
            r = min(1.5, 0.4 + 0.085 * n)
            local = {v: np.array(xyz) / span * r for v, xyz in raw.items()}
        row, col = divmod(i, ncols)
        for v, xyz in local.items():
            pos[v] = (col * cell + xyz[0], -row * cell + xyz[1], xyz[2])
    return pos
