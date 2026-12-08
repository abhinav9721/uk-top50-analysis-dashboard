"""Run with:  python -m pytest -q"""
import numpy as np
import pandas as pd
import pytest

from src import config, kpis as K
from src.data_cleaning import clean, explode_artists, load_raw, split_artists
from src.filters import apply_filters


@pytest.fixture(scope="module")
def data():
    return clean(load_raw())


def test_split_artists_basic():
    assert split_artists("Calvin Harris & Ellie Goulding") == ["Calvin Harris", "Ellie Goulding"]
    assert split_artists("Taylor Swift") == ["Taylor Swift"]


def test_split_artists_protected_acts():
    assert split_artists("Chase & Status") == ["Chase & Status"]
    assert split_artists("Tyler, The Creator") == ["Tyler, The Creator"]
    assert split_artists("Becky Hill & Chase & Status") == ["Becky Hill", "Chase & Status"]
    assert split_artists("Earth, Wind & Fire & sped up + slowed") == ["Earth, Wind & Fire"]


def test_split_artists_various():
    assert split_artists("Various Artists") == []


def test_clean_structure(data):
    df, rep = data
    assert df.groupby("date").size().eq(50).all()
    assert not df.duplicated(["date", "position"]).any()
    assert rep["raw_rows"] == 27800 and rep["clean_rows"] == 27750
    assert rep["duplicate_snapshot_dates"] == ["2025-03-01"]
    assert len(rep["missing_dates"]) == 4
    assert df["position"].between(1, 50).all()


def test_artist_name_normalised(data):
    df, _ = data
    names = explode_artists(df)["artist_name"]
    assert names.str.casefold().nunique() == names.nunique()  # no case variants
    assert "Chase" not in set(names) and "Status" not in set(names)


def test_popularity_zero_is_nan(data):
    df, _ = data
    assert df.loc[df["popularity"] == 0, "popularity_clean"].isna().all()


def test_kpi_ranges(data):
    df, _ = data
    k = K.compute_kpis(df)
    assert 0 < k["artist_concentration_index"] < 10_000
    assert 0 <= k["collaboration_ratio"] <= 1
    assert 0 <= k["explicit_content_share"] <= 1
    assert 0 <= k["content_variety_index"] <= 1
    assert 0 <= k["gini"] <= 1
    assert k["cr1"] <= k["cr5"] <= k["cr10"] <= 1
    assert k["unique_artist_count"] == len(K.artist_leaderboard(df))


def test_leaderboard_shares_sum_to_100(data):
    df, _ = data
    lb = K.artist_leaderboard(df)
    assert lb["share_pct"].sum() == pytest.approx(100)
    assert lb["appearances"].sum() == len(explode_artists(df))


def test_hhi_known_case():
    d = pd.DataFrame({"artists": [["A"], ["A"], ["B"], ["B"]], "artist_countries": [["UK"]] * 4})
    # two equal artists -> HHI = 0.5
    base = {
        "date": pd.to_datetime(["2024-01-01"] * 4), "position": [1, 2, 3, 4], "song_key": list("wxyz"),
        "album_cover_url": "u", "song": list("wxyz"), "is_top10": True, "is_collab": False,
    }
    df = pd.DataFrame(base).assign(**d)
    assert K.concentration_metrics(df)["hhi"] == pytest.approx(5000)


def test_collab_ratio_matches_manual(data):
    df, _ = data
    assert K.collaboration_metrics(df)["collab_ratio_slots"] == pytest.approx((df["n_artists"] > 1).mean())
    t = K.collab_by_rank_group(df)
    assert t.iloc[-1]["collab_ratio"] == pytest.approx(df["is_collab"].mean())


def test_origin_classes(data):
    df, _ = data
    assert set(df["origin"].unique()) <= set(config.ORIGIN_COLORS)
    row = df[df["artist"] == "Central Cee"].iloc[0]
    assert row["origin"] == "Domestic (UK)"
    row = df[df["artist"] == "Taylor Swift"].iloc[0]
    assert row["origin"] == "International"
    mixed = df[df["artist"] == "Calvin Harris & Ellie Goulding"].iloc[0]
    assert mixed["origin"] == "Domestic (UK)"
    assert (df["origin"] == "Mixed (UK x Intl)").any()


def test_filters(data):
    df, _ = data
    solo = apply_filters(df, collab_mode="Solo")
    assert not solo["is_collab"].any()
    collab = apply_filters(df, collab_mode="Collaboration")
    assert collab["is_collab"].all()
    assert len(solo) + len(collab) + df["is_various_artists"].sum() >= len(df) - 0
    ts = apply_filters(df, artists=["Taylor Swift"])
    assert ts["artists"].map(lambda l: "Taylor Swift" in l).all()
    top10 = apply_filters(df, max_rank=10)
    assert top10["position"].max() == 10
    rng = apply_filters(df, date_range=(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-01-31")))
    assert rng["date"].min() >= pd.Timestamp("2025-01-01") and rng["date"].max() <= pd.Timestamp("2025-01-31")
    assert apply_filters(df, artists=["Nobody At All"]).empty


def test_kpis_on_filtered_subsets(data):
    df, _ = data
    for kw in [dict(collab_mode="Collaboration"), dict(explicit_mode="Explicit"), dict(album_types=["Single"]),
               dict(origins=["Domestic (UK)"]), dict(max_rank=10), dict(artists=["Drake"])]:
        sub = apply_filters(df, **kw)
        k = K.compute_kpis(sub)
        assert k["slots"] == len(sub)
        K.network_stats(sub)
        K.collab_edges(sub)


def test_network_edges(data):
    df, _ = data
    e = K.collab_edges(df)
    assert (e["source"] < e["target"]).all()
    assert e["songs"].min() >= 1


def test_3d_helpers(data):
    df, _ = data
    s = K.song_universe(df)
    assert {"song", "days_on_chart", "avg_popularity", "duration_min", "origin", "is_explicit"} <= set(s.columns)
    assert s["avg_popularity"].notna().all() and len(s) > 700
    for metric in K.MATRIX_METRICS:
        m = K.month_position_matrix(df, metric)
        assert m.shape[0] == 10 and m.shape[1] >= 18
        assert np.nanmin(m.to_numpy()) >= 0 and np.nanmax(m.to_numpy()) <= 1
    # explicit surface agrees with overall share (weighted mean of cells within tolerance)
    m = K.month_position_matrix(df, "Explicit share")
    assert abs(np.nanmean(m.to_numpy()) - df["is_explicit"].mean()) < 0.03


def test_3d_network_layout(data):
    import networkx as nx
    df, _ = data
    e = K.collab_edges(df)
    G = nx.Graph()
    G.add_edges_from(zip(e["source"], e["target"]))
    pos = K.layout_components_3d(G)
    assert set(pos) == set(G.nodes)
    assert all(len(v) == 3 and np.isfinite(v).all() for v in pos.values())
