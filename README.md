# 🎵 Oceanus Folk: Visual Analytics Dashboard
## VAST 2025 Mini-Challenge 1

A comprehensive interactive analysis of **Sailor Shift**, the rise of **Oceanus Folk**, and the global music network that connects them.

---

## 📊 What This Dashboard Does

Explore the influence and impact of Oceanus Folk artist **Sailor Shift** across a knowledge graph of **~17,000 artists, ~38,000 collaborations**, revealing patterns in genre adoption, artist trajectories, and cultural influence.

### Four Interactive Pages:

| Page | Focus | Key Questions |
|------|-------|---------------|
| **Q1 — Sailor Shift** | Career trajectory & influence | Who influenced her? Who did she influence? What's her impact on OF? |
| **Q2 — OF Spread** | Genre adoption & diffusion | How fast did OF grow? Which genres & artists adopted it? |
| **Q3 — Rising Stars** | Emerging talent & predictions | Which artists are next breakout stars? What patterns indicate success? |
| **Network Analysis** | Collaboration graph metrics | How central are key players? Which artists bridge communities? |

---

## 🚀 Quick Start

### 1. Prerequisites
- **Python 3.11+** (tested with 3.13.11)
- **Dependencies**: See `requirements.txt`

### 2. Setup
```bash
# Navigate to project directory
cd /path/to/vabd_assignment

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Dashboard
```bash
# Interactive editing mode (RECOMMENDED)
marimo edit dashboard.py
```
Opens at `http://localhost:2718` — click cells to explore, adjust filters in real-time.

**Alternative: Read-only mode**
```bash
marimo run dashboard.py
```

---

## 📈 Page Guides

### **Q1 — Sailor Shift Career**
- **Top Chart**: Influence timeline showing who shaped Sailor's sound
- **Work Timeline**: Individual collaborations and influence moments
- **Top Influencers**: Pre/post-breakthrough sources
- **Collaborators**: Ego network of artists and their Oceanus Folk adoption

**Interactive filters**: Toggle influence/work relationships by type

---

### **Q2 — Oceanus Folk Spread**
- **Timeline**: Year-by-year influence adoption (when did OF go viral?)
- **Genre Heatmap**: Which genres referenced OF most? Which artists within them?
- **Era Comparison**: Pre/post-breakthrough genre mix and adoption patterns
- **Animated Races**: Top artists over time (Plotly interactive visualization)

**Interactive controls**: Filter by year range, top N artists, edge type

---

### **Q3 — Rising Stars**
- **Career Profiles**: Established stars (Ping Tian, Kimberly Snyder, Lei Duan)
  - Career timeline with milestones
  - Collaboration networks
- **Predictions**: ML-based scoring for next likely breakout artists
  - CRITIC multi-criteria weighting (output, growth, genre reach, catalog depth, recency)
  - Top 3 candidates ranked by likelihood

**Interactive slider**: Adjust prediction window (5-year look-ahead)

---

### **Network Analysis**
- **Centrality Metrics**: Degree, betweenness, and eigenvector centrality
- **Temporal Snapshots**: How artist importance changed year-by-year
- **Breakout Analysis**: Scatter plot of rise speed vs. current prominence
- **Component Breakdown**: Attributes driving each artist's breakout potential

---

## ⚙️ Technical Stack

| Component | Purpose |
|-----------|---------|
| **Marimo** | Interactive Python notebook environment |
| **Pandas** | Data processing & temporal aggregation |
| **NetworkX** | Graph algorithms, centrality metrics |
| **Altair** | Interactive Altair visualizations (dark theme) |
| **Plotly** | 3D networks & animated time-series |
| **PyArrow** | Parquet export for reproducibility |

### Data Flow
1. Load `MC1-data/MC1_graph.json` (knowledge graph)
2. Parse into NetworkX graph + Pandas DataFrames
3. Compute centrality, influence flows, temporal snapshots
4. Export processed data as Parquet for future analysis

**First run**: ~2–3 minutes (mostly network temporal analysis)
**Subsequent runs**: Cached in memory (instant)

---

## 📁 Files & Outputs

```
vabd_assignment/
├── dashboard.py                 # Main interactive notebook (2,875 lines)
├── MC1-data/
│   ├── MC1_graph.json           # Input knowledge graph (REQUIRED)
│   ├── nodes_df.parquet         # Processed nodes (auto-generated)
│   └── edges_df.parquet         # Processed edges (auto-generated)
├── requirements.txt             # Python dependencies
└── README.md                    # This guide
```

### Reusing Processed Data
```python
import pandas as pd

# Load pre-computed datasets
nodes = pd.read_parquet('MC1-data/nodes_df.parquet')
edges = pd.read_parquet('MC1-data/edges_df.parquet')

# Continue analysis externally...
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Charts not updating** | All data cells are hidden by default. Refresh browser or check cell console for errors |
| **Slow Network Analysis** | First run computes centrality for each year (30–60s). Results cache in memory for the session |
| **Missing data** | Verify `MC1-data/MC1_graph.json` exists before running. Parquet files are optional (auto-generated on first run) |
| **Import errors** | Run `pip install -r requirements.txt` again or check Python version is 3.11+ |

---

## 🎓 Assignment Questions

### 1. Sailor Shift Career Profile
- Who has she been most influenced by over time?
- Who has she collaborated with, and how did she influence them?
- How has she influenced the broader Oceanus Folk community?

### 2. Oceanus Folk Spread
- Was the influence intermittent or gradual?
- What genres and artists were most influenced by OF?
- How has OF changed with Sailor's rise?

### 3. Rising Star Characterization
- Profile established rising stars: Ping Tian, Kimberly Snyder, Lei Duan
- Predict next three likely breakout artists using ML scoring

---

## 📝 Notes

- **Dark theme**: All Altair charts use a cohesive dark background for readability
- **Responsive filters**: All interactive controls update charts in real-time
- **Temporal depth**: Network analysis includes year-by-year snapshots (2000–2030+)
- **Reproducibility**: All processed datasets exported as Parquet for external validation

---

**Version**: 1.0
**Built with**: Marimo 0.20.4 | Python 3.13.11
**Last updated**: March 2026
