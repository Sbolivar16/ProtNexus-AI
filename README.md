<p align="center">
  <img src="assets/icon_1024.png" alt="ProtNexus AI Logo" width="120" />
</p>

<h1 align="center">ProtNexus AI</h1>

<p align="center">
  <strong>Cytoscape-Style Protein-Protein Interaction (PIP / PPI) &amp; 3D Structural Docking Studio with a Real-Time Context-Aware AI Tutor</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-2563eb?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/FastAPI-Cytoscape.js%20%7C%203Dmol.js-0d9488?style=flat-square" alt="FastAPI Cytoscape 3Dmol" />
  <img src="https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-0f172a?style=flat-square" alt="Cross Platform" />
  <img src="https://img.shields.io/badge/App%20UI-English%20%7C%20Spanish-7c3aed?style=flat-square" alt="Bilingual UI" />
  <img src="https://img.shields.io/badge/License-MIT-16a34a?style=flat-square" alt="MIT License" />
</p>

---

## Overview

Protein-Protein Interaction (**PIP / PPI**) platforms such as Cytoscape, STRING, and 3D PDB structural analyzers are essential in computational biology, yet dense interaction graphs, centrality statistics (*Degree*, *Betweenness*, *Modularity*), enrichment dotplots (*FDR*), and atomic 3D interfaces often create a steep barrier for newcomers.

**ProtNexus AI** solves this with a clean, light-editorial **Cytoscape-style studio** designed so **anyone—even with zero prior bioinformatics experience—can explore, understand, and generate publication-grade PPI and 3D structural analyses**, guided live by a context-aware AI Tutor.

---

## Visual Tour

### 1. Cytoscape-Style PPI Workbench & Real-Time AI Tutor
Interactive network canvas with live visual mapping (color by functional module, topological role, or centrality heatmap; dynamic node sizing; node shapes; edge confidence labels; instant protein search; *1st Neighbors* selection; and floating zoom/fit/PNG dock) synchronized in real time with the **ProtNexus AI Tutor**.

![Cytoscape-Style PPI Network and AI Tutor](docs/screenshots/01_cytoscape_ppi_network.png)

### 2. Topological Diagnostics: Leaders (Hubs) vs. Bridges (Bottlenecks)
Interactive *Degree vs. Betweenness* quadrant analysis paired with scale-free degree distributions and a clickable centrality ranking table.

![Topology Hubs vs Bottlenecks](docs/screenshots/02_topology_hubs_bottlenecks.png)

### 3. Biological Roles: Functional Enrichment Dotplot (GO / KEGG / Reactome)
Translate gene sets into statistically enriched biological pathways with interactive filtering by database category and plain-language summaries.

![Functional Enrichment Dotplot](docs/screenshots/03_enrichment_dotplot.png)

### 4. In Silico Knockout Simulator
Test network fragility by virtually turning off one or more target proteins and measuring signal efficiency loss, broken interactions, network fragmentation, and structural severity.

![In Silico Knockout Simulator](docs/screenshots/04_knockout_simulator.png)

### 5. 3D Structural Protein-Protein Interface & 2D Contact Map (PDB)
Fetch any RCSB PDB complex, upload a `.pdb` file, or explore the curated PD-1 / PD-L1 immune checkpoint model to inspect **Salt Bridges**, **Hydrogen Bonds**, **Aromatic Pi-Stacking**, **Hydrophobic Contacts**, **2D Contact Maps**, and **Hotspot Residues** in 3D (`3Dmol.js`).

![3D Structural Protein-Protein Interface](docs/screenshots/05_3d_structural_interface.png)

---

## Key Capabilities

| Capability | Description |
| :--- | :--- |
| **Zero-Knowledge Onboarding** | 3-path welcome guide, 1-click disease/topic presets (*Breast Cancer*, *Alzheimer's*, *Insulin Signaling*, *Immunotherapy*), automatic 10-second plain-language insights above every chart, and a jargon-free Visual Glossary. |
| **Cytoscape-Style Visual Mapping** | Map node color (*Module/Team*, *Hub/Bottleneck Role*, *Degree/Betweenness Heatmap*), node size, node shapes (*Circle*, *Cytoscape Pill*, *Hexagon*, *Diamond*), edge score labels, hide isolated nodes, live search, *1st Neighbors*, and direct **`.sif` export**. |
| **Live Bioinformatics Connectors** | Built-in **STRING DB** (interactions + GO/KEGG/Reactome enrichment), **UniProt** functional annotations, **RCSB PDB** structural downloads, local SQLite caching, and custom `.csv` / `.tsv` / `.sif` / `.pdb` uploads. |
| **Real-Time Context-Aware AI Tutor** | Watches the active chart, selected protein, or 3D contact; adapts across 3 levels (*Beginner*, *Intermediate*, *Expert*); executes natural-language Copilot commands (e.g., *"Filter score > 0.9"*, *"Simulate knockout of TP53"*); and generates interactive Socratic quizzes. |
| **Flexible AI Backends (Zero-Key Ready)** | Includes a **100% free Offline Bioinformatics Tutor** requiring no API key or internet, plus optional BYOK support for **Google Gemini**, **OpenAI**, and **Ollama Local**. |
| **Scientific Reproducibility Exports** | Export multi-sheet **Excel workbooks (`.xlsx`)**, **Markdown reports (`.md`)**, high-res **PNG figures**, **Cytoscape `.sif`** networks, and standalone **reproducible Python scripts (`.py`)**. |
| **Bilingual Interface (`EN` \| `ES`)** | Instant language switcher inside the web application for international classrooms and research teams. |

---

## Platform Architecture

```mermaid
flowchart TD
    A["Input: 1-Click Presets / Gene List / CSV-TSV-SIF / PDB ID / Guided Stories"] --> B["Bioinformatics Connectors + SQLite Cache (STRING, UniProt, RCSB PDB)"]
    B --> C["Python Analysis Engine (NetworkX Topology, Knockout, NumPy 3D Interface)"]
    C --> D["Light-Editorial Cytoscape-Style Studio (Cytoscape.js, Plotly.js, 3Dmol.js)"]
    D --> E["Live Context Snapshot (Active Tab, Selected Node/Contact, Metrics)"]
    E --> F["Real-Time AI Tutor & Copilot (Gemini / OpenAI / Ollama / Offline Bio Tutor)"]
    F --> C
```

---

## One-Click Installation (macOS · Linux · Windows)

### macOS
Installs the virtual environment and creates a native **`/Applications/ProtNexus AI.app`** icon (accessible via **Applications**, **Launchpad**, or **Spotlight**):
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_mac.sh
```

### Linux
Installs the virtual environment and creates a native `.desktop` launcher with icon in your application menu and Desktop:
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_linux.sh
```

### Windows
Double-click **`install_windows.bat`** or run in PowerShell to set up the environment and create **Desktop** and **Start Menu** shortcuts with a native `.ico` icon:
```powershell
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
.\install_windows.ps1
```

### Manual Launch (Any OS)
```bash
.venv/bin/python run_app.py       # macOS / Linux
.\.venv\Scripts\python.exe run_app.py  # Windows
```
The studio opens automatically at **`http://127.0.0.1:8045`**.

---

## Project Structure

```text
ProtNexus-AI/
├── app/
│   ├── main.py                  # FastAPI server & REST API endpoints
│   ├── core/
│   │   ├── cache.py             # SQLite local cache for STRING/UniProt/PDB
│   │   ├── ppi_clients.py       # STRING DB, UniProt, RCSB PDB & CSV/TSV/SIF parsers
│   │   ├── network_engine.py    # NetworkX topology, hubs/bottlenecks, knockout
│   │   ├── pdb_interface.py     # Pure-NumPy 3D protein-protein interface analyzer
│   │   └── exporter.py          # Excel, Markdown, SIF & reproducible Python exports
│   ├── tutor/
│   │   ├── context_builder.py   # Live UI snapshot normalizer & LLM prompt builder
│   │   ├── action_executor.py   # Natural-language Copilot action parser
│   │   ├── rule_tutor.py        # Zero-key offline bioinformatics tutor & quizzes
│   │   └── ai_tutor.py          # Multi-provider router (Gemini / OpenAI / Ollama)
│   ├── data/
│   │   └── tutorials.py         # 3 curated offline guided datasets + 3D PDB complex
│   └── web/                     # Light-editorial Cytoscape-style frontend
├── assets/                      # High-res app icons (.png, .icns, .ico)
├── docs/screenshots/            # High-resolution interface captures
├── scripts/                     # Native macOS, Linux, and Windows icon installers
├── tests/                       # Automated unit & FastAPI integration tests
├── install_mac.sh
├── install_linux.sh
├── install_windows.ps1
├── install_windows.bat
├── CITATION.cff
└── LICENSE
```

---

## Automated Tests

```bash
.venv/bin/pytest -v
```

---

## Citation & License

Released under the [MIT License](LICENSE). If you use **ProtNexus AI** in academic work or teaching, please cite it using [CITATION.cff](CITATION.cff).
