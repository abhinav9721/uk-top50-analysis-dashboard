"""Phase 8: Plotly figures (light theme) used by the Streamlit dashboard."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from . import config, kpis as K

FONT = dict(family="Inter, Helvetica, Arial, sans-serif", color=config.NAVY, size=13)


def _style(fig: go.Figure, height: int = 380, legend: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        font=FONT,
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, x=0),
        title=dict(font=dict(size=16, color=config.NAVY), x=0.0),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D9DEE7")
    fig.update_yaxes(gridcolor="#EEF1F6", zeroline=False)
    return fig


def _empty(msg: str = "No data for the current filters") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(size=15, color=config.SLATE))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _style(fig, 300, legend=False)


# ------------------------------------------------------------------ artists --
def artist_bar(lb: pd.DataFrame, top_n: int = 15) -> go.Figure:
    if lb.empty:
        return _empty()
    d = lb.head(top_n).iloc[::-1]
    fig = px.bar(
        d, x="appearances", y="artist", orientation="h", text="share_pct",
        color="country", color_discrete_map={"UK": config.NAVY, "US": config.CORAL},
        hover_data={"days_on_chart": True, "unique_songs": True, "best_position": True, "share_pct": ":.2f"},
        title=f"Top {min(top_n, len(lb))} artists by playlist appearances",
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_layout(yaxis_title=None, xaxis_title="Playlist slots (artist-credits)", legend_title="Origin")
    return _style(fig, 30 * len(d) + 130)


def lorenz_chart(df: pd.DataFrame) -> go.Figure:
    lz = K.lorenz_curve(df)
    if lz.empty:
        return _empty()
    g = K.gini(df)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=lz["artist_pct"], y=lz["appearance_pct"], mode="lines", name="Actual",
                             line=dict(color=config.CORAL, width=3), fill="tozeroy", fillcolor="rgba(228,87,46,0.10)"))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Perfect equality",
                             line=dict(color=config.SLATE, dash="dash")))
    fig.update_layout(title=f"Inequality of artist presence (Gini = {g:.2f})",
                      xaxis_title="Cumulative share of artists", yaxis_title="Cumulative share of appearances")
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(tickformat=".0%")
    return _style(fig, 360)


def concentration_trend(df: pd.DataFrame) -> go.Figure:
    d = K.daily_hhi(df)
    if d.empty:
        return _empty()
    d = d.set_index("date").resample("W").mean().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d["date"], y=d["hhi"], name="Daily HHI (weekly avg)", line=dict(color=config.NAVY, width=2.5)))
    fig.add_trace(go.Scatter(x=d["date"], y=d["cr5"] * 100, name="Top-5 share % (weekly avg)", yaxis="y2",
                             line=dict(color=config.GOLD, width=2.5)))
    fig.update_layout(
        title="Daily artist concentration over time",
        yaxis=dict(title="HHI (x 10,000)"),
        yaxis2=dict(title="Top-5 share (%)", overlaying="y", side="right", showgrid=False),
    )
    return _style(fig, 340)


def unique_artists_trend(df: pd.DataFrame) -> go.Figure:
    d = K.daily_artist_diversity(df)
    if d.empty:
        return _empty()
    d = d.set_index("date").resample("W").mean().reset_index()
    fig = px.area(d, x="date", y="unique_artists", title="Unique artists per day (weekly average)")
    fig.update_traces(line_color=config.TEAL, fillcolor="rgba(23,163,152,0.18)")
    fig.update_layout(yaxis_title="Unique artists", xaxis_title=None)
    return _style(fig, 320, legend=False)


def artist_timeline(df: pd.DataFrame, artists: list[str]) -> go.Figure:
    ex = K.explode_artists(df)
    ex = ex[ex["artist_name"].isin(artists)]
    if ex.empty:
        return _empty()
    t = ex.groupby([pd.Grouper(key="date", freq="MS"), "artist_name"]).size().rename("slots").reset_index()
    fig = px.line(t, x="date", y="slots", color="artist_name", markers=True,
                  color_discrete_sequence=config.PALETTE, title="Monthly playlist slots - selected artists")
    fig.update_layout(xaxis_title=None, yaxis_title="Slots per month", legend_title=None)
    return _style(fig, 340)


# ------------------------------------------------------------------- origin --
def origin_donut(df: pd.DataFrame) -> go.Figure:
    c = df[df["origin"] != "Unclassified"]
    if c.empty:
        return _empty()
    t = c["origin"].value_counts().reset_index()
    t.columns = ["origin", "slots"]
    fig = px.pie(t, names="origin", values="slots", hole=0.55, color="origin",
                 color_discrete_map=config.ORIGIN_COLORS, title="Domestic vs international share of slots")
    fig.update_traces(textinfo="percent", sort=False)
    return _style(fig, 340)


def origin_trend(df: pd.DataFrame) -> go.Figure:
    t = K.origin_over_time(df)
    if t.empty:
        return _empty()
    fig = px.area(t, x="date", y="share", color="origin", color_discrete_map=config.ORIGIN_COLORS,
                  title="Origin mix over time (monthly)")
    fig.update_yaxes(tickformat=".0%", title="Share of slots")
    fig.update_layout(xaxis_title=None, legend_title=None)
    return _style(fig, 340)


def origin_by_rank(df: pd.DataFrame) -> go.Figure:
    t = K.origin_by_rank_group(df)
    if t.empty:
        return _empty()
    m = t.melt(id_vars="rank_group", var_name="origin", value_name="share")
    fig = px.bar(m, x="rank_group", y="share", color="origin", barmode="stack",
                 color_discrete_map=config.ORIGIN_COLORS, title="Origin mix by rank group")
    fig.update_yaxes(tickformat=".0%", title="Share")
    fig.update_layout(xaxis_title=None, legend_title=None)
    return _style(fig, 340)


def country_bar(df: pd.DataFrame, top_n: int = 12) -> go.Figure:
    t = K.country_breakdown(df).head(top_n).iloc[::-1]
    if t.empty:
        return _empty()
    fig = px.bar(t, x="appearances", y="artist_country", orientation="h", text="share_pct",
                 title="Artist home country (credited appearances)")
    fig.update_traces(marker_color=config.NAVY, texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_layout(xaxis_title="Appearances", yaxis_title=None)
    return _style(fig, 30 * len(t) + 120, legend=False)


# ------------------------------------------------------------ collaboration --
def collab_rank_chart(df: pd.DataFrame) -> go.Figure:
    t = K.collab_by_rank_group(df)
    if t.empty:
        return _empty()
    fig = px.bar(t, x="rank_group", y="collab_ratio", text="collab_ratio", title="Collaboration frequency by rank group")
    fig.update_traces(marker_color=[config.NAVY, config.NAVY, config.NAVY, config.CORAL][: len(t)],
                      texttemplate="%{text:.1%}", textposition="outside")
    fig.update_yaxes(tickformat=".0%", title="Share of slots that are collaborations")
    fig.update_layout(xaxis_title=None)
    return _style(fig, 340, legend=False)


def collab_trend(df: pd.DataFrame) -> go.Figure:
    t = K.collab_over_time(df)
    if t.empty:
        return _empty()
    fig = px.line(t, x="date", y="collab_ratio", title="Collaboration ratio over time (weekly)")
    fig.update_traces(line_color=config.TEAL, line_width=2.5)
    fig.update_yaxes(tickformat=".0%", title="Collaboration ratio")
    fig.update_layout(xaxis_title=None)
    return _style(fig, 320, legend=False)


def collab_size_chart(df: pd.DataFrame) -> go.Figure:
    t = df[df["n_artists"] > 0]["n_artists"].value_counts().sort_index().rename_axis("artists").reset_index(name="slots")
    if t.empty:
        return _empty()
    t["label"] = t["artists"].map(lambda n: "Solo" if n == 1 else f"{n} artists")
    fig = px.bar(t, x="label", y="slots", text="slots", title="Tracks by number of credited artists")
    fig.update_traces(marker_color=config.NAVY, textposition="outside")
    fig.update_layout(xaxis_title=None, yaxis_title="Slots")
    return _style(fig, 320, legend=False)


def collab_network(df: pd.DataFrame, min_songs: int = 1, max_nodes: int = 60) -> go.Figure:
    import networkx as nx

    e = K.collab_edges(df)
    e = e[e["songs"] >= min_songs]
    if e.empty:
        return _empty("No collaborations match the current filters")
    G = nx.Graph()
    for r in e.itertuples():
        G.add_edge(r.source, r.target, songs=r.songs, days=r.days)
    # keep the most connected / most present nodes so the picture stays readable
    lb = K.artist_leaderboard(df).set_index("artist")
    score = {n: (G.degree(n), lb["appearances"].get(n, 0)) for n in G}
    keep = sorted(G.nodes, key=lambda n: score[n], reverse=True)[:max_nodes]
    G = G.subgraph(keep).copy()
    pos = K.layout_components(G)

    ex, ey = [], []
    for a, b in G.edges:
        ex += [pos[a][0], pos[b][0], None]
        ey += [pos[a][1], pos[b][1], None]
    edge_trace = go.Scatter(x=ex, y=ey, mode="lines", line=dict(width=1.2, color="#C5CCD8"), hoverinfo="none", showlegend=False)

    traces = [edge_trace]
    for origin_key, color in [("UK", config.NAVY), ("Other", config.CORAL)]:
        nodes = [n for n in G if (lb["country"].get(n, "Unknown") == "UK") == (origin_key == "UK")]
        if not nodes:
            continue
        traces.append(go.Scatter(
            x=[pos[n][0] for n in nodes], y=[pos[n][1] for n in nodes], mode="markers+text",
            text=[n if G.degree(n) >= 2 or lb["appearances"].get(n, 0) > 300 else "" for n in nodes],
            textposition="top center", textfont=dict(size=10),
            marker=dict(size=[10 + 2.2 * G.degree(n) + min(lb["appearances"].get(n, 0) / 60, 16) for n in nodes],
                        color=color, line=dict(width=1, color="white"), opacity=0.92),
            hovertext=[f"<b>{n}</b><br>Collab partners: {G.degree(n)}<br>Appearances: {int(lb['appearances'].get(n, 0))}" for n in nodes],
            hoverinfo="text", name="UK artist" if origin_key == "UK" else "International / other",
        ))
    fig = go.Figure(traces)
    fig.update_layout(title=f"Artist collaboration network ({G.number_of_nodes()} artists, {G.number_of_edges()} links)")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _style(fig, 560)


# ----------------------------------------------------------------- explicit --
def explicit_donut(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty()
    t = df["explicit_label"].value_counts().reset_index()
    t.columns = ["type", "slots"]
    fig = px.pie(t, names="type", values="slots", hole=0.55, color="type",
                 color_discrete_map={"Explicit": config.CORAL, "Clean": config.NAVY}, title="Explicit vs clean (share of slots)")
    fig.update_traces(textinfo="percent")
    return _style(fig, 320)


def explicit_rank_chart(df: pd.DataFrame) -> go.Figure:
    t = K.explicit_by_rank_group(df)
    if t.empty:
        return _empty()
    fig = px.bar(t, x="rank_group", y="explicit_share", text="explicit_share", title="Explicit share by rank group")
    fig.update_traces(marker_color=config.CORAL, texttemplate="%{text:.1%}", textposition="outside")
    fig.update_yaxes(tickformat=".0%", title="Explicit share")
    fig.update_layout(xaxis_title=None)
    return _style(fig, 320, legend=False)


def explicit_position_chart(df: pd.DataFrame) -> go.Figure:
    t = K.explicit_by_position(df)
    if t.empty:
        return _empty()
    t["smooth"] = t["explicit_share"].rolling(5, center=True, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=t["position"], y=t["explicit_share"], name="Explicit share", marker_color="rgba(228,87,46,0.35)"))
    fig.add_trace(go.Scatter(x=t["position"], y=t["smooth"], name="5-position average", line=dict(color=config.NAVY, width=3)))
    fig.update_layout(title="Explicit share at each playlist position", xaxis_title="Position (1 = top)")
    fig.update_yaxes(tickformat=".0%", title="Explicit share")
    return _style(fig, 340)


def explicit_trend(df: pd.DataFrame) -> go.Figure:
    t = K.explicit_over_time(df)
    if t.empty:
        return _empty()
    fig = px.line(t, x="date", y="explicit_share", title="Explicit share over time (weekly)")
    fig.update_traces(line_color=config.CORAL, line_width=2.5)
    fig.update_yaxes(tickformat=".0%", title="Explicit share")
    fig.update_layout(xaxis_title=None)
    return _style(fig, 320, legend=False)


# -------------------------------------------------------------- album/format --
def format_donut(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty()
    t = df["format"].value_counts().reset_index()
    t.columns = ["format", "slots"]
    fig = px.pie(t, names="format", values="slots", hole=0.55, color="format",
                 color_discrete_map={"Single": config.CORAL, "Album": config.NAVY, "Compilation": config.GOLD},
                 title="Release format (share of slots)")
    fig.update_traces(textinfo="percent")
    return _style(fig, 320)


def format_rank_chart(df: pd.DataFrame) -> go.Figure:
    t = K.format_by_rank_group(df)
    if t.empty:
        return _empty()
    m = t.melt(id_vars="rank_group", var_name="format", value_name="share")
    fig = px.bar(m, x="rank_group", y="share", color="format", barmode="stack",
                 color_discrete_map={"Single": config.CORAL, "Album": config.NAVY, "Compilation": config.GOLD},
                 title="Release format by rank group")
    fig.update_yaxes(tickformat=".0%", title="Share")
    fig.update_layout(xaxis_title=None, legend_title=None)
    return _style(fig, 320)


def format_trend(df: pd.DataFrame) -> go.Figure:
    t = K.format_over_time(df)
    if t.empty:
        return _empty()
    fig = px.area(t, x="date", y="share", color="format",
                  color_discrete_map={"Single": config.CORAL, "Album": config.NAVY, "Compilation": config.GOLD},
                  title="Release format over time (monthly)")
    fig.update_yaxes(tickformat=".0%", title="Share of slots")
    fig.update_layout(xaxis_title=None, legend_title=None)
    return _style(fig, 320)


def album_size_chart(df: pd.DataFrame) -> go.Figure:
    t = K.size_bucket_profile(df)
    if t.empty:
        return _empty()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=t["album_size_bucket"].astype(str), y=t["slot_share"], name="Share of slots",
                         marker_color=config.NAVY, text=[f"{v:.0%}" for v in t["slot_share"]], textposition="outside"))
    fig.add_trace(go.Scatter(x=t["album_size_bucket"].astype(str), y=t["avg_position"], name="Avg position (right axis)",
                             yaxis="y2", mode="lines+markers", line=dict(color=config.CORAL, width=3)))
    fig.update_layout(title="Album size (tracks on parent release) vs playlist presence",
                      yaxis=dict(title="Share of slots", tickformat=".0%"),
                      yaxis2=dict(title="Average position", overlaying="y", side="right", showgrid=False, autorange="reversed"))
    return _style(fig, 360)


# ----------------------------------------------------------------- duration --
def duration_hist(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return _empty()
    fig = px.histogram(df, x="duration_min", nbins=45, title="Track duration distribution")
    fig.update_traces(marker_color=config.NAVY, opacity=0.9)
    med = df["duration_min"].median()
    fig.add_vline(x=med, line_dash="dash", line_color=config.CORAL, annotation_text=f"median {med:.2f} min")
    fig.update_layout(xaxis_title="Minutes", yaxis_title="Slots")
    return _style(fig, 340, legend=False)


def duration_bucket_chart(df: pd.DataFrame) -> go.Figure:
    t = K.duration_bucket_profile(df)
    if t.empty:
        return _empty()
    fig = px.bar(t, x="duration_bucket", y="slot_share", text="slot_share", title="Share of slots by duration bucket")
    fig.update_traces(marker_color=config.TEAL, texttemplate="%{text:.0%}", textposition="outside")
    fig.update_yaxes(tickformat=".0%", title="Share of slots")
    fig.update_layout(xaxis_title=None)
    return _style(fig, 340, legend=False)


def duration_popularity_heatmap(df: pd.DataFrame) -> go.Figure:
    t = K.duration_vs_popularity(df)
    if t.empty:
        return _empty()
    p = t.pivot(index="popularity_bucket", columns="duration_bucket", values="slots").fillna(0)
    p = p.div(p.sum(axis=1), axis=0)
    fig = px.imshow(p, text_auto=".0%", aspect="auto", color_continuous_scale=["#FFFFFF", config.TEAL],
                    title="Duration mix within each popularity bucket")
    fig.update_layout(xaxis_title="Duration bucket", yaxis_title="Popularity bucket", coloraxis_showscale=False)
    return _style(fig, 340, legend=False)


def duration_trend(df: pd.DataFrame) -> go.Figure:
    t = K.duration_over_time(df)
    if t.empty:
        return _empty()
    fig = px.line(t, x="date", y="avg_duration_min", markers=True, title="Average track length over time (monthly)")
    fig.update_traces(line_color=config.NAVY)
    fig.update_layout(xaxis_title=None, yaxis_title="Minutes")
    return _style(fig, 320, legend=False)


def duration_position_scatter(df: pd.DataFrame) -> go.Figure:
    s = df.drop_duplicates("song_key")
    if s.empty:
        return _empty()
    fig = px.scatter(s, x="duration_min", y="popularity_clean", color="explicit_label", opacity=0.55,
                     color_discrete_map={"Explicit": config.CORAL, "Clean": config.NAVY},
                     hover_data=["song", "artist"], title="Duration vs popularity (one dot per song)")
    fig.update_layout(xaxis_title="Minutes", yaxis_title="Popularity score", legend_title=None)
    return _style(fig, 340)


def kpi_radar(components: dict) -> go.Figure:
    if not components:
        return _empty()
    labels = list(components)
    vals = [components[k] for k in labels]
    fig = go.Figure(go.Scatterpolar(r=vals + vals[:1], theta=labels + labels[:1], fill="toself",
                                    line=dict(color=config.CORAL), fillcolor="rgba(228,87,46,0.2)"))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 1], tickformat=".0%")), title="Content Variety Index - components")
    return _style(fig, 340, legend=False)
