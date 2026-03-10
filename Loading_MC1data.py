# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "marimo",
#     "altair>=5.0.0",
#     "pandas>=2.0.0",
#     "numpy>=1.24.0",
# ]
# ///

import marimo

__generated_with = "0.19.2"
app = marimo.App(width="medium")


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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Loading the .... dataset
    """)
    return


@app.cell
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
    return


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
def _(alt, nodes_df):
    of_songs = nodes_df[(nodes_df["Node Type"] == "Song") & (nodes_df["genre"] == "Oceanus Folk") & (nodes_df["release_date"].notna()) ].copy()
    print(of_songs)
    of_songs["year"] = of_songs["release_date"].astype(int)

    by_year = of_songs.groupby("year").agg(
        total=("id", "count"),
        notable=("notable", "sum")
    ).reset_index()


    bars = alt.Chart(by_year).mark_bar(color="#4fc3f7", opacity=0.4).encode(
        x=alt.X("year:O", title="Year"),
        y=alt.Y("total:Q", title="Songs"),
        tooltip=["year", "total", "notable"]
    )

    line = alt.Chart(by_year).mark_line(color="#f48fb1", strokeWidth=2).encode(
        x="year:O",
        y="notable:Q"
    )

    (bars + line).properties(width=700, height=300, title="Oceanus Folk Output Over Time")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
