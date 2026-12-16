"""Natural-language Copilot action parser (ES/EN) translating chat requests into live UI actions."""

from __future__ import annotations

import re
from typing import Any, Dict, List


def extract_actions_from_message(message: str, ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect safe, structured executable platform actions from Spanish or English user requests."""
    text = message.strip()
    low = text.lower()
    lang = ctx.get("language", "es")
    available_nodes: List[str] = [str(n) for n in ctx.get("available_nodes", [])]
    top_hubs = ctx.get("top_hubs") or []
    actions: List[Dict[str, Any]] = []

    # Helper to find protein names mentioned in user message
    mentioned_nodes: List[str] = []
    for node in available_nodes:
        if re.search(rf"\b{re.escape(node.lower())}\b", low):
            mentioned_nodes.append(node)

    # 1. Reset filters
    if any(k in low for k in ("restablec", "reinicia filtro", "reset filter", "reset view", "quitar filtro", "clear filter")):
        actions.append(
            {
                "type": "reset_filters",
                "params": {},
                "label_es": "Restablecer todos los filtros",
                "label_en": "Reset all filters",
            }
        )
        return actions

    # 2. Score threshold filter (e.g., "score > 0.85", "confianza mayor a 0.7")
    score_match = re.search(
        r"(?:score|confianza|confidence|umbral|threshold)\s*(?:>|>=|mayor\s*a|above|over|=|de)?\s*(0?\.\d+|1\.0|\d{3})",
        low,
    )
    if score_match:
        val = float(score_match.group(1))
        if val > 1.0:
            val = val / 1000.0
        val = max(0.15, min(0.99, round(val, 2)))
        actions.append(
            {
                "type": "set_min_score",
                "params": {"min_score": val},
                "label_es": f"Aplicar score >= {val:.2f}",
                "label_en": f"Apply score >= {val:.2f}",
            }
        )

    # 3. Evidence channel filter
    if any(k in low for k in ("solo experimental", "evidencia experimental", "experimental only", "experimental evidence")):
        actions.append(
            {
                "type": "set_evidence_filter",
                "params": {"evidence": "experimental"},
                "label_es": "Filtrar solo evidencia experimental",
                "label_en": "Filter experimental evidence only",
            }
        )
    elif any(k in low for k in ("coexpres", "co-expres")):
        actions.append(
            {
                "type": "set_evidence_filter",
                "params": {"evidence": "coexpression"},
                "label_es": "Filtrar evidencia de coexpresión",
                "label_en": "Filter co-expression evidence",
            }
        )
    elif any(k in low for k in ("todas las evidencias", "all evidence")):
        actions.append(
            {
                "type": "set_evidence_filter",
                "params": {"evidence": "all"},
                "label_es": "Mostrar todas las evidencias",
                "label_en": "Show all evidence channels",
            }
        )

    # 4. In silico knockout
    if any(k in low for k in ("knockout", "elimina ", "eliminar ", "remove ", "delete ", "inhibir ", "bloquear ")):
        targets = list(mentioned_nodes)
        if not targets and any(k in low for k in ("hub principal", "top hub", "más conectado", "most connected")):
            if top_hubs:
                targets = [top_hubs[0]["id"]]
        if targets:
            actions.append(
                {
                    "type": "run_knockout",
                    "params": {"targets": targets},
                    "label_es": f"Simular Knockout: {', '.join(targets)}",
                    "label_en": f"Simulate Knockout: {', '.join(targets)}",
                }
            )

    # 5. Isolate neighborhood of a protein
    if any(k in low for k in ("aísla", "aisla", "vecindad", "vecinos de", "isolate", "neighborhood", "neighbors of", "subred de", "subnetwork")):
        target = mentioned_nodes[0] if mentioned_nodes else (ctx.get("selected_node", {}) or {}).get("id")
        if target:
            actions.append(
                {
                    "type": "isolate_node",
                    "params": {"node": target},
                    "label_es": f"Aislar subred de {target}",
                    "label_en": f"Isolate {target} subnetwork",
                }
            )

    # 6. Highlight hubs or bottlenecks
    if any(k in low for k in ("resalta", "destaca", "highlight", "marca", "muestra los")):
        if "bottleneck" in low or "cuello" in low or "puente" in low:
            actions.append(
                {
                    "type": "highlight_role",
                    "params": {"role": "bottleneck"},
                    "label_es": "Resaltar Bottlenecks en la red",
                    "label_en": "Highlight Bottlenecks in network",
                }
            )
        elif "hub" in low:
            k_match = re.search(r"\b([1-9])\b", low)
            top_k = int(k_match.group(1)) if k_match else 5
            actions.append(
                {
                    "type": "highlight_role",
                    "params": {"role": "hub", "top_k": top_k},
                    "label_es": f"Resaltar Top {top_k} Hubs",
                    "label_en": f"Highlight Top {top_k} Hubs",
                }
            )

    # 7. 3D Bond type filters
    if any(k in low for k in ("puentes salinos", "puente salino", "salt bridge")):
        if any(k in low for k in ("solo", "only", "filtr", "muestra", "show")):
            actions.append(
                {
                    "type": "filter_3d_bonds",
                    "params": {"bond_type": "salt_bridge"},
                    "label_es": "Filtrar Puentes Salinos (3D)",
                    "label_en": "Filter Salt Bridges (3D)",
                }
            )
    elif any(k in low for k in ("hidrógeno", "hidrogeno", "hydrogen bond", "h-bond")):
        if any(k in low for k in ("solo", "only", "filtr", "muestra", "show")):
            actions.append(
                {
                    "type": "filter_3d_bonds",
                    "params": {"bond_type": "hydrogen_bond"},
                    "label_es": "Filtrar Puentes de Hidrógeno (3D)",
                    "label_en": "Filter Hydrogen Bonds (3D)",
                }
            )
    elif any(k in low for k in ("hidrofób", "hidrofob", "hydrophobic")):
        if any(k in low for k in ("solo", "only", "filtr", "muestra", "show")):
            actions.append(
                {
                    "type": "filter_3d_bonds",
                    "params": {"bond_type": "hydrophobic"},
                    "label_es": "Filtrar Contactos Hidrofóbicos (3D)",
                    "label_en": "Filter Hydrophobic Contacts (3D)",
                }
            )
    elif any(k in low for k in ("pi-stacking", "apilamiento pi", "aromátic", "aromatic")):
        if any(k in low for k in ("solo", "only", "filtr", "muestra", "show")):
            actions.append(
                {
                    "type": "filter_3d_bonds",
                    "params": {"bond_type": "pi_stacking"},
                    "label_es": "Filtrar Apilamiento Pi (3D)",
                    "label_en": "Filter Pi-Stacking (3D)",
                }
            )

    # 8. Switch tabs explicitly
    if any(k in low for k in ("abre enriquecimiento", "ir a enriquecimiento", "corre kegg", "enriquecimiento kegg", "switch to enrichment", "open enrichment", "run kegg")):
        actions.append(
            {
                "type": "switch_tab",
                "params": {"tab": "enrichment"},
                "label_es": "Abrir Enriquecimiento GO/KEGG",
                "label_en": "Open GO/KEGG Enrichment",
            }
        )
    elif any(k in low for k in ("abre topolog", "ver topolog", "switch to topology", "open topology")):
        actions.append(
            {
                "type": "switch_tab",
                "params": {"tab": "topology"},
                "label_es": "Abrir Gráficos de Topología",
                "label_en": "Open Topology Charts",
            }
        )
    elif any(k in low for k in ("abre 3d", "ver 3d", "interfaz 3d", "switch to 3d", "open 3d")):
        actions.append(
            {
                "type": "switch_tab",
                "params": {"tab": "structure3d"},
                "label_es": "Abrir Interfaz Estructural 3D",
                "label_en": "Open 3D Structural Interface",
            }
        )

    # Attach localized display label
    for act in actions:
        act["label"] = act["label_es"] if lang == "es" else act["label_en"]
    return actions
