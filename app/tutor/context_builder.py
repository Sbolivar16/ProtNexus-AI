"""Build structured bioinformatics context snapshots and bilingual prompts for the AI Tutor."""

from __future__ import annotations

import json
from typing import Any, Dict, List


def normalize_context(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize live frontend state into a clean snapshot dictionary."""
    lang = str(raw.get("language", "es")).lower()
    if lang not in ("es", "en"):
        lang = "es"

    level = str(raw.get("level", "intermediate")).lower()
    if level not in ("student", "intermediate", "researcher"):
        level = "intermediate"

    return {
        "language": lang,
        "level": level,
        "active_tab": str(raw.get("active_tab", "network")),
        "dataset_title": str(raw.get("dataset_title", "")),
        "filters": raw.get("filters") or {},
        "network_stats": raw.get("network_stats") or {},
        "top_hubs": (raw.get("top_hubs") or [])[:5],
        "top_bottlenecks": (raw.get("top_bottlenecks") or [])[:5],
        "communities": (raw.get("communities") or [])[:6],
        "available_nodes": (raw.get("available_nodes") or [])[:60],
        "selected_node": raw.get("selected_node"),
        "selected_edge": raw.get("selected_edge"),
        "enrichment_top": (raw.get("enrichment_top") or [])[:6],
        "knockout": raw.get("knockout"),
        "structure": raw.get("structure"),
        "selected_contact": raw.get("selected_contact"),
    }


def build_llm_system_prompt(ctx: Dict[str, Any]) -> str:
    """Create a tailored bilingual pedagogical system prompt grounded in exact live metrics."""
    lang = ctx["language"]
    level = ctx["level"]

    lang_instruction = (
        "Respond strictly in clear, natural Spanish (Español). Keep technical bioinformatics terms clear (e.g., Hub, Bottleneck, Betweenness, FDR, Hotspot)."
        if lang == "es"
        else "Respond strictly in clear, natural English."
    )

    level_guide = {
        "student": (
            "Adapt for a beginner student: use concrete everyday analogies, explain every metric before citing its number, and avoid unexplained jargon."
            if lang == "en"
            else "Adapta para un estudiante principiante: usa analogías cotidianas claras, explica qué mide cada métrica antes de citar el valor y evita jerga sin explicar."
        ),
        "intermediate": (
            "Adapt for an intermediate bioinformatics learner: connect graph metrics and 3D contacts directly to biological function and suggest practical next analyses."
            if lang == "en"
            else "Adapta para un usuario intermedio en bioinformática: conecta las métricas topológicas y contactos 3D con la función biológica y sugiere el siguiente paso analítico."
        ),
        "researcher": (
            "Adapt for a computational biology researcher: be concise and rigorous, discuss statistical caveats (confidence bias, literature ascertainment, FDR, energy proxies), experimental validation assays (Co-IP, Y2H, SPR, alanine scanning), and therapeutic targeting."
            if lang == "en"
            else "Adapta para un investigador en biología computacional: sé riguroso y conciso, discute sesgos estadísticos (sesgo de literatura, FDR, aproximación energética), ensayos de validación experimental (Co-IP, Y2H, SPR, mutagénesis de alanina) y potencial farmacológico."
        ),
    }[level]

    snapshot_json = json.dumps(ctx, ensure_ascii=False, indent=2)

    return (
        "You are ProtNexus AI, a friendly, real-time computational biology tutor embedded inside a Protein-Protein Interaction (PIP/PPI) and 3D Structural Interface studio.\n"
        f"{lang_instruction}\n"
        f"{level_guide}\n"
        "Rules:\n"
        "1. Base every claim strictly on the LIVE ANALYSIS SNAPSHOT JSON below. Never invent nodes, metrics, or residues not present in the snapshot.\n"
        "2. Explain what the user is visually seeing right now (axes, node size/color, quadrants, dotplot size/color, or 3D bond colors).\n"
        "3. Be concise (structured with short bullets, <= 220 words unless asked for a detailed report).\n"
        "4. End with 1 concrete suggested next analysis step.\n\n"
        f"LIVE ANALYSIS SNAPSHOT:\n{snapshot_json}"
    )


def suggested_quick_prompts(ctx: Dict[str, Any]) -> List[str]:
    """Generate smart bilingual quick-prompt buttons tailored to the active tab and selection."""
    lang = ctx["language"]
    tab = ctx["active_tab"]
    sel_node = ctx.get("selected_node")
    sel_contact = ctx.get("selected_contact")

    if lang == "es":
        if sel_node:
            nid = sel_node.get("id", "esta proteína")
            return [
                f"¿Por qué {nid} es importante en esta red?",
                f"Haz knockout de {nid}",
                f"Aísla la vecindad de {nid}",
                "¿Qué experimento validaría estas interacciones?",
            ]
        if tab == "topology":
            return [
                "Explícame el gráfico Hubs vs. Bottlenecks",
                "¿Esta red es libre de escala (scale-free)?",
                "Resalta los 3 hubs principales",
                "Haz un reto rápido sobre topología",
            ]
        if tab == "enrichment":
            return [
                "Explícame cómo leer este Dotplot GO/KEGG",
                "¿Qué significa el valor FDR y -log10(FDR)?",
                "¿Qué vía biológica domina esta red?",
                "¿Qué análisis debería hacer ahora?",
            ]
        if tab == "knockout":
            return [
                "Interpreta el impacto de este knockout",
                "¿Qué diferencia hay entre eliminar un Hub vs. un nodo periférico?",
                "Haz knockout del hub principal",
                "¿Cómo se relaciona esto con dianas farmacológicas?",
            ]
        if tab == "structure3d":
            if sel_contact:
                ra = sel_contact.get("res_a", "")
                rb = sel_contact.get("res_b", "")
                return [
                    f"Explícame la interacción {ra} - {rb}",
                    "Muestra solo puentes salinos en 3D",
                    "¿Qué son los residuos hotspot?",
                    "¿Cómo validar esto con mutagénesis de alanina?",
                ]
            return [
                "Explícame esta interfaz 3D y el mapa de contactos",
                "¿Cuáles son los residuos hotspot más críticos?",
                "Muestra solo puentes de hidrógeno",
                "¿Por qué importan los puentes salinos y el apilamiento pi?",
            ]
        return [
            "Explícame este gráfico de red PPI",
            "Filtra interacciones con score > 0.9",
            "Resalta los cuellos de botella (bottlenecks)",
            "Sugiéreme mi siguiente análisis",
        ]

    # English quick prompts
    if sel_node:
        nid = sel_node.get("id", "this protein")
        return [
            f"Why is {nid} important in this network?",
            f"Simulate knockout of {nid}",
            f"Isolate {nid} neighborhood",
            "Which wet-lab assay validates these interactions?",
        ]
    if tab == "topology":
        return [
            "Explain the Hubs vs. Bottlenecks scatter plot",
            "Is this network scale-free?",
            "Highlight top 3 hubs",
            "Give me a quick topology quiz",
        ]
    if tab == "enrichment":
        return [
            "Explain how to read this GO/KEGG Dotplot",
            "What do FDR and -log10(FDR) mean?",
            "Which biological pathway dominates this network?",
            "What analysis should I run next?",
        ]
    if tab == "knockout":
        return [
            "Interpret this knockout impact",
            "Hub removal vs. peripheral node removal?",
            "Simulate knockout of the top hub",
            "How does this relate to drug target discovery?",
        ]
    if tab == "structure3d":
        if sel_contact:
            ra = sel_contact.get("res_a", "")
            rb = sel_contact.get("res_b", "")
            return [
                f"Explain the {ra} - {rb} contact",
                "Show only salt bridges in 3D",
                "What are interface hotspot residues?",
                "How would alanine scanning test this?",
            ]
        return [
            "Explain this 3D interface and contact map",
            "Which hotspot residues are most critical?",
            "Filter hydrogen bonds only",
            "Why do salt bridges and pi-stacking matter?",
        ]
    return [
        "Explain this PPI network chart",
        "Filter interactions with score > 0.9",
        "Highlight network bottlenecks",
        "Suggest my next analysis",
    ]
