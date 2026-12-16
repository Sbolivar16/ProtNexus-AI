# ProtNexus AI

**Bilingual (English / Spanish) Cytoscape-Style Protein-Protein Interaction (PIP / PPI) & 3D Structural Studio with a Real-Time AI Tutor — Built for Everyone, from First-Time Learners to Researchers**

[🇪🇸 Leer documentación en Español](README.es.md)

---

## Why ProtNexus AI?

Protein-Protein Interaction (**PIP / PPI**) tools like Cytoscape, STRING, and 3D PDB interface analyzers are powerful, but steep to learn if you are new to bioinformatics.

**ProtNexus AI** brings a clean **Light Editorial Scientific** Cytoscape-style workspace that anyone can use on day one—even with zero prior knowledge:
- **Zero-Knowledge Friendly Onboarding**: Interactive welcome guide, **1-click disease/topic presets** (Breast Cancer, Alzheimer's, Insulin Signaling, Immunotherapy), automatic **10-second plain-language insights** above every chart, and a **Visual Jargon-Free Glossary**.
- **Cytoscape-Style Visual Mapping Workbench (`Cytoscape.js`)**: Map node colors by *Module/Team*, *Hub/Bottleneck Role*, or *Degree/Betweenness Heatmap*; scale node size dynamically; switch shapes (*Circle*, *Cytoscape Pill*, *Hexagon*, *Diamond*); toggle edge confidence labels; hide isolated nodes; instant node search; *Select 1st Neighbors*; floating zoom/fit/PNG dock; and **Cytoscape `.sif` export**.
- **Topological Analytics & In Silico Knockout Simulator (`NetworkX` + `Plotly.js`)**: Hubs vs. Bottlenecks quadrants, scale-free degree distribution, shortest-path finder, community detection, and virtual protein knockout impact testing.
- **Biological Roles (GO / KEGG / Reactome)** interactive dotplot + live **STRING DB** & **UniProt** connectors + custom CSV/TSV/SIF upload.
- **3D Structural Protein-Protein Docking Interface (`3Dmol.js` + NumPy)**: Salt bridges, H-bonds, aromatic pi-stacking, hydrophobic contacts, interactive 2D Contact Map, and Hotspot residue ranking from RCSB PDB IDs or `.pdb` files.
- **Real-Time Context-Aware AI Tutor & Copilot (`ES` | `EN`)**: Synced live with every click and chart in 3 levels (*Beginner*, *Intermediate*, *Expert*), supporting **Google Gemini**, **OpenAI**, **Ollama Local**, plus a **100% free Offline Bio Tutor** requiring no API key.

---

## Cross-Platform 1-Click Installation (macOS · Linux · Windows)

### macOS (Installs `/Applications/ProtNexus AI.app` + Icon)
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_mac.sh
```
Open **ProtNexus AI** from **Applications**, **Launchpad**, or **Spotlight** (`Cmd + Space`).

### Linux (Installs Application Menu & Desktop `.desktop` Icon)
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_linux.sh
```
Launch **ProtNexus AI** from your desktop application menu or via `.venv/bin/python run_app.py`.

### Windows (Installs Desktop & Start Menu `.lnk` Shortcut + `.ico`)
Double-click **`install_windows.bat`** or run in PowerShell:
```powershell
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
.\install_windows.ps1
```
Open **ProtNexus AI** directly from your **Desktop** or **Start Menu**.

---

## Running Automated Tests

```bash
.venv/bin/pytest -v
```

---

## Citation & License

Licensed under the [MIT License](LICENSE). See [CITATION.cff](CITATION.cff) for academic citation metadata.
