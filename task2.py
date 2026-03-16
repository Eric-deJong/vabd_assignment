import marimo

__generated_with = "0.20.4"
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


@app.function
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


@app.cell
def _(nodes_df):
    # Here we include only edges of interest which show "influence"
    EDGES = {
        "InStyleOf", "InterpolatesFrom", "CoverOf",
        "DirectlySamples", "LyricalReferenceTo",
    }
    oceanusfolk_node_ids = set(nodes_df[nodes_df["genre"] == "Oceanus Folk"]["id"])
    return EDGES, oceanusfolk_node_ids


@app.cell
def _(EDGES, G, oceanusfolk_node_ids, pd):
    # _s = source node
    # _t = target node
    # _a = edge attribute
    _inf_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in EDGES: # Ignore if not edges of interest
            continue
        if _t not in oceanusfolk_node_ids: # Target node here must be Oceanus Folk otherwise it does not show influencing Oceanus Folk
            continue
        _sa = G.nodes[_s] # Here we just get the song attributes.
        if _sa.get("genre") == "Oceanus Folk": # We skip it if the source is also Oceanus Folk. We only want external sources  influencing OF.
            continue
        _yr = _sa.get("release_date")
        # Register for all others the info we care about
        _inf_rows.append({
            "source_id":    _s,
            "source_name":  _sa.get("name", "?"),
            "source_genre": _sa.get("genre") or "Unknown",
            "year":         int(_yr) if _yr else None,
            "edge_type":    _a.get("Edge Type"),
        })
    influence_df = pd.DataFrame(_inf_rows).dropna(subset=["year"]) # Here we drop the songs with no year, since we cannot include them in a timeline
    influence_df["year"] = influence_df["year"].astype(int)    # Convert year to type int
    # So influence_df is every song from outside Oceanus Folk that referenced an OF song, and when.
    return (influence_df,)


@app.cell
def _(EDGES, G, oceanusfolk_node_ids, pd):
    # _s = source node
    # _t = target node
    # _a = edge attribute

    _out_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in EDGES:  # Ignore if its not the edges of interest
            continue
        if _s not in oceanusfolk_node_ids:     # Ignore if the source is not OF. Here we want the songs influenced by OF.
            continue
        _sa = G.nodes[_s]  # Get the Attributes
        _ta = G.nodes[_t]  # Get the Attributes
        _tg = _ta.get("genre")
        if _tg == "Oceanus Folk": # Do not include the OF targeting OF
            continue
        _yr = _sa.get("release_date")
        # Register for all others the info we care about
        _out_rows.append({
            "of_song_id":   _s,
            "of_song_name": _sa.get("name", "?"),
            "year":         int(_yr) if _yr else None,
            "edge_type":    _a.get("Edge Type"),
            "target_genre": _tg or "Unknown",
        })
    q3_df = pd.DataFrame(_out_rows).dropna(subset=["year"]) # Here we drop the songs with no year, since we cannot include them in a timeline
    q3_df["year"] = q3_df["year"].astype(int)    # Convert year to type int
    # So q3_df is every influence event where an OF song pointed outward to a non-OF genre, and when.
    return (q3_df,)


@app.cell
def _(G, influence_df, pd):

    _art_rows = []
    _inf_ids = set(influence_df["source_id"]) # This collects all song IDs which referenced OF.
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") != "PerformerOf": # only care about PerformerOf edges, which connect an Artist node to a Song node.
            continue
        if _t not in _inf_ids: # The song(target of PerformerOf) must be one of the songs that referenced OF. 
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
    return (artist_df,)


@app.cell
def _(artist_df, influence_df, q3_df):
    print(f"Inward events : {len(influence_df):,}")
    print(f"Outward events: {len(q3_df):,}")
    print(f"Artist rows   : {len(artist_df):,}")
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Q2a — The Spread of Oceanus Folk Influence Over Time
    *Was the influence intermittent, or a gradual rise?*
    """)
    return


@app.cell
def _(influence_df, mo):
    # Just adding a dropdown menu for edge types, sorted, unique.
    q1_edge_filter = mo.ui.dropdown(
        options=["All"] + sorted(influence_df["edge_type"].dropna().unique().tolist()),
        value="All",
        label="Influence edge type",
    )
    q1_edge_filter
    return (q1_edge_filter,)


@app.cell
def _(influence_df, pd, q1_edge_filter):
    # Choose what to use as filter for edge type. 
    _base = (
        influence_df if q1_edge_filter.value == "All"
        else influence_df[influence_df["edge_type"] == q1_edge_filter.value]
    )
    # Here we group by year and compute 2 things. 1. How many songs referenced OF each year? 2. How many distinct genres those songs came from.
    _agg = (
        _base.groupby("year")
        .agg(total=("source_id", "count"), unique_genres=("source_genre", "nunique"))
        .reset_index()
    )
    _fill = pd.DataFrame({"year": range(int(_base["year"].min()), int(_base["year"].max()) + 1)}) # Create a range of years for the songs.
    q1_by_year = _fill.merge(_agg, on="year", how="left").fillna(0) # We leftjoin on year so the years where no song appears is NaN and gets filled with 0.

    # Just change the types of the columns
    q1_by_year["total"]         = q1_by_year["total"].astype(int)
    q1_by_year["unique_genres"] = q1_by_year["unique_genres"].astype(int)
    q1_by_year["cumulative"]    = q1_by_year["total"].cumsum()

    # groups by both year and genre, counting how many songs came from each genre each year
    q1_genre_year = (
        _base.groupby(["year", "source_genre"])
        .size().reset_index(name="count")
    )
    return q1_by_year, q1_genre_year


@app.cell
def _(alt, pd, q1_by_year, q1_genre_year):
    _XDOM  = [2000, 2041]

    # This creates selection interval. Whatever you select in the top chart, the bottom one shows.
    _brush = alt.selection_interval(encodings=["x"], name="q1_brush") 


    # Just shows the year Sailor went viral.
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


    # This is the main bar chart. Each bar is a year and height of the bar = total influence events.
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
        .add_params(_brush) # This adds the selection intervall above.
        .properties(width=820, height=240)
    )



    # a red line overlaid on the bars showing unique genres reached per year.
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

    # layers all four elements together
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
            width=1000, height=240,
        )
    )
    _top_genres = (
        q1_genre_year.groupby("source_genre")["count"]
        .sum().nlargest(12).index.tolist()
    )

    # this is the stacked bar chart below.
    _breakdown = (
        alt.Chart(q1_genre_year[q1_genre_year["source_genre"].isin(_top_genres)])
        .mark_bar(height=18, cornerRadiusEnd=4)
        .encode(
            x=alt.X("sum(count):Q", axis=alt.Axis(title="Total songs in selected range")),
            y=alt.Y("source_genre:N", sort="-x", axis=alt.Axis(title=None)),
            color=alt.Color(
                "source_genre:N",
                scale=alt.Scale(scheme="tableau20"),
                legend=None,
            ),
            tooltip=[
                "source_genre:N",
                alt.Tooltip("sum(count):Q", title="Total songs"),
            ],
        )
        .transform_filter(_brush)
        .properties(
            title=alt.TitleParams(
                "Genre Totals — brush the chart above to filter",
                fontSize=14,
            ),
            width=820, height=alt.Step(26),
        )
    )

    # this stacks the chart together with spacing 6 and applies the dark theme.
    dark_theme(alt.vconcat(_timeline, _breakdown, spacing=6))
    return


@app.cell
def _():
    # for the below chart add maybe a bar chart showing for the selected years above for each genre, but the total. Replace the below chart with this suggestion.
    return


@app.cell
def _(mo):
    mo.md(r"""
    OF had almost no influence before 2015, then steadily grew until a sharp spike around **2027–2028**, right when Sailor went viral. At the peak, 9 genres were referencing OF simultaneously, with **Desert Rock** dominating. Post-2028 it drops off sharply. The genre mix diversifying toward the peak confirms the viral moment pulled in multiple scenes at once, not just OF's natural neighbours.
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Q2b — Which Genres and Artists Were Most Influenced?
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
def _(artist_df, influence_df, q2_top_n, q2_year):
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

    # was: groups by genre too, causing undercounting when filtered
    # fix: total per artist per year, dominant genre only for filter
    _at_year = (
        _at.groupby(["artist", "year"])
        .agg(count=("song_id", "count"))
        .reset_index()
    )
    q2_artist_time = _at_year.merge(_artist_genre, on="artist")
    q2_top_names = _top
    return q2_artist_counts, q2_artist_time, q2_genre_counts, q2_top_names


@app.cell
def _(alt, q2_artist_counts, q2_artist_time, q2_genre_counts, q2_top_names):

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


@app.cell
def _():
    # Fix this because when filtering the most influenced genres, the When did artists reference OF does not work well(shows more artists then actually shown in the second chart)
    return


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
def _(alt, era_cutoff, pd, q3_compare, q3_genre_order, q3_xmax):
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
            width=320, height=alt.Step(24),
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
            width=320, height=alt.Step(24),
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
            width=240, height=alt.Step(24),
            title=alt.TitleParams("% Change", fontSize=15),
        )
    )
    _zero = (
        alt.Chart(pd.DataFrame({"x": [0]}))
        .mark_rule(color="#30363d", strokeWidth=1.5)
        .encode(x="x:Q")
    )

    dark_theme(
        alt.hconcat(_pre_bar, _post_bar, alt.layer(_pct, _zero), spacing=24)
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
    return


@app.cell
def _(pd, q3_time, q3_top12):
    import plotly.express as px

    _px_df = q3_time[q3_time["target_genre"].isin(q3_top12)].copy()

    _all_years = _px_df["year"].unique()
    _full_idx = pd.MultiIndex.from_product([_all_years, q3_top12], names=["year", "target_genre"])
    _px_df = (
        _px_df.set_index(["year", "target_genre"])["count"]
        .reindex(_full_idx, fill_value=0)
        .reset_index()
    )
    _px_df["share"] = _px_df.groupby("year")["count"].transform(
        lambda _x: (_x / _x.sum() * 100).round(1) if _x.sum() > 0 else 0.0
    )
    _px_df = _px_df.sort_values(["year", "share"], ascending=[True, True])

    _fig = px.bar(
        _px_df,
        x="share",
        y="target_genre",
        color="target_genre",
        animation_frame="year",
        orientation="h",
        range_x=[0, 100],
        color_discrete_sequence=px.colors.qualitative.Plotly,
        labels={"share": "% of inspiration", "target_genre": ""},
        title="Oceanus Folk's Inspiration Mix Over Time",
    )
    _fig.update_layout(
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        font=dict(color="#c9d1d9", family="Courier New, monospace"),
        title=dict(font=dict(size=17, color="#f0f6fc")),
        showlegend=False,
        height=500,
        margin=dict(l=10, r=20, t=50, b=40),
        xaxis=dict(gridcolor="#21262d"),
        yaxis=dict(gridcolor="#21262d"),
        updatemenus=[dict(
            type="buttons",
            buttons=[
                dict(label="▶ Play",  method="animate",
                     args=[None, {"frame": {"duration": 800, "redraw": True},
                                  "transition": {"duration": 400},
                                  "fromcurrent": True}]),
                dict(label="⏸ Pause", method="animate",
                     args=[[None], {"frame": {"duration": 0},
                                    "transition": {"duration": 0},
                                    "mode": "immediate"}]),
            ]
        )]
    )

    _fig
    return


@app.cell
def _():
    # Add the not normalized plot for the chart below to get a better understanding.
    # Make Sailor viral(2028) a darker color to actually distinguish it.
    return


@app.cell
def _(G, pd):
    # ── Full career data for all artists in the graph ────────────────────────
    _all_art_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") != "PerformerOf":
            continue
        _song_attrs = G.nodes[_t]
        _yr = _song_attrs.get("release_date")
        if not _yr:
            continue
        _all_art_rows.append({
            "artist":  G.nodes[_s].get("name", "?"),
            "song_id": _t,
            "genre":   _song_attrs.get("genre") or "Unknown",
            "year":    int(_yr),
        })
    _full_career_df = pd.DataFrame(_all_art_rows)

    # ── Score on full career ──────────────────────────────────────────────────
    _totals = (
        _full_career_df.groupby("artist")
        .agg(total_songs=("song_id","count"),
             first_year=("year","min"),
             last_year=("year","max"),
             genres_reached=("genre","nunique"))
        .reset_index()
    )
    _totals["career_span"] = _totals["last_year"] - _totals["first_year"]

    # Collaborations
    _collab2 = []
    for _song, _grp in _full_career_df.groupby("song_id"):
        _arts = _grp["artist"].unique()
        if len(_arts) > 1:
            for _a in _arts:
                _collab2.append({"artist": _a, "n": len(_arts) - 1})
    _collab_totals = (
        pd.DataFrame(_collab2).groupby("artist")["n"].sum().reset_index(name="collaborators")
        if _collab2 else pd.DataFrame(columns=["artist","collaborators"])
    )

    _scores2 = (
        _totals
        .merge(_collab_totals, on="artist", how="left")
        .fillna({"collaborators": 0})
    )

    # Only artists with at least 5 songs
    _scores2 = _scores2[_scores2["total_songs"] >= 5]

    for _col in ["total_songs", "genres_reached", "collaborators"]:
        _m = _scores2[_col].max()
        _scores2[f"{_col}_norm"] = (_scores2[_col] / _m * 100).round(1) if _m > 0 else 0

    _scores2["rising_star_score"] = (
        _scores2["total_songs_norm"] * 0.4 +
        _scores2["genres_reached_norm"] * 0.35 +
        _scores2["collaborators_norm"] * 0.25
    ).round(1)

    _scores2 = _scores2.sort_values("rising_star_score", ascending=False)
    print(_scores2[["artist","total_songs","genres_reached","collaborators",
                    "first_year","last_year","career_span","rising_star_score"]]
          .head(20).to_string())
    return


@app.cell
def _(G, pd):
    _STARS  = ["Ping Tian", "Kimberly Snyder", "Lei Duan"]
    _COLORS = {"Ping Tian": "#f5a623", "Kimberly Snyder": "#58a6ff", "Lei Duan": "#3fb950"}

    # Rebuild full career from graph
    _art_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") != "PerformerOf":
            continue
        _sa = G.nodes[_t]
        _yr = _sa.get("release_date")
        if not _yr:
            continue
        _art_rows.append({
            "artist":  G.nodes[_s].get("name", "?"),
            "song_id": _t,
            "genre":   _sa.get("genre") or "Unknown",
            "year":    int(_yr),
        })
    _fcd      = pd.DataFrame(_art_rows)
    _star_raw = _fcd[_fcd["artist"].isin(_STARS)].copy()

    # Songs per year
    q3_songs = (
        _star_raw.groupby(["artist", "year"])
        .agg(songs=("song_id", "count"))
        .reset_index()
    )

    # Cumulative genres per year
    _gr = []
    for _a in _STARS:
        _seen = set()
        for _yr2, _g in _star_raw[_star_raw["artist"] == _a].sort_values("year").groupby("year"):
            _seen |= set(_g["genre"])
            _gr.append({"artist": _a, "year": _yr2, "cum_genres": len(_seen)})
    q3_genres = pd.DataFrame(_gr)

    # Collaborations
    _song_year = _star_raw.set_index("song_id")["year"].to_dict()
    _cr = []
    for _song, _g in _fcd.groupby("song_id"):
        _arts   = _g["artist"].unique()
        _sin    = [_a for _a in _arts if _a in _STARS]
        _others = [_a for _a in _arts if _a not in _STARS]
        _yr3    = _song_year.get(_song)
        for _s2 in _sin:
            for _o in _others:
                _cr.append({"artist": _s2, "collaborator": _o, "year": _yr3})
    q3_collabs = (
        pd.DataFrame(_cr)
        .groupby(["artist", "collaborator"])
        .agg(count=("year", "count"))
        .reset_index()
        if _cr else pd.DataFrame(columns=["artist", "collaborator", "count"])
    )

    # Milestones
    _mr = []
    for _a in _STARS:
        _sd = q3_songs[q3_songs["artist"] == _a].sort_values("year")
        _gd = q3_genres[q3_genres["artist"] == _a].sort_values("year")
        _used = set()
        # Debut
        _y = int(_sd["year"].min())
        _mr.append({"artist": _a, "year": _y, "label": "Debut"})
        _used.add(_y)
        # Peak
        _y = int(_sd.loc[_sd["songs"].idxmax(), "year"])
        if _y not in _used:
            _mr.append({"artist": _a, "year": _y, "label": "Peak output"})
            _used.add(_y)
        # First genre expansion
        _exp = _gd[_gd["cum_genres"] >= 2]
        if len(_exp) > 0:
            _y = int(_exp["year"].min())
            if _y not in _used:
                _mr.append({"artist": _a, "year": _y, "label": "Genre expansion"})
                _used.add(_y)
        # Most recent
        _y = int(_sd["year"].max())
        if _y not in _used:
            _mr.append({"artist": _a, "year": _y, "label": "Most recent"})
    q3_milestones = pd.DataFrame(_mr)
    q3_colors     = _COLORS
    q3_names      = _STARS
    return q3_collabs, q3_colors, q3_genres, q3_milestones, q3_names, q3_songs


@app.cell
def _(alt, q3_colors, q3_genres, q3_names, q3_songs):
    _panels = []
    for _a in q3_names:
        _c  = q3_colors[_a]
        _sd = q3_songs[q3_songs["artist"] == _a].copy()
        _gd = q3_genres[q3_genres["artist"] == _a].copy()

        _bars = (
            alt.Chart(_sd)
            .mark_bar(color=_c, opacity=0.85, width=14,
                      cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("year:Q", axis=alt.Axis(format="d", title=None, labelAngle=0)),
                y=alt.Y("songs:Q", axis=alt.Axis(title="Songs/yr", tickMinStep=1)),
                tooltip=[alt.Tooltip("year:Q", format="d"), "songs:Q"],
            )
        )
        _line = (
            alt.Chart(_gd)
            .mark_line(color="#ffffff", strokeWidth=2.5, interpolate="step-after",
                       opacity=0.85,
                       point=alt.OverlayMarkDef(color="#ffffff", size=50, opacity=0.9))
            .encode(
                x="year:Q",
                y=alt.Y("cum_genres:Q",
                        axis=alt.Axis(title="Genres", orient="right", tickMinStep=1)),
                tooltip=[alt.Tooltip("year:Q", format="d"), "cum_genres:Q"],
            )
        )
        _panels.append(
            alt.layer(_bars, _line)
            .resolve_scale(y="independent")
            .properties(
                width="container", height=150,
                title=alt.TitleParams(_a, fontSize=14, color=_c, anchor="start"),
            )
        )


    dark_theme(
        alt.vconcat(*_panels, spacing=10)
        .properties(
            title=alt.TitleParams("Career Output & Genre Exploration",
                subtitle="Bars = songs per year · White line = cumulative genres unlocked",
                fontSize=17, subtitleFontSize=12,)
        )
    )
    return


@app.cell
def _(q3_colors, q3_milestones, q3_names, q3_songs):
    import plotly.graph_objects as go

    _fig = go.Figure()

    for _i, _a in enumerate(q3_names):
        _c  = q3_colors[_a]
        _sd = q3_songs[q3_songs["artist"] == _a].sort_values("year")
        _md = q3_milestones[q3_milestones["artist"] == _a]

        # Career line
        _fig.add_trace(go.Scatter(
            x=_sd["year"], y=[_a] * len(_sd),
            mode="lines",
            line=dict(color=_c, width=1.5, dash="dot"),
            hoverinfo="none", showlegend=False,
        ))
        # Song dots sized by output
        _fig.add_trace(go.Scatter(
            x=_sd["year"], y=[_a] * len(_sd),
            mode="markers",
            marker=dict(size=_sd["songs"] * 18, color=_c, opacity=0.85,
                        line=dict(color="#ffffff", width=1)),
            name=_a,
            text=[f"{int(_r['year'])}: {_r['songs']} song(s)"
                  for _, _r in _sd.iterrows()],
            hovertemplate="%{text}<extra></extra>",
        ))
        # Milestone annotations
        for _, _m in _md.iterrows():
            _fig.add_annotation(
                x=_m["year"], y=_a,
                text=f"<b>{_m['label']}</b>",
                showarrow=True, arrowhead=2,
                arrowcolor=_c, arrowsize=0.8, arrowwidth=1.5,
                ax=0, ay=-50,
                font=dict(color=_c, size=10, family="Courier New, monospace"),
                bgcolor="#0d1117", bordercolor=_c, borderwidth=1, borderpad=3,
            )

    _fig.update_layout(
        paper_bgcolor="#0d1117", plot_bgcolor="#161b22",
        font=dict(color="#c9d1d9", family="Courier New, monospace"),
        title=dict(
        text="Career Milestones Timeline",
        subtitle=dict(
            text="Dot size = songs released that year · annotated key moments",
            font=dict(size=12, color="#8b949e"),
        ),
        font=dict(size=17, color="#f0f6fc"),
        ),
        height=420,
        showlegend=False,
        margin=dict(l=20, r=20, t=80, b=40),
        xaxis=dict(gridcolor="#21262d", title="Year", tickformat="d"),
        yaxis=dict(gridcolor="#21262d", title=None),
    )
    _fig
    return


@app.cell
def _(nx, q3_collabs, q3_colors, q3_names):
    import plotly.graph_objects as _go
    from plotly.subplots import make_subplots

    _fig = make_subplots(rows=1, cols=3, subplot_titles=q3_names)

    for _i, _a in enumerate(q3_names):
        _c   = q3_colors[_a]
        _cdf = q3_collabs[q3_collabs["artist"] == _a].nlargest(15, "count")

        _H = nx.Graph()
        _H.add_node(_a)
        for _, _row in _cdf.iterrows():
            _H.add_node(_row["collaborator"])
            _H.add_edge(_a, _row["collaborator"], weight=_row["count"])

        _pos = nx.spring_layout(_H, seed=42, k=1.8)

        for _e0, _e1, _ed in _H.edges(data=True):
            _x0, _y0 = _pos[_e0]
            _x1, _y1 = _pos[_e1]
            _fig.add_trace(_go.Scatter(
                x=[_x0, _x1, None], y=[_y0, _y1, None],
                mode="lines",
                line=dict(color=_c, width=_ed.get("weight", 1) * 0.8),
                opacity=0.4, hoverinfo="none", showlegend=False,
            ), row=1, col=_i + 1)

        for _node in _H.nodes():
            _x, _y = _pos[_node]
            _is_star = _node == _a
            _sz = 22 if _is_star else 8 + _H.degree(_node) * 3
            _nc = _c if _is_star else "#8b949e"
            _fig.add_trace(_go.Scatter(
                x=[_x], y=[_y],
                mode="markers+text" if _is_star else "markers",
                marker=dict(size=_sz, color=_nc,
                            line=dict(color="#ffffff" if _is_star else "#30363d",
                                      width=2 if _is_star else 0.5)),
                text=[_node] if _is_star else [],
                textposition="top center",
                textfont=dict(color=_c, size=11, family="Courier New, monospace"),
                hovertext=_node, hoverinfo="text", showlegend=False,
            ), row=1, col=_i + 1)

    _fig.update_layout(
        paper_bgcolor="#0d1117", plot_bgcolor="#0d1117",
        font=dict(color="#c9d1d9", family="Courier New, monospace"),
        title=dict(text="Collaboration Networks — Top 15 Collaborators per Artist",
                   font=dict(size=17, color="#f0f6fc")),
        height=520,
        margin=dict(l=10, r=10, t=80, b=20),
    )
    for _j in range(1, 4):
        _fig.update_xaxes(showgrid=False, showticklabels=False, zeroline=False, row=1, col=_j)
        _fig.update_yaxes(showgrid=False, showticklabels=False, zeroline=False, row=1, col=_j)
    _fig.update_annotations(font=dict(color="#8b949e", size=13))

    _fig
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Predicted Next Oceanus Folk Stars
    This view predicts three likely Oceanus Folk breakout artists for the next five years.
    """)
    return


@app.cell
def _(mo):
    q3a_window_slider = mo.ui.slider(
        start=3,
        stop=7,
        step=1,
        value=5,
        label="Recent momentum window (years)",
    )
    q3a_profile_dd = mo.ui.dropdown(
        options=[
            "Balanced",
            "Momentum-first",
            "Collaboration-first",
            "Genre-expansion-first",
        ],
        value="Balanced",
        label="Prediction profile",
    )
    mo.hstack([q3a_window_slider, q3a_profile_dd], gap="2rem")
    return q3a_profile_dd, q3a_window_slider


@app.cell
def _(G, pd, q3a_profile_dd, q3a_window_slider):
    q3a_rows = []
    for q3a_source, q3a_target, q3a_attrs in G.edges(data=True):
        if q3a_attrs.get("Edge Type") != "PerformerOf":
            continue
        q3a_song_attrs = G.nodes[q3a_target]
        q3a_year_raw = q3a_song_attrs.get("release_date")
        if not q3a_year_raw:
            continue
        q3a_rows.append(
            {
                "artist_id_q3a": q3a_source,
                "artist_q3a": G.nodes[q3a_source].get("name", "?"),
                "song_id_q3a": q3a_target,
                "genre_q3a": q3a_song_attrs.get("genre") or "Unknown",
                "year_q3a": int(q3a_year_raw),
            }
        )

    q3a_perf_df = pd.DataFrame(q3a_rows)
    q3a_perf_df = q3a_perf_df.dropna(subset=["artist_q3a", "song_id_q3a", "genre_q3a", "year_q3a"]).copy()
    q3a_perf_df["year_q3a"] = q3a_perf_df["year_q3a"].astype(int)

    q3a_current_year = int(q3a_perf_df["year_q3a"].max())
    q3a_window_years = int(q3a_window_slider.value)
    q3a_recent_start = q3a_current_year - (q3a_window_years - 1)
    q3a_prior_end = q3a_recent_start - 1
    q3a_prior_start = q3a_prior_end - (q3a_window_years - 1)

    q3a_recent_df = q3a_perf_df[
        q3a_perf_df["year_q3a"].between(q3a_recent_start, q3a_current_year)
    ].copy()

    q3a_of_df = q3a_perf_df[q3a_perf_df["genre_q3a"] == "Oceanus Folk"].copy()
    q3a_of_recent_df = q3a_of_df[
        q3a_of_df["year_q3a"].between(q3a_recent_start, q3a_current_year)
    ].copy()
    q3a_of_prior_df = q3a_of_df[
        q3a_of_df["year_q3a"].between(q3a_prior_start, q3a_prior_end)
    ].copy()

    q3a_of_total = (
        q3a_of_df.groupby("artist_q3a")["song_id_q3a"]
        .nunique()
        .reset_index(name="of_total_songs_q3a")
    )
    q3a_of_last_year = (
        q3a_of_df.groupby("artist_q3a")["year_q3a"]
        .max()
        .reset_index(name="of_last_year_q3a")
    )
    q3a_of_recent = (
        q3a_of_recent_df.groupby("artist_q3a")["song_id_q3a"]
        .nunique()
        .reset_index(name="of_recent_songs_q3a")
    )
    q3a_of_prior = (
        q3a_of_prior_df.groupby("artist_q3a")["song_id_q3a"]
        .nunique()
        .reset_index(name="of_prior_songs_q3a")
    )
    q3a_genre_reach_recent = (
        q3a_recent_df.groupby("artist_q3a")["genre_q3a"]
        .nunique()
        .reset_index(name="recent_genre_reach_q3a")
    )

    q3a_recent_song_artist = q3a_recent_df[["song_id_q3a", "artist_q3a"]].drop_duplicates()
    q3a_collab_pairs = []
    for _, q3a_song_group in q3a_recent_song_artist.groupby("song_id_q3a"):
        q3a_artists_on_song = q3a_song_group["artist_q3a"].tolist()
        if len(q3a_artists_on_song) < 2:
            continue
        for q3a_artist in q3a_artists_on_song:
            for q3a_other_artist in q3a_artists_on_song:
                if q3a_artist != q3a_other_artist:
                    q3a_collab_pairs.append(
                        {"artist_q3a": q3a_artist, "collaborator_q3a": q3a_other_artist}
                    )

    if len(q3a_collab_pairs) > 0:
        q3a_collab_recent = (
            pd.DataFrame(q3a_collab_pairs)
            .drop_duplicates()
            .groupby("artist_q3a")["collaborator_q3a"]
            .nunique()
            .reset_index(name="recent_collaborators_q3a")
        )
    else:
        q3a_collab_recent = pd.DataFrame(
            columns=["artist_q3a", "recent_collaborators_q3a"]
        )

    q3a_scores = (
        q3a_of_total
        .merge(q3a_of_last_year, on="artist_q3a", how="left")
        .merge(q3a_of_recent, on="artist_q3a", how="left")
        .merge(q3a_of_prior, on="artist_q3a", how="left")
        .merge(q3a_genre_reach_recent, on="artist_q3a", how="left")
        .merge(q3a_collab_recent, on="artist_q3a", how="left")
        .fillna({
            "of_last_year_q3a": q3a_prior_start,
            "of_recent_songs_q3a": 0,
            "of_prior_songs_q3a": 0,
            "recent_genre_reach_q3a": 0,
            "recent_collaborators_q3a": 0,
        })
    )
    q3a_scores = q3a_scores.infer_objects(copy=False)

    q3a_scores["of_growth_q3a"] = (
        q3a_scores["of_recent_songs_q3a"] - q3a_scores["of_prior_songs_q3a"]
    ).clip(lower=0)
    q3a_scores["catalog_depth_q3a"] = q3a_scores["of_total_songs_q3a"]
    q3a_scores["of_recency_signal_q3a"] = (
        q3a_scores["of_last_year_q3a"] - q3a_scores["of_last_year_q3a"].min()
    ).clip(lower=0)

    q3a_scores["artist_state_q3a"] = q3a_scores["of_recent_songs_q3a"].apply(
        lambda q3a_val: "Active candidate" if q3a_val > 0 else "Watchlist candidate"
    )

    q3a_scores = q3a_scores[
        (q3a_scores["artist_q3a"] != "Sailor Shift")
        & (q3a_scores["of_total_songs_q3a"] >= 3)
    ].copy()

    for q3a_metric_col in [
        "of_recent_songs_q3a",
        "of_growth_q3a",
        "recent_collaborators_q3a",
        "recent_genre_reach_q3a",
        "catalog_depth_q3a",
        "of_recency_signal_q3a",
    ]:
        q3a_max_metric = q3a_scores[q3a_metric_col].max()
        q3a_scores[f"{q3a_metric_col}_norm_q3a"] = (
            (q3a_scores[q3a_metric_col] / q3a_max_metric) * 100 if q3a_max_metric > 0 else 0
        )

    q3a_weight_sets = {
        "Balanced": {
            "recent": 0.30,
            "growth": 0.20,
            "collabs": 0.18,
            "genre": 0.12,
            "catalog": 0.12,
            "recency": 0.08,
        },
        "Momentum-first": {
            "recent": 0.42,
            "growth": 0.26,
            "collabs": 0.10,
            "genre": 0.08,
            "catalog": 0.08,
            "recency": 0.06,
        },
        "Collaboration-first": {
            "recent": 0.22,
            "growth": 0.16,
            "collabs": 0.34,
            "genre": 0.10,
            "catalog": 0.10,
            "recency": 0.08,
        },
        "Genre-expansion-first": {
            "recent": 0.22,
            "growth": 0.14,
            "collabs": 0.14,
            "genre": 0.30,
            "catalog": 0.10,
            "recency": 0.10,
        },
    }
    q3a_weights = q3a_weight_sets[q3a_profile_dd.value]

    q3a_scores["prediction_score_q3a"] = (
        q3a_weights["recent"] * q3a_scores["of_recent_songs_q3a_norm_q3a"]
        + q3a_weights["growth"] * q3a_scores["of_growth_q3a_norm_q3a"]
        + q3a_weights["collabs"] * q3a_scores["recent_collaborators_q3a_norm_q3a"]
        + q3a_weights["genre"] * q3a_scores["recent_genre_reach_q3a_norm_q3a"]
        + q3a_weights["catalog"] * q3a_scores["catalog_depth_q3a_norm_q3a"]
        + q3a_weights["recency"] * q3a_scores["of_recency_signal_q3a_norm_q3a"]
    ).round(1)

    q3a_top3 = q3a_scores.sort_values(
        [
            "prediction_score_q3a",
            "of_recent_songs_q3a",
            "recent_collaborators_q3a",
            "of_total_songs_q3a",
            "of_last_year_q3a",
        ],
        ascending=[False, False, False, False, False],
    ).head(3).copy()
    q3a_top3["rank_q3a"] = range(1, len(q3a_top3) + 1)

    q3a_component_long = q3a_top3.melt(
        id_vars=[
            "artist_q3a",
            "rank_q3a",
            "prediction_score_q3a",
            "artist_state_q3a",
        ],
        value_vars=[
            "of_recent_songs_q3a_norm_q3a",
            "of_growth_q3a_norm_q3a",
            "recent_collaborators_q3a_norm_q3a",
            "recent_genre_reach_q3a_norm_q3a",
            "catalog_depth_q3a_norm_q3a",
            "of_recency_signal_q3a_norm_q3a",
        ],
        var_name="metric_key_q3a",
        value_name="metric_score_q3a",
    )
    q3a_component_map = {
        "of_recent_songs_q3a_norm_q3a": "Recent OF output",
        "of_growth_q3a_norm_q3a": "Growth vs prior window",
        "recent_collaborators_q3a_norm_q3a": "Recent collaborator breadth",
        "recent_genre_reach_q3a_norm_q3a": "Recent genre reach",
        "catalog_depth_q3a_norm_q3a": "Oceanus Folk catalog depth",
        "of_recency_signal_q3a_norm_q3a": "Recency of OF output",
    }
    q3a_component_long["metric_label_q3a"] = q3a_component_long["metric_key_q3a"].map(q3a_component_map)

    q3a_prediction_window = f"{q3a_current_year + 1}-{q3a_current_year + 5}"
    return (
        q3a_component_long,
        q3a_prediction_window,
        q3a_recent_start,
        q3a_top3,
        q3a_window_years,
    )


@app.cell
def _(
    alt,
    mo,
    q3a_component_long,
    q3a_prediction_window,
    q3a_recent_start,
    q3a_top3,
    q3a_window_years,
):
    q3a_select = alt.selection_point(fields=["artist_q3a"], empty="none", value=[{"artist_q3a": q3a_top3.iloc[0]["artist_q3a"]}] if len(q3a_top3) > 0 else [])

    q3a_rank_chart = (
        alt.Chart(q3a_top3)
        .mark_bar(cornerRadiusEnd=10)
        .encode(
            x=alt.X("prediction_score_q3a:Q", title="Predicted breakout score"),
            y=alt.Y(
                "artist_q3a:N",
                sort=alt.SortField(field="prediction_score_q3a", order="descending"),
                title=None,
            ),
            color=alt.Color(
                "artist_state_q3a:N",
                scale=alt.Scale(
                    domain=["Active candidate", "Watchlist candidate"],
                    range=["#58a6ff", "#f5a623"],
                ),
                title="Candidate type",
            ),
            opacity=alt.condition(q3a_select, alt.value(1), alt.value(0.55)),
            tooltip=[
                alt.Tooltip("rank_q3a:Q", title="Rank"),
                alt.Tooltip("artist_q3a:N", title="Artist"),
                alt.Tooltip("artist_state_q3a:N", title="Type"),
                alt.Tooltip("prediction_score_q3a:Q", title="Prediction score"),
                alt.Tooltip("of_recent_songs_q3a:Q", title="Recent OF songs"),
                alt.Tooltip("of_growth_q3a:Q", title="Growth vs prior window"),
                alt.Tooltip("recent_collaborators_q3a:Q", title="Recent collaborators"),
                alt.Tooltip("recent_genre_reach_q3a:Q", title="Recent genre reach"),
                alt.Tooltip("of_total_songs_q3a:Q", title="Oceanus Folk catalog"),
                alt.Tooltip("of_last_year_q3a:Q", title="Last OF release"),
            ],
        )
        .add_params(q3a_select)
        .properties(width=500, height=220)
    )

    q3a_rank_labels = (
        alt.Chart(q3a_top3)
        .mark_text(align="left", dx=6, fontWeight="bold")
        .encode(
            x="prediction_score_q3a:Q",
            y=alt.Y(
                "artist_q3a:N",
                sort=alt.SortField(field="prediction_score_q3a", order="descending"),
            ),
            text=alt.Text("prediction_score_q3a:Q", format=".1f"),
            opacity=alt.condition(q3a_select, alt.value(1), alt.value(0.55)),
        )
    )

    q3a_component_chart = (
        alt.Chart(q3a_component_long)
        .transform_filter(q3a_select)
        .mark_bar(cornerRadiusEnd=8)
        .encode(
            x=alt.X("metric_score_q3a:Q", title="Normalized component score", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y(
                "metric_label_q3a:N",
                sort=[
                    "Recent OF output",
                    "Growth vs prior window",
                    "Recent collaborator breadth",
                    "Recent genre reach",
                    "Oceanus Folk catalog depth",
                    "Recency of OF output",
                ],
                title=None,
            ),
            color=alt.Color(
                "metric_label_q3a:N",
                scale=alt.Scale(
                    domain=[
                        "Recent OF output",
                        "Growth vs prior window",
                        "Recent collaborator breadth",
                        "Recent genre reach",
                        "Oceanus Folk catalog depth",
                        "Recency of OF output",
                    ],
                    range=["#58a6ff", "#3fb950", "#f5a623", "#d29922", "#a371f7", "#ff7b72"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("artist_q3a:N", title="Artist"),
                alt.Tooltip("metric_label_q3a:N", title="Component"),
                alt.Tooltip("metric_score_q3a:Q", title="Normalized score", format=".1f"),
            ],
        )
        .properties(width=280, height=220, title="Why the selected artist ranks here")
    )

    q3a_dashboard = dark_theme(
        ((q3a_rank_chart + q3a_rank_labels) | q3a_component_chart).properties(
            title=alt.TitleParams(
                "Three Predicted Next Oceanus Folk Stars",
                subtitle=(
                    f"Prediction horizon: {q3a_prediction_window} · "
                    f"Recent window: {q3a_recent_start}-{q3a_recent_start + q3a_window_years - 1} · "
                    "Click a bar to inspect the scoring profile"
                ),
                fontSize=17,
                subtitleFontSize=12,
            ),
        )
    )

    q3a_cards = []
    q3a_card_colors = ["#58a6ff", "#3fb950", "#f5a623"]
    for q3a_idx, (_, q3a_row) in enumerate(q3a_top3.iterrows()):
        q3a_border = q3a_card_colors[q3a_idx % len(q3a_card_colors)]
        q3a_cards.append(
            mo.md(
                f"""
    <div style="padding: 14px 16px; border-left: 6px solid {q3a_border}; background: #161b22; border-radius: 10px; min-height: 120px;">
      <div style="font-size: 12px; color: #8b949e; text-transform: uppercase;">Prediction #{int(q3a_row['rank_q3a'])}</div>
      <div style="font-size: 22px; font-weight: 700; color: #f0f6fc; margin-top: 4px;">{q3a_row['artist_q3a']}</div>
      <div style="font-size: 13px; color: #8b949e; margin-top: 4px;">{q3a_row['artist_state_q3a']}</div>
      <div style="font-size: 28px; font-weight: 700; color: #f0f6fc; margin-top: 10px;">{q3a_row['prediction_score_q3a']:.1f}</div>
      <div style="font-size: 12px; color: #8b949e;">score</div>
      <div style="font-size: 12px; color: #8b949e; margin-top: 10px;">OF catalog: {int(q3a_row['of_total_songs_q3a'])} songs</div>
      <div style="font-size: 12px; color: #8b949e;">Last OF release: {int(q3a_row['of_last_year_q3a'])}</div>
    </div>
    """
            )
        )

    mo.vstack(
        [
            mo.hstack(q3a_cards, widths="equal", gap=1.2),
            q3a_dashboard,
        ],
        gap=1.2,
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    This predicts the three most likely next Oceanus Folk breakout artists over the coming five years by combining recent Oceanus Folk output, growth relative to an earlier period, collaboration breadth, genre reach, overall Oceanus Folk catalog depth, and recency of release activity. The top cards summarize the leading candidates and their overall scores, while the ranking chart compares the three predictions directly. Selecting an artist reveals the component breakdown behind the score, making the prediction interpretable rather than purely algorithmic. The interactive controls allow the analysis to be adjusted by changing the recent time window and by emphasizing different breakout profiles, such as momentum, collaboration, or genre expansion.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    The score is based on six signals from the dataset:

    - **Recent OF output:** how many Oceanus Folk songs the artist released in the recent window.
    - **Growth vs prior window:** whether their Oceanus Folk output increased compared with the previous same-length window.
    - **Recent collaborator breadth:** how many distinct collaborators they had recently.
    - **Recent genre reach:** how many genres they touched recently.
    - **Oceanus Folk catalog depth:** their total Oceanus Folk catalog size.
    - **Recency of OF output:** how recently they last released Oceanus Folk material.

    The final score is a weighted combination of those signals. The exact weights depend on the selected Prediction profile.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
 
    """)
    return


if __name__ == "__main__":
    app.run()
