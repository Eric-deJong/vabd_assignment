import marimo

__generated_with = "0.19.2"
app = marimo.App(width="full", auto_download=["ipynb"])


@app.cell
def _():
    import marimo as mo
    import altair as alt
    import pandas as pd
    import numpy as np
    import json
    import networkx as nx
    return alt, json, mo, np, nx, pd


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


@app.cell(hide_code=True)
def _(json):
    with open(r"MC1-data/MC1_graph.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return (data,)


@app.cell(hide_code=True)
def _(data, nx):
    G = nx.node_link_graph(data, edges="links")
    return (G,)


@app.cell(hide_code=True)
def _(data, pd):
    nodes_df = pd.DataFrame(data["nodes"])
    return (nodes_df,)


@app.cell(hide_code=True)
def _(data, pd):
    edges_df = pd.DataFrame(data["links"])
    return (edges_df,)


@app.cell(hide_code=True)
def _(nodes_df):
    EDGES = {
        "InStyleOf", "InterpolatesFrom", "CoverOf",
        "DirectlySamples", "LyricalReferenceTo",
    }
    oceanusfolk_node_ids = set(nodes_df[nodes_df["genre"] == "Oceanus Folk"]["id"])
    return EDGES, oceanusfolk_node_ids


@app.cell(hide_code=True)
def _(EDGES, G, oceanusfolk_node_ids, pd):
    _inf_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in EDGES:
            continue
        if _t not in oceanusfolk_node_ids:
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
    return (influence_df,)


@app.cell(hide_code=True)
def _(EDGES, G, oceanusfolk_node_ids, pd):
    _out_rows = []
    for _s, _t, _a in G.edges(data=True):
        if _a.get("Edge Type") not in EDGES:
            continue
        if _s not in oceanusfolk_node_ids:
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
    return (q3_df,)


@app.cell(hide_code=True)
def _(G, influence_df, pd):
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
    return (artist_df,)


@app.cell(hide_code=True)
def _(edges_df, nodes_df):
    nodes_df.to_parquet("MC1-data/nodes_df.parquet", index=False)
    edges_df.to_parquet("MC1-data/edges_df.parquet", index=False)
    return


@app.cell(hide_code=True)
def _(mo):
    _story_start_year_task1, _story_end_year_task1 = 2023, 2040
    global_year_filter_task1 = mo.ui.range_slider(
        start=_story_start_year_task1,
        stop=_story_end_year_task1,
        step=1,
        value=[_story_start_year_task1, _story_end_year_task1],
        label="Global story year range",
    )
    return (global_year_filter_task1,)


@app.cell
def _(pd):
    story_milestones_task1 = pd.DataFrame(
        [
            {"year_task1": 2023, "milestone_task1": "2023: Ivy Echoes formed"},
            {"year_task1": 2026, "milestone_task1": "2026: Ivy Echoes split"},
            {"year_task1": 2028, "milestone_task1": "2028: Global breakout"},
            {"year_task1": 2040, "milestone_task1": "2040: Return to Oceanus"},
        ]
    )
    return (story_milestones_task1,)


@app.cell
def _(global_year_filter_task1, story_milestones_task1):
    _milestone_year_min_task1, _milestone_year_max_task1 = global_year_filter_task1.value
    filtered_story_milestones_task1 = story_milestones_task1[
        story_milestones_task1["year_task1"].between(_milestone_year_min_task1, _milestone_year_max_task1)
    ].copy()
    return (filtered_story_milestones_task1,)


@app.cell(hide_code=True)
def _(edges_df, nodes_df, pd):
    source_col_task1a = "source"
    target_col_task1a = "target"
    edge_type_col_task1a = "Edge Type"

    sailor_id_task1a = nodes_df[
        nodes_df["name"].astype(str).str.contains("Sailor Shift", case=False, na=False)
    ].iloc[0]["id"]

    sailor_work_edges_task1a = edges_df[
        (
            ((edges_df[source_col_task1a] == sailor_id_task1a) | (edges_df[target_col_task1a] == sailor_id_task1a))
            &
            (edges_df[edge_type_col_task1a].isin(["PerformerOf", "LyricistOf", "ProducerOf"]))
        )
    ].copy()

    sailor_work_edges_task1a["work_id_task1a"] = sailor_work_edges_task1a.apply(
        lambda row: row[target_col_task1a] if row[source_col_task1a] == sailor_id_task1a else row[source_col_task1a],
        axis=1,
    )

    sailor_works_task1a = sailor_work_edges_task1a.merge(
        nodes_df,
        left_on="work_id_task1a",
        right_on="id",
        how="left",
    )

    sailor_works_task1a = sailor_works_task1a[
        sailor_works_task1a["Node Type"].isin(["Song", "Album"])
    ].copy()

    def extract_year_task1a(row):
        for col in ["release_date", "written_date", "notoriety_date"]:
            if col in row.index and pd.notna(row[col]):
                value_task1a = str(row[col])
                if len(value_task1a) >= 4 and value_task1a[:4].isdigit():
                    return int(value_task1a[:4])
        return pd.NA

    sailor_works_task1a["year_task1a"] = sailor_works_task1a.apply(extract_year_task1a, axis=1)

    sailor_works_task1a = sailor_works_task1a[
        ["work_id_task1a", "name", "Node Type", "year_task1a"]
    ].drop_duplicates()

    sailor_works_task1a = sailor_works_task1a.rename(
        columns={
            "name": "sailor_work_task1a",
            "Node Type": "work_type_task1a",
        }
    )

    sailor_works_task1a = sailor_works_task1a.dropna(subset=["year_task1a"]).copy()
    sailor_works_task1a["year_task1a"] = sailor_works_task1a["year_task1a"].astype(int)

    influence_types_task1a = [
        "InStyleOf",
        "LyricalReferenceTo",
        "InterpolatesFrom",
        "DirectlySamples",
    ]

    sailor_work_ids_task1a = set(sailor_works_task1a["work_id_task1a"].tolist())

    work_influence_edges_task1a = edges_df[
        (
            (edges_df[source_col_task1a].isin(sailor_work_ids_task1a)) |
            (edges_df[target_col_task1a].isin(sailor_work_ids_task1a))
        )
        &
        (edges_df[edge_type_col_task1a].isin(influence_types_task1a))
    ].copy()

    work_influence_edges_task1a["sailor_work_id_task1a"] = work_influence_edges_task1a.apply(
        lambda row: row[source_col_task1a] if row[source_col_task1a] in sailor_work_ids_task1a else row[target_col_task1a],
        axis=1,
    )

    work_influence_edges_task1a["influence_source_id_task1a"] = work_influence_edges_task1a.apply(
        lambda row: row[target_col_task1a] if row[source_col_task1a] in sailor_work_ids_task1a else row[source_col_task1a],
        axis=1,
    )

    work_influences_task1a = work_influence_edges_task1a.merge(
        sailor_works_task1a,
        left_on="sailor_work_id_task1a",
        right_on="work_id_task1a",
        how="left",
    )

    work_influences_task1a = work_influences_task1a.merge(
        nodes_df[["id", "name", "Node Type"]],
        left_on="influence_source_id_task1a",
        right_on="id",
        how="left",
    )

    work_influences_task1a = work_influences_task1a.rename(
        columns={
            edge_type_col_task1a: "influence_type_task1a",
            "name": "influence_source_task1a",
            "Node Type": "influence_source_type_task1a",
        }
    )

    work_influences_task1a = work_influences_task1a[
        [
            "year_task1a",
            "sailor_work_task1a",
            "work_type_task1a",
            "influence_source_task1a",
            "influence_source_type_task1a",
            "influence_type_task1a",
        ]
    ].drop_duplicates()
    return (work_influences_task1a,)


@app.cell(hide_code=True)
def _(mo, work_influences_task1a):
    influence_type_options_task1a = ["All"] + sorted(
        work_influences_task1a["influence_type_task1a"].dropna().unique().tolist()
    )

    work_type_options_task1a = ["All"] + sorted(
        work_influences_task1a["work_type_task1a"].dropna().unique().tolist()
    )

    influence_type_filter_task1a = mo.ui.dropdown(
        options=influence_type_options_task1a,
        value="All",
        label="Influence type",
    )

    work_type_filter_task1a = mo.ui.dropdown(
        options=work_type_options_task1a,
        value="All",
        label="Work type",
    )
    return influence_type_filter_task1a, work_type_filter_task1a


@app.cell(hide_code=True)
def _(
    global_year_filter_task1,
    influence_type_filter_task1a,
    work_influences_task1a,
    work_type_filter_task1a,
):
    year_min_task1a, year_max_task1a = global_year_filter_task1.value

    filtered_work_influences_task1a = work_influences_task1a[
        (work_influences_task1a["year_task1a"] >= year_min_task1a) &
        (work_influences_task1a["year_task1a"] <= year_max_task1a)
    ].copy()

    if influence_type_filter_task1a.value != "All":
        filtered_work_influences_task1a = filtered_work_influences_task1a[
            filtered_work_influences_task1a["influence_type_task1a"] == influence_type_filter_task1a.value
        ].copy()

    if work_type_filter_task1a.value != "All":
        filtered_work_influences_task1a = filtered_work_influences_task1a[
            filtered_work_influences_task1a["work_type_task1a"] == work_type_filter_task1a.value
        ].copy()
    return (filtered_work_influences_task1a,)


@app.cell(hide_code=True)
def _(filtered_work_influences_task1a):
    influence_by_year_task1a = (
        filtered_work_influences_task1a.groupby(["year_task1a", "influence_type_task1a"])
        .size()
        .reset_index(name="count_task1a")
        .sort_values("year_task1a")
    )
    return (influence_by_year_task1a,)


@app.cell(hide_code=True)
def _(alt, filtered_story_milestones_task1, influence_by_year_task1a):
    _influence_type_scale_year_task1a = alt.Scale(
        domain=["InStyleOf", "LyricalReferenceTo", "InterpolatesFrom", "DirectlySamples"],
        range=["#60a5fa", "#a78bfa", "#f59e0b", "#34d399"],
    )

    influence_by_year_chart_task1a = alt.Chart(influence_by_year_task1a).mark_bar().encode(
        x=alt.X("year_task1a:O", title="Year", sort="ascending"),
        y=alt.Y("count_task1a:Q", title="Number of influence relationships"),
        color=alt.Color("influence_type_task1a:N", title="Influence type", scale=_influence_type_scale_year_task1a),
        tooltip=[
            alt.Tooltip("year_task1a:O", title="Year"),
            alt.Tooltip("influence_type_task1a:N", title="Influence type"),
            alt.Tooltip("count_task1a:Q", title="Count"),
        ],
    )

    influence_milestone_rules_task1a = alt.Chart(filtered_story_milestones_task1).mark_rule(
        color="#f59e0b",
        strokeDash=[6, 4],
        opacity=0.55,
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
    )

    influence_milestone_labels_task1a = alt.Chart(filtered_story_milestones_task1).mark_text(
        angle=270,
        align="left",
        baseline="top",
        dx=7,
        dy=8,
        fontSize=10,
        color="#fbbf24",
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
        y=alt.value(8),
        text="milestone_task1:N",
    )

    influence_chart_with_milestones_task1a = (
        influence_by_year_chart_task1a
        + influence_milestone_rules_task1a
        + influence_milestone_labels_task1a
    ).properties(
        width=760,
        height=260,
        title={
            "text": "Influence relationships by year",
            "subtitle": "Overview of how influence types appear across Sailor Shift's works",
            "subtitleFontSize": 13,
            "fontSize": 16,
        },
    )
    chart_q1a_influence_by_year = dark_theme(influence_chart_with_milestones_task1a)
    return (chart_q1a_influence_by_year,)


@app.cell(hide_code=True)
def _(alt, filtered_story_milestones_task1, filtered_work_influences_task1a):
    _influence_type_scale_timeline_task1a = alt.Scale(
        domain=["InStyleOf", "LyricalReferenceTo", "InterpolatesFrom", "DirectlySamples"],
        range=["#60a5fa", "#a78bfa", "#f59e0b", "#34d399"],
    )

    work_level_timeline_chart_task1a = alt.Chart(filtered_work_influences_task1a).mark_circle(
        size=220,
        stroke="black",
        strokeWidth=0.6
    ).encode(
        x=alt.X("year_task1a:O", title="Year", sort="ascending"),
        y=alt.Y(
            "sailor_work_task1a:N",
            sort=alt.SortField(field="year_task1a", order="ascending"),
            title="Sailor work",
        ),
        color=alt.Color("influence_type_task1a:N", title="Influence type", scale=_influence_type_scale_timeline_task1a),
        shape=alt.Shape("work_type_task1a:N", title="Work type"),
        tooltip=[
            alt.Tooltip("year_task1a:O", title="Year"),
            alt.Tooltip("sailor_work_task1a:N", title="Sailor work"),
            alt.Tooltip("work_type_task1a:N", title="Work type"),
            alt.Tooltip("influence_source_task1a:N", title="Influence source"),
            alt.Tooltip("influence_source_type_task1a:N", title="Source type"),
            alt.Tooltip("influence_type_task1a:N", title="Influence type"),
        ],
    )

    timeline_milestone_rules_task1a = alt.Chart(filtered_story_milestones_task1).mark_rule(
        color="#f59e0b",
        strokeDash=[6, 4],
        opacity=0.45,
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
    )

    timeline_milestone_labels_task1a = alt.Chart(filtered_story_milestones_task1).mark_text(
        angle=270,
        align="left",
        baseline="top",
        dx=6,
        dy=8,
        fontSize=10,
        color="#fbbf24",
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
        y=alt.value(8),
        text="milestone_task1:N",
    )

    work_timeline_with_milestones_task1a = (
        timeline_milestone_rules_task1a
        + work_level_timeline_chart_task1a
        + timeline_milestone_labels_task1a
    ).properties(
        width=760,
        height=420,
        title={
            "text": "Influences on Sailor Shift's works over time",
            "subtitle": "Each point is one influence relationship attached to a Sailor song or album",
            "subtitleFontSize": 13,
            "fontSize": 16,
        },
    )
    chart_q1a_work_timeline = dark_theme(work_timeline_with_milestones_task1a)
    return (chart_q1a_work_timeline,)


@app.cell(hide_code=True)
def _(filtered_work_influences_task1a):
    ranked_influence_sources_task1a = filtered_work_influences_task1a.dropna(
        subset=["influence_source_task1a"]
    ).copy()

    ranked_influence_sources_task1a["period_task1a"] = ranked_influence_sources_task1a[
        "year_task1a"
    ].apply(
        lambda yr_task1a: "Pre-breakthrough (<2028)"
        if int(yr_task1a) < 2028
        else "Post-breakthrough (2028+)"
    )

    ranked_influence_sources_task1a = (
        ranked_influence_sources_task1a.groupby(
            ["period_task1a", "influence_source_task1a"], as_index=False
        )
        .size()
        .rename(columns={"size": "relationships_task1a"})
    )

    period_totals_task1a = ranked_influence_sources_task1a.groupby(
        "period_task1a", as_index=False
    )["relationships_task1a"].sum().rename(
        columns={"relationships_task1a": "period_total_task1a"}
    )

    ranked_influence_sources_task1a = ranked_influence_sources_task1a.merge(
        period_totals_task1a,
        on="period_task1a",
        how="left",
    )

    ranked_influence_sources_task1a["share_task1a"] = (
        100
        * ranked_influence_sources_task1a["relationships_task1a"]
        / ranked_influence_sources_task1a["period_total_task1a"].clip(lower=1)
    )

    ranked_influence_sources_task1a = ranked_influence_sources_task1a.sort_values(
        ["period_task1a", "relationships_task1a", "influence_source_task1a"],
        ascending=[True, False, True],
    )

    ranked_influence_sources_task1a["rank_task1a"] = ranked_influence_sources_task1a.groupby(
        "period_task1a"
    )["relationships_task1a"].rank(method="first", ascending=False)

    top_influence_sources_task1a = ranked_influence_sources_task1a[
        ranked_influence_sources_task1a["rank_task1a"] <= 8
    ].copy()
    return (top_influence_sources_task1a,)


@app.cell(hide_code=True)
def _(alt, top_influence_sources_task1a):
    period_color_scale_task1a = alt.Scale(
        domain=["Pre-breakthrough (<2028)", "Post-breakthrough (2028+)"],
        range=["#f59e0b", "#38bdf8"],
    )

    top_influencers_base_chart_task1a = alt.Chart(top_influence_sources_task1a).mark_bar(
        cornerRadiusEnd=3
    ).encode(
        x=alt.X("relationships_task1a:Q", title="Influence relationships"),
        y=alt.Y(
            "influence_source_task1a:N",
            sort=alt.SortField(field="rank_task1a", order="ascending"),
            title="Influence source",
        ),
        color=alt.Color("period_task1a:N", scale=period_color_scale_task1a, legend=None),
        tooltip=[
            alt.Tooltip("period_task1a:N", title="Period"),
            alt.Tooltip("influence_source_task1a:N", title="Influence source"),
            alt.Tooltip("relationships_task1a:Q", title="Relationships"),
            alt.Tooltip("share_task1a:Q", title="Share in period (%)", format=".1f"),
        ],
    ).properties(
        width=360,
        height=260,
    )

    top_influencers_chart_task1a = top_influencers_base_chart_task1a.facet(
        column=alt.Column(
            "period_task1a:N",
            sort=["Pre-breakthrough (<2028)", "Post-breakthrough (2028+)"],
            title=None,
            header=alt.Header(labelOrient="bottom"),
        )
    ).properties(
        title={
            "text": "Who influenced Sailor most before vs after breakout",
            "subtitle": "Top influence sources by relationship count and period share",
            "subtitleFontSize": 13,
            "fontSize": 16,
        },
    )
    chart_q1a_top_influencers = dark_theme(top_influencers_chart_task1a)
    return (chart_q1a_top_influencers,)


@app.cell(hide_code=True)
def _(mo, top_influence_sources_task1a):
    if len(top_influence_sources_task1a) == 0:
        _influence_takeaway_text_task1a = "No influence-source ranking is available for the current filters."
    else:
        top_rows_task1a = top_influence_sources_task1a[
            top_influence_sources_task1a["rank_task1a"] == 1
        ][["period_task1a", "influence_source_task1a", "share_task1a"]]

        period_lookup_task1a = {
            row_task1a["period_task1a"]: (
                row_task1a["influence_source_task1a"],
                row_task1a["share_task1a"],
            )
            for _, row_task1a in top_rows_task1a.iterrows()
        }

        pre_source_task1a, pre_share_task1a = period_lookup_task1a.get(
            "Pre-breakthrough (<2028)", ("N/A", 0.0)
        )
        post_source_task1a, post_share_task1a = period_lookup_task1a.get(
            "Post-breakthrough (2028+)", ("N/A", 0.0)
        )

        _influence_takeaway_text_task1a = (
            f"Story takeaway: before 2028, the leading influence source is **{pre_source_task1a}** "
            f"({pre_share_task1a:.1f}% of period influence links), while after 2028 it shifts to "
            f"**{post_source_task1a}** ({post_share_task1a:.1f}%)."
        )

    _ = mo.md(_influence_takeaway_text_task1a)
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(edges_df, nodes_df, nx, pd):
    source_col_task1bc = "source"
    target_col_task1bc = "target"
    edge_type_col_task1bc = "Edge Type"

    collab_edge_types_task1bc = ["PerformerOf", "LyricistOf", "ProducerOf", "MemberOf"]

    sailor_id_task1bc = nodes_df[
        nodes_df["name"].astype(str).str.contains("Sailor Shift", case=False, na=False)
    ].iloc[0]["id"]

    node_lookup_task1bc = nodes_df[["id", "name", "Node Type"]].copy()

    def extract_year_task1bc(date_row_task1bc):
        for date_col_task1bc in ["release_date", "written_date", "notoriety_date"]:
            if (
                date_col_task1bc in date_row_task1bc.index
                and pd.notna(date_row_task1bc[date_col_task1bc])
            ):
                date_value_task1bc = str(date_row_task1bc[date_col_task1bc])
                if len(date_value_task1bc) >= 4 and date_value_task1bc[:4].isdigit():
                    return int(date_value_task1bc[:4])
        return pd.NA

    # -------------------------------------------------
    # 1. Sailor's own works / groups
    # -------------------------------------------------
    sailor_edges_task1bc = edges_df[
        (
            ((edges_df[source_col_task1bc] == sailor_id_task1bc) | (edges_df[target_col_task1bc] == sailor_id_task1bc))
            &
            (edges_df[edge_type_col_task1bc].isin(collab_edge_types_task1bc))
        )
    ].copy()

    sailor_edges_task1bc["shared_node_id_task1bc"] = sailor_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[target_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] == sailor_id_task1bc
        else edge_row_task1bc[source_col_task1bc],
        axis=1,
    )

    sailor_shared_nodes_task1bc = sailor_edges_task1bc.merge(
        node_lookup_task1bc,
        left_on="shared_node_id_task1bc",
        right_on="id",
        how="left",
    ).rename(
        columns={
            "name": "shared_node_name_task1bc",
            "Node Type": "shared_node_type_task1bc",
        }
    )[["shared_node_id_task1bc", "shared_node_name_task1bc", "shared_node_type_task1bc"]].drop_duplicates()

    sailor_shared_ids_task1bc = set(sailor_shared_nodes_task1bc["shared_node_id_task1bc"].tolist())

    # -------------------------------------------------
    # 2. Direct collaborators
    # -------------------------------------------------
    direct_edges_task1bc = edges_df[
        (
            (edges_df[source_col_task1bc].isin(sailor_shared_ids_task1bc) | edges_df[target_col_task1bc].isin(sailor_shared_ids_task1bc))
            &
            (edges_df[edge_type_col_task1bc].isin(collab_edge_types_task1bc))
        )
    ].copy()

    direct_edges_task1bc = direct_edges_task1bc[
        (direct_edges_task1bc[source_col_task1bc] != sailor_id_task1bc)
        & (direct_edges_task1bc[target_col_task1bc] != sailor_id_task1bc)
    ].copy()

    direct_edges_task1bc["shared_node_id_task1bc"] = direct_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[source_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in sailor_shared_ids_task1bc
        else edge_row_task1bc[target_col_task1bc],
        axis=1,
    )

    direct_edges_task1bc["collaborator_id_task1bc"] = direct_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[target_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in sailor_shared_ids_task1bc
        else edge_row_task1bc[source_col_task1bc],
        axis=1,
    )

    direct_named_task1bc = direct_edges_task1bc.merge(
        node_lookup_task1bc,
        left_on="collaborator_id_task1bc",
        right_on="id",
        how="left",
    ).rename(
        columns={
            "name": "collaborator_name_task1bc",
            "Node Type": "collaborator_type_task1bc",
        }
    )

    direct_named_task1bc = direct_named_task1bc[
        direct_named_task1bc["collaborator_type_task1bc"].isin(["Person", "MusicalGroup"])
    ].merge(
        sailor_shared_nodes_task1bc,
        on="shared_node_id_task1bc",
        how="left",
    )

    direct_summary_task1bc = (
        direct_named_task1bc.groupby(
            ["collaborator_id_task1bc", "collaborator_name_task1bc", "collaborator_type_task1bc"]
        )
        .agg(
            collaborations_with_sailor_task1bc=("shared_node_id_task1bc", "nunique"),
            collaborated_on_task1bc=("shared_node_name_task1bc", lambda names_task1bc: ", ".join(sorted(set(names_task1bc))[:10])),
        )
        .reset_index()
    )

    direct_ids_task1bc = set(direct_summary_task1bc["collaborator_id_task1bc"].tolist())

    # -------------------------------------------------
    # 3. Indirect collaborators
    # -------------------------------------------------
    anchor_edges_task1bc = edges_df[
        (
            ((edges_df[source_col_task1bc].isin(direct_ids_task1bc)) | (edges_df[target_col_task1bc].isin(direct_ids_task1bc)))
            &
            (edges_df[edge_type_col_task1bc].isin(collab_edge_types_task1bc))
        )
    ].copy()

    anchor_edges_task1bc["anchor_shared_node_id_task1bc"] = anchor_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[target_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in direct_ids_task1bc
        else edge_row_task1bc[source_col_task1bc],
        axis=1,
    )

    indirect_anchor_ids_task1bc = set(anchor_edges_task1bc["anchor_shared_node_id_task1bc"].tolist()) - sailor_shared_ids_task1bc

    indirect_edges_task1bc = edges_df[
        (
            (edges_df[source_col_task1bc].isin(indirect_anchor_ids_task1bc) | edges_df[target_col_task1bc].isin(indirect_anchor_ids_task1bc))
            &
            (edges_df[edge_type_col_task1bc].isin(collab_edge_types_task1bc))
        )
    ].copy()

    indirect_edges_task1bc["anchor_shared_node_id_task1bc"] = indirect_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[source_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in indirect_anchor_ids_task1bc
        else edge_row_task1bc[target_col_task1bc],
        axis=1,
    )

    indirect_edges_task1bc["collaborator_id_task1bc"] = indirect_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[target_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in indirect_anchor_ids_task1bc
        else edge_row_task1bc[source_col_task1bc],
        axis=1,
    )

    indirect_edges_task1bc = indirect_edges_task1bc[
        (~indirect_edges_task1bc["collaborator_id_task1bc"].isin(direct_ids_task1bc))
        & (indirect_edges_task1bc["collaborator_id_task1bc"] != sailor_id_task1bc)
    ].copy()

    indirect_named_task1bc = indirect_edges_task1bc.merge(
        node_lookup_task1bc,
        left_on="collaborator_id_task1bc",
        right_on="id",
        how="left",
    ).rename(
        columns={
            "name": "collaborator_name_task1bc",
            "Node Type": "collaborator_type_task1bc",
        }
    )

    indirect_named_task1bc = indirect_named_task1bc[
        indirect_named_task1bc["collaborator_type_task1bc"].isin(["Person", "MusicalGroup"])
    ]

    anchor_lookup_task1bc = nodes_df[["id", "name"]].rename(
        columns={"id": "anchor_shared_node_id_task1bc", "name": "anchor_shared_name_task1bc"}
    )

    indirect_named_task1bc = indirect_named_task1bc.merge(
        anchor_lookup_task1bc,
        on="anchor_shared_node_id_task1bc",
        how="left",
    )

    indirect_summary_task1bc = (
        indirect_named_task1bc.groupby(
            ["collaborator_id_task1bc", "collaborator_name_task1bc", "collaborator_type_task1bc"]
        )
        .agg(
            collaborations_with_sailor_task1bc=("anchor_shared_node_id_task1bc", lambda vals_task1bc: 0),
            collaborated_on_task1bc=("anchor_shared_name_task1bc", lambda names_task1bc: ", ".join(sorted(set(names_task1bc))[:10])),
        )
        .reset_index()
    )

    # -------------------------------------------------
    # 4. First collaboration year with Sailor
    # -------------------------------------------------
    shared_node_dates_task1bc = nodes_df[["id", "release_date", "written_date", "notoriety_date"]].copy()

    direct_collab_dates_task1bc = direct_named_task1bc.merge(
        shared_node_dates_task1bc,
        left_on="shared_node_id_task1bc",
        right_on="id",
        how="left",
    )

    direct_collab_dates_task1bc["collab_year_task1bc"] = direct_collab_dates_task1bc.apply(
        extract_year_task1bc,
        axis=1,
    )

    first_collab_year_task1bc = (
        direct_collab_dates_task1bc.dropna(subset=["collab_year_task1bc"])
        .groupby("collaborator_id_task1bc")["collab_year_task1bc"]
        .min()
        .reset_index()
    )

    # -------------------------------------------------
    # 5. Oceanus Folk works/releases after first collaboration
    # -------------------------------------------------
    oceanus_work_nodes_task1bc = nodes_df[
        nodes_df["Node Type"].isin(["Song", "Album"])
        & nodes_df["genre"].astype(str).str.contains("Oceanus Folk", case=False, na=False)
    ].copy()

    oceanus_work_ids_task1bc = set(oceanus_work_nodes_task1bc["id"].tolist())

    oceanus_work_edges_task1bc = edges_df[
        (
            ((edges_df[source_col_task1bc].isin(oceanus_work_ids_task1bc)) | (edges_df[target_col_task1bc].isin(oceanus_work_ids_task1bc)))
            &
            (edges_df[edge_type_col_task1bc].isin(collab_edge_types_task1bc))
        )
    ].copy()

    oceanus_work_edges_task1bc["oceanus_work_id_task1bc"] = oceanus_work_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[source_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in oceanus_work_ids_task1bc
        else edge_row_task1bc[target_col_task1bc],
        axis=1,
    )

    oceanus_work_edges_task1bc["community_artist_id_task1bc"] = oceanus_work_edges_task1bc.apply(
        lambda edge_row_task1bc: edge_row_task1bc[target_col_task1bc]
        if edge_row_task1bc[source_col_task1bc] in oceanus_work_ids_task1bc
        else edge_row_task1bc[source_col_task1bc],
        axis=1,
    )

    oceanus_work_edges_task1bc = oceanus_work_edges_task1bc.merge(
        nodes_df[["id", "release_date", "written_date", "notoriety_date"]],
        left_on="oceanus_work_id_task1bc",
        right_on="id",
        how="left",
    )

    oceanus_work_edges_task1bc["oceanus_work_year_task1bc"] = oceanus_work_edges_task1bc.apply(
        extract_year_task1bc,
        axis=1,
    )

    oceanus_work_edges_task1bc = oceanus_work_edges_task1bc.merge(
        first_collab_year_task1bc,
        left_on="community_artist_id_task1bc",
        right_on="collaborator_id_task1bc",
        how="left",
    )

    oceanus_work_edges_task1bc = oceanus_work_edges_task1bc[
        pd.notna(oceanus_work_edges_task1bc["collab_year_task1bc"])
        & pd.notna(oceanus_work_edges_task1bc["oceanus_work_year_task1bc"])
    ].copy()

    oceanus_work_edges_task1bc["time_relative_to_first_collab_task1bc"] = oceanus_work_edges_task1bc.apply(
        lambda edge_row_task1bc: "After first collaboration"
        if int(edge_row_task1bc["oceanus_work_year_task1bc"]) >= int(edge_row_task1bc["collab_year_task1bc"])
        else "Before first collaboration",
        axis=1,
    )

    oceanus_before_after_summary_task1bc = (
        oceanus_work_edges_task1bc.groupby(
            ["community_artist_id_task1bc", "time_relative_to_first_collab_task1bc"]
        )["oceanus_work_id_task1bc"]
        .nunique()
        .reset_index(name="oceanus_work_count_task1bc")
        .pivot(
            index="community_artist_id_task1bc",
            columns="time_relative_to_first_collab_task1bc",
            values="oceanus_work_count_task1bc",
        )
        .fillna(0)
        .reset_index()
        .rename(columns={"community_artist_id_task1bc": "collaborator_id_task1bc"})
    )

    for period_col_task1bc in ["Before first collaboration", "After first collaboration"]:
        if period_col_task1bc not in oceanus_before_after_summary_task1bc.columns:
            oceanus_before_after_summary_task1bc[period_col_task1bc] = 0

    oceanus_before_after_summary_task1bc = oceanus_before_after_summary_task1bc.rename(
        columns={
            "Before first collaboration": "oceanus_works_before_collab_task1bc",
            "After first collaboration": "oceanus_works_after_collab_task1bc",
        }
    )

    oceanus_before_after_summary_task1bc["oceanus_delta_task1bc"] = (
        oceanus_before_after_summary_task1bc["oceanus_works_after_collab_task1bc"]
        - oceanus_before_after_summary_task1bc["oceanus_works_before_collab_task1bc"]
    )

    # -------------------------------------------------
    # 6. Combined metrics
    # -------------------------------------------------
    collaborator_metrics_task1bc = pd.concat(
        [
            direct_summary_task1bc.assign(role_task1bc="Direct collaborator"),
            indirect_summary_task1bc.assign(role_task1bc="Indirect collaborator"),
        ],
        ignore_index=True,
    ).drop_duplicates(subset=["collaborator_id_task1bc", "role_task1bc"])

    collaborator_metrics_task1bc = collaborator_metrics_task1bc.merge(
        oceanus_before_after_summary_task1bc,
        on="collaborator_id_task1bc",
        how="left",
    )

    collaborator_metrics_task1bc["oceanus_works_before_collab_task1bc"] = (
        collaborator_metrics_task1bc["oceanus_works_before_collab_task1bc"].fillna(0).astype(int)
    )

    collaborator_metrics_task1bc["oceanus_works_after_collab_task1bc"] = (
        collaborator_metrics_task1bc["oceanus_works_after_collab_task1bc"].fillna(0).astype(int)
    )

    collaborator_metrics_task1bc["oceanus_delta_task1bc"] = (
        collaborator_metrics_task1bc["oceanus_delta_task1bc"].fillna(0).astype(int)
    )

    collaborator_metrics_task1bc["bubble_size_task1bc"] = (
        collaborator_metrics_task1bc["collaborations_with_sailor_task1bc"]
        + collaborator_metrics_task1bc["oceanus_works_after_collab_task1bc"]
    ).clip(lower=1)

    collaborator_pre_post_task1bc = collaborator_metrics_task1bc[
        collaborator_metrics_task1bc["role_task1bc"] == "Direct collaborator"
    ][
        [
            "collaborator_name_task1bc",
            "role_task1bc",
            "collaborations_with_sailor_task1bc",
            "oceanus_works_before_collab_task1bc",
            "oceanus_works_after_collab_task1bc",
            "oceanus_delta_task1bc",
        ]
    ].copy()

    collaborator_pre_post_task1bc = collaborator_pre_post_task1bc.sort_values(
        ["oceanus_delta_task1bc", "oceanus_works_after_collab_task1bc"],
        ascending=[False, False],
    ).head(20)

    # -------------------------------------------------
    # 7. Ego network
    # -------------------------------------------------
    ego_graph_task1bc = nx.Graph()
    ego_graph_task1bc.add_node(
        sailor_id_task1bc,
        collaborator_name_task1bc="Sailor Shift",
        role_task1bc="Sailor Shift",
        collaborator_type_task1bc="Person",
        collaborations_with_sailor_task1bc=max(
            1,
            int(collaborator_metrics_task1bc["collaborations_with_sailor_task1bc"].max()) if len(collaborator_metrics_task1bc) > 0 else 1
        ),
        collaborated_on_task1bc="Central artist",
        oceanus_works_after_collab_task1bc=0,
    )

    for metric_row_task1bc in collaborator_metrics_task1bc.itertuples(index=False):
        ego_graph_task1bc.add_node(
            metric_row_task1bc.collaborator_id_task1bc,
            collaborator_name_task1bc=metric_row_task1bc.collaborator_name_task1bc,
            role_task1bc=metric_row_task1bc.role_task1bc,
            collaborator_type_task1bc=metric_row_task1bc.collaborator_type_task1bc,
            collaborations_with_sailor_task1bc=int(metric_row_task1bc.collaborations_with_sailor_task1bc),
            collaborated_on_task1bc=metric_row_task1bc.collaborated_on_task1bc,
            oceanus_works_after_collab_task1bc=int(metric_row_task1bc.oceanus_works_after_collab_task1bc),
        )

    direct_ids_list_task1bc = collaborator_metrics_task1bc[
        collaborator_metrics_task1bc["role_task1bc"] == "Direct collaborator"
    ]["collaborator_id_task1bc"].tolist()

    for direct_row_task1bc in collaborator_metrics_task1bc[
        collaborator_metrics_task1bc["role_task1bc"] == "Direct collaborator"
    ].itertuples(index=False):
        ego_graph_task1bc.add_edge(sailor_id_task1bc, direct_row_task1bc.collaborator_id_task1bc)

    for indirect_index_task1bc, indirect_row_task1bc in enumerate(
        collaborator_metrics_task1bc[
            collaborator_metrics_task1bc["role_task1bc"] == "Indirect collaborator"
        ].itertuples(index=False)
    ):
        if len(direct_ids_list_task1bc) > 0:
            ego_graph_task1bc.add_edge(
                direct_ids_list_task1bc[indirect_index_task1bc % len(direct_ids_list_task1bc)],
                indirect_row_task1bc.collaborator_id_task1bc,
            )

    pos_task1bc = nx.spring_layout(ego_graph_task1bc, seed=5, k=1.25)

    ego_nodes_df_task1bc = pd.DataFrame(
        [
            {
                "id_task1bc": node_id_task1bc,
                "collaborator_name_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["collaborator_name_task1bc"],
                "role_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["role_task1bc"],
                "collaborator_type_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["collaborator_type_task1bc"],
                "collaborations_with_sailor_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["collaborations_with_sailor_task1bc"],
                "collaborated_on_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["collaborated_on_task1bc"],
                "oceanus_works_after_collab_task1bc": ego_graph_task1bc.nodes[node_id_task1bc]["oceanus_works_after_collab_task1bc"],
                "x_task1bc": pos_task1bc[node_id_task1bc][0],
                "y_task1bc": pos_task1bc[node_id_task1bc][1],
            }
            for node_id_task1bc in ego_graph_task1bc.nodes()
        ]
    )

    ego_edges_df_task1bc = pd.DataFrame(
        [
            {
                "source_task1bc": edge_src_task1bc,
                "target_task1bc": edge_tgt_task1bc,
                "edge_relation_task1bc": (
                    "Direct tie to Sailor"
                    if (edge_src_task1bc == sailor_id_task1bc or edge_tgt_task1bc == sailor_id_task1bc)
                    else "Indirect community tie"
                ),
                "x_task1bc": pos_task1bc[edge_src_task1bc][0],
                "y_task1bc": pos_task1bc[edge_src_task1bc][1],
                "x2_task1bc": pos_task1bc[edge_tgt_task1bc][0],
                "y2_task1bc": pos_task1bc[edge_tgt_task1bc][1],
            }
            for edge_src_task1bc, edge_tgt_task1bc in ego_graph_task1bc.edges()
        ]
    )
    return (
        collaborator_metrics_task1bc,
        collaborator_pre_post_task1bc,
        ego_edges_df_task1bc,
        ego_nodes_df_task1bc,
    )


@app.cell(hide_code=True)
def _(
    alt,
    collaborator_metrics_task1bc,
    collaborator_pre_post_task1bc,
    ego_edges_df_task1bc,
    ego_nodes_df_task1bc,
):
    role_color_scale_task1bc = alt.Scale(
        domain=["Sailor Shift", "Direct collaborator", "Indirect collaborator"],
        range=["#e11d48", "#3b82f6", "#f97316"],
    )

    collaborator_select_task1bc = alt.selection_point(
        fields=["collaborator_name_task1bc"],
        empty="all"
    )

    ego_edge_chart_task1bc = alt.Chart(ego_edges_df_task1bc).mark_rule(
        strokeCap="round"
    ).encode(
        x=alt.X("x_task1bc:Q", axis=None),
        y=alt.Y("y_task1bc:Q", axis=None),
        x2="x2_task1bc:Q",
        y2="y2_task1bc:Q",
        strokeWidth=alt.StrokeWidth(
            "edge_relation_task1bc:N",
            scale=alt.Scale(
                domain=["Direct tie to Sailor", "Indirect community tie"],
                range=[2.2, 1.1],
            ),
            legend=alt.Legend(title="Edge relation"),
        ),
        strokeDash=alt.StrokeDash(
            "edge_relation_task1bc:N",
            scale=alt.Scale(
                domain=["Direct tie to Sailor", "Indirect community tie"],
                range=[[1, 0], [5, 4]],
            ),
            legend=None,
        ),
        color=alt.Color(
            "edge_relation_task1bc:N",
            scale=alt.Scale(
                domain=["Direct tie to Sailor", "Indirect community tie"],
                range=["#1f2937", "#94a3b8"],
            ),
            legend=None,
        ),
        opacity=alt.value(0.9),
    )

    ego_node_chart_task1bc = alt.Chart(ego_nodes_df_task1bc).mark_circle(
        filled=True,
        stroke="black",
        strokeWidth=0.8
    ).encode(
        x=alt.X("x_task1bc:Q", axis=None),
        y=alt.Y("y_task1bc:Q", axis=None),
        size=alt.Size(
            "collaborations_with_sailor_task1bc:Q",
            scale=alt.Scale(range=[250, 2600]),
            legend=alt.Legend(title="Collaborations with Sailor")
        ),
        color=alt.Color("role_task1bc:N", title="Role", scale=role_color_scale_task1bc),
        opacity=alt.condition(collaborator_select_task1bc, alt.value(1), alt.value(0.18)),
        tooltip=[
            alt.Tooltip("collaborator_name_task1bc:N", title="Artist / group"),
            alt.Tooltip("role_task1bc:N", title="Role"),
            alt.Tooltip("collaborator_type_task1bc:N", title="Node type"),
            alt.Tooltip("collaborations_with_sailor_task1bc:Q", title="Collaborations with Sailor"),
            alt.Tooltip("oceanus_works_after_collab_task1bc:Q", title="Oceanus Folk works after collaboration"),
            alt.Tooltip("collaborated_on_task1bc:N", title="Collaborated on"),
        ],
    ).add_params(collaborator_select_task1bc)

    ego_text_chart_task1bc = alt.Chart(ego_nodes_df_task1bc).mark_text(
        dx=8,
        dy=-8,
        fontSize=10,
        color="white"
    ).encode(
        x="x_task1bc:Q",
        y="y_task1bc:Q",
        text="collaborator_name_task1bc:N",
        opacity=alt.condition(collaborator_select_task1bc, alt.value(1), alt.value(0.18)),
    )

    ego_network_chart_task1bc = (
        ego_edge_chart_task1bc + ego_node_chart_task1bc + ego_text_chart_task1bc
    ).properties(
        width=430,
        height=470,
        title={
            "text": "Ego network",
            "subtitle": "Click a node to inspect the collaborator",
            "subtitleFontSize": 12,
            "fontSize": 15,
        }
    )

    bubble_chart_task1bc = (
        alt.Chart(collaborator_metrics_task1bc)
        .mark_circle(filled=True, stroke="black", strokeWidth=0.8, opacity=0.85)
        .encode(
            x=alt.X(
                "collaborations_with_sailor_task1bc:Q",
                title="Collaborations with Sailor Shift"
            ),
            y=alt.Y(
                "oceanus_works_after_collab_task1bc:Q",
                title="Oceanus Folk works/releases after first collaboration"
            ),
            size=alt.Size(
                "bubble_size_task1bc:Q",
                scale=alt.Scale(range=[120, 1600]),
                title="Overall activity"
            ),
            color=alt.Color("role_task1bc:N", title="Role", scale=role_color_scale_task1bc),
            opacity=alt.condition(collaborator_select_task1bc, alt.value(1), alt.value(0.18)),
            tooltip=[
                alt.Tooltip("collaborator_name_task1bc:N", title="Artist / group"),
                alt.Tooltip("role_task1bc:N", title="Role"),
                alt.Tooltip("collaborator_type_task1bc:N", title="Node type"),
                alt.Tooltip("collaborations_with_sailor_task1bc:Q", title="Collaborations with Sailor"),
                alt.Tooltip("oceanus_works_before_collab_task1bc:Q", title="Oceanus Folk works before first collaboration"),
                alt.Tooltip("oceanus_works_after_collab_task1bc:Q", title="Oceanus Folk works after collaboration"),
                alt.Tooltip("oceanus_delta_task1bc:Q", title="After - before"),
                alt.Tooltip("collaborated_on_task1bc:N", title="Collaborated on"),
            ],
        )
    ).properties(
        width=430,
        height=470,
        title={
            "text": "Broader Oceanus Folk influence",
            "subtitle": "Selection is linked to the ego network",
            "subtitleFontSize": 12,
            "fontSize": 15,
        }
    )

    pre_post_range_chart_task1bc = alt.Chart(collaborator_pre_post_task1bc).mark_rule(
        color="#64748b",
        strokeWidth=2,
        opacity=0.9,
    ).encode(
        x=alt.X(
            "oceanus_works_before_collab_task1bc:Q",
            title="Oceanus Folk works connected to collaborator",
        ),
        x2="oceanus_works_after_collab_task1bc:Q",
        y=alt.Y(
            "collaborator_name_task1bc:N",
            sort=alt.SortField(field="oceanus_delta_task1bc", order="descending"),
            title="Direct collaborator",
        ),
        opacity=alt.condition(collaborator_select_task1bc, alt.value(1), alt.value(0.2)),
        tooltip=[
            alt.Tooltip("collaborator_name_task1bc:N", title="Collaborator"),
            alt.Tooltip("oceanus_works_before_collab_task1bc:Q", title="Before first collaboration"),
            alt.Tooltip("oceanus_works_after_collab_task1bc:Q", title="After first collaboration"),
            alt.Tooltip("oceanus_delta_task1bc:Q", title="After - before"),
        ],
    )

    pre_post_points_chart_task1bc = (
        alt.Chart(collaborator_pre_post_task1bc)
        .transform_fold(
            ["oceanus_works_before_collab_task1bc", "oceanus_works_after_collab_task1bc"],
            as_=["period_key_task1bc", "works_count_task1bc"],
        )
        .transform_calculate(
            period_task1bc=(
                "datum.period_key_task1bc === 'oceanus_works_before_collab_task1bc'"
                " ? 'Before first collaboration' : 'After first collaboration'"
            )
        )
        .mark_circle(stroke="black", strokeWidth=0.6, size=90)
        .encode(
            x=alt.X("works_count_task1bc:Q", title="Oceanus Folk works connected to collaborator"),
            y=alt.Y(
                "collaborator_name_task1bc:N",
                sort=alt.SortField(field="oceanus_delta_task1bc", order="descending"),
                title="Direct collaborator",
            ),
            color=alt.Color(
                "period_task1bc:N",
                scale=alt.Scale(
                    domain=["Before first collaboration", "After first collaboration"],
                    range=["#f59e0b", "#38bdf8"],
                ),
                title="Period",
            ),
            opacity=alt.condition(collaborator_select_task1bc, alt.value(1), alt.value(0.2)),
            tooltip=[
                alt.Tooltip("collaborator_name_task1bc:N", title="Collaborator"),
                alt.Tooltip("period_task1bc:N", title="Period"),
                alt.Tooltip("works_count_task1bc:Q", title="Oceanus Folk works"),
                alt.Tooltip("oceanus_delta_task1bc:Q", title="After - before"),
            ],
        )
    )

    pre_post_chart_task1bc = (pre_post_range_chart_task1bc + pre_post_points_chart_task1bc).properties(
        width=860,
        height=320,
        title={
            "text": "Collaborator impact before vs after first collaboration with Sailor",
            "subtitle": "Top direct collaborators ranked by Oceanus Folk lift (after - before)",
            "subtitleFontSize": 12,
            "fontSize": 15,
        },
    )

    task1bc_dashboard_chart = (
        (ego_network_chart_task1bc | bubble_chart_task1bc)
        & pre_post_chart_task1bc
    )
    chart_q1bc_dashboard = dark_theme(task1bc_dashboard_chart)
    return (chart_q1bc_dashboard,)


@app.cell(hide_code=True)
def _(collaborator_pre_post_task1bc, mo):
    if len(collaborator_pre_post_task1bc) == 0:
        _collab_takeaway_text_task1bc = (
            "Story takeaway: no direct collaborator has enough date coverage for a before/after comparison."
        )
    else:
        top_lift_row_task1bc = collaborator_pre_post_task1bc.iloc[0]
        collab_name = top_lift_row_task1bc["collaborator_name_task1bc"]
        oceanus_delta = int(top_lift_row_task1bc["oceanus_delta_task1bc"])
        _collab_takeaway_text_task1bc = (
            f"Story takeaway: **{collab_name}** shows the largest "
            f"post-collaboration Oceanus Folk lift (**{oceanus_delta}** works), "
            "supporting the claim that Sailor’s collaboration network helps propagate the genre."
        )

    _ = mo.md(_collab_takeaway_text_task1bc)
    return


@app.cell
def _():
    return


@app.cell
def _(influence_df, mo):
    # Just adding a dropdown menu for edge types, sorted, unique.
    q1_edge_filter = mo.ui.dropdown(
        options=["All"] + sorted(influence_df["edge_type"].dropna().unique().tolist()),
        value="All",
        label="Influence edge type",
    )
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
    chart_q2a = dark_theme(alt.vconcat(_timeline, _breakdown, spacing=6))
    return (chart_q2a,)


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

    chart_q2b = dark_theme(
        alt.vconcat(
            alt.hconcat(_gchart, _achart, spacing=28)
            .resolve_scale(y="independent", color="independent"),
            _heatmap,
            spacing=24,
        )
    )
    return (chart_q2b,)


@app.cell
def _(influence_df, mo):
    q2_top_n = mo.ui.slider(5, 20, step=1, value=12, label="Top N artists")
    q2_year  = mo.ui.range_slider(
        int(influence_df["year"].min()), int(influence_df["year"].max()),
        step=1,
        value=[int(influence_df["year"].min()), int(influence_df["year"].max())],
        label="Year window",
    )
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

    q3c_time       = _b.groupby(["year", "target_genre"]).size().reset_index(name="count")
    q3c_top12      = _top12
    q3c_xmax       = _xmax
    q3c_genre_order = _genre_order
    return q3_compare, q3c_genre_order, q3c_time, q3c_top12, q3c_xmax


@app.cell
def _(alt, era_cutoff, pd, q3_compare, q3c_genre_order, q3c_xmax):
    _c = era_cutoff.value

    _pre_bar = (
        alt.Chart(q3_compare)
        .mark_bar(color="#388bfd", opacity=0.88, height=17, cornerRadiusEnd=4)
        .encode(
            x=alt.X("pre_count:Q",
                    scale=alt.Scale(domain=[0, q3c_xmax]),
                    axis=alt.Axis(title=f"Songs (Pre-{_c})", titleColor="#388bfd")),
            y=alt.Y("target_genre:N", sort=q3c_genre_order, axis=alt.Axis(title=None)),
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
                    scale=alt.Scale(domain=[0, q3c_xmax]),
                    axis=alt.Axis(title=f"Songs (Post-{_c})", titleColor="#ff7b72")),
            y=alt.Y("target_genre:N", sort=q3c_genre_order,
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
            y=alt.Y("target_genre:N", sort=q3c_genre_order,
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

    chart_q2c = dark_theme(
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
    return (chart_q2c,)


@app.cell
def _(mo, pd, q3c_time, q3c_top12):
    import plotly.express as _px

    _px_df = q3c_time[q3c_time["target_genre"].isin(q3c_top12)].copy()

    _all_years = _px_df["year"].unique()
    _full_idx = pd.MultiIndex.from_product([_all_years, q3c_top12], names=["year", "target_genre"])
    _px_df = (
        _px_df.set_index(["year", "target_genre"])["count"]
        .reindex(_full_idx, fill_value=0)
        .reset_index()
    )
    _px_df["share"] = _px_df.groupby("year")["count"].transform(
        lambda _x: (_x / _x.sum() * 100).round(1) if _x.sum() > 0 else 0.0
    )
    _px_df = _px_df.sort_values(["year", "share"], ascending=[True, True])

    _fig = _px.bar(
        _px_df,
        x="share",
        y="target_genre",
        color="target_genre",
        animation_frame="year",
        orientation="h",
        range_x=[0, 100],
        color_discrete_sequence=_px.colors.qualitative.Plotly,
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

    chart_q2c_animated = mo.ui.plotly(_fig)
    return (chart_q2c_animated,)


@app.cell
def _(mo):
    mo.md("""
    ---
    # Mini-challenge 1: The Rise of Oceanus Folk
    """)
    return


@app.cell
def _(G, pd):
    _STARS  = ["Ping Tian", "Kimberly Snyder", "Lei Duan"]
    _COLORS = {"Ping Tian": "#f5a623", "Kimberly Snyder": "#58a6ff", "Lei Duan": "#3fb950"}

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

    q3_songs = (
        _star_raw.groupby(["artist", "year"])
        .agg(songs=("song_id", "count"))
        .reset_index()
    )

    _gr = []
    for _a in _STARS:
        _seen = set()
        for _yr2, _g in _star_raw[_star_raw["artist"] == _a].sort_values("year").groupby("year"):
            _seen |= set(_g["genre"])
            _gr.append({"artist": _a, "year": _yr2, "cum_genres": len(_seen)})
    q3_genres = pd.DataFrame(_gr)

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

    _mr = []
    for _a in _STARS:
        _sd = q3_songs[q3_songs["artist"] == _a].sort_values("year")
        _gd = q3_genres[q3_genres["artist"] == _a].sort_values("year")
        _used = set()
        _y = int(_sd["year"].min())
        _mr.append({"artist": _a, "year": _y, "label": "Debut"})
        _used.add(_y)
        _y = int(_sd.loc[_sd["songs"].idxmax(), "year"])
        if _y not in _used:
            _mr.append({"artist": _a, "year": _y, "label": "Peak output"})
            _used.add(_y)
        _exp = _gd[_gd["cum_genres"] >= 2]
        if len(_exp) > 0:
            _y = int(_exp["year"].min())
            if _y not in _used:
                _mr.append({"artist": _a, "year": _y, "label": "Genre expansion"})
                _used.add(_y)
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

    chart_q3a_career = dark_theme(
        alt.vconcat(*_panels, spacing=10)
        .properties(
            title=alt.TitleParams("Career Output & Genre Exploration",
                subtitle="Bars = songs per year · White line = cumulative genres unlocked",
                fontSize=17, subtitleFontSize=12,)
        )
    )
    return (chart_q3a_career,)


@app.cell
def _(q3_colors, q3_milestones, q3_names, q3_songs):
    import plotly.graph_objects as go

    _fig = go.Figure()

    for _i, _a in enumerate(q3_names):
        _c  = q3_colors[_a]
        _sd = q3_songs[q3_songs["artist"] == _a].sort_values("year")
        _md = q3_milestones[q3_milestones["artist"] == _a]

        _fig.add_trace(go.Scatter(
            x=_sd["year"], y=[_a] * len(_sd),
            mode="lines",
            line=dict(color=_c, width=1.5, dash="dot"),
            hoverinfo="none", showlegend=False,
        ))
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
    chart_q3a_milestones = _fig
    return (chart_q3a_milestones,)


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

    chart_q3a_networks = _fig
    return (chart_q3a_networks,)


@app.cell
def _(mo):
    q3a_window_slider = mo.ui.slider(
        start=3,
        stop=7,
        step=1,
        value=5,
        label="Recent momentum window (years)",
    )
    return (q3a_window_slider,)


@app.cell
def _(G, np, pd, q3a_window_slider):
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

    q3a_scores = (
        q3a_of_total
        .merge(q3a_of_last_year, on="artist_q3a", how="left")
        .merge(q3a_of_recent, on="artist_q3a", how="left")
        .merge(q3a_of_prior, on="artist_q3a", how="left")
        .merge(q3a_genre_reach_recent, on="artist_q3a", how="left")
        .fillna({
            "of_last_year_q3a": q3a_prior_start,
            "of_recent_songs_q3a": 0,
            "of_prior_songs_q3a": 0,
            "recent_genre_reach_q3a": 0,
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

    q3a_metric_cols = [
        "of_recent_songs_q3a",
        "of_growth_q3a",
        "recent_genre_reach_q3a",
        "catalog_depth_q3a",
        "of_recency_signal_q3a",
    ]
    q3a_metric_labels = {
        "of_recent_songs_q3a": "Recent OF output",
        "of_growth_q3a": "Growth vs prior window",
        "recent_genre_reach_q3a": "Recent genre reach",
        "catalog_depth_q3a": "Oceanus Folk catalog depth",
        "of_recency_signal_q3a": "Recency of OF output",
    }

    for q3a_metric_col in q3a_metric_cols:
        q3a_min_metric = q3a_scores[q3a_metric_col].min()
        q3a_max_metric = q3a_scores[q3a_metric_col].max()
        q3a_metric_span = q3a_max_metric - q3a_min_metric
        q3a_scores[f"{q3a_metric_col}_norm_q3a"] = (
            ((q3a_scores[q3a_metric_col] - q3a_min_metric) / q3a_metric_span) * 100
            if q3a_metric_span > 0
            else 0
        )

    def q3a_compute_critic_weights(q3a_frame, q3a_columns):
        q3a_norm = pd.DataFrame(index=q3a_frame.index)
        for q3a_col in q3a_columns:
            q3a_col_min = q3a_frame[q3a_col].min()
            q3a_col_max = q3a_frame[q3a_col].max()
            q3a_col_span = q3a_col_max - q3a_col_min
            q3a_norm[q3a_col] = (
                (q3a_frame[q3a_col] - q3a_col_min) / q3a_col_span
                if q3a_col_span > 0
                else 0.0
            )

        q3a_sigma = q3a_norm.std(ddof=0)
        q3a_corr = q3a_norm.corr().fillna(0.0)
        q3a_information = q3a_sigma * (1 - q3a_corr).sum(axis=1)
        q3a_information = q3a_information.clip(lower=0.0)
        q3a_information_sum = float(q3a_information.sum())

        if q3a_information_sum <= 0:
            q3a_equal_weight = 1 / len(q3a_columns)
            return {q3a_col: q3a_equal_weight for q3a_col in q3a_columns}

        return {
            q3a_col: float(q3a_information[q3a_col] / q3a_information_sum)
            for q3a_col in q3a_columns
        }

    q3a_weights = q3a_compute_critic_weights(q3a_scores, q3a_metric_cols)

    q3a_scores["prediction_score_q3a"] = np.zeros(len(q3a_scores), dtype=float)
    for q3a_metric_col in q3a_metric_cols:
        q3a_scores["prediction_score_q3a"] += (
            q3a_weights[q3a_metric_col] * q3a_scores[f"{q3a_metric_col}_norm_q3a"]
        )
    q3a_scores["prediction_score_q3a"] = q3a_scores["prediction_score_q3a"].round(1)

    q3a_top3 = q3a_scores.sort_values(
        [
            "prediction_score_q3a",
            "of_recent_songs_q3a",
            "of_total_songs_q3a",
            "of_last_year_q3a",
        ],
        ascending=[False, False, False, False],
    ).head(3).copy()
    q3a_top3["rank_q3a"] = range(1, len(q3a_top3) + 1)

    q3a_weight_table = pd.DataFrame(
        {
            "metric_key_q3a": q3a_metric_cols,
            "metric_label_q3a": [q3a_metric_labels[q3a_metric_col] for q3a_metric_col in q3a_metric_cols],
            "weight_q3a": [q3a_weights[q3a_metric_col] for q3a_metric_col in q3a_metric_cols],
        }
    )
    q3a_weight_table["weight_pct_q3a"] = (q3a_weight_table["weight_q3a"] * 100).round(1)
    q3a_weight_method_q3a = "CRITIC objective weights"

    q3a_prediction_window = f"{q3a_current_year + 1}-{q3a_current_year + 5}"
    return (
        q3a_prediction_window,
        q3a_recent_start,
        q3a_top3,
        q3a_weight_method_q3a,
        q3a_weight_table,
        q3a_window_years,
    )


@app.cell
def _(
    alt,
    mo,
    q3a_prediction_window,
    q3a_recent_start,
    q3a_top3,
    q3a_weight_method_q3a,
    q3a_weight_table,
    q3a_window_years,
):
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
            tooltip=[
                alt.Tooltip("rank_q3a:Q", title="Rank"),
                alt.Tooltip("artist_q3a:N", title="Artist"),
                alt.Tooltip("artist_state_q3a:N", title="Type"),
                alt.Tooltip("prediction_score_q3a:Q", title="Prediction score"),
                alt.Tooltip("of_recent_songs_q3a:Q", title="Recent OF songs"),
                alt.Tooltip("of_growth_q3a:Q", title="Growth vs prior window"),
                alt.Tooltip("recent_genre_reach_q3a:Q", title="Recent genre reach"),
                alt.Tooltip("of_total_songs_q3a:Q", title="Oceanus Folk catalog"),
                alt.Tooltip("of_last_year_q3a:Q", title="Last OF release"),
            ],
        )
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
        )
    )

    q3a_weight_chart = (
        alt.Chart(q3a_weight_table)
        .mark_bar(cornerRadiusEnd=8)
        .encode(
            x=alt.X("weight_pct_q3a:Q", title="Weight (%)", scale=alt.Scale(domain=[0, max(40, q3a_weight_table["weight_pct_q3a"].max() + 5)])),
            y=alt.Y(
                "metric_label_q3a:N",
                sort=[
                    "Recent OF output",
                    "Growth vs prior window",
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
                        "Recent genre reach",
                        "Oceanus Folk catalog depth",
                        "Recency of OF output",
                    ],
                    range=["#58a6ff", "#3fb950", "#f5a623", "#d29922", "#a371f7", "#ff7b72"],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("metric_label_q3a:N", title="Signal"),
                alt.Tooltip("weight_pct_q3a:Q", title="Weight", format=".1f"),
            ],
        )
        .properties(width=280, height=180, title=f"Current weights ({q3a_weight_method_q3a})")
    )

    q3a_dashboard = dark_theme(
        ((q3a_rank_chart + q3a_rank_labels) | q3a_weight_chart).properties(
            title=alt.TitleParams(
                "Three Predicted Next Oceanus Folk Stars",
                subtitle=(
                    f"Prediction horizon: {q3a_prediction_window} · "
                    f"Recent window: {q3a_recent_start}-{q3a_recent_start + q3a_window_years - 1} · "
                    "Method: CRITIC objective weights"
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

    q3b_panel = mo.vstack(
        [
            mo.hstack(q3a_cards, widths="equal", gap=1.2),
            q3a_dashboard,
        ],
        gap=1.2,
    )
    return (q3b_panel,)


@app.cell(hide_code=True)
def _(edges_df, nodes_df, nx, pd):
    collab_edge_types_task1d = ["PerformerOf", "LyricistOf", "ProducerOf", "MemberOf"]

    artist_lookup_task1d = nodes_df[
        nodes_df["Node Type"].isin(["Person", "MusicalGroup"])
    ][["id", "name", "Node Type"]].copy()
    artist_lookup_task1d = artist_lookup_task1d.rename(
        columns={
            "name": "artist_name_task1d",
            "Node Type": "artist_type_task1d",
        }
    )

    anchor_lookup_task1d = nodes_df[["id", "Node Type", "release_date", "written_date", "notoriety_date"]].copy()
    anchor_lookup_task1d = anchor_lookup_task1d.rename(columns={"Node Type": "anchor_type_task1d"})

    participation_edges_task1d = edges_df[
        edges_df["Edge Type"].isin(collab_edge_types_task1d)
    ][["source", "target", "Edge Type"]].copy()

    participation_src_task1d = participation_edges_task1d.merge(
        artist_lookup_task1d,
        left_on="source",
        right_on="id",
        how="left",
    ).rename(columns={
        "source": "artist_id_task1d",
        "target": "anchor_id_task1d",
    })

    participation_src_task1d = participation_src_task1d[
        participation_src_task1d["artist_name_task1d"].notna()
    ][[
        "artist_id_task1d",
        "artist_name_task1d",
        "artist_type_task1d",
        "anchor_id_task1d",
        "Edge Type",
    ]].copy()

    participation_tgt_task1d = participation_edges_task1d.merge(
        artist_lookup_task1d,
        left_on="target",
        right_on="id",
        how="left",
    ).rename(columns={
        "target": "artist_id_task1d",
        "source": "anchor_id_task1d",
    })

    participation_tgt_task1d = participation_tgt_task1d[
        participation_tgt_task1d["artist_name_task1d"].notna()
    ][[
        "artist_id_task1d",
        "artist_name_task1d",
        "artist_type_task1d",
        "anchor_id_task1d",
        "Edge Type",
    ]].copy()

    participation_task1d = pd.concat(
        [participation_src_task1d, participation_tgt_task1d],
        ignore_index=True,
    ).drop_duplicates()

    participation_task1d = participation_task1d.merge(
        anchor_lookup_task1d,
        left_on="anchor_id_task1d",
        right_on="id",
        how="left",
    )

    participation_task1d = participation_task1d[
        participation_task1d["anchor_type_task1d"].isin(["Song", "Album", "MusicalGroup"])
    ].copy()

    def extract_anchor_year_task1d(anchor_row_task1d):
        for date_col_task1d in ["release_date", "written_date", "notoriety_date"]:
            if date_col_task1d in anchor_row_task1d.index and pd.notna(anchor_row_task1d[date_col_task1d]):
                anchor_value_task1d = str(anchor_row_task1d[date_col_task1d])
                if len(anchor_value_task1d) >= 4 and anchor_value_task1d[:4].isdigit():
                    return int(anchor_value_task1d[:4])
        return pd.NA

    participation_task1d["anchor_year_task1d"] = participation_task1d.apply(
        extract_anchor_year_task1d,
        axis=1,
    )

    artist_collab_graph_task1d = nx.Graph()

    for artist_row_task1d in artist_lookup_task1d.itertuples(index=False):
        artist_collab_graph_task1d.add_node(
            artist_row_task1d.id,
            artist_name_task1d=artist_row_task1d.artist_name_task1d,
            artist_type_task1d=artist_row_task1d.artist_type_task1d,
        )

    collaboration_pairs_task1d = []
    anchor_grouped_task1d = participation_task1d.groupby("anchor_id_task1d")

    for anchor_id_task1d, anchor_group_task1d in anchor_grouped_task1d:
        artist_ids_task1d = sorted(anchor_group_task1d["artist_id_task1d"].dropna().unique().tolist())
        if len(artist_ids_task1d) < 2:
            continue

        anchor_year_task1d = anchor_group_task1d["anchor_year_task1d"].dropna()
        anchor_year_value_task1d = int(anchor_year_task1d.iloc[0]) if len(anchor_year_task1d) > 0 else pd.NA

        for pair_i_task1d in range(len(artist_ids_task1d)):
            for pair_j_task1d in range(pair_i_task1d + 1, len(artist_ids_task1d)):
                collaboration_pairs_task1d.append(
                    {
                        "artist_a_task1d": artist_ids_task1d[pair_i_task1d],
                        "artist_b_task1d": artist_ids_task1d[pair_j_task1d],
                        "anchor_id_task1d": anchor_id_task1d,
                        "anchor_year_task1d": anchor_year_value_task1d,
                    }
                )

    collaboration_pairs_df_task1d = pd.DataFrame(collaboration_pairs_task1d)

    if len(collaboration_pairs_df_task1d) > 0:
        pair_weight_summary_task1d = (
            collaboration_pairs_df_task1d.groupby(["artist_a_task1d", "artist_b_task1d"])
            .agg(
                weight_task1d=("anchor_id_task1d", "count"),
                first_year_task1d=("anchor_year_task1d", "min"),
                shared_anchors_task1d=("anchor_id_task1d", lambda vals_task1d: ", ".join(map(str, list(vals_task1d)[:8]))),
            )
            .reset_index()
        )
    else:
        pair_weight_summary_task1d = pd.DataFrame(
            columns=["artist_a_task1d", "artist_b_task1d", "weight_task1d", "first_year_task1d", "shared_anchors_task1d"]
        )

    for pair_row_task1d in pair_weight_summary_task1d.itertuples(index=False):
        artist_collab_graph_task1d.add_edge(
            pair_row_task1d.artist_a_task1d,
            pair_row_task1d.artist_b_task1d,
            weight=pair_row_task1d.weight_task1d,
            first_year_task1d=pair_row_task1d.first_year_task1d,
            shared_anchors_task1d=pair_row_task1d.shared_anchors_task1d,
        )

    degree_centrality_task1d = nx.degree_centrality(artist_collab_graph_task1d)

    betweenness_sample_k_task1d = min(200, max(10, artist_collab_graph_task1d.number_of_nodes() // 20))
    betweenness_centrality_task1d = nx.betweenness_centrality(
        artist_collab_graph_task1d,
        k=betweenness_sample_k_task1d,
        weight="weight",
        normalized=True,
        seed=42,
    )

    try:
        eigenvector_centrality_task1d = nx.eigenvector_centrality(
            artist_collab_graph_task1d,
            max_iter=1000,
            weight="weight",
        )
    except Exception:
        eigenvector_centrality_task1d = {node_id_task1d: 0.0 for node_id_task1d in artist_collab_graph_task1d.nodes()}

    centrality_metrics_df_task1d = pd.DataFrame(
        [
            {
                "artist_id_task1d": node_id_task1d,
                "artist_name_task1d": artist_collab_graph_task1d.nodes[node_id_task1d].get("artist_name_task1d"),
                "artist_type_task1d": artist_collab_graph_task1d.nodes[node_id_task1d].get("artist_type_task1d"),
                "degree_task1d": artist_collab_graph_task1d.degree(node_id_task1d),
                "degree_centrality_task1d": degree_centrality_task1d.get(node_id_task1d, 0.0),
                "betweenness_centrality_task1d": betweenness_centrality_task1d.get(node_id_task1d, 0.0),
                "eigenvector_centrality_task1d": eigenvector_centrality_task1d.get(node_id_task1d, 0.0),
            }
            for node_id_task1d in artist_collab_graph_task1d.nodes()
        ]
    ).sort_values(
        ["eigenvector_centrality_task1d", "degree_task1d"],
        ascending=[False, False],
    )
    return centrality_metrics_df_task1d, collaboration_pairs_df_task1d


@app.cell(hide_code=True)
def _(collaboration_pairs_df_task1d, nodes_df, nx, pd):
    temporal_rows_task1d = []

    collaboration_pairs_with_year_task1d = collaboration_pairs_df_task1d.copy()
    collaboration_pairs_with_year_task1d["anchor_year_num_task1d"] = pd.to_numeric(
        collaboration_pairs_with_year_task1d["anchor_year_task1d"],
        errors="coerce",
    )

    if len(collaboration_pairs_with_year_task1d) > 0:
        years_task1d = sorted(
            collaboration_pairs_with_year_task1d["anchor_year_num_task1d"]
            .dropna()
            .astype(int)
            .unique()
            .tolist()
        )
    else:
        years_task1d = []

    for current_year_task1d in years_task1d:
        graph_year_task1d = nx.Graph()

        current_pairs_task1d = collaboration_pairs_with_year_task1d[
            collaboration_pairs_with_year_task1d["anchor_year_num_task1d"].notna()
            & (collaboration_pairs_with_year_task1d["anchor_year_num_task1d"] <= current_year_task1d)
        ].copy()

        edge_weight_summary_year_task1d = (
            current_pairs_task1d.groupby(["artist_a_task1d", "artist_b_task1d"])
            .size()
            .reset_index(name="weight_task1d")
        )

        for year_edge_row_task1d in edge_weight_summary_year_task1d.itertuples(index=False):
            graph_year_task1d.add_edge(
                year_edge_row_task1d.artist_a_task1d,
                year_edge_row_task1d.artist_b_task1d,
                weight=year_edge_row_task1d.weight_task1d,
            )

        if graph_year_task1d.number_of_nodes() == 0:
            continue

        degree_centrality_year_task1d = nx.degree_centrality(graph_year_task1d)

        for node_id_task1d in graph_year_task1d.nodes():
            name_match_task1d = nodes_df.loc[nodes_df["id"] == node_id_task1d, "name"]
            type_match_task1d = nodes_df.loc[nodes_df["id"] == node_id_task1d, "Node Type"]
            temporal_rows_task1d.append(
                {
                    "year_task1d": current_year_task1d,
                    "artist_id_task1d": node_id_task1d,
                    "artist_name_task1d": name_match_task1d.iloc[0] if len(name_match_task1d) > 0 else str(node_id_task1d),
                    "artist_type_task1d": type_match_task1d.iloc[0] if len(type_match_task1d) > 0 else pd.NA,
                    "degree_task1d": graph_year_task1d.degree(node_id_task1d),
                    "degree_centrality_task1d": degree_centrality_year_task1d.get(node_id_task1d, 0.0),
                }
            )

    temporal_centrality_df_task1d = pd.DataFrame(temporal_rows_task1d)
    return (temporal_centrality_df_task1d,)


@app.cell(hide_code=True)
def _(alt, centrality_metrics_df_task1d):
    top_centrality_artists_task1d = centrality_metrics_df_task1d.head(20).copy()

    top_centrality_chart_task1d = alt.Chart(top_centrality_artists_task1d).mark_bar().encode(
        x=alt.X("eigenvector_centrality_task1d:Q", title="Eigenvector centrality"),
        y=alt.Y("artist_name_task1d:N", sort="-x", title="Artist"),
        tooltip=[
            alt.Tooltip("artist_name_task1d:N", title="Artist"),
            alt.Tooltip("artist_type_task1d:N", title="Type"),
            alt.Tooltip("degree_task1d:Q", title="Degree"),
            alt.Tooltip("degree_centrality_task1d:Q", title="Degree centrality", format=".4f"),
            alt.Tooltip("betweenness_centrality_task1d:Q", title="Betweenness centrality", format=".4f"),
            alt.Tooltip("eigenvector_centrality_task1d:Q", title="Eigenvector centrality", format=".4f"),
        ],
    ).properties(
        width=760,
        height=440,
        title={
            "text": "Top artists by eigenvector centrality",
            "subtitle": "Literature-based network metrics for identifying influential actors",
            "subtitleFontSize": 12,
            "fontSize": 16,
        },
    ).configure_view(strokeWidth=0)
    chart_q4_top_centrality = dark_theme(top_centrality_chart_task1d)
    return (chart_q4_top_centrality,)


@app.cell(hide_code=True)
def _(
    alt,
    filtered_story_milestones_task1,
    global_year_filter_task1,
    temporal_centrality_df_task1d,
):
    _temporal_year_min_task1, _temporal_year_max_task1 = global_year_filter_task1.value

    sailor_temporal_metrics_task1d = temporal_centrality_df_task1d[
        temporal_centrality_df_task1d["artist_name_task1d"].astype(str).str.contains("Sailor Shift", case=False, na=False)
    ].copy()

    sailor_temporal_metrics_task1d = sailor_temporal_metrics_task1d[
        sailor_temporal_metrics_task1d["year_task1d"].between(_temporal_year_min_task1, _temporal_year_max_task1)
    ].copy()

    sailor_temporal_chart_task1d = alt.Chart(sailor_temporal_metrics_task1d).mark_line(
        point=True,
        strokeWidth=2.4,
        color="#38bdf8",
    ).encode(
        x=alt.X("year_task1d:O", title="Year", sort="ascending"),
        y=alt.Y("degree_centrality_task1d:Q", title="Degree centrality"),
        tooltip=[
            alt.Tooltip("year_task1d:O", title="Year"),
            alt.Tooltip("artist_name_task1d:N", title="Artist"),
            alt.Tooltip("degree_task1d:Q", title="Degree"),
            alt.Tooltip("degree_centrality_task1d:Q", title="Degree centrality", format=".4f"),
        ],
    )

    temporal_milestone_rules_task1d = alt.Chart(filtered_story_milestones_task1).mark_rule(
        color="#f59e0b",
        strokeDash=[6, 4],
        opacity=0.55,
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
    )

    temporal_milestone_labels_task1d = alt.Chart(filtered_story_milestones_task1).mark_text(
        angle=270,
        align="left",
        baseline="top",
        dx=7,
        dy=8,
        fontSize=10,
        color="#fbbf24",
    ).encode(
        x=alt.X("year_task1:O", sort="ascending"),
        y=alt.value(8),
        text="milestone_task1:N",
    )

    temporal_chart_with_milestones_task1d = (
        sailor_temporal_chart_task1d
        + temporal_milestone_rules_task1d
        + temporal_milestone_labels_task1d
    ).properties(
        width=760,
        height=280,
        title={
            "text": "Sailor Shift's centrality over time",
            "subtitle": "Cumulative degree centrality across yearly collaboration snapshots",
            "subtitleFontSize": 12,
            "fontSize": 16,
        },
    ).configure_view(strokeWidth=0)
    chart_q4_temporal = dark_theme(temporal_chart_with_milestones_task1d)
    return (chart_q4_temporal,)


@app.cell
def _(
    centrality_metrics_df_task1d,
    global_year_filter_task1,
    temporal_centrality_df_task1d,
):
    _breakout_year_min_task1, _breakout_year_max_task1 = global_year_filter_task1.value

    filtered_temporal_centrality_task1d = temporal_centrality_df_task1d[
        temporal_centrality_df_task1d["year_task1d"].between(_breakout_year_min_task1, _breakout_year_max_task1)
    ].copy()

    if len(filtered_temporal_centrality_task1d) > 0:
        first_year_task1d = int(filtered_temporal_centrality_task1d["year_task1d"].min())
        latest_year_task1d = int(filtered_temporal_centrality_task1d["year_task1d"].max())

        early_snapshot_task1d = filtered_temporal_centrality_task1d[
            filtered_temporal_centrality_task1d["year_task1d"] == first_year_task1d
        ][["artist_id_task1d", "degree_centrality_task1d"]].rename(
            columns={"degree_centrality_task1d": "early_degree_centrality_task1d"}
        )

        latest_snapshot_task1d = filtered_temporal_centrality_task1d[
            filtered_temporal_centrality_task1d["year_task1d"] == latest_year_task1d
        ][["artist_id_task1d", "artist_name_task1d", "degree_centrality_task1d", "degree_task1d"]].rename(
            columns={
                "degree_centrality_task1d": "latest_degree_centrality_task1d",
                "degree_task1d": "latest_degree_task1d",
            }
        )

        breakout_candidates_task1d = latest_snapshot_task1d.merge(
            early_snapshot_task1d,
            on="artist_id_task1d",
            how="left",
        )
    else:
        breakout_candidates_task1d = centrality_metrics_df_task1d[[
            "artist_id_task1d",
            "artist_name_task1d",
            "degree_centrality_task1d",
            "degree_task1d",
        ]].rename(columns={
            "degree_centrality_task1d": "latest_degree_centrality_task1d",
            "degree_task1d": "latest_degree_task1d",
        }).copy()
        breakout_candidates_task1d["early_degree_centrality_task1d"] = 0.0

    breakout_candidates_task1d["early_degree_centrality_task1d"] = (
        breakout_candidates_task1d["early_degree_centrality_task1d"].fillna(0.0)
    )

    breakout_candidates_task1d = breakout_candidates_task1d.merge(
        centrality_metrics_df_task1d[
            [
                "artist_id_task1d",
                "betweenness_centrality_task1d",
                "eigenvector_centrality_task1d",
                "artist_type_task1d",
            ]
        ],
        on="artist_id_task1d",
        how="left",
    )

    breakout_candidates_task1d["growth_task1d"] = (
        breakout_candidates_task1d["latest_degree_centrality_task1d"]
        - breakout_candidates_task1d["early_degree_centrality_task1d"]
    )

    breakout_candidates_task1d["breakout_score_task1d"] = (
        0.4 * breakout_candidates_task1d["growth_task1d"]
        + 0.3 * breakout_candidates_task1d["betweenness_centrality_task1d"].fillna(0.0)
        + 0.3 * breakout_candidates_task1d["eigenvector_centrality_task1d"].fillna(0.0)
    )

    breakout_candidates_task1d = breakout_candidates_task1d.sort_values(
        ["breakout_score_task1d", "growth_task1d"],
        ascending=[False, False],
    )
    return (breakout_candidates_task1d,)


@app.cell
def _(breakout_candidates_task1d):
    breakout_components_task1d = breakout_candidates_task1d.head(12).copy()
    breakout_components_task1d["growth_component_task1d"] = (
        0.4 * breakout_components_task1d["growth_task1d"]
    )
    breakout_components_task1d["betweenness_component_task1d"] = (
        0.3 * breakout_components_task1d["betweenness_centrality_task1d"].fillna(0.0)
    )
    breakout_components_task1d["eigenvector_component_task1d"] = (
        0.3 * breakout_components_task1d["eigenvector_centrality_task1d"].fillna(0.0)
    )

    breakout_component_long_task1d = breakout_components_task1d.melt(
        id_vars=["artist_name_task1d", "breakout_score_task1d"],
        value_vars=[
            "growth_component_task1d",
            "betweenness_component_task1d",
            "eigenvector_component_task1d",
        ],
        var_name="component_key_task1d",
        value_name="component_value_task1d",
    )

    component_label_map_task1d = {
        "growth_component_task1d": "Growth contribution (40%)",
        "betweenness_component_task1d": "Betweenness contribution (30%)",
        "eigenvector_component_task1d": "Eigenvector contribution (30%)",
    }
    breakout_component_long_task1d["component_label_task1d"] = breakout_component_long_task1d[
        "component_key_task1d"
    ].map(component_label_map_task1d)
    return (breakout_component_long_task1d,)


@app.cell(hide_code=True)
def _(alt, breakout_candidates_task1d):
    breakout_plot_df_task1d = breakout_candidates_task1d.head(25).copy()

    breakout_chart_task1d = alt.Chart(breakout_plot_df_task1d).mark_circle(
        stroke="black",
        strokeWidth=0.6
    ).encode(
        x=alt.X("growth_task1d:Q", title="Growth in degree centrality"),
        y=alt.Y("eigenvector_centrality_task1d:Q", title="Eigenvector centrality"),
        color=alt.Color("betweenness_centrality_task1d:Q", title="Betweenness centrality"),
        size=alt.Size("latest_degree_task1d:Q", title="Latest degree", scale=alt.Scale(range=[80, 1000])),
        tooltip=[
            alt.Tooltip("artist_name_task1d:N", title="Artist"),
            alt.Tooltip("artist_type_task1d:N", title="Type"),
            alt.Tooltip("growth_task1d:Q", title="Growth", format=".4f"),
            alt.Tooltip("betweenness_centrality_task1d:Q", title="Betweenness", format=".4f"),
            alt.Tooltip("eigenvector_centrality_task1d:Q", title="Eigenvector", format=".4f"),
            alt.Tooltip("breakout_score_task1d:Q", title="Breakout score", format=".4f"),
        ],
    ).properties(
        width=760,
        height=420,
        title={
            "text": "Potential breakout artists",
            "subtitle": "Candidates based on growth, bridging position, and ties to influential artists",
            "subtitleFontSize": 12,
            "fontSize": 16,
        },
    ).configure_view(strokeWidth=0)
    chart_q4_breakout_scatter = dark_theme(breakout_chart_task1d)
    return (chart_q4_breakout_scatter,)


@app.cell(hide_code=True)
def _(alt, breakout_component_long_task1d):
    breakout_components_chart_task1d = alt.Chart(breakout_component_long_task1d).mark_bar().encode(
        x=alt.X("sum(component_value_task1d):Q", title="Weighted contribution to breakout score"),
        y=alt.Y("artist_name_task1d:N", sort="-x", title="Top breakout candidates"),
        color=alt.Color(
            "component_label_task1d:N",
            title="Score component",
            scale=alt.Scale(
                domain=[
                    "Growth contribution (40%)",
                    "Betweenness contribution (30%)",
                    "Eigenvector contribution (30%)",
                ],
                range=["#22c55e", "#f59e0b", "#38bdf8"],
            ),
        ),
        tooltip=[
            alt.Tooltip("artist_name_task1d:N", title="Artist"),
            alt.Tooltip("component_label_task1d:N", title="Component"),
            alt.Tooltip("component_value_task1d:Q", title="Weighted value", format=".4f"),
            alt.Tooltip("breakout_score_task1d:Q", title="Total breakout score", format=".4f"),
        ],
    ).properties(
        width=760,
        height=360,
        title={
            "text": "Why these artists rank as breakout candidates",
            "subtitle": "Breakout score decomposition by weighted component",
            "subtitleFontSize": 12,
            "fontSize": 16,
        },
    ).configure_view(strokeWidth=0)
    chart_q4_breakout_components = dark_theme(breakout_components_chart_task1d)
    return (chart_q4_breakout_components,)


@app.cell
def _(
    chart_q1a_influence_by_year,
    chart_q1a_top_influencers,
    chart_q1a_work_timeline,
    chart_q1bc_dashboard,
    chart_q2a,
    chart_q2b,
    chart_q2c,
    chart_q2c_animated,
    chart_q3a_career,
    chart_q3a_milestones,
    chart_q3a_networks,
    chart_q4_breakout_components,
    chart_q4_breakout_scatter,
    chart_q4_temporal,
    chart_q4_top_centrality,
    global_year_filter_task1,
    influence_type_filter_task1a,
    mo,
    era_cutoff,
    q1_edge_filter,
    q2_top_n,
    q2_year,
    q3_edge_dd,
    q3a_window_slider,
    q3b_panel,
    work_type_filter_task1a,
):
    dashboard = mo.tabs({
        "Q1 — Sailor Shift Career": mo.vstack([
            mo.md("""
            # 🎤 Sailor Shift — Career Analysis

            Sailor Shift is the breakout artist at the centre of this investigation. Born out of the Oceanus Folk scene,
            her viral moment in **2028** fundamentally changed the trajectory of the genre — pulling in listeners, collaborators,
            and imitators from across the musical spectrum. This tab traces the story of her career: who inspired her,
            what she created, and how her influence rippled outward.

            > Use the **year range filter** below to zoom into specific periods of her career. All three charts in the
            > *Influences & Work Timeline* section respond to this filter simultaneously.
            """),
            mo.md("**🗓 Year Range Filter** — drag the handles to focus on a specific period"),
            mo.vstack([
                global_year_filter_task1,
            ], gap="1rem"),
            mo.md("""
            ## 📊 Influences & Work Timeline

            Three complementary views of how Sailor Shift's sound was shaped:

            - **Influence by Year** — when did she absorb ideas from other artists? Look for clusters that precede her own creative peaks.
            - **Work Timeline** — a chronological map of her output, coloured by work type (original, cover, collaboration, etc.).
            - **Top Influencers** — ranked list of the artists who left the deepest mark on her catalogue.

            > **Tip:** Use the *Influence Type* and *Work Type* dropdowns to isolate specific relationships.
            > For example, filtering to `DirectlySamples` shows which tracks she explicitly built on.
            """),
            mo.md("**🔗 Relationship Filters**"),
            mo.hstack([influence_type_filter_task1a, work_type_filter_task1a], gap="2rem"),
            mo.vstack([
                chart_q1a_influence_by_year,
                chart_q1a_work_timeline,
                chart_q1a_top_influencers,
            ], gap="2rem"),
            mo.md("""
            ## 🤝 Collaborations & Community Impact

            Sailor Shift did not rise in isolation — her collaborations were a key vector for spreading Oceanus Folk
            into new communities. This section maps the **collaboration network** around her: who she worked with,
            how central those artists were to the broader scene, and which collaborators went on to carry OF influence
            into other genres.

            Look for **bridge nodes** — artists who sit between Sailor Shift's immediate circle and more distant genre
            communities. These are the individuals who acted as cultural translators, bringing OF aesthetics into
            Desert Rock, Indie Pop, and beyond.
            """),
            chart_q1bc_dashboard,
        ], gap="1.5rem"),

        "Q2 — OF Spread": mo.vstack([
            mo.md("""
            # 📈 Oceanus Folk Diffusion

            Oceanus Folk began as a niche coastal genre, but by the late 2020s it had touched nearly every corner of
            the music world. This tab answers three questions: **When** did the spread happen? **Who** was most
            influenced? And **how** did OF itself evolve in response to those it inspired?

            The story unfolds in three acts — scroll down to follow the full arc.
            """),
            mo.md("""
            ## 🕐 Act I — Timeline of Influence Adoption

            The top chart shows how many songs from outside the OF genre referenced OF each year (bars),
            alongside how many distinct genres those songs came from (red line). Together they reveal whether
            the spread was **broad** (many genres at once) or **deep** (concentrated in a few).

            **Key things to look for:**
            - The sharp spike around **2027–2028** marks Sailor Shift's viral moment — a single event that collapsed years of slow growth into months.
            - The red *Genres Reached* line peaks slightly after the bar peak, suggesting new communities kept arriving even as the initial frenzy cooled.
            - Post-2028 the drop-off is steep — viral influence events are intense but not always sustained.

            > **How to interact:** Click and drag on the timeline to **brush a year range** — the *Genre Totals* chart
            > below will update instantly to show which genres were most active in that window.
            > Use the edge-type dropdown to isolate a specific influence relationship (e.g. `CoverOf` vs `InStyleOf`).
            """),
            mo.md("**🔍 Filter by Relationship Type**"),
            mo.vstack([q1_edge_filter], gap="1rem"),
            chart_q2a,
            mo.md("""
            ## 🎸 Act II — Most Influenced Genres & Artists

            Now that we know *when* the spread happened, we look at *who* was drawn in.
            The left chart ranks genres by total songs referencing OF; the right chart shows the top individual artists.
            Below, the heatmap reveals **when** each artist was most active — showing whether their engagement was
            a brief spike or a sustained creative relationship with OF.

            **Key things to look for:**
            - Genres that appear early in the heatmap were early adopters; those appearing only post-2028 were riding the viral wave.
            - Artists with wide horizontal bands in the heatmap had a long-running dialogue with OF, not just a one-off reference.
            - Bright isolated cells suggest a single prolific year — perhaps an album heavily inspired by OF.

            > **How to interact:** **Click a genre** in the left chart to filter both the artist chart and the heatmap
            > to that genre's community. Click an empty area to reset.
            > Use the sliders to narrow the year window and adjust how many artists appear.
            """),
            mo.md("**⚙️ Customize View**"),
            mo.hstack([q2_top_n, q2_year], gap="2rem"),
            chart_q2b,
            mo.md("""
            ## 🔄 Act III — How Has Oceanus Folk Itself Changed?

            Influence is never one-directional. As OF spread outward, external genres began flowing *back into* OF —
            reshaping its sound in the process. This section looks at OF as a **target** of influence rather than a source,
            asking: which genres began inspiring OF songs after Sailor's breakthrough, and how does that compare to before?

            The **Pre vs Post** chart splits the data at a cutoff year you control. Green bars in the % Change column
            mean a genre grew in OF's inspiration palette; red bars mean it shrank. The **animated chart** lets you
            watch this evolution play out year by year.

            **Key things to look for:**
            - Genres that surge post-2028 were likely drawn into dialogue with OF *because* of Sailor's success — new communities engaging back.
            - Genres that shrink may represent OF's original roots being diluted as the sound became more eclectic.
            - In the animation, watch for genres that appear suddenly in a single year — these often correspond to a specific collaboration or sampling event.

            > **How to interact:** Drag the **Era cutoff** slider to move the Pre/Post boundary.
            > Use the **Edge type** dropdown to focus on a specific type of inspiration (e.g. `InterpolatesFrom`).
            > In the animated chart, press **▶ Play** to watch the genre mix shift across the years.
            """),
            mo.md("**🎛️ Filter**"),
            mo.hstack([era_cutoff, q3_edge_dd], gap="3rem"),
            chart_q2c,
            chart_q2c_animated,
        ], gap="1.5rem"),

        "Q3 — Rising Stars": mo.vstack([
            mo.md("""
            # ⭐ Rising Stars & Breakout Predictions

            Who comes after Sailor Shift? This tab profiles the next generation of Oceanus Folk artists —
            those who are building serious catalogues, forging wide collaboration networks, and whose influence
            is quietly spreading into new genres. It also presents a **data-driven prediction model** that scores
            every active artist on their breakout potential.
            """),
            mo.md("""
            ## 🎵 Career Trajectories of Established Rising Stars

            Three artists have been selected as exemplars of the emerging OF generation. For each, we show:

            - **Career Output & Genre Exploration** — bars show songs released per year; the white line tracks cumulative genre diversity unlocked.
              A steeply rising line means the artist is actively exploring new sonic territory, not just repeating a formula.
            - **Career Milestones Timeline** — key events plotted on a shared timeline. Dot size encodes total song output.
              Look for inflection points where output surges — these often follow a successful collaboration or festival appearance.
            - **Collaboration Networks** — the top 15 collaborators for each artist, with edge weight proportional to collaboration frequency.
              Densely connected artists are well-embedded in the OF community; thin, far-reaching edges suggest cross-genre bridge-building.

            > Scroll through all three panels to compare how differently each artist has built their network and catalogue.
            """),
            mo.vstack([
                chart_q3a_career,
                chart_q3a_milestones,
                chart_q3a_networks,
            ], gap="2rem"),
            mo.md("""
            ## 🤖 Artist Breakout Predictions

            Using the **CRITIC** method (CRiteria Importance Through Intercriteria Correlation), five objective signals
            are combined into a single breakout score for every active artist in the dataset:

            | Signal | What it measures |
            |---|---|
            | **Recent OF output** | How many Oceanus Folk songs did the artist release in the recent window? |
            | **Growth vs prior window** | How much did their OF output increase compared to the previous period? |
            | **Recent genre reach** | How many distinct genres did the artist touch recently? |
            | **OF catalog depth** | How large is the artist's total Oceanus Folk catalogue? |
            | **Recency of OF output** | How recently did the artist last release an OF song? |

            CRITIC weights each signal by how much unique information it contributes — signals that are highly
            correlated with each other get downweighted, while signals that capture something the others miss
            get upweighted. The result is a more balanced score than a simple average.

            > **How to interact:** Use the **Prediction Window** slider to define how far ahead you are predicting.
            > A shorter window favours artists who are *already* gaining momentum; a longer window favours those
            > with strong fundamentals but slower trajectories.
            """),
            mo.md("**📅 Prediction Window (years ahead)**"),
            mo.vstack([q3a_window_slider], gap="1rem"),
            q3b_panel,
        ], gap="1.5rem"),

        "Network Analysis": mo.vstack([
            mo.md("""
            # 🔗 Collaboration Network — Graph Metrics

            The full Oceanus Folk knowledge graph contains thousands of artists connected by collaboration,
            influence, and sampling relationships. This tab analyses the **structural properties** of that graph
            to identify who the most important nodes are — not just by popularity, but by their role in holding
            the network together.

            Three centrality measures are used, each capturing a different dimension of importance:

            | Measure | What it captures |
            |---|---|
            | **Degree centrality** | Raw connectivity — how many direct collaborators does the artist have? |
            | **Betweenness centrality** | Brokerage — how often does the artist appear on the shortest path between two other artists? High betweenness = cultural bridge. |
            | **Eigenvector centrality** | Prestige — is the artist connected to other well-connected artists? Similar to PageRank. |
            """),
            mo.md("""
            ## 📉 Artist Centrality Over Time

            The top chart ranks artists by each centrality measure so you can see who dominates each dimension.
            An artist who scores highly on **betweenness but not degree** is a quiet broker — fewer collaborators,
            but positioned at critical junctions in the network. An artist high on **eigenvector but not betweenness**
            is well-connected within a tight cluster but doesn't bridge out.

            The temporal chart below shows how centrality scores have evolved year by year, revealing whether
            an artist's network position is growing, stable, or declining.

            > **Look for artists whose betweenness surges in a specific year** — this often corresponds to a
            > cross-genre collaboration that opened a new bridge between previously disconnected communities.
            """),
            mo.vstack([
                chart_q4_top_centrality,
                chart_q4_temporal,
            ], gap="2rem"),
            mo.md("""
            ## 🚀 Breakout Candidate Analysis

            This scatter plot maps every candidate artist on two axes simultaneously — **growth in degree centrality**
            (x-axis) and **eigenvector centrality** (y-axis) — while encoding **betweenness centrality** as colour
            and **current network size** as dot size.

            The ideal breakout candidate lives in the **top-right** of this plot: growing fast, already connected to
            prestigious nodes, and sized large enough to show they have meaningful reach. Artists in the top-left
            have prestige but slow growth; artists in the bottom-right are growing fast but haven't yet broken into
            the high-value part of the network.

            The bar chart below breaks each artist's total breakout score into its component contributions,
            letting you see *which signals* are driving each prediction.

            > **Hover over any dot** to see the artist's name, scores, and type (active artist vs watchlist candidate).
            """),
            mo.vstack([
                chart_q4_breakout_scatter,
                chart_q4_breakout_components,
            ], gap="2rem"),
        ], gap="1.5rem"),
    })
    return (dashboard,)


@app.cell
def _(dashboard):
    dashboard
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
