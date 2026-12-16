# ProtNexus AI

**Estudio Bilingüe (Español / Inglés) estilo Cytoscape para Interacciones Proteína-Proteína (PIP / PPI) y Encaje Estructural 3D con Tutor IA en Tiempo Real — Diseñado para Cualquier Persona, desde Principiantes sin Experiencia hasta Investigadores**

[🇬🇧 Read documentation in English](README.md)

---

## ¿Por qué ProtNexus AI?

Las herramientas de interacción proteína-proteína (**PIP / PPI**) como Cytoscape, STRING o los analizadores de interfaces PDB son muy útiles, pero intimidantes si no tienes formación previa en bioinformática.

**ProtNexus AI** ofrece un estudio editorial luminoso y moderno **estilo Cytoscape** pensado para que cualquier persona lo entienda desde el primer minuto:
- **Accesible sin conocimientos previos**: Guía de inicio en 3 caminos, **temas en 1 clic** (Cáncer de mama, Alzheimer, Diabetes/Insulina, Inmunoterapia), **lectura automática en lenguaje sencillo** sobre cada gráfico y **Glosario Visual sin tecnicismos**.
- **Lienzo Interactivo estilo Cytoscape (`Cytoscape.js`)**: Mapeo visual de color por *Equipo/Módulo*, *Rol Hub/Bottleneck* o *Mapa de calor de Centralidad*; tamaño dinámico por métrica; selector de formas (*Círculo*, *Píldora Cytoscape*, *Hexágono*, *Diamante*); etiquetas de confianza en aristas; búsqueda instantánea de proteínas; *1er Vecindario*; barra flotante de Zoom/Ajuste/PNG; y **exportación directa a Cytoscape `.sif`**.
- **Topología y Simulador Knockout In Silico (`NetworkX` + `Plotly.js`)**: Mapa de Líderes (Hubs) vs. Puentes (Bottlenecks), distribución de conexiones, ruta más corta entre 2 proteínas y simulación virtual de qué ocurre al apagar una proteína.
- **Funciones Biológicas (GO / KEGG / Reactome)** con Dotplot interactivo, conectores en vivo a **STRING DB** y **UniProt**, y carga de tablas propias (`.csv`, `.tsv`, `.sif`).
- **Encaje Estructural 3D (PDB) (`3Dmol.js` + NumPy)**: Detecta puentes salinos, enlaces de hidrógeno, apilamiento $\pi$ y contactos hidrofóbicos, con Mapa de Contactos 2D y ranking de puntos de anclaje (*Hotspots*).
- **Tutor IA en Tiempo Real (`ES` | `EN`)**: Conectado en vivo a cada clic y gráfico en 3 niveles (*Principiante*, *Intermedio*, *Experto*), compatible con **Google Gemini**, **OpenAI**, **Ollama local** y un **Tutor Bioinformático Offline 100% gratis sin API Key**.

---

## Instalación en 1 Clic (macOS · Linux · Windows)

### macOS (Instala `/Applications/ProtNexus AI.app` con su icono)
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_mac.sh
```
Ábrelo desde **Aplicaciones**, **Launchpad** o **Spotlight** (`Cmd + Espacio` → `ProtNexus AI`).

### Linux (Instala icono en el menú de aplicaciones y Escritorio `.desktop`)
```bash
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
./install_linux.sh
```

### Windows (Instala acceso directo en Escritorio y Menú Inicio con icono `.ico`)
Haz doble clic en **`install_windows.bat`** o ejecuta en PowerShell:
```powershell
git clone https://github.com/Sbolivar16/ProtNexus-AI.git
cd ProtNexus-AI
.\install_windows.ps1
```

---

## Pruebas Automatizadas

```bash
.venv/bin/pytest -v
```

---

## Citación y Licencia

Publicado bajo [Licencia MIT](LICENSE). Consulta [CITATION.cff](CITATION.cff) para citación académica.
