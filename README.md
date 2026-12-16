# InteractoTutor AI

**Bilingual (English / Spanish) Interactive Protein-Protein Interaction (PIP / PPI) & 3D Structural Interface Workbench with a Real-Time Context-Aware AI Tutor**

[🇪🇸 Leer documentación en Español](README.es.md)

---

## Why InteractoTutor AI?

Protein-Protein Interaction (**PIP / PPI**) tools such as STRING, Cytoscape, and 3D structural interface analyzers are indispensable in computational biology, yet interpreting dense network graphs, centrality metrics (*Degree*, *Betweenness*, *Modularity*), enrichment dotplots (*FDR*), and atomic 3D binding interfaces remains a steep barrier for students and interdisciplinary researchers.

**InteractoTutor AI** bridges this gap by combining:
- **Interactive PPI Network Analysis** (`Cytoscape.js` + `NetworkX` + live **STRING DB** & **UniProt** connectors + custom CSV/TSV/SIF upload).
- **Topological Diagnostics & In Silico Knockout Simulator** (Hubs vs. Bottlenecks scatter plots, scale-free degree distributions, community detection, shortest path finder, and perturbation fragility tests).
- **Functional Enrichment Dotplots** (GO Biological Process / Molecular Function, KEGG, Reactome).
- **3D Structural Protein-Protein Interface Analyzer** (`3Dmol.js` + pure-NumPy atomic contact engine detecting **Salt Bridges**, **Hydrogen Bonds**, **Pi-Stacking**, **Hydrophobic Contacts**, **2D Contact Maps**, and **Hotspot Residues** from RCSB PDB IDs or uploaded `.pdb` files).
- **Real-Time Context-Aware AI Tutor & Analysis Copilot** synchronized live with every click, chart, and filter—supporting **Google Gemini**, **OpenAI**, **Ollama Local**, plus a **100% free Offline Bioinformatics Tutor** requiring no API key.
- **Full Bilingual UI (`ES` | `EN`)** and **Scientific Reproducibility Exports** (Excel `.xlsx`, Markdown reports `.md`, high-res PNG graphs, and standalone reproducible Python `.py` scripts).

---

## Platform Architecture

```mermaid
flowchart TD
    A["Input: Gene List / CSV-TSV-SIF / PDB ID / Guided Tutorials"] --> B["Bioinformatics Connectors + SQLite Cache (STRING, UniProt, RCSB PDB)"]
    B --> C["Python Analysis Engine (NetworkX Topology, Knockout, NumPy 3D Interface)"]
    C --> D["Interactive 3-Panel UI (Cytoscape.js, Plotly.js, 3Dmol.js, ES/EN)"]
    D --> E["Live Context Snapshot (Active Tab, Selected Node/Contact, Metrics)"]
    E --> F["Real-Time AI Tutor & Copilot (Gemini / OpenAI / Ollama / Offline Bio Tutor)"]
    F --> C
```

---

## Quick Start

### macOS / Linux
```bash
git clone https://github.com/Sbolivar16/InteractoTutor-AI.git
cd InteractoTutor-AI
./install_mac.sh      # or ./install_linux.sh
.venv/bin/python run_app.py
```

### Windows (PowerShell)
```powershell
git clone https://github.com/Sbolivar16/InteractoTutor-AI.git
cd InteractoTutor-AI
.\install_windows.ps1
.\.venv\Scripts\python.exe run_app.py
```

The platform automatically opens at **`http://127.0.0.1:8042`**.

---

## Included Offline Guided Tutorials
1. **p53 DNA Damage & Apoptosis Pathway** — Learn Hubs, Bottlenecks, modularity, and TP53 *in silico* knockout.
2. **EGFR / PI3K-AKT / MAPK Signaling in Cancer** — Explore parallel pathways, bypass resistance, and KEGG enrichment dotplots.
3. **PD-1 / PD-L1 Immune Checkpoint (Network + 3D Complex)** — Inspect atomic salt bridges, hydrogen bonds, pi-stacking, 2D contact maps, and interface hotspot residues alongside the T-cell signaling network.

---

## Running Tests

```bash
.venv/bin/pytest -v
```

---

## Citation & License

Licensed under the [MIT License](LICENSE). See [CITATION.cff](CITATION.cff) for academic citation metadata.
