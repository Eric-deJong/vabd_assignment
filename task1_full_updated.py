import marimo

__generated_with = "0.19.2"
app = marimo.App(width="full", auto_download=["ipynb"])


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Part I: Setting Up and Loading Data**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Import libraries
    """)
    return


@app.cell
def _():
    import altair as alt
    import pandas as pd
    import numpy as np
    import json
    import networkx as nx
    return alt, json, nx, pd


@app.cell
def _():
    def apply_dark_altair_theme(chart):
        return chart
    return (apply_dark_altair_theme,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Loading the dataset
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    In this mini-challenge, we explore a large-scale knowledge graph representing artists, songs, albums, record labels, collaborations, and musical influences within the global music industry. The dataset has been structured as a directed multigraph, enabling the representation of multiple relationship types between entities, such as performance, composition, production, stylistic influence, sampling, and collaboration.

    The primary objective of this analysis is to trace the rise of the Oceanus native artist Sailor Shift, understand the evolution of her career, and examine the broader spread of the Oceanus Folk genre throughout the musical world. Beyond reconstructing Sailor’s trajectory, the analysis aims to identify patterns of influence, collaboration dynamics, and structural characteristics of artists who transition from local recognition to global prominence.

    The graph consists of over 17,000 nodes and nearly 38,000 edges, capturing relationships between five main entity types: Person, Song, Album, RecordLabel, and MusicalGroup. Relationships are directed and typed, meaning that the direction of connections and the semantic meaning of edges (e.g., PerformerOf, CoverOf, InterpolatesFrom) play a critical role in understanding influence and collaboration structures.

    To support visual analytics and predictive exploration, this project focuses on:

    Reconstructing Sailor Shift’s artistic trajectory over time

    Identifying her collaborators and artistic influences

    Tracing how Oceanus Folk spread beyond its regional origins

    Examining whether this influence emerged gradually or in bursts

    Characterizing structural features of “rising stars” in the industry

    Predicting the next potential breakout artists

    By combining network analysis, temporal analysis, and genre-based exploration, this work aims to provide a data-driven narrative of artistic growth and genre diffusion within a complex creative ecosystem.
    """)
    return


@app.cell
def _(json):
    path = r"MC1-data/MC1_graph.json"

    # JSON openen
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(data.keys()) 

    print("links in json:", len(data["links"]))   # dit is het echte #edges in het bestand
    return (data,)


@app.cell
def _(data, nx):
    G = nx.node_link_graph(data, edges="links")

    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    print("Is directed:", G.is_directed())
    print("Is multigraph:", G.is_multigraph())
    return (G,)


@app.cell
def _(data, pd):
    nodes_df = pd.DataFrame(data["nodes"])
    print(nodes_df.shape)
    print(nodes_df.columns)
    return (nodes_df,)


@app.cell
def _(data, pd):
    edges_df = pd.DataFrame(data["links"])
    print(edges_df.shape)
    print(edges_df.columns)
    return (edges_df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Part II: Data Exploration**
    """)
    return


@app.cell
def _(G, nodes_df, nx, pd):
    # 1) Node types verdeling
    node_types = pd.Series(nx.get_node_attributes(G, "Node Type")).value_counts(dropna=False)
    print("\nNode Type counts:\n", node_types)

    # 2) Edge types verdeling (edge attribute heet vaak 'Edge Type' of 'type')
    # per node type: welke velden zijn relevant en hoe vaak niet-null?
    for t in nodes_df["Node Type"].dropna().unique():
        sub = nodes_df[nodes_df["Node Type"] == t]
        non_null = (sub.notna().mean().sort_values(ascending=False) * 100).round(1)
        print("\n===", t, "===")
        print(non_null.head(15))

    # edge types = pd.series ....

    edge_types = []
    for _, _, _, d in G.edges(keys=True, data=True):
        edge_types.append(d.get("Edge Type") or d.get("type"))
    edge_types = pd.Series(edge_types).value_counts(dropna=False)
    print("\nEdge Type counts:\n", edge_types)

    # 3) Degree stats (handig om hubs te zien)
    in_degs  = pd.Series(dict(G.in_degree()))
    out_degs = pd.Series(dict(G.out_degree()))
    print("\nIn-degree stats:\n", in_degs.describe())
    print("\nOut-degree stats:\n", out_degs.describe())
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Part III: Sailor Shift career**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Part III 1a : Sailor Shift
    """)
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

    mo.vstack(
        [
            mo.md("### Global Story Filter"),
            mo.md("Use one year range for all timeline charts in this dashboard."),
            global_year_filter_task1,
        ]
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

    mo.hstack([influence_type_filter_task1a, work_type_filter_task1a], gap=2)
    return (influence_type_filter_task1a, work_type_filter_task1a)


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
def _(
    alt,
    apply_dark_altair_theme,
    filtered_story_milestones_task1,
    influence_by_year_task1a,
):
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
    ).configure_view(strokeWidth=0)
    apply_dark_altair_theme(influence_chart_with_milestones_task1a)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2. Work-level influence timeline
    """)
    return


@app.cell(hide_code=True)
def _(
    alt,
    apply_dark_altair_theme,
    filtered_story_milestones_task1,
    filtered_work_influences_task1a,
):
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
    ).configure_view(strokeWidth=0)
    apply_dark_altair_theme(work_timeline_with_milestones_task1a)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3. Who influenced Sailor most?
    """)
    return


@app.cell(hide_code=True)
def _(filtered_work_influences_task1a, pd):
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
def _(alt, apply_dark_altair_theme, top_influence_sources_task1a):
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
    ).configure_view(strokeWidth=0)
    apply_dark_altair_theme(top_influencers_chart_task1a)
    return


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

    mo.md(_influence_takeaway_text_task1a)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4. Detail table
    """)
    return


@app.cell(hide_code=True)
def _(filtered_work_influences_task1a):
    filtered_work_influences_task1a.sort_values(
        ["year_task1a", "sailor_work_task1a", "influence_type_task1a"]
    ).reset_index(drop=True)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 1b 1c
    """)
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
        collaborator_pre_post_task1bc,
        collaborator_metrics_task1bc,
        ego_edges_df_task1bc,
        ego_nodes_df_task1bc,
    )


@app.cell(hide_code=True)
def _(
    alt,
    apply_dark_altair_theme,
    collaborator_pre_post_task1bc,
    collaborator_metrics_task1bc,
    ego_edges_df_task1bc,
    ego_nodes_df_task1bc,
):
    role_color_scale_task1bc = alt.Scale(
        domain=["Sailor Shift", "Direct collaborator", "Indirect collaborator"],
        range=["#e11d48", "#3b82f6", "#f59e0b"],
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
        color="black"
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
    ).configure_view(strokeWidth=0)
    apply_dark_altair_theme(task1bc_dashboard_chart)
    return


@app.cell(hide_code=True)
def _(collaborator_pre_post_task1bc, mo):
    if len(collaborator_pre_post_task1bc) == 0:
        _collab_takeaway_text_task1bc = (
            "Story takeaway: no direct collaborator has enough date coverage for a before/after comparison."
        )
    else:
        top_lift_row_task1bc = collaborator_pre_post_task1bc.iloc[0]
        _collab_takeaway_text_task1bc = (
            f"Story takeaway: **{top_lift_row_task1bc['collaborator_name_task1bc']}** shows the largest "
            f"post-collaboration Oceanus Folk lift (**{int(top_lift_row_task1bc['oceanus_delta_task1bc'])}** works), "
            "supporting the claim that Sailor’s collaboration network helps propagate the genre."
        )

    mo.md(_collab_takeaway_text_task1bc)
    return


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Part IV: Literature-based network metrics and breakout analysis**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Artist collaboration graph and centrality metrics
    """)
    return


@app.cell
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

    print("Artist collaboration graph nodes:", artist_collab_graph_task1d.number_of_nodes())
    print("Artist collaboration graph edges:", artist_collab_graph_task1d.number_of_edges())
    print("Approximation k for betweenness:", betweenness_sample_k_task1d)

    return (
        artist_collab_graph_task1d,
        centrality_metrics_df_task1d,
        collaboration_pairs_df_task1d,
        participation_task1d,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Sailor Shift metrics and top artists
    """)
    return


@app.cell(hide_code=True)
def _(centrality_metrics_df_task1d):
    sailor_metrics_task1d = centrality_metrics_df_task1d[
        centrality_metrics_df_task1d["artist_name_task1d"].astype(str).str.contains("Sailor Shift", case=False, na=False)
    ].copy()
    sailor_metrics_task1d
    return (sailor_metrics_task1d,)


@app.cell(hide_code=True)
def _(alt, apply_dark_altair_theme, centrality_metrics_df_task1d):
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
    apply_dark_altair_theme(top_centrality_chart_task1d)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Temporal network development
    """)
    return


@app.cell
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
    temporal_centrality_df_task1d
    return (temporal_centrality_df_task1d,)


@app.cell(hide_code=True)
def _(
    alt,
    apply_dark_altair_theme,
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
    apply_dark_altair_theme(temporal_chart_with_milestones_task1d)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Breakout artist candidates
    """)
    return


@app.cell
def _(centrality_metrics_df_task1d, global_year_filter_task1, temporal_centrality_df_task1d, pd):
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

    breakout_candidates_task1d.head(25)
    return (breakout_candidates_task1d,)


@app.cell
def _(breakout_candidates_task1d, pd):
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
def _(alt, apply_dark_altair_theme, breakout_candidates_task1d):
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
    apply_dark_altair_theme(breakout_chart_task1d)
    return


@app.cell(hide_code=True)
def _(alt, apply_dark_altair_theme, breakout_component_long_task1d):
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
    apply_dark_altair_theme(breakout_components_chart_task1d)
    return


@app.cell(hide_code=True)
def _(breakout_candidates_task1d, mo):
    if len(breakout_candidates_task1d) == 0:
        _breakout_takeaway_text_task1d = (
            "Story takeaway: no breakout candidate could be ranked for the selected time window."
        )
    else:
        top_breakout_task1d = breakout_candidates_task1d.iloc[0]
        _breakout_takeaway_text_task1d = (
            f"Story takeaway: the current top breakout candidate is **{top_breakout_task1d['artist_name_task1d']}** "
            f"with a composite score of **{top_breakout_task1d['breakout_score_task1d']:.4f}**. "
            "Use the contribution chart to verify whether growth, betweenness, or eigenvector influence drives that rank."
        )

    mo.md(_breakout_takeaway_text_task1d)
    return


if __name__ == "__main__":
    app.run()
