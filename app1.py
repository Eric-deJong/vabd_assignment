import marimo

__generated_with = "0.19.2"
app = marimo.App(width="full")


@app.cell
def _():
    import json
    from pathlib import Path

    import marimo as mo
    import networkx as nx
    import numpy as np
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from networkx.readwrite import json_graph

    DATA_PATHS = [
        Path("MC1-data/MC1_graph.json"),
        Path("MC1_graph.json"),
        Path("data/MC1_graph.json"),
    ]

    INFLUENCE_TYPES = [
        "InStyleOf",
        "InterpolatesFrom",
        "CoverOf",
        "LyricalReferenceTo",
        "DirectlySamples",
    ]
    CREATIVE_ROLE_TYPES = ["PerformerOf", "ComposerOf", "LyricistOf", "ProducerOf"]
    INDUSTRY_TYPES = ["RecordedBy", "DistributedBy"]
    MEMBERSHIP_TYPES = ["MemberOf"]
    EDGE_TYPE_GROUPS = {
        "All": None,
        "Influence": INFLUENCE_TYPES,
        "Creative roles": CREATIVE_ROLE_TYPES,
        "Industry": INDUSTRY_TYPES,
        "Membership": MEMBERSHIP_TYPES,
    }

    def find_data_path():
        for p in DATA_PATHS:
            if p.exists():
                return p
        return DATA_PATHS[0]

    def to_year(series):
        if series is None:
            return pd.Series(dtype="float")
        return pd.to_numeric(series, errors="coerce")

    def first_present(df, cols):
        out = pd.Series(np.nan, index=df.index, dtype="float")
        for c in cols:
            if c in df.columns:
                _candidate = to_year(df[c])
                if not _candidate.empty:
                    out = out.combine_first(_candidate)
        return out

    def normalize_nodes_edges(G):
        nodes = pd.DataFrame([{"id": n, **attrs} for n, attrs in G.nodes(data=True)])
        if G.is_multigraph():
            edges = pd.DataFrame(
                [
                    {"source": u, "target": v, "key": k, **attrs}
                    for u, v, k, attrs in G.edges(keys=True, data=True)
                ]
            )
        else:
            edges = pd.DataFrame(
                [{"source": u, "target": v, **attrs} for u, v, attrs in G.edges(data=True)]
            )
            edges["key"] = 0

        if "name" not in nodes.columns:
            nodes["name"] = nodes["id"].astype(str)
        if "Node Type" not in nodes.columns:
            nodes["Node Type"] = "Unknown"

        nodes["work_year"] = first_present(
            nodes, ["release_date", "written_date", "notoriety_date"]
        )

        nodes_min = nodes[["id", "name", "Node Type", "work_year"]].rename(
            columns={
                "name": "node_name",
                "Node Type": "node_type",
                "work_year": "node_work_year",
            }
        )

        edges = (
            edges.merge(nodes_min, left_on="source", right_on="id", how="left")
            .drop(columns=["id"])
            .rename(
                columns={
                    "node_name": "source_name",
                    "node_type": "source_type",
                    "node_work_year": "source_year",
                }
            )
        )
        edges = (
            edges.merge(nodes_min, left_on="target", right_on="id", how="left")
            .drop(columns=["id"])
            .rename(
                columns={
                    "node_name": "target_name",
                    "node_type": "target_type",
                    "node_work_year": "target_year",
                }
            )
        )
        if "Edge Type" not in edges.columns:
            edges["Edge Type"] = "Unknown"
        return nodes, edges

    def filter_edges(edges, year_range, allowed_types=None):
        lo, hi = year_range
        out = edges.copy()
        if allowed_types is not None:
            out = out[out["Edge Type"].isin(allowed_types)].copy()
        in_range = (
            out["source_year"].between(lo, hi, inclusive="both")
            | out["target_year"].between(lo, hi, inclusive="both")
            | (out["source_year"].isna() & out["target_year"].isna())
        )
        return out.loc[in_range].copy()

    def people_list(nodes):
        people = (
            nodes.loc[nodes["Node Type"].eq("Person"), "name"]
            .dropna()
            .sort_values()
            .unique()
            .tolist()
        )
        return people

    def person_id(nodes, name):
        rows = nodes[(nodes["Node Type"] == "Person") & (nodes["name"] == name)]
        if rows.empty:
            return None
        return rows.iloc[0]["id"]

    def get_artist_works(edges, nodes, artist_id):
        rel = edges[edges["Edge Type"].isin(CREATIVE_ROLE_TYPES)].copy()
        rel = rel[rel["source"] == artist_id].copy()
        works = rel.merge(nodes, left_on="target", right_on="id", how="left", suffixes=("", "_node"))
        works = works[works["Node Type"].isin(["Song", "Album"])].copy()
        works["work_year"] = first_present(works, ["release_date", "written_date", "notoriety_date"])
        works = works.dropna(subset=["work_year"])
        return works

    def get_shared_work_collaborators(edges, artist_id):
        base = edges[
            (edges["source"] == artist_id) & (edges["Edge Type"].isin(CREATIVE_ROLE_TYPES))
        ].copy()
        work_ids = base["target"].dropna().unique().tolist()
        collab_edges = edges[
            edges["target"].isin(work_ids) & edges["Edge Type"].isin(CREATIVE_ROLE_TYPES)
        ].copy()
        collab_edges = collab_edges[
            (collab_edges["source"] != artist_id) & collab_edges["source_type"].eq("Person")
        ]
        summary = (
            collab_edges.groupby(["source", "source_name"], as_index=False)
            .agg(
                shared_works_count=("target", "nunique"),
                role_edges=("Edge Type", "size"),
                first_year=("target_year", "min"),
                last_year=("target_year", "max"),
            )
            .sort_values(["shared_works_count", "role_edges"], ascending=[False, False])
        )
        return work_ids, collab_edges, summary

    def get_influence_tables(edges, work_ids):
        influence = edges[edges["Edge Type"].isin(INFLUENCE_TYPES)].copy()
        upstream = influence[influence["source"].isin(work_ids)].copy()
        downstream = influence[influence["target"].isin(work_ids)].copy()
        return upstream, downstream

    def cumulative_counts(df, year_col, group_col=None, value_name="count"):
        if df.empty or year_col not in df.columns:
            return pd.DataFrame(columns=[year_col, value_name] + ([group_col] if group_col else []))
        tmp = df.dropna(subset=[year_col]).copy()
        tmp[year_col] = tmp[year_col].astype(int)
        if group_col is None:
            out = tmp.groupby(year_col).size().reset_index(name=value_name)
            out[f"cumulative_{value_name}"] = out[value_name].cumsum()
            return out
        out = tmp.groupby([year_col, group_col]).size().reset_index(name=value_name)
        out = out.sort_values([group_col, year_col])
        out[f"cumulative_{value_name}"] = out.groupby(group_col)[value_name].cumsum()
        return out

    def artist_year_profile(edges, nodes, artist_id):
        works = get_artist_works(edges, nodes, artist_id)
        work_ids = works["id"].dropna().unique().tolist()
        _, collab_edges, collab_summary = get_shared_work_collaborators(edges, artist_id)
        upstream, downstream = get_influence_tables(edges, work_ids)

        releases = cumulative_counts(works, "work_year", value_name="works")
        genres = cumulative_counts(works, "work_year", group_col="genre", value_name="works")
        collabs = cumulative_counts(
            collab_edges.rename(columns={"target_year": "year"}),
            "year",
            value_name="collaboration_edges",
        )
        upstream_y = cumulative_counts(
            upstream.rename(columns={"source_year": "year"}), "year", value_name="upstream_influences"
        )
        downstream_y = cumulative_counts(
            downstream.rename(columns={"source_year": "year"}), "year", value_name="downstream_influences"
        )

        metrics = {
            "debut_year": int(works["work_year"].min()) if not works.empty else None,
            "latest_year": int(works["work_year"].max()) if not works.empty else None,
            "total_works": int(works["id"].nunique()) if not works.empty else 0,
            "unique_collaborators": int(collab_summary["source"].nunique()) if not collab_summary.empty else 0,
            "direct_upstream": int(len(upstream)),
            "direct_downstream": int(len(downstream)),
            "genre_count": int(works["genre"].dropna().nunique()) if "genre" in works.columns and not works.empty else 0,
        }
        return {
            "works": works,
            "work_ids": work_ids,
            "collab_edges": collab_edges,
            "collab_summary": collab_summary,
            "upstream": upstream,
            "downstream": downstream,
            "releases": releases,
            "genres": genres,
            "collabs": collabs,
            "upstream_y": upstream_y,
            "downstream_y": downstream_y,
            "metrics": metrics,
        }

    def oceanus_diffusion(edges, nodes):
        works = nodes[nodes["Node Type"].isin(["Song", "Album"])].copy()
        works["work_year"] = first_present(works, ["release_date", "written_date", "notoriety_date"])
        genre_series = works["genre"] if "genre" in works.columns else pd.Series(index=works.index, dtype="object")
        folk_ids = set(
            works.loc[genre_series.eq("Oceanus Folk"), "id"]
            .dropna()
            .tolist()
        )
        influence = edges[edges["Edge Type"].isin(INFLUENCE_TYPES)].copy()
        outward = influence[influence["source"].isin(folk_ids)].copy()
        inward = influence[influence["target"].isin(folk_ids)].copy()

        work_meta = works[["id", "name", "genre", "work_year"]].copy()
        outward = outward.merge(
            work_meta.rename(
                columns={
                    "id": "target",
                    "name": "target_work_name",
                    "genre": "target_genre",
                    "work_year": "target_work_year",
                }
            ),
            on="target",
            how="left",
        )
        inward = inward.merge(
            work_meta.rename(
                columns={
                    "id": "source",
                    "name": "source_work_name",
                    "genre": "source_genre",
                    "work_year": "source_work_year",
                }
            ),
            on="source",
            how="left",
        )

        outward_year = cumulative_counts(
            outward.rename(columns={"target_work_year": "year", "target_genre": "genre"}),
            "year",
            group_col="genre",
            value_name="influenced_works",
        )
        inward_year = cumulative_counts(
            inward.rename(columns={"source_work_year": "year", "source_genre": "genre"}),
            "year",
            group_col="genre",
            value_name="influencing_works",
        )
        return outward, inward, outward_year, inward_year

    def build_person_graph(edges):
        role_edges = edges[edges["Edge Type"].isin(CREATIVE_ROLE_TYPES)].copy()
        person_role = role_edges[role_edges["source_type"].eq("Person")].copy()
        shared = person_role[["source", "source_name", "target", "target_year"]].copy()
        if shared.empty:
            return nx.Graph()
        pairs = shared.merge(shared, on="target", suffixes=("_a", "_b"))
        pairs = pairs[pairs["source_a"] < pairs["source_b"]].copy()
        if pairs.empty:
            return nx.Graph()
        summary = (
            pairs.groupby(["source_a", "source_name_a", "source_b", "source_name_b"], as_index=False)
            .agg(weight=("target", "nunique"), first_year=("target_year_a", "min"), last_year=("target_year_a", "max"))
        )
        Gp = nx.Graph()
        for _, r in summary.iterrows():
            Gp.add_node(r["source_a"], name=r["source_name_a"])
            Gp.add_node(r["source_b"], name=r["source_name_b"])
            Gp.add_edge(
                r["source_a"],
                r["source_b"],
                weight=float(r["weight"]),
                first_year=r["first_year"],
                last_year=r["last_year"],
            )
        return Gp

    def person_features(edges, nodes):
        people = nodes[nodes["Node Type"].eq("Person")][["id", "name"]].copy()
        role_edges = edges[edges["Edge Type"].isin(CREATIVE_ROLE_TYPES)].copy()
        person_roles = role_edges[role_edges["source_type"].eq("Person")].copy()

        works_per_person = person_roles.groupby("source")["target"].nunique().rename("total_works")
        recent_cutoff = np.nanmax(nodes["work_year"]) - 5 if nodes["work_year"].notna().any() else 2035
        recent_roles = person_roles[person_roles["target_year"] >= recent_cutoff].copy()
        recent_works = recent_roles.groupby("source")["target"].nunique().rename("recent_works")

        collabs = person_roles.merge(
            person_roles[["source", "target"]], on="target", suffixes=("", "_other")
        )
        collabs = collabs[collabs["source"] != collabs["source_other"]]
        unique_collabs = collabs.groupby("source")["source_other"].nunique().rename("unique_collaborators")

        influence = edges[edges["Edge Type"].isin(INFLUENCE_TYPES)].copy()
        work_to_artist = person_roles[["source", "target"]].drop_duplicates()

        downstream_counts = (
            influence[influence["target"].isin(work_to_artist["target"])]
            .merge(work_to_artist.rename(columns={"source": "artist_id", "target": "target"}), on="target", how="left")
            .groupby("artist_id")
            .size()
            .rename("downstream_mentions")
        )
        upstream_counts = (
            influence[influence["source"].isin(work_to_artist["target"])]
            .merge(work_to_artist.rename(columns={"source": "artist_id", "target": "source"}), on="source", how="left")
            .groupby("artist_id")
            .size()
            .rename("upstream_mentions")
        )

        genre_reach = (
            person_roles.merge(nodes[["id", "genre"]], left_on="target", right_on="id", how="left")
            .groupby("source")["genre"]
            .nunique()
            .rename("genre_reach")
        )

        Gp = build_person_graph(edges)
        if len(Gp) > 0:
            centrality = pd.Series(nx.degree_centrality(Gp), name="degree_centrality")
            if len(Gp) > 1:
                k_val = min(100, max(10, len(Gp) - 1))
                k_val = min(k_val, len(Gp))
                betweenness = pd.Series(
                    nx.betweenness_centrality(Gp, k=k_val),
                    name="betweenness",
                )
            else:
                betweenness = pd.Series({list(Gp.nodes())[0]: 0.0}, name="betweenness")
        else:
            centrality = pd.Series(dtype=float, name="degree_centrality")
            betweenness = pd.Series(dtype=float, name="betweenness")

        feats = people.set_index("id")
        feats = feats.join(works_per_person, how="left")
        feats = feats.join(recent_works, how="left")
        feats = feats.join(unique_collabs, how="left")
        feats = feats.join(downstream_counts.rename_axis("id"), how="left")
        feats = feats.join(upstream_counts.rename_axis("id"), how="left")
        feats = feats.join(genre_reach, how="left")
        feats = feats.join(centrality.rename_axis("id"), how="left")
        feats = feats.join(betweenness.rename_axis("id"), how="left")
        feats = feats.fillna(0).reset_index()

        sailor_id = person_id(nodes, "Sailor Shift")
        if sailor_id is not None and len(Gp) > 0 and sailor_id in Gp:
            path_lengths = nx.single_source_shortest_path_length(Gp, sailor_id, cutoff=4)
            feats["distance_to_sailor"] = feats["id"].map(lambda pid: path_lengths.get(pid, 5))
        else:
            feats["distance_to_sailor"] = 5

        def scale(s):
            s = pd.to_numeric(s, errors="coerce").fillna(0)
            rng = s.max() - s.min()
            if rng == 0:
                return pd.Series(0, index=s.index, dtype=float)
            return (s - s.min()) / rng

        feats["rising_star_score"] = (
            0.24 * scale(feats["recent_works"])
            + 0.18 * scale(feats["downstream_mentions"])
            + 0.16 * scale(feats["unique_collaborators"])
            + 0.14 * scale(feats["genre_reach"])
            + 0.14 * scale(feats["degree_centrality"])
            + 0.08 * (1 - scale(feats["distance_to_sailor"]))
            + 0.06 * scale(feats["betweenness"])
        )
        return feats.sort_values("rising_star_score", ascending=False), Gp

    def artist_summary_text(row):
        return (
            f"{row['name']} scores well because of recent output ({int(row['recent_works'])}), "
            f"collaborator breadth ({int(row['unique_collaborators'])}), downstream attention ({int(row['downstream_mentions'])}), "
            f"and network position (degree centrality {row['degree_centrality']:.3f})."
        )

    return (
        CREATIVE_ROLE_TYPES,
        EDGE_TYPE_GROUPS,
        INFLUENCE_TYPES,
        INDUSTRY_TYPES,
        MEMBERSHIP_TYPES,
        artist_summary_text,
        build_person_graph,
        cumulative_counts,
        filter_edges,
        find_data_path,
        first_present,
        get_artist_works,
        get_influence_tables,
        get_shared_work_collaborators,
        go,
        json,
        json_graph,
        mo,
        np,
        nx,
        oceanus_diffusion,
        pd,
        people_list,
        person_features,
        person_id,
        px,
        to_year,
        normalize_nodes_edges,
        artist_year_profile,
    )


@app.cell
def _(find_data_path, json, json_graph, mo):
    data_path = find_data_path()
    if not data_path.exists():
        mo.stop(
            "Could not find the graph JSON. Expected one of: "
            "MC1-data/MC1_graph.json, MC1_graph.json, or data/MC1_graph.json."
        )

    with open(data_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    G = json_graph.node_link_graph(raw, edges="links")
    mo.md(
        f"""
# Oceanus Folk: Then-and-Now — Visual Analytics App

Loaded `{data_path}` with **{G.number_of_nodes():,} nodes** and **{G.number_of_edges():,} edges**.
This rewrite is organized around the challenge questions: tracing Sailor Shift's rise, mapping influence, comparing artists, and predicting the next Oceanus Folk stars.
"""
    )
    return G, data_path


@app.cell
def _(G, normalize_nodes_edges):
    nodes_df, edges_df = normalize_nodes_edges(G)
    return edges_df, nodes_df


@app.cell
def _(EDGE_TYPE_GROUPS, mo, nodes_df, people_list):
    people = people_list(nodes_df)
    default_artist = "Sailor Shift" if "Sailor Shift" in people else (people[0] if people else None)

    year_min = int(nodes_df["work_year"].dropna().min()) if nodes_df["work_year"].notna().any() else 1900
    year_max = int(nodes_df["work_year"].dropna().max()) if nodes_df["work_year"].notna().any() else 2100

    page_ui = mo.ui.dropdown(
        options=[
            "Sailor's Rise",
            "Influence Explorer",
            "Oceanus Folk Diffusion",
            "Compare Artists",
            "Rising Stars",
            "Data Preview",
        ],
        value="Sailor's Rise",
        label="View",
    )
    artist_ui = mo.ui.dropdown(options=people, value=default_artist, label="Focus artist")
    compare_1_ui = mo.ui.dropdown(options=people, value=default_artist, label="Compare artist 1")
    compare_2_ui = mo.ui.dropdown(
        options=people,
        value=people[1] if len(people) > 1 else default_artist,
        label="Compare artist 2",
    )
    compare_3_ui = mo.ui.dropdown(
        options=people,
        value=people[2] if len(people) > 2 else default_artist,
        label="Compare artist 3",
    )
    year_ui = mo.ui.range_slider(
        start=year_min,
        stop=year_max,
        value=(max(year_min, year_max - 20), year_max),
        label="Year range",
    )
    edge_group_ui = mo.ui.dropdown(
        options=list(EDGE_TYPE_GROUPS.keys()), value="All", label="Edge type filter"
    )
    radius_ui = mo.ui.slider(start=1, stop=3, step=1, value=2, label="Network radius")
    topk_ui = mo.ui.slider(start=5, stop=25, step=1, value=10, label="Top-k")

    mo.sidebar(
        mo.vstack(
            [
                mo.md("## Controls"),
                page_ui,
                artist_ui,
                year_ui,
                edge_group_ui,
                radius_ui,
                topk_ui,
                mo.md("### Comparison"),
                compare_1_ui,
                compare_2_ui,
                compare_3_ui,
            ],
            gap=1,
        )
    )
    return (
        artist_ui,
        compare_1_ui,
        compare_2_ui,
        compare_3_ui,
        edge_group_ui,
        page_ui,
        radius_ui,
        topk_ui,
        year_ui,
    )


@app.cell
def _(artist_ui, compare_1_ui, compare_2_ui, compare_3_ui, edge_group_ui, page_ui, radius_ui, topk_ui, year_ui):
    artist_name = artist_ui.value
    compare_names = [compare_1_ui.value, compare_2_ui.value, compare_3_ui.value]
    edge_group = edge_group_ui.value
    page = page_ui.value
    radius = radius_ui.value
    topk = topk_ui.value
    year_range = year_ui.value
    return artist_name, compare_names, edge_group, page, radius, topk, year_range


@app.cell
def _(EDGE_TYPE_GROUPS, edge_group, edges_df, filter_edges, year_range):
    allowed_edge_types = EDGE_TYPE_GROUPS[edge_group]
    filtered_edges_df = filter_edges(edges_df, year_range, allowed_edge_types)
    return allowed_edge_types, filtered_edges_df


@app.cell
def _(artist_name, nodes_df, person_id):
    artist_id = person_id(nodes_df, artist_name) if artist_name else None
    return artist_id


@app.cell
def _(artist_id, artist_year_profile, filtered_edges_df, nodes_df):
    profile = artist_year_profile(filtered_edges_df, nodes_df, artist_id) if artist_id is not None else None
    return profile


@app.cell
def _(filtered_edges_df, nodes_df, oceanus_diffusion, person_features):
    outward, inward, outward_year, inward_year = oceanus_diffusion(filtered_edges_df, nodes_df)
    feature_df, person_graph = person_features(filtered_edges_df, nodes_df)
    return feature_df, inward, inward_year, outward, outward_year, person_graph


@app.cell
def _(mo, page):
    mo.md(f"## {page}")
    return


@app.cell
def _(artist_id, artist_name, go, mo, nx, pd, person_graph, profile, px, radius, topk):
    if profile is None or artist_id is None:
        mo.stop("Choose a valid artist.")

    def _get_cumulative_col(df, preferred):
        if df is None or df.empty:
            return None
        if preferred in df.columns:
            return preferred
        _cands = [c for c in df.columns if c.startswith("cumulative_")]
        return _cands[0] if _cands else None

    metrics = profile["metrics"]
    _kpis = pd.DataFrame(
        [
            {"metric": "Debut year", "value": metrics["debut_year"]},
            {"metric": "Total works", "value": metrics["total_works"]},
            {"metric": "Unique collaborators", "value": metrics["unique_collaborators"]},
            {"metric": "Direct upstream influences", "value": metrics["direct_upstream"]},
            {"metric": "Direct downstream influences", "value": metrics["direct_downstream"]},
            {"metric": "Genres touched", "value": metrics["genre_count"]},
        ]
    )

    sailor_rise_components = []
    sailor_rise_components.append(mo.md(f"### {artist_name} at a glance"))
    sailor_rise_components.append(mo.ui.dataframe(_kpis))

    _releases = profile["releases"]
    if not _releases.empty:
        _fig_sailor_releases = px.bar(
            _releases, x="work_year", y="works", title="Works released by year"
        )
        sailor_rise_components.append(mo.ui.plotly(_fig_sailor_releases))

    _genres = profile["genres"]
    if not _genres.empty and "genre" in _genres.columns and "cumulative_works" in _genres.columns:
        _top_genres_sailor = (
            _genres.groupby("genre")["works"]
            .sum()
            .sort_values(ascending=False)
            .head(8)
            .index.tolist()
        )
        _fig_sailor_genres = px.area(
            _genres[_genres["genre"].isin(_top_genres_sailor)],
            x="work_year",
            y="cumulative_works",
            color="genre",
            title="Genre trajectory over time",
        )
        sailor_rise_components.append(mo.ui.plotly(_fig_sailor_genres))

    _collabs_df = profile["collabs"].copy()
    _downstream_df = profile["downstream_y"].copy()

    _collab_cum_col = _get_cumulative_col(
        _collabs_df, "cumulative_collaboration_edges"
    )
    _downstream_cum_col = _get_cumulative_col(
        _downstream_df, "cumulative_downstream_influences"
    )

    _combo_parts = []

    if (
        not _collabs_df.empty
        and "year" in _collabs_df.columns
        and _collab_cum_col is not None
    ):
        _left_combo = _collabs_df[["year", _collab_cum_col]].rename(
            columns={_collab_cum_col: "cumulative_collaboration_edges"}
        )
        _combo_parts.append(_left_combo)

    if (
        not _downstream_df.empty
        and "year" in _downstream_df.columns
        and _downstream_cum_col is not None
    ):
        _right_combo = _downstream_df[["year", _downstream_cum_col]].rename(
            columns={_downstream_cum_col: "cumulative_downstream_influences"}
        )
        _combo_parts.append(_right_combo)

    if _combo_parts:
        _combo = _combo_parts[0]
        for _part in _combo_parts[1:]:
            _combo = _combo.merge(_part, on="year", how="outer")
        _combo = _combo.sort_values("year").fillna(0)

        if "cumulative_collaboration_edges" not in _combo.columns:
            _combo["cumulative_collaboration_edges"] = 0
        if "cumulative_downstream_influences" not in _combo.columns:
            _combo["cumulative_downstream_influences"] = 0

        _fig_sailor_combo = go.Figure()
        _fig_sailor_combo.add_trace(
            go.Scatter(
                x=_combo["year"],
                y=_combo["cumulative_collaboration_edges"],
                mode="lines+markers",
                name="Cumulative collaborations",
            )
        )
        _fig_sailor_combo.add_trace(
            go.Scatter(
                x=_combo["year"],
                y=_combo["cumulative_downstream_influences"],
                mode="lines+markers",
                name="Cumulative downstream influence",
            )
        )
        _fig_sailor_combo.update_layout(title="Rise profile: collaboration and influence growth")
        sailor_rise_components.append(mo.ui.plotly(_fig_sailor_combo))

    _top_collabs = profile["collab_summary"].head(topk)
    if not _top_collabs.empty:
        _fig_sailor_collabs = px.bar(
            _top_collabs.sort_values("shared_works_count"),
            x="shared_works_count",
            y="source_name",
            orientation="h",
            title="Top collaborators",
        )
        sailor_rise_components.append(mo.ui.plotly(_fig_sailor_collabs))

    if len(person_graph) > 0 and artist_id in person_graph:
        _ego = nx.ego_graph(person_graph, artist_id, radius=radius)
        _pos = nx.spring_layout(_ego, seed=42)
        _edge_x, _edge_y = [], []
        for u, v in _ego.edges():
            x0, y0 = _pos[u]
            x1, y1 = _pos[v]
            _edge_x += [x0, x1, None]
            _edge_y += [y0, y1, None]

        _edge_trace = go.Scatter(
            x=_edge_x, y=_edge_y, mode="lines", hoverinfo="none", name="connections"
        )
        _node_df = pd.DataFrame(
            [
                {
                    "id": n,
                    "x": _pos[n][0],
                    "y": _pos[n][1],
                    "name": _ego.nodes[n].get("name", str(n)),
                    "degree": _ego.degree[n],
                    "is_focus": n == artist_id,
                }
                for n in _ego.nodes()
            ]
        )
        _node_trace = go.Scatter(
            x=_node_df["x"],
            y=_node_df["y"],
            mode="markers+text",
            text=_node_df["name"],
            textposition="top center",
            marker={"size": 10 + 4 * _node_df["degree"]},
            customdata=_node_df[["name", "degree"]],
            hovertemplate="%{customdata[0]}<br>Degree: %{customdata[1]}<extra></extra>",
            name="artists",
        )
        _fig_sailor_ego = go.Figure([_edge_trace, _node_trace])
        _fig_sailor_ego.update_layout(
            title=f"Collaboration ego network (radius {radius})",
            showlegend=False,
        )
        sailor_rise_components.append(mo.ui.plotly(_fig_sailor_ego))
    else:
        sailor_rise_components.append(
            mo.md("_Not enough collaboration data to draw an ego network for this artist._")
        )

    return sailor_rise_components

@app.cell
def _(mo, profile, px, topk):
    if profile is None:
        mo.stop("Choose a valid artist.")

    _upstream = profile["upstream"]
    _downstream = profile["downstream"]
    _collab_summary = profile["collab_summary"]
    influence_components = [mo.md("### Direct and indirect influence")]

    if not _upstream.empty:
        _top_up = (
            _upstream.groupby(["target_name", "target_type"], as_index=False)
            .size()
            .rename(columns={"size": "count"})
            .sort_values("count", ascending=False)
            .head(topk)
        )
        _fig_influence_up = px.bar(
            _top_up.sort_values("count"),
            x="count",
            y="target_name",
            orientation="h",
            title="Who influenced this artist the most?",
        )
        influence_components.append(mo.ui.plotly(_fig_influence_up))
    else:
        influence_components.append(
            mo.md("_No upstream influence edges found in the filtered data._")
        )

    if not _downstream.empty:
        _top_down = (
            _downstream.groupby(["source_name", "source_type"], as_index=False)
            .size()
            .rename(columns={"size": "count"})
            .sort_values("count", ascending=False)
            .head(topk)
        )
        _fig_influence_down = px.bar(
            _top_down.sort_values("count"),
            x="count",
            y="source_name",
            orientation="h",
            title="Who has this artist directly influenced?",
        )
        influence_components.append(mo.ui.plotly(_fig_influence_down))
    else:
        influence_components.append(
            mo.md("_No downstream influence edges found in the filtered data._")
        )

    if not _collab_summary.empty and not _downstream.empty:
        _collab_names = set(_collab_summary["source_name"])
        _downstream_people = _downstream[_downstream["source_name"].isin(_collab_names)].copy()
        if not _downstream_people.empty:
            _bridge = (
                _downstream_people.groupby("source_name", as_index=False)
                .size()
                .rename(columns={"size": "count"})
                .sort_values("count", ascending=False)
                .head(topk)
            )
            _fig_influence_bridge = px.bar(
                _bridge.sort_values("count"),
                x="count",
                y="source_name",
                orientation="h",
                title="Collaborators carrying this artist's influence forward",
            )
            influence_components.append(mo.ui.plotly(_fig_influence_bridge))

    return influence_components


@app.cell
def _(inward, inward_year, mo, outward, outward_year, px, topk):
    diffusion_components = [mo.md("### Oceanus Folk across the wider musical world")]

    if not outward_year.empty:
        _top_genres_diffusion = (
            outward_year.groupby("genre")["influenced_works"]
            .sum()
            .sort_values(ascending=False)
            .head(8)
            .index.tolist()
        )
        _fig_diffusion_out = px.area(
            outward_year[outward_year["genre"].isin(_top_genres_diffusion)],
            x="year",
            y="cumulative_influenced_works",
            color="genre",
            title="Spread of Oceanus Folk into other genres over time",
        )
        diffusion_components.append(mo.ui.plotly(_fig_diffusion_out))

        _top_artists_diffusion = (
            outward.groupby("source_name", as_index=False)
            .size()
            .rename(columns={"size": "influence_edges"})
            .sort_values("influence_edges", ascending=False)
            .head(topk)
        )
        if not _top_artists_diffusion.empty:
            _fig_diffusion_artists = px.bar(
                _top_artists_diffusion.sort_values("influence_edges"),
                x="influence_edges",
                y="source_name",
                orientation="h",
                title="Top Oceanus Folk source works driving diffusion",
            )
            diffusion_components.append(mo.ui.plotly(_fig_diffusion_artists))
    else:
        diffusion_components.append(
            mo.md("_No outward Oceanus Folk influence edges found in the filtered data._")
        )

    if not inward_year.empty:
        _top_in_genres_diffusion = (
            inward_year.groupby("genre")["influencing_works"]
            .sum()
            .sort_values(ascending=False)
            .head(8)
            .index.tolist()
        )
        _fig_diffusion_in = px.area(
            inward_year[inward_year["genre"].isin(_top_in_genres_diffusion)],
            x="year",
            y="cumulative_influencing_works",
            color="genre",
            title="Which genres now shape contemporary Oceanus Folk?",
        )
        diffusion_components.append(mo.ui.plotly(_fig_diffusion_in))
    else:
        diffusion_components.append(
            mo.md("_No incoming influence into Oceanus Folk found in the filtered data._")
        )

    return diffusion_components


@app.cell
def _(artist_year_profile, compare_names, filtered_edges_df, mo, nodes_df, pd, person_id, px):
    _chosen_compare = [name for name in compare_names if name]
    _profiles_compare = []
    compare_artists_components = [mo.md("### Compare three artists")]

    for name in _chosen_compare:
        _pid_compare = person_id(nodes_df, name)
        if _pid_compare is None:
            continue
        _prof_compare = artist_year_profile(filtered_edges_df, nodes_df, _pid_compare)
        _debut_compare = _prof_compare["metrics"]["debut_year"]
        _rel_compare = _prof_compare["releases"].copy()
        if not _rel_compare.empty and _debut_compare is not None:
            _rel_compare["artist"] = name
            _rel_compare["years_since_debut"] = _rel_compare["work_year"] - _debut_compare
            _rel_compare["trajectory"] = _rel_compare["cumulative_works"]
            _profiles_compare.append(
                _rel_compare[["artist", "years_since_debut", "trajectory"]]
            )

    if _profiles_compare:
        _traj_compare = pd.concat(_profiles_compare, ignore_index=True)
        _fig_compare_traj = px.line(
            _traj_compare,
            x="years_since_debut",
            y="trajectory",
            color="artist",
            markers=True,
            title="Normalized career trajectories from each artist's debut",
        )
        compare_artists_components.append(mo.ui.plotly(_fig_compare_traj))

    _rows_compare = []
    for name in _chosen_compare:
        _pid_compare2 = person_id(nodes_df, name)
        if _pid_compare2 is None:
            continue
        _prof_compare2 = artist_year_profile(filtered_edges_df, nodes_df, _pid_compare2)
        _m_compare = _prof_compare2["metrics"]
        _rows_compare.append(
            {
                "artist": name,
                "debut_year": _m_compare["debut_year"],
                "total_works": _m_compare["total_works"],
                "unique_collaborators": _m_compare["unique_collaborators"],
                "upstream": _m_compare["direct_upstream"],
                "downstream": _m_compare["direct_downstream"],
                "genres": _m_compare["genre_count"],
            }
        )
    if _rows_compare:
        compare_artists_components.append(mo.ui.dataframe(pd.DataFrame(_rows_compare)))

    return compare_artists_components


@app.cell
def _(artist_summary_text, feature_df, mo, px, topk):
    rising_stars_components = [mo.md("### Predicted next Oceanus Folk stars")]
    _preds_rising = feature_df.head(topk).copy()

    if _preds_rising.empty:
        rising_stars_components.append(mo.md("_No candidate artists found._"))
    else:
        _fig_rising = px.bar(
            _preds_rising.sort_values("rising_star_score"),
            x="rising_star_score",
            y="name",
            orientation="h",
            title="Rising star score",
            hover_data=[
                "recent_works",
                "unique_collaborators",
                "downstream_mentions",
                "genre_reach",
                "degree_centrality",
                "distance_to_sailor",
            ],
        )
        rising_stars_components.append(mo.ui.plotly(_fig_rising))

        _top3_rising = _preds_rising.head(3).copy()
        _top3_rising["why"] = _top3_rising.apply(artist_summary_text, axis=1)
        rising_stars_components.append(
            mo.ui.dataframe(_top3_rising[["name", "rising_star_score", "why"]])
        )

    return rising_stars_components


@app.cell
def _(edges_df, mo, nodes_df):
    data_preview = mo.accordion(
        {
            "Nodes preview": mo.ui.dataframe(nodes_df.head(25)),
            "Edges preview": mo.ui.dataframe(edges_df.head(25)),
        }
    )
    return data_preview


@app.cell
def _(
    compare_artists_components,
    data_preview,
    diffusion_components,
    influence_components,
    mo,
    page,
    rising_stars_components,
    sailor_rise_components,
):
    section_map = {
        "Sailor's Rise": sailor_rise_components,
        "Influence Explorer": influence_components,
        "Oceanus Folk Diffusion": diffusion_components,
        "Compare Artists": compare_artists_components,
        "Rising Stars": rising_stars_components,
        "Data Preview": [data_preview],
    }
    content = section_map.get(page, sailor_rise_components)
    rendered_page = mo.vstack(content, gap=2)
    rendered_page
    return rendered_page


if __name__ == "__main__":
    app.run()