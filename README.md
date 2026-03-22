# VAST 2025 Mini-Challenge 1

An interactive visual analytics dashboard exploring the rise of Oceanus Folk, the career of Sailor Shift, and the music influence network surrounding them.

## Getting Started

**Requirements:** Python 3.11+

```bash
pip install -r requirements.txt
marimo run dashboard.py
```

Opens at `http://localhost:2718`. First run takes 2–3 minutes while network metrics are computed; subsequent runs are instant.

## Dashboard Tabs

| Tab | What it covers |
|---|---|
| **Q1 — Sailor Shift** | Her influences, collaborators, and impact on the Oceanus Folk community |
| **Q2 — OF Spread** | How and when OF spread across genres and artists, and how OF itself evolved |
| **Q3 — Rising Stars** | Career profiles of three established rising stars and ML-based breakout predictions |
| **Network Analysis** | Centrality metrics and breakout candidate scoring across the collaboration graph |

## Data

Place `MC1_graph.json` in the `MC1-data/` folder before running. Processed Parquet files are generated automatically on first run.

## Stack

Marimo, Pandas, NetworkX, Altair, Plotly

**Built with** Marimo 0.20.4 | Python 3.13.11 | March 2026
