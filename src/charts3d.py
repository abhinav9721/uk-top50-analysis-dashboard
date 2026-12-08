"""3D interactive figures (Plotly Scatter3d / Surface) for the '3D Explorer' tab.

All figures can be dragged to rotate, scroll-zoomed and hovered. ``_with_autorotate`` adds
Play / Pause buttons that spin the camera.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import config, kpis as K
from .charts import FONT, _empty

AXIS = dict(showbackground=True, backgroundcolor="#F6F7FB", gridcolor="#DDE2EC", zerolinecolor="#DDE2EC")


def _scene(fig: go.Figure, title: str, xt: str, yt: str, zt: str, height: int = 640) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        font=FONT,
        height=height,
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor="white",
        title=dict(text=title, x=0.0, font=dict(size=16, color=config.NAVY)),
        legend=dict(orientation="h", yanchor="bottom", y=-0.02, x=0),
        scene=dict(
            xaxis=dict(title=xt, **AXIS),
            yaxis=dict(title=yt, **AXIS),
            zaxis=dict(title=zt, **AXIS),
            camera=dict(eye=dict(x=1.55, y=1.55, z=0.95)),
        ),
    )
    return fig


def _with_autorotate(fig: go.Figure, radius: float = 2.2, z: float = 0.95, steps: int = 90) -> go.Figure:
    """Add Play / Pause buttons that orbit the camera around the scene."""
    angles = np.linspace(0, 2 * np.pi, steps, endpoint=False)
    fig.frames = [
        go.Frame(layout=dict(scene_camera=dict(eye=dict(x=float(radius * np.cos(a)), y=float(radius * np.sin(a)), z=z))))
        for a in angles
    ]
    fig.update_layout(
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                direction="left",
                x=0.0,
                y=1.0,
                xanchor="left",
                yanchor="bottom",
                pad=dict(t=0, r=8),
                buttons=[
                    dict(
                        label="▶ Rotate",
                        method="animate",
                        args=[None, dict(frame=dict(duration=70, redraw=True), transition=dict(duration=0),
                                         fromcurrent=True, mode="immediate")],
                    ),
                    dict(
                        label="⏸ Pause",
                        method="animate",
                        args=[[None], dict(frame=dict(duration=0, redraw=False), transition=dict(duration=0), mode="immediate")],
                    ),
                ],
            )
        ]
    )
    return fig


# ----------------------------------------------------------------------------
def artist_universe(df: pd.DataFrame, top_n: int = 60) -> go.Figure:
    """Each bubble is an artist: x = average position, y = distinct songs, z = days on chart, size = slots."""
    lb = K.artist_leaderboard(df).head(top_n)
    if lb.empty:
        return _empty()
    lb = lb.assign(group=np.where(lb["country"] == "UK", "UK artist", np.where(lb["country"] == "Unknown", "Origin unknown", "International")))
    colors = {"UK artist": config.NAVY, "International": config.CORAL, "Origin unknown": "#B8C0CC"}
    fig = go.Figure()
    for grp, d in lb.groupby("group"):
        top_names = set(lb["artist"].head(12))
        fig.add_trace(
            go.Scatter3d(
                x=d["avg_position"], y=d["unique_songs"], z=d["days_on_chart"], mode="markers+text", name=grp,
                text=[a if a in top_names else "" for a in d["artist"]], textposition="top center", textfont=dict(size=10),
                marker=dict(size=np.clip(d["appearances"] / d["appearances"].max() * 34 + 5, 5, 40), color=colors[grp],
                            opacity=0.85, line=dict(width=1, color="white")),
                hovertext=[
                    f"<b>{r.artist}</b><br>{int(r.appearances):,} slots ({r.share_pct:.1f}%)<br>{int(r.days_on_chart)} days on chart"
                    f"<br>{int(r.unique_songs)} songs<br>best #{int(r.best_position)}, avg #{r.avg_position:.1f}"
                    for r in d.itertuples()
                ],
                hoverinfo="text",
            )
        )
    _scene(fig, f"Artist universe - top {len(lb)} artists", "Average position (lower = better)", "Distinct songs", "Days on chart")
    fig.update_layout(scene_xaxis_autorange="reversed")
    return _with_autorotate(fig)


def song_universe(df: pd.DataFrame) -> go.Figure:
    """Each point is a song: x = duration, y = popularity, z = days on chart, colour = origin, diamond = explicit."""
    s = K.song_universe(df)
    if s.empty:
        return _empty()
    fig = go.Figure()
    for origin, d in s.groupby("origin"):
        fig.add_trace(
            go.Scatter3d(
                x=d["duration_min"], y=d["avg_popularity"], z=d["days_on_chart"], mode="markers", name=origin,
                marker=dict(size=np.clip(5 + (60 - d["avg_position"]).clip(lower=0) / 6, 4, 14),
                            color=config.ORIGIN_COLORS.get(origin, config.SLATE), opacity=0.78,
                            symbol=np.where(d["is_explicit"], "diamond", "circle"), line=dict(width=0.5, color="white")),
                hovertext=[
                    f"<b>{r.song}</b><br>{r.artist}<br>{r.duration_min:.2f} min - popularity {r.avg_popularity:.0f}"
                    f"<br>{int(r.days_on_chart)} days, best #{int(r.best_position)}<br>{'Explicit' if r.is_explicit else 'Clean'} - {r.format}"
                    for r in d.itertuples()
                ],
                hoverinfo="text",
            )
        )
    _scene(fig, "Song universe (diamond = explicit, size = better average position)", "Duration (min)", "Avg popularity", "Days on chart")
    return _with_autorotate(fig)


def time_rank_surface(df: pd.DataFrame, metric: str = "Explicit share") -> go.Figure:
    """Surface: x = month, y = position band, z = share of slots with the chosen property."""
    m = K.month_position_matrix(df, metric)
    if m.empty or m.shape[1] < 2 or m.shape[0] < 2:
        return _empty("Need at least two months and two position bands for the surface")
    z = m.to_numpy()
    months = [c.strftime("%b %y") for c in m.columns]
    fig = go.Figure(
        go.Surface(
            z=z, x=list(range(len(months))), y=list(range(len(m.index))),
            colorscale=[[0, "#EAF6F5"], [0.5, config.TEAL], [1, config.CORAL]],
            colorbar=dict(title=dict(text="Share"), tickformat=".0%", len=0.7),
            contours=dict(z=dict(show=True, usecolormap=True, project=dict(z=True))),
            text=[[f"{mo} | positions {band}" for mo in months] for band in m.index],
            hovertemplate="%{text}<br>share %{z:.1%}<extra></extra>",
        )
    )
    _scene(fig, f"{metric}: month x chart position", "Month", "Position band", metric)
    step = max(1, len(months) // 8)
    fig.update_layout(scene=dict(
        xaxis=dict(title="Month", tickvals=list(range(0, len(months), step)), ticktext=months[::step], **AXIS),
        yaxis=dict(title="Position band", tickvals=list(range(len(m.index))), ticktext=list(m.index), **AXIS),
        zaxis=dict(title=metric, tickformat=".0%", **AXIS),
        camera=dict(eye=dict(x=1.7, y=-1.7, z=1.0)),
    ))
    return _with_autorotate(fig)


def collab_network_3d(df: pd.DataFrame, min_songs: int = 1, max_nodes: int = 80) -> go.Figure:
    import networkx as nx

    e = K.collab_edges(df)
    e = e[e["songs"] >= min_songs]
    if e.empty:
        return _empty("No collaborations match the current filters")
    G = nx.Graph()
    for r in e.itertuples():
        G.add_edge(r.source, r.target, songs=r.songs)
    lb = K.artist_leaderboard(df).set_index("artist")
    keep = sorted(G.nodes, key=lambda n: (G.degree(n), lb["appearances"].get(n, 0)), reverse=True)[:max_nodes]
    G = G.subgraph(keep).copy()
    pos = K.layout_components_3d(G)

    ex, ey, ez = [], [], []
    for a, b in G.edges:
        ex += [pos[a][0], pos[b][0], None]
        ey += [pos[a][1], pos[b][1], None]
        ez += [pos[a][2], pos[b][2], None]
    traces = [go.Scatter3d(x=ex, y=ey, z=ez, mode="lines", line=dict(color="#AEB8CA", width=3), hoverinfo="none", showlegend=False)]
    for is_uk, color, label in [(True, config.NAVY, "UK artist"), (False, config.CORAL, "International / other")]:
        nodes = [n for n in G if (lb["country"].get(n, "Unknown") == "UK") == is_uk]
        if not nodes:
            continue
        traces.append(
            go.Scatter3d(
                x=[pos[n][0] for n in nodes], y=[pos[n][1] for n in nodes], z=[pos[n][2] for n in nodes],
                mode="markers+text", name=label,
                text=[n if G.degree(n) >= 2 else "" for n in nodes], textposition="top center", textfont=dict(size=9),
                marker=dict(size=[7 + 2.2 * G.degree(n) + min(lb["appearances"].get(n, 0) / 90, 12) for n in nodes],
                            color=color, opacity=0.9, line=dict(width=1, color="white")),
                hovertext=[f"<b>{n}</b><br>{G.degree(n)} collaboration partner(s)<br>{int(lb['appearances'].get(n, 0)):,} slots" for n in nodes],
                hoverinfo="text",
            )
        )
    fig = go.Figure(traces)
    _scene(fig, f"3D collaboration network ({G.number_of_nodes()} artists, {G.number_of_edges()} links)", "", "", "", height=680)
    for ax in ("xaxis", "yaxis", "zaxis"):
        fig.update_layout(scene={ax: dict(visible=False)})
    return _with_autorotate(fig, radius=2.4)
