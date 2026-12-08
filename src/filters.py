"""Sidebar filter logic (kept out of app.py so it can be unit-tested)."""
from __future__ import annotations

import pandas as pd


def apply_filters(
    df: pd.DataFrame,
    date_range: tuple | None = None,
    artists: list[str] | None = None,
    collab_mode: str = "All",          # All | Solo | Collaboration
    album_types: list[str] | None = None,
    origins: list[str] | None = None,
    explicit_mode: str = "All",        # All | Explicit | Clean
    max_rank: int = 50,
) -> pd.DataFrame:
    out = df
    if date_range and len(date_range) == 2:
        start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        out = out[(out["date"] >= start) & (out["date"] <= end)]
    if max_rank < 50:
        out = out[out["position"] <= max_rank]
    if artists:
        wanted = set(artists)
        out = out[out["artists"].map(lambda l: bool(wanted.intersection(l)))]
    if collab_mode == "Solo":
        out = out[~out["is_collab"]]
    elif collab_mode == "Collaboration":
        out = out[out["is_collab"]]
    if album_types:
        out = out[out["album_type"].isin([a.lower() for a in album_types])]
    if origins:
        out = out[out["origin"].isin(origins)]
    if explicit_mode == "Explicit":
        out = out[out["is_explicit"]]
    elif explicit_mode == "Clean":
        out = out[~out["is_explicit"]]
    return out
