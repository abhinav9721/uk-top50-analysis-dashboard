"""Phase 2-3: data understanding, validation and standardisation.

Main entry point: ``load_clean_data()`` -> (DataFrame, quality_report dict)

One row of the cleaned frame = one playlist slot (date x position).
"""
from __future__ import annotations

import pandas as pd

from . import config

# Private-use characters used to protect delimiters inside act names.
_AMP = "\uE000"
_COMMA = "\uE001"


# --------------------------------------------------------------------------- #
# Artist parsing
# --------------------------------------------------------------------------- #
def split_artists(credit: str) -> list[str]:
    """Split an artist credit into individual artists.

    * delimiter is " & " (per project spec)
    * acts whose real name contains "&" or "," are protected (config.PROTECTED_ACTS)
    * descriptor tokens such as "sped up + slowed" are dropped
    """
    text = str(credit).strip()
    for act in config.PROTECTED_ACTS:
        text = text.replace(act, act.replace(" & ", _AMP).replace(", ", _COMMA))
    parts = [p.strip().replace(_AMP, " & ").replace(_COMMA, ", ") for p in text.split(" & ")]
    parts = [p for p in parts if p and p not in config.NON_ARTISTS]
    # keep order, remove repeats inside one credit
    return list(dict.fromkeys(parts))


def _canonical_names(all_artists: pd.Series) -> dict[str, str]:
    """Map casefolded name -> most frequent surface form (fixes 'Charli xcx' vs 'Charli XCX')."""
    counts = all_artists.value_counts()
    canon: dict[str, str] = {}
    for name in counts.index:  # most frequent first
        canon.setdefault(name.casefold(), name)
    return canon


# --------------------------------------------------------------------------- #
# Main pipeline
# --------------------------------------------------------------------------- #
def load_raw(path=config.RAW_CSV) -> pd.DataFrame:
    return pd.read_csv(path)


def clean(raw: pd.DataFrame, country_map: pd.DataFrame | None = None):
    """Return (clean_df, report). ``report`` documents every cleaning decision."""
    report: dict = {"raw_rows": int(len(raw))}
    df = raw.copy()

    # ---- types / strings ---------------------------------------------------
    for col in ["song", "artist", "album_type"]:
        df[col] = df[col].astype(str).str.strip()
    df["album_type"] = df["album_type"].str.lower()
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    report["unparseable_dates"] = int(df["date"].isna().sum())
    df = df.dropna(subset=["date"])
    df["is_explicit"] = df["is_explicit"].astype(bool)

    # ---- validity of rank ---------------------------------------------------
    bad_rank = ~df["position"].between(1, config.PLAYLIST_SIZE)
    report["invalid_position_rows"] = int(bad_rank.sum())
    df = df[~bad_rank]

    # ---- exact duplicates ---------------------------------------------------
    n_before = len(df)
    df = df.drop_duplicates()
    report["exact_duplicate_rows_removed"] = int(n_before - len(df))

    # ---- duplicate snapshots (same date + position twice) -------------------
    dup_mask = df.duplicated(["date", "position"], keep=False)
    report["duplicate_snapshot_dates"] = sorted(
        d.strftime("%Y-%m-%d") for d in df.loc[dup_mask, "date"].unique()
    )
    n_before = len(df)
    # keep the last captured snapshot (verified to agree best with neighbouring days)
    df = df.drop_duplicates(["date", "position"], keep="last")
    report["duplicate_snapshot_rows_removed"] = int(n_before - len(df))

    df = df.sort_values(["date", "position"]).reset_index(drop=True)

    # ---- coverage -----------------------------------------------------------
    full_range = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    missing = full_range.difference(pd.DatetimeIndex(df["date"].unique()))
    report["date_min"] = df["date"].min().strftime("%Y-%m-%d")
    report["date_max"] = df["date"].max().strftime("%Y-%m-%d")
    report["days_expected"] = int(len(full_range))
    report["days_present"] = int(df["date"].nunique())
    report["missing_dates"] = [d.strftime("%Y-%m-%d") for d in missing]
    per_day = df.groupby("date").size()
    report["days_not_50_entries"] = int((per_day != config.PLAYLIST_SIZE).sum())

    # ---- popularity: 0 is an API gap, not a real score -----------------------
    df["popularity_valid"] = df["popularity"] > 0
    report["popularity_zero_rows"] = int((~df["popularity_valid"]).sum())
    df["popularity_clean"] = df["popularity"].where(df["popularity_valid"])

    # ---- artists ---------------------------------------------------------------
    lists = df["artist"].map(split_artists)
    canon = _canonical_names(pd.Series([a for l in lists for a in l]))
    lists = lists.map(lambda l: list(dict.fromkeys(canon[a.casefold()] for a in l)))
    df["artists"] = lists
    df["n_artists"] = lists.map(len)
    df["is_various_artists"] = df["artist"].eq("Various Artists")
    df["primary_artist"] = lists.map(lambda l: l[0] if l else "Various Artists")
    df["is_collab"] = df["n_artists"] > 1
    df["collab_type"] = df["is_collab"].map({True: "Collaboration", False: "Solo"})
    report["various_artists_rows"] = int(df["is_various_artists"].sum())

    # ---- derived columns -----------------------------------------------------------
    df["duration_min"] = df["duration_ms"] / 60_000
    df["duration_bucket"] = pd.cut(
        df["duration_ms"], bins=config.DURATION_BINS, labels=config.DURATION_LABELS, right=False
    )
    df["popularity_bucket"] = pd.cut(
        df["popularity_clean"], bins=config.POP_BINS, labels=config.POP_LABELS
    )
    df["album_size_bucket"] = pd.cut(df["total_tracks"], bins=config.SIZE_BINS, labels=config.SIZE_LABELS)
    df["rank_group"] = pd.cut(df["position"], bins=config.RANK_BINS, labels=config.RANK_LABELS)
    df["is_top10"] = df["position"] <= 10
    df["format"] = df["album_type"].map({"single": "Single", "album": "Album", "compilation": "Compilation"})
    df["is_ep_style_single"] = (df["album_type"] == "single") & (df["total_tracks"] > 1)
    report["single_with_multiple_tracks_rows"] = int(df["is_ep_style_single"].sum())
    df["explicit_label"] = df["is_explicit"].map({True: "Explicit", False: "Clean"})
    df["song_key"] = df["song"] + " | " + df["artist"]

    # ---- origin (domestic vs international) ------------------------------------------
    df = _add_origin(df, country_map)

    report["clean_rows"] = int(len(df))
    report["unique_songs"] = int(df["song_key"].nunique())
    return df, report


def _add_origin(df: pd.DataFrame, country_map: pd.DataFrame | None) -> pd.DataFrame:
    if country_map is None:
        country_map = pd.read_csv(config.COUNTRY_CSV)
    cmap = {a.casefold(): c for a, c in zip(country_map["artist"], country_map["country"])}

    def countries(artists: list[str]) -> list[str]:
        return [cmap.get(a.casefold(), "Unknown") for a in artists]

    def origin(cs: list[str]) -> str:
        if not cs or "Unknown" in cs:
            return "Unclassified"
        uk = sum(c == "UK" for c in cs)
        if uk == len(cs):
            return "Domestic (UK)"
        if uk == 0:
            return "International"
        return "Mixed (UK x Intl)"

    df["artist_countries"] = df["artists"].map(countries)
    df["origin"] = df["artist_countries"].map(origin)
    df["primary_country"] = df["artist_countries"].map(lambda cs: cs[0] if cs else "Unknown")
    return df


def explode_artists(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (slot, artist credit). Various Artists is excluded."""
    ex = df.explode(["artists", "artist_countries"]).rename(
        columns={"artists": "artist_name", "artist_countries": "artist_country"}
    )
    return ex.dropna(subset=["artist_name"]).reset_index(drop=True)


def load_clean_data():
    raw = load_raw()
    return clean(raw)
