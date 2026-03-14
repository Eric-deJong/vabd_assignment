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

    dark_theme(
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
def _():
    # do 3a.
    return


if __name__ == "__main__":
    app.run()
