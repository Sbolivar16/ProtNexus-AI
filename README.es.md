# InteractoTutor AI

**Plataforma Bilingüe (Español / Inglés) de Análisis Interactivo de Interacciones Proteína-Proteína (PIP / PPI) e Interfaces Estructurales 3D con Tutor IA en Tiempo Real**

[🇬🇧 Read documentation in English](README.md)

---

## ¿Por qué InteractoTutor AI?

Las herramientas computacionales de interacción proteína-proteína (**PIP / PPI**) como STRING, Cytoscape o los analizadores de interfaces PDB son fundamentales en biología computacional, pero interpretar redes densas, métricas de centralidad (*Degree*, *Betweenness*, *Modularidad*), gráficos de enriquecimiento (*FDR*) y contactos atómicos 3D suele ser difícil al aprender o al diseñar análisis propios.

**InteractoTutor AI** resuelve este problema integrando en un solo espacio de trabajo:
- **Análisis Interactivo de Redes PPI** (`Cytoscape.js` + `NetworkX` + conectores en vivo a **STRING DB** y **UniProt** + carga de archivos propios CSV/TSV/SIF).
- **Topología y Simulador de Knockout In Silico** (dispersión *Hubs vs. Bottlenecks*, distribución de grado *scale-free*, detección de comunidades, ruta más corta y simulación de fragilidad al eliminar proteínas).
- **Enriquecimiento Funcional (GO / KEGG / Reactome)** con Dotplot interactivo.
- **Analizador de Interfaces Estructurales Proteína-Proteína 3D** (`3Dmol.js` + motor atómico en NumPy que detecta **Puentes Salinos**, **Puentes de Hidrógeno**, **Apilamiento π**, **Contactos Hidrofóbicos**, **Mapa de Contactos 2D** y **Residuos Hotspot** desde códigos RCSB PDB o archivos `.pdb` propios).
- **Tutor IA Contextual y Copiloto de Análisis en Tiempo Real**: observa en vivo el gráfico y el nodo/contacto seleccionado para explicar resultados en 3 niveles (**Estudiante**, **Intermedio**, **Investigador**), ejecutar acciones desde lenguaje natural (*"Filtra score > 0.9"*, *"Haz knockout de TP53"*) y plantear retos socráticos. Compatible con **Google Gemini**, **OpenAI**, **Ollama local** y un **Tutor Bioinformático Offline 100% gratuito sin API Key**.
- **Interfaz 100% Bilingüe (`ES` | `EN`)** y **Exportación Científica Reproducible** (Excel `.xlsx`, Reporte `.md`, figuras PNG y **script Python `.py` reproducible**).

---

## Arquitectura de la Plataforma

```mermaid
flowchart TD
    A["Entrada: Lista de genes / CSV-TSV-SIF / Codigo PDB / Tutoriales Guiados"] --> B["Conectores Bioinformaticos + Cache SQLite (STRING, UniProt, RCSB PDB)"]
    B --> C["Motor Python (Topologia NetworkX, Knockout, Interfaz 3D NumPy)"]
    C --> D["Interfaz Interactiva 3 Paneles (Cytoscape.js, Plotly.js, 3Dmol.js, ES/EN)"]
    D --> E["Snapshot de Contexto Vivo (Pestana, Nodo/Contacto, Metricas)"]
    E --> F["Tutor IA y Copiloto (Gemini / OpenAI / Ollama / Tutor Bioinformatico Offline)"]
    F --> C
```

---

## Instalación Rápida

### macOS / Linux
```bash
git clone https://github.com/Sbolivar16/InteractoTutor-AI.git
cd InteractoTutor-AI
./install_mac.sh      # o ./install_linux.sh
.venv/bin/python run_app.py
```

### Windows (PowerShell o doble clic en `install_windows.bat`)
```powershell
git clone https://github.com/Sbolivar16/InteractoTutor-AI.git
cd InteractoTutor-AI
.\install_windows.ps1
.\.venv\Scripts\python.exe run_app.py
```

La plataforma abrirá automáticamente en **`http://127.0.0.1:8042`**.

---

## Laboratorios Guiados Incluidos (Funcionan Sin Internet)
1. **Vía p53: Daño al ADN y Apoptosis** — Aprende a distinguir Hubs, Bottlenecks, módulos y simular un knockout de TP53.
2. **Señalización EGFR / PI3K-AKT / MAPK en Cáncer** — Explora rutas paralelas, resistencia terapéutica y dotplots KEGG.
3. **Checkpoints Inmunes PD-1 / PD-L1 (Red + Complejo 3D)** — Inspecciona puentes salinos, enlaces de hidrógeno, apilamiento π, mapas de contacto 2D y residuos *hotspot* junto a la red de señalización de células T.

---

## Pruebas Automatizadas

```bash
.venv/bin/pytest -v
```

---

## Citación y Licencia

Publicado bajo [Licencia MIT](LICENSE). Consulta [CITATION.cff](CITATION.cff) para los metadatos de citación académica.
