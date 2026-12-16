"""FastAPI application serving InteractoTutor AI APIs and interactive bilingual workbench."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.core.exporter import build_excel_workbook, build_markdown_report, build_reproducible_script
from app.core.network_engine import analyze_ppi_network, find_shortest_path, simulate_knockout
from app.core.pdb_interface import analyze_pdb_interface
from app.core.ppi_clients import (
    SPECIES_TAXONS,
    fetch_rcsb_pdb,
    fetch_string_network,
    parse_custom_ppi_table,
)
from app.data.tutorials import DEMO_PD1_PDL1_PDB, get_tutorial, list_tutorials
from app.tutor.ai_tutor import AITutorService


WEB_DIR = Path(__file__).resolve().parent / "web"

app = FastAPI(
    title="ProtNexus AI",
    description="Bilingual (ES/EN) Accessible Protein-Protein Interaction & 3D Structural Interface Platform with Real-Time AI Tutor",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

tutor_service = AITutorService()


# --- Pydantic Request Schemas ---

class StringQueryRequest(BaseModel):
    proteins: List[str] = Field(..., min_length=1)
    species: int = 9606
    min_score: float = Field(0.4, ge=0.15, le=0.99)
    add_nodes: int = Field(5, ge=0, le=25)


class NetworkAnalyzeRequest(BaseModel):
    edges: List[Dict[str, Any]]
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None
    min_score: float = Field(0.4, ge=0.0, le=1.0)
    evidence_filter: Optional[str] = None
    isolate_node: Optional[str] = None


class KnockoutRequest(BaseModel):
    edges: List[Dict[str, Any]]
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None
    targets: List[str] = Field(..., min_length=1)
    min_score: float = Field(0.4, ge=0.0, le=1.0)
    evidence_filter: Optional[str] = None


class ShortestPathRequest(BaseModel):
    edges: List[Dict[str, Any]]
    source: str
    target: str
    min_score: float = 0.4


class PdbAnalyzeRequest(BaseModel):
    pdb_id: Optional[str] = None
    pdb_text: Optional[str] = None
    chain_a: Optional[str] = None
    chain_b: Optional[str] = None
    cutoff: float = Field(4.5, ge=2.5, le=7.0)
    bond_filter: Optional[str] = "all"


class TutorChatRequest(BaseModel):
    message: str = ""
    mode: str = "chat"  # "chat" | "explain"
    context: Dict[str, Any] = Field(default_factory=dict)
    provider: str = "auto"  # "auto" | "heuristic" | "gemini" | "openai" | "ollama"
    api_key: Optional[str] = None
    model: Optional[str] = None
    ollama_url: str = "http://localhost:11434"
    history: Optional[List[Dict[str, str]]] = None


class TutorQuizRequest(BaseModel):
    context: Dict[str, Any] = Field(default_factory=dict)


class ExportRequest(BaseModel):
    title: str = "ProtNexus_Analysis"
    language: str = "es"
    format: str = "markdown"  # "markdown" | "excel" | "python"
    min_score: float = 0.4
    network: Optional[Dict[str, Any]] = None
    raw_edges: Optional[List[Dict[str, Any]]] = None
    enrichment: Optional[List[Dict[str, Any]]] = None
    knockout: Optional[Dict[str, Any]] = None
    structure: Optional[Dict[str, Any]] = None


# --- API Endpoints ---

@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "service": "ProtNexus AI", "version": "1.0.0"}


@app.get("/api/metadata")
def metadata() -> Dict[str, Any]:
    return {
        "species": SPECIES_TAXONS,
        "tutorials": list_tutorials(),
    }


@app.get("/api/tutorials/{tutorial_id}")
def load_tutorial(tutorial_id: str, min_score: float = 0.4) -> Dict[str, Any]:
    try:
        tut = get_tutorial(tutorial_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    network = analyze_ppi_network(
        edges=tut["edges"],
        node_meta=tut["node_meta"],
        min_score=min_score,
    )

    structure_payload = None
    if "pdb_demo" in tut:
        demo = tut["pdb_demo"]
        analysis = analyze_pdb_interface(
            pdb_text=demo["pdb_text"],
            chain_a=demo["chain_a"],
            chain_b=demo["chain_b"],
            cutoff=4.5,
        )
        structure_payload = {
            "pdb_id": demo["pdb_id"],
            "title_es": demo["title_es"],
            "title_en": demo["title_en"],
            "pdb_text": demo["pdb_text"],
            "analysis": analysis,
        }

    return {
        "tutorial": {
            "id": tut["id"],
            "title_es": tut["title_es"],
            "title_en": tut["title_en"],
            "subtitle_es": tut["subtitle_es"],
            "subtitle_en": tut["subtitle_en"],
            "recommended_tab": tut.get("recommended_tab", "network"),
            "guided_steps": tut.get("guided_steps", []),
        },
        "raw_edges": tut["edges"],
        "node_meta": tut["node_meta"],
        "network": network,
        "enrichment": tut.get("enrichment", []),
        "structure": structure_payload,
    }


@app.post("/api/ppi/string")
def query_string(req: StringQueryRequest) -> Dict[str, Any]:
    try:
        raw = fetch_string_network(
            proteins=req.proteins,
            species=req.species,
            min_score=req.min_score,
            add_nodes=req.add_nodes,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"STRING DB query failed: {exc}") from exc

    if not raw["edges"]:
        raise HTTPException(
            status_code=404,
            detail="No interactions found for these proteins at the selected score threshold.",
        )

    network = analyze_ppi_network(
        edges=raw["edges"],
        node_meta=raw["node_meta"],
        min_score=req.min_score,
    )
    return {
        "source": raw["source"],
        "from_cache": raw.get("from_cache", False),
        "raw_edges": raw["edges"],
        "node_meta": raw["node_meta"],
        "network": network,
        "enrichment": raw.get("enrichment", []),
    }


@app.post("/api/ppi/upload")
async def upload_ppi_file(file: UploadFile = File(...), min_score: float = 0.4) -> Dict[str, Any]:
    raw_bytes = await file.read()
    try:
        text = raw_bytes.decode("utf-8", errors="replace")
        edges, node_meta = parse_custom_ppi_table(text, filename=file.filename or "upload.csv")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    network = analyze_ppi_network(edges=edges, node_meta=node_meta, min_score=min_score)
    return {
        "source": f"Upload ({file.filename})",
        "raw_edges": edges,
        "node_meta": node_meta,
        "network": network,
        "enrichment": [],
    }


@app.post("/api/ppi/analyze")
def reanalyze_network(req: NetworkAnalyzeRequest) -> Dict[str, Any]:
    return analyze_ppi_network(
        edges=req.edges,
        node_meta=req.node_meta,
        min_score=req.min_score,
        evidence_filter=req.evidence_filter,
        isolate_node=req.isolate_node,
    )


@app.post("/api/ppi/knockout")
def run_knockout(req: KnockoutRequest) -> Dict[str, Any]:
    return simulate_knockout(
        edges=req.edges,
        targets=req.targets,
        node_meta=req.node_meta,
        min_score=req.min_score,
        evidence_filter=req.evidence_filter,
    )


@app.post("/api/ppi/path")
def shortest_path(req: ShortestPathRequest) -> Dict[str, Any]:
    return find_shortest_path(
        edges=req.edges,
        source=req.source,
        target=req.target,
        min_score=req.min_score,
    )


@app.post("/api/pdb/analyze")
def analyze_pdb(req: PdbAnalyzeRequest) -> Dict[str, Any]:
    pdb_text = req.pdb_text
    title = "Uploaded PDB Structure"
    pdb_id = (req.pdb_id or "").strip().upper()
    resolution = None
    method = ""

    if not pdb_text:
        if pdb_id in ("", "DEMO", "DEMO_4ZQK"):
            pdb_id = "DEMO_4ZQK"
            pdb_text = DEMO_PD1_PDL1_PDB
            title = "PD-1 (Chain A) / PD-L1 (Chain B) Curated Interface Model"
        else:
            try:
                fetched = fetch_rcsb_pdb(pdb_id)
                pdb_text = fetched["pdb_text"]
                title = fetched["title"]
                resolution = fetched.get("resolution")
                method = fetched.get("method", "")
            except Exception as exc:
                raise HTTPException(status_code=502, detail=f"Could not fetch PDB {pdb_id}: {exc}") from exc

    analysis = analyze_pdb_interface(
        pdb_text=pdb_text,
        chain_a=req.chain_a,
        chain_b=req.chain_b,
        cutoff=req.cutoff,
        bond_filter=req.bond_filter,
    )
    if not analysis.get("ok"):
        raise HTTPException(
            status_code=400,
            detail="PDB structure requires at least 2 protein chains to compute a protein-protein interface.",
        )

    return {
        "pdb_id": pdb_id or "CUSTOM",
        "title": title,
        "method": method,
        "resolution": resolution,
        "pdb_text": pdb_text,
        "analysis": analysis,
    }


@app.post("/api/pdb/upload")
async def upload_pdb_file(
    file: UploadFile = File(...),
    cutoff: float = 4.5,
) -> Dict[str, Any]:
    raw_bytes = await file.read()
    pdb_text = raw_bytes.decode("utf-8", errors="replace")
    analysis = analyze_pdb_interface(pdb_text=pdb_text, cutoff=cutoff)
    if not analysis.get("ok"):
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDB file must contain at least 2 standard protein chains.",
        )
    return {
        "pdb_id": (file.filename or "CUSTOM.pdb").replace(".pdb", "").upper(),
        "title": f"Uploaded PDB: {file.filename}",
        "pdb_text": pdb_text,
        "analysis": analysis,
    }


@app.post("/api/tutor/chat")
def tutor_chat(req: TutorChatRequest) -> Dict[str, Any]:
    return tutor_service.chat(
        message=req.message,
        raw_context=req.context,
        mode=req.mode,
        provider=req.provider,
        api_key=req.api_key,
        model=req.model,
        ollama_url=req.ollama_url,
        history=req.history,
    )


@app.post("/api/tutor/quiz")
def tutor_quiz(req: TutorQuizRequest) -> Dict[str, Any]:
    return tutor_service.quiz(req.context)


@app.post("/api/export")
def export_analysis(req: ExportRequest) -> Response:
    safe_name = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in req.title)[:48] or "ProtNexus"
    if req.format == "excel":
        content = build_excel_workbook(
            network_data=req.network,
            enrichment=req.enrichment,
            structure_data=req.structure,
        )
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.xlsx"'},
        )
    if req.format == "sif":
        edges = req.raw_edges or (req.network.get("edges", []) if req.network else [])
        sif_lines = [
            f"{e['source']}\t{e.get('dominant_evidence', 'pp')}\t{e['target']}"
            for e in edges
            if float(e.get("score", 0.0)) >= req.min_score
        ]
        return Response(
            content=("\n".join(sif_lines) + "\n").encode("utf-8"),
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.sif"'},
        )
    if req.format == "python":
        edges = req.raw_edges or (req.network.get("edges", []) if req.network else [])
        ko_targets = (req.knockout or {}).get("targets", [])
        script = build_reproducible_script(
            title=req.title,
            edges=edges,
            min_score=req.min_score,
            knockout_targets=ko_targets,
        )
        return Response(
            content=script.encode("utf-8"),
            media_type="text/x-python",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}_reproducible.py"'},
        )

    md = build_markdown_report(
        title=req.title,
        lang=req.language,
        network_data=req.network,
        enrichment=req.enrichment,
        knockout=req.knockout,
        structure_data=req.structure,
    )
    return Response(
        content=md.encode("utf-8"),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_report.md"'},
    )


# --- Static Frontend ---
app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(WEB_DIR / "index.html"))
