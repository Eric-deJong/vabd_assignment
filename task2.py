import marimo

__generated_with = "0.19.2"
app = marimo.App(width="full")


@app.cell
def _():
    import marimo as mo
    import altair as alt
    import pandas as pd
    import json
    import networkx as nx
    return alt, json, mo, nx, pd


@app.cell
def _(json):
    with open(r"MC1-data/MC1_graph.json", "r", encoding="utf-8") as _f:
        data = json.load(_f)
    return (data,)


@app.cell
def _(data, nx):
    G = nx.node_link_graph(data, edges="links")
    return (G,)


@app.cell
def _(data, pd):
    nodes_df = pd.DataFrame(data["nodes"])
    return (nodes_df,)


@app.cell
def _(alt):
    def dark_theme(chart):
        return (
            chart
            .configure(background="#0d1117")
            .configure_view(stroke=None, fill="#0d1117")
            .configure_axis(
                domainColor="#30363d",
                gridColor="#21262d",
                tickColor="#30363d",
                labelColor="#8b949e",
                titleColor="#c9d1d9",
                labelFontSize=11,
                titleFontSize=12,
                titleFontWeight="normal",
                labelFont="'Courier New', monospace",
                titleFont="'Courier New', monospace",
            )
            .configure_legend(
                labelColor="#c9d1d9",
                titleColor="#8b949e",
                labelFontSize=11,
                titleFontSize=11,
                fillColor="#161b22",
                strokeColor="#30363d",
                padding=10,
                cornerRadius=6,
                labelFont="'Courier New', monospace",
                titleFont="'Courier New', monospace",
            )
            .configure_title(
                color="#f0f6fc",
                subtitleColor="#8b949e",
                fontSize=16,
                subtitleFontSize=12,
                font="'Courier New', monospace",
                subtitleFont="'Courier New', monospace",
                anchor="start",
                offset=16,
            )
            .configure_header(
                labelColor="#8b949e",
                titleColor="#8b949e",
                labelFont="'Courier New', monospace",
            )
        )
    return (dark_theme,)


@app.cell
def _(G, nodes_df, pd):
    _EDGES = {
        "InStyleOf", "InterpolatesFrom", "CoverOf",
        "DirectlySamples", "LyricalReferenceTo",
    }
    of_node_ids = set(nodes_df[nodes_df["genre"] == "Oceanus Folk"]["id"])

    _inf_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in _EDGES:
            continue
        if _t not in of_node_ids:
            continue
        _sa = G.nodes[_s]
        if _sa.get("genre") == "Oceanus Folk":
            continue
        _yr = _sa.get("release_date")
        _inf_rows.append({
            "source_id":    _s,
            "source_name":  _sa.get("name", "?"),
            "source_genre": _sa.get("genre") or "Unknown",
            "year":         int(_yr) if _yr else None,
            "edge_type":    _a.get("Edge Type"),
        })
    influence_df = pd.DataFrame(_inf_rows).dropna(subset=["year"])
    influence_df["year"] = influence_df["year"].astype(int)

    _out_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in _EDGES:
            continue
        if _s not in of_node_ids:
            continue
        _sa = G.nodes[_s]
        _ta = G.nodes[_t]
        _tg = _ta.get("genre")
        if _tg == "Oceanus Folk":
            continue
        _yr = _sa.get("release_date")
        _out_rows.append({
            "of_song_id":   _s,
            "of_song_name": _sa.get("name", "?"),
            "year":         int(_yr) if _yr else None,
            "edge_type":    _a.get("Edge Type"),
            "target_genre": _tg or "Unknown",
        })
    q3_df = pd.DataFrame(_out_rows).dropna(subset=["year"])
    q3_df["year"] = q3_df["year"].astype(int)

    _art_rows = []
    _inf_ids = set(influence_df["source_id"])
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") != "PerformerOf":
            continue
        if _t not in _inf_ids:
            continue
        _song_attrs = G.nodes[_t]
        _yr = _song_attrs.get("release_date")
        _art_rows.append({
            "artist":       G.nodes[_s].get("name", "?"),
            "song_id":      _t,
            "source_genre": _song_attrs.get("genre") or "Unknown",
            "year":         int(_yr) if _yr else None,
        })
    artist_df = pd.DataFrame(_art_rows).dropna(subset=["year"])
    artist_df["year"] = artist_df["year"].astype(int)

    print(f"Inward events : {len(influence_df):,}")
    print(f"Outward events: {len(q3_df):,}")
    print(f"Artist rows   : {len(artist_df):,}")
    return artist_df, influence_df, of_node_ids, q3_df


# Q2a — SPREAD OF INFLUENCE OVER TIME

@app.cell
def _(mo):
    mo.md("""
    ---
    ## Q1a — The Spread of Oceanus Folk Influence Over Time
    *Was the influence intermittent, or a gradual rise?*

    """)
    return


@app.cell
def _(influence_df, mo):
    q1_edge_filter = mo.ui.dropdown(
        options=["All"] + sorted(influence_df["edge_type"].dropna().unique().tolist()),
        value="All",
        label="Influence edge type",
    )
    q1_edge_filter
    return (q1_edge_filter,)


@app.cell
def _(influence_df, pd, q1_edge_filter):
    _base = (
        influence_df if q1_edge_filter.value == "All"
        else influence_df[influence_df["edge_type"] == q1_edge_filter.value]
    )
    _agg = (
        _base.groupby("year")
        .agg(total=("source_id", "count"), unique_genres=("source_genre", "nunique"))
        .reset_index()
    )
    _fill = pd.DataFrame({"year": range(int(_base["year"].min()), int(_base["year"].max()) + 1)})
    q1_by_year = _fill.merge(_agg, on="year", how="left").fillna(0)
    q1_by_year["total"]         = q1_by_year["total"].astype(int)
    q1_by_year["unique_genres"] = q1_by_year["unique_genres"].astype(int)
    q1_by_year["cumulative"]    = q1_by_year["total"].cumsum()

    q1_genre_year = (
        _base.groupby(["year", "source_genre"])
        .size().reset_index(name="count")
    )
    return q1_by_year, q1_genre_year


@app.cell
def _(alt, dark_theme, pd, q1_by_year, q1_genre_year):
    _XDOM  = [1990, 2041]
    _brush = alt.selection_interval(encodings=["x"], name="q1_brush")

    _ref = pd.DataFrame({"year": [2028], "label": ["◀  Sailor viral, 2028"]})
    _rule = (
        alt.Chart(_ref)
        .mark_rule(color="#f5a623", strokeWidth=1.8, strokeDash=[4, 3])
        .encode(x=alt.X("year:Q", scale=alt.Scale(domain=_XDOM)))
    )
    _rlabel = (
        alt.Chart(_ref)
        .mark_text(align="right", dx=-4, dy=-100,
                   color="#f5a623", fontSize=11, fontWeight="bold",
                   font="'Courier New', monospace")
        .encode(x="year:Q", text="label:N")
    )

    _bars = (
        alt.Chart(q1_by_year)
        .mark_bar(opacity=0.9, binSpacing=1)
        .encode(
            x=alt.X("year:Q",
                    scale=alt.Scale(domain=_XDOM),
                    axis=alt.Axis(format="d", title=None, labelAngle=0)),
            y=alt.Y("total:Q",
                    axis=alt.Axis(title="Influence events", titleColor="#c9d1d9")),
            color=alt.condition(
                _brush,
                alt.Color("total:Q",
                          scale=alt.Scale(scheme="viridis",
                                          domain=[0, int(q1_by_year["total"].max())]),
                          legend=None),
                alt.value("#21262d"),
            ),
            tooltip=[
                alt.Tooltip("year:Q", format="d", title="Year"),
                alt.Tooltip("total:Q", title="Events"),
                alt.Tooltip("unique_genres:Q", title="Genres reached"),
                alt.Tooltip("cumulative:Q", title="Cumulative"),
            ],
        )
        .add_params(_brush)
        .properties(width=820, height=240)
    )

    _gl = (
        alt.Chart(q1_by_year)
        .mark_line(color="#ff7b72", strokeWidth=2.5,
                   point=alt.OverlayMarkDef(color="#ff7b72", size=30, opacity=0.7))
        .encode(
            x=alt.X("year:Q", scale=alt.Scale(domain=_XDOM)),
            y=alt.Y("unique_genres:Q",
                    axis=alt.Axis(title="Genres reached (line)",
                                  titleColor="#ff7b72", orient="right")),
        )
    )

    _timeline = (
        alt.layer(_bars, _gl, _rule, _rlabel)
        .resolve_scale(y="independent")
        .properties(
            title=alt.TitleParams(
                "How Many Songs Referenced Oceanus Folk Each Year?",
                subtitle="Bars = total events · Colour intensity = volume · "
                         "Red line = genres reached · Brush to filter below",
                fontSize=17, subtitleFontSize=12,
            ),
            width=820, height=240,
        )
    )

    _top_genres = (
        q1_genre_year.groupby("source_genre")["count"]
        .sum().nlargest(12).index.tolist()
    )
    _breakdown = (
        alt.Chart(q1_genre_year[q1_genre_year["source_genre"].isin(_top_genres)])
        .mark_bar(binSpacing=1)
        .encode(
            x=alt.X("year:Q",
                    scale=alt.Scale(domain=_XDOM),
                    axis=alt.Axis(format="d", title="Year", labelAngle=0)),
            y=alt.Y("count:Q", axis=alt.Axis(title="Songs", titleColor="#c9d1d9")),
            color=alt.Color(
                "source_genre:N",
                scale=alt.Scale(scheme="tableau20"),
                legend=alt.Legend(title="Genre", columns=2, orient="right"),
            ),
            tooltip=["year:Q", "source_genre:N", "count:Q"],
        )
        .transform_filter(_brush)
        .properties(
            title=alt.TitleParams("Genre Breakdown — brush the chart above", fontSize=14),
            width=820, height=210,
        )
    )

    dark_theme(alt.vconcat(_timeline, _breakdown, spacing=6))
    return


# Q2b — MOST INFLUENCED GENRES & ARTISTS

@app.cell
def _(mo):
    mo.md("""
    ---
    ## Q1b — Which Genres and Artists Were Most Influenced?
    """)
    return


@app.cell
def _(influence_df, mo):
    q2_top_n = mo.ui.slider(5, 20, step=1, value=12, label="Top N artists")
    q2_year  = mo.ui.range_slider(
        int(influence_df["year"].min()), int(influence_df["year"].max()),
        step=1,
        value=[int(influence_df["year"].min()), int(influence_df["year"].max())],
        label="Year window",
    )
    mo.hstack([q2_top_n, q2_year], gap="3rem")
    return q2_top_n, q2_year


@app.cell
def _(artist_df, influence_df, pd, q2_top_n, q2_year):
    _y0, _y1 = q2_year.value
    _inf = influence_df[(influence_df["year"] >= _y0) & (influence_df["year"] <= _y1)]

    q2_genre_counts = (
        _inf.groupby("source_genre")
        .agg(count=("source_id", "count"))
        .reset_index()
        .sort_values("count", ascending=False)
    )

    _art = artist_df[(artist_df["year"] >= _y0) & (artist_df["year"] <= _y1)]
    _top = _art.groupby("artist")["song_id"].count().nlargest(q2_top_n.value).index.tolist()
    _at  = _art[_art["artist"].isin(_top)]

    _artist_totals = (
        _at.groupby("artist")
        .agg(count=("song_id", "count"))
        .reset_index()
    )
    _artist_genre = (
        _at.groupby(["artist", "source_genre"])
        .size().reset_index(name="_n")
        .sort_values("_n", ascending=False)
        .groupby("artist").first()
        .reset_index()[["artist", "source_genre"]]
    )
    q2_artist_counts = (
        _artist_totals
        .merge(_artist_genre, on="artist")
        .sort_values("count", ascending=False)
    )

    q2_artist_time = (
        _at.groupby(["artist", "source_genre", "year"])
        .agg(count=("song_id", "count"))
        .reset_index()
    )
    q2_top_names = _top
    return q2_artist_counts, q2_artist_time, q2_genre_counts, q2_top_names


@app.cell
def _(alt, dark_theme, q2_artist_counts, q2_artist_time,
      q2_genre_counts, q2_top_names):

    _sel = alt.selection_point(fields=["source_genre"], name="q2_sel", empty=True)

    _gchart = (
        alt.Chart(q2_genre_counts.head(20))
        .mark_bar(height=18, cornerRadiusEnd=4)
        .encode(
            x=alt.X("count:Q", axis=alt.Axis(title="Songs referencing OF")),
            y=alt.Y("source_genre:N", sort="-x", axis=alt.Axis(title=None)),
            color=alt.condition(
                _sel,
                alt.Color("source_genre:N",
                          scale=alt.Scale(scheme="tableau20"), legend=None),
                alt.value("#21262d"),
            ),
            opacity=alt.condition(_sel, alt.value(1.0), alt.value(0.35)),
            tooltip=["source_genre:N", alt.Tooltip("count:Q", title="Songs")],
        )
        .add_params(_sel)
        .properties(
            width=300, height=alt.Step(26),
            title=alt.TitleParams(
                "Most Influenced Genres",
                subtitle="Click to filter →",
                fontSize=15, subtitleFontSize=11,
            ),
        )
    )

    _achart = (
        alt.Chart(q2_artist_counts)
        .mark_bar(height=18, cornerRadiusEnd=4)
        .encode(
            x=alt.X("count:Q",
                    axis=alt.Axis(title="Songs referencing OF", tickMinStep=1)),
            y=alt.Y("artist:N", sort="-x", axis=alt.Axis(title=None)),
            color=alt.Color(
                "count:Q",
                scale=alt.Scale(scheme="viridis"),
                legend=None,
            ),
            tooltip=["artist:N", "source_genre:N",
                     alt.Tooltip("count:Q", title="Total songs")],
        )
        .transform_filter(_sel)
        .properties(
            width=320, height=alt.Step(26),
            title=alt.TitleParams(
                "Top Artists",
                subtitle="Filtered by selected genre · brighter = more songs",
                fontSize=15, subtitleFontSize=11,
            ),
        )
    )

    _heatmap = (
        alt.Chart(q2_artist_time[q2_artist_time["artist"].isin(q2_top_names)])
        .mark_rect(cornerRadius=2)
        .encode(
            x=alt.X("year:O", axis=alt.Axis(title="Year", labelAngle=-45)),
            y=alt.Y("artist:N", sort="-x", axis=alt.Axis(title=None)),
            color=alt.Color(
                "count:Q",
                scale=alt.Scale(scheme="viridis"),
                legend=None,
            ),
            opacity=alt.condition(_sel, alt.value(1.0), alt.value(0.15)),
            tooltip=["artist:N", "source_genre:N", "year:O",
                     alt.Tooltip("count:Q", title="Songs")],
        )
        .transform_filter(_sel)
        .properties(
            width=740, height=alt.Step(26),
            title=alt.TitleParams(
                "When Did Artists Reference Oceanus Folk?",
                subtitle="Each cell = songs that year · brighter = more active · click a genre to filter",
                fontSize=15, subtitleFontSize=11,
            ),
        )
    )

    dark_theme(
        alt.vconcat(
            alt.hconcat(_gchart, _achart, spacing=28)
            .resolve_scale(y="independent", color="independent"),
            _heatmap,
            spacing=24,
        )
    )
    return


# Q2c — HOW HAS OCEANUS FOLK ITSELF CHANGED?

@app.cell
def _(mo):
    mo.md("""
    ---
    ## Q1c — How Has Oceanus Folk Changed?
    *What external genres began inspiring OF after Sailor's breakthrough?*
    """)
    return


@app.cell
def _(mo):
    era_cutoff = mo.ui.slider(
        start=2020, stop=2035, step=1, value=2028,
        label="Era cutoff year",
    )
    q3_edge_dd = mo.ui.dropdown(
        options=["All", "InStyleOf", "InterpolatesFrom", "CoverOf",
                 "DirectlySamples", "LyricalReferenceTo"],
        value="All",
        label="Edge type",
    )
    mo.hstack([era_cutoff, q3_edge_dd], gap="3rem")
    return era_cutoff, q3_edge_dd


@app.cell
def _(era_cutoff, pd, q3_df, q3_edge_dd):
    _c    = era_cutoff.value
    _base = q3_df if q3_edge_dd.value == "All" else q3_df[q3_df["edge_type"] == q3_edge_dd.value]

    _top12 = _base["target_genre"].value_counts().head(12).index.tolist()
    _b     = _base[_base["target_genre"].isin(_top12)].copy()
    _b["era"] = _b["year"].apply(lambda _y: f"Post-{_c}" if _y >= _c else f"Pre-{_c}")

    _pre  = _b[_b["era"] == f"Pre-{_c}"].groupby("target_genre").size().rename("pre")
    _post = _b[_b["era"] == f"Post-{_c}"].groupby("target_genre").size().rename("post")

    q3_compare = (
        pd.concat([_pre, _post], axis=1)
        .reindex(_top12).fillna(0).astype(int).reset_index()
    )
    q3_compare.columns = ["target_genre", "pre_count", "post_count"]
    q3_compare["pct_change"] = (
        (q3_compare["post_count"] - q3_compare["pre_count"])
        / (q3_compare["pre_count"] + 1) * 100
    ).round(1)

    _xmax = int(max(q3_compare["pre_count"].max(), q3_compare["post_count"].max()) * 1.1) + 1
    _genre_order = q3_compare.sort_values("post_count", ascending=False)["target_genre"].tolist()

    q3_time       = _b.groupby(["year", "target_genre"]).size().reset_index(name="count")
    q3_top12      = _top12
    q3_xmax       = _xmax
    q3_genre_order = _genre_order

    return q3_compare, q3_genre_order, q3_time, q3_top12, q3_xmax


@app.cell
def _(alt, dark_theme, era_cutoff, pd,
      q3_compare, q3_genre_order, q3_time, q3_top12, q3_xmax):

    _c = era_cutoff.value

    _pre_bar = (
        alt.Chart(q3_compare)
        .mark_bar(color="#388bfd", opacity=0.88, height=17, cornerRadiusEnd=4)
        .encode(
            x=alt.X("pre_count:Q",
                    scale=alt.Scale(domain=[0, q3_xmax]),
                    axis=alt.Axis(title=f"Songs (Pre-{_c})", titleColor="#388bfd")),
            y=alt.Y("target_genre:N", sort=q3_genre_order, axis=alt.Axis(title=None)),
            tooltip=["target_genre:N", alt.Tooltip("pre_count:Q", title=f"Pre-{_c}")],
        )
        .properties(
            width=230, height=alt.Step(24),
            title=alt.TitleParams(f"Pre-{_c}", fontSize=15, color="#388bfd"),
        )
    )

    _post_bar = (
        alt.Chart(q3_compare)
        .mark_bar(color="#ff7b72", opacity=0.88, height=17, cornerRadiusEnd=4)
        .encode(
            x=alt.X("post_count:Q",
                    scale=alt.Scale(domain=[0, q3_xmax]),
                    axis=alt.Axis(title=f"Songs (Post-{_c})", titleColor="#ff7b72")),
            y=alt.Y("target_genre:N", sort=q3_genre_order,
                    axis=alt.Axis(title=None, labels=False, ticks=False)),
            tooltip=["target_genre:N", alt.Tooltip("post_count:Q", title=f"Post-{_c}")],
        )
        .properties(
            width=230, height=alt.Step(24),
            title=alt.TitleParams(f"Post-{_c}", fontSize=15, color="#ff7b72"),
        )
    )

    _pct = (
        alt.Chart(q3_compare)
        .mark_bar(height=17, cornerRadiusEnd=4)
        .encode(
            x=alt.X("pct_change:Q", axis=alt.Axis(title="% Change", format=".0f")),
            y=alt.Y("target_genre:N", sort=q3_genre_order,
                    axis=alt.Axis(title=None, labels=False, ticks=False)),
            color=alt.condition(
                alt.datum.pct_change >= 0,
                alt.value("#3fb950"),
                alt.value("#da3633"),
            ),
            tooltip=[
                "target_genre:N",
                alt.Tooltip("pre_count:Q",  title=f"Pre-{_c}"),
                alt.Tooltip("post_count:Q", title=f"Post-{_c}"),
                alt.Tooltip("pct_change:Q", title="% Change", format=".1f"),
            ],
        )
        .properties(
            width=170, height=alt.Step(24),
            title=alt.TitleParams("% Change", fontSize=15),
        )
    )
    _zero = (
        alt.Chart(pd.DataFrame({"x": [0]}))
        .mark_rule(color="#30363d", strokeWidth=1.5)
        .encode(x="x:Q")
    )

    _comparison = (
        alt.hconcat(_pre_bar, _post_bar, alt.layer(_pct, _zero), spacing=14)
        .resolve_scale(y="shared")
        .properties(
            title=alt.TitleParams(
                f"What Genres Inspire Oceanus Folk? — Pre vs Post {_c}",
                subtitle="Green % = genre grew in OF's palette · "
                         "Red % = genre shrank · Shared y-axis for direct comparison",
                fontSize=17, subtitleFontSize=12,
            )
        )
    )

    _XDOM3 = [1990, 2041]
    _rdf   = pd.DataFrame({"year": [2028], "label": ["Sailor viral →"]})
    _rrule = (
        alt.Chart(_rdf)
        .mark_rule(color="#f5a623", strokeWidth=1.8, strokeDash=[5, 3])
        .encode(x=alt.X("year:Q", scale=alt.Scale(domain=_XDOM3)))
    )
    _rlbl = (
        alt.Chart(_rdf)
        .mark_text(align="right", dx=-6, dy=-105,
                   color="#f5a623", fontSize=11, fontWeight="bold",
                   font="'Courier New', monospace")
        .encode(x="year:Q", text="label:N")
    )
    _area = (
        alt.Chart(q3_time[q3_time["target_genre"].isin(q3_top12)])
        .mark_area(opacity=0.9, interpolate="monotone")
        .encode(
            x=alt.X("year:Q",
                    scale=alt.Scale(domain=_XDOM3),
                    axis=alt.Axis(format="d", title="Year", labelAngle=0)),
            y=alt.Y("count:Q", stack="normalize",
                    axis=alt.Axis(title="Share of inspiration", format="%")),
            color=alt.Color(
                "target_genre:N",
                scale=alt.Scale(scheme="tableau20"),
                legend=alt.Legend(title="Genre", orient="right", columns=1),
            ),
            tooltip=["year:Q", "target_genre:N", "count:Q"],
        )
        .properties(
            width=820, height=300,
            title=alt.TitleParams(
                "Oceanus Folk's Inspiration Mix Over Time",
                subtitle="Each band = share of OF songs drawing from that genre · "
                         "Normalised to 100% per year",
                fontSize=17, subtitleFontSize=12,
            ),
        )
    )

    dark_theme(
        alt.vconcat(
            _comparison,
            alt.layer(_area, _rrule, _rlbl),
            spacing=28,
        )
    )
    return


if __name__ == "__main__":
    app.run()