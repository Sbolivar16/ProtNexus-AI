"""NetworkX-based Protein-Protein Interaction (PPI) topological analysis engine."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import networkx as nx
import numpy as np


EVIDENCE_CHANNELS = (
    "experimental",
    "database",
    "coexpression",
    "textmining",
    "neighborhood",
    "fusion",
    "cooccurence",
)

COMMUNITY_COLORS = [
    "#2563eb",  # cobalt blue
    "#0d9488",  # scientific teal
    "#7c3aed",  # royal violet
    "#ea580c",  # warm coral
    "#db2777",  # magenta rose
    "#d97706",  # deep amber
    "#0284c7",  # ocean sky
    "#059669",  # emerald
]


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return 0.0 if (math.isnan(f) or math.isinf(f)) else f
    except (TypeError, ValueError):
        return default


def build_ppi_graph(
    edges: Sequence[Dict[str, Any]],
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None,
    min_score: float = 0.4,
    evidence_filter: Optional[str] = None,
    isolate_node: Optional[str] = None,
    removed_nodes: Optional[Sequence[str]] = None,
) -> nx.Graph:
    """Construct an undirected weighted PPI graph with optional filters."""
    G = nx.Graph()
    meta = node_meta or {}
    removed_set = {n.strip().upper() for n in (removed_nodes or []) if n and n.strip()}

    # Add known nodes from metadata even if later filtered, unless removed
    for node_id, info in meta.items():
        clean_id = str(node_id).strip()
        if clean_id.upper() in removed_set:
            continue
        G.add_node(clean_id, **info)

    for edge in edges:
        src = str(edge.get("source", "")).strip()
        tgt = str(edge.get("target", "")).strip()
        if not src or not tgt or src == tgt:
            continue
        if src.upper() in removed_set or tgt.upper() in removed_set:
            continue

        score = _safe_float(edge.get("score", 0.7), 0.7)
        if score > 1.0:
            score = round(score / 1000.0, 4)
        if score < min_score:
            continue

        evidence = edge.get("evidence") or {}
        if evidence_filter and evidence_filter != "all":
            ev_val = _safe_float(evidence.get(evidence_filter, 0.0), 0.0)
            if ev_val <= 0.05:
                continue

        if src not in G:
            G.add_node(src, **(meta.get(src, {})))
        if tgt not in G:
            G.add_node(tgt, **(meta.get(tgt, {})))

        dominant = edge.get("dominant_evidence") or _dominant_evidence(evidence)
        if G.has_edge(src, tgt):
            if score > G[src][tgt]["score"]:
                G[src][tgt]["score"] = round(score, 4)
                G[src][tgt]["evidence"] = evidence
                G[src][tgt]["dominant_evidence"] = dominant
        else:
            G.add_edge(
                src,
                tgt,
                score=round(score, 4),
                distance=max(0.05, round(1.05 - min(score, 1.0), 4)),
                evidence=evidence,
                dominant_evidence=dominant,
                interaction_type=edge.get("interaction_type", "functional"),
            )

    if isolate_node:
        target = _match_node_case(G, isolate_node)
        if target is not None:
            keep = {target} | set(G.neighbors(target))
            G = G.subgraph(keep).copy()

    return G


def _match_node_case(G: nx.Graph, name: str) -> Optional[str]:
    if name in G:
        return name
    upper = name.strip().upper()
    for n in G.nodes():
        if str(n).upper() == upper:
            return str(n)
    return None


def _dominant_evidence(evidence: Dict[str, Any]) -> str:
    if not evidence:
        return "curated"
    best_k = "curated"
    best_v = -1.0
    for ch in EVIDENCE_CHANNELS:
        v = _safe_float(evidence.get(ch, 0.0), 0.0)
        if v > best_v:
            best_v = v
            best_k = ch
    return best_k if best_v > 0 else "curated"


def _detect_communities(G: nx.Graph) -> Tuple[Dict[str, int], float]:
    """Detect functional modules using greedy modularity communities."""
    if G.number_of_nodes() == 0:
        return {}, 0.0
    if G.number_of_edges() == 0:
        return {n: idx % len(COMMUNITY_COLORS) for idx, n in enumerate(G.nodes())}, 0.0

    try:
        communities = list(nx.community.greedy_modularity_communities(G, weight="score"))
        modularity = float(nx.community.modularity(G, communities, weight="score"))
    except Exception:
        communities = [set(c) for c in nx.connected_components(G)]
        modularity = 0.0

    mapping: Dict[str, int] = {}
    for cid, comm in enumerate(communities):
        for node in comm:
            mapping[str(node)] = cid
    return mapping, round(modularity, 4)


def _compute_global_stats(G: nx.Graph, modularity: float) -> Dict[str, Any]:
    n = G.number_of_nodes()
    m = G.number_of_edges()
    if n == 0:
        return {
            "node_count": 0,
            "edge_count": 0,
            "density": 0.0,
            "avg_degree": 0.0,
            "avg_clustering": 0.0,
            "connected_components": 0,
            "giant_component_size": 0,
            "giant_component_fraction": 0.0,
            "global_efficiency": 0.0,
            "diameter": 0,
            "modularity": 0.0,
            "power_law_r2": 0.0,
        }

    degrees = [d for _, d in G.degree()]
    avg_degree = float(np.mean(degrees)) if degrees else 0.0
    density = float(nx.density(G))
    avg_clustering = float(nx.average_clustering(G)) if m > 0 else 0.0
    components = sorted(nx.connected_components(G), key=len, reverse=True)
    giant_size = len(components[0]) if components else 0
    giant_frac = giant_size / n if n > 0 else 0.0
    global_eff = float(nx.global_efficiency(G)) if n > 1 else 0.0

    diameter = 0
    if giant_size > 1:
        giant_sub = G.subgraph(components[0])
        try:
            diameter = int(nx.diameter(giant_sub))
        except Exception:
            diameter = 0

    # Simple log-log R^2 for scale-free intuition
    pos_degrees = [d for d in degrees if d > 0]
    power_law_r2 = 0.0
    if len(set(pos_degrees)) >= 3:
        vals, counts = np.unique(pos_degrees, return_counts=True)
        log_x = np.log10(vals.astype(float))
        log_y = np.log10(counts.astype(float))
        corr = np.corrcoef(log_x, log_y)[0, 1]
        if not math.isnan(corr):
            power_law_r2 = round(float(corr ** 2), 3)

    return {
        "node_count": n,
        "edge_count": m,
        "density": round(density, 4),
        "avg_degree": round(avg_degree, 2),
        "avg_clustering": round(avg_clustering, 4),
        "connected_components": len(components),
        "giant_component_size": giant_size,
        "giant_component_fraction": round(giant_frac, 4),
        "global_efficiency": round(global_eff, 4),
        "diameter": diameter,
        "modularity": round(modularity, 4),
        "power_law_r2": power_law_r2,
    }


def analyze_ppi_network(
    edges: Sequence[Dict[str, Any]],
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None,
    min_score: float = 0.4,
    evidence_filter: Optional[str] = None,
    isolate_node: Optional[str] = None,
    removed_nodes: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Run full topological analysis on a PPI network and return UI-ready structures."""
    G = build_ppi_graph(
        edges=edges,
        node_meta=node_meta,
        min_score=min_score,
        evidence_filter=evidence_filter,
        isolate_node=isolate_node,
        removed_nodes=removed_nodes,
    )

    n = G.number_of_nodes()
    comm_map, modularity = _detect_communities(G)
    global_stats = _compute_global_stats(G, modularity)

    if n == 0:
        return {
            "stats": global_stats,
            "nodes": [],
            "edges": [],
            "communities": [],
            "degree_distribution": [],
            "top_hubs": [],
            "top_bottlenecks": [],
            "thresholds": {"hub_degree": 0.0, "bottleneck_betweenness": 0.0},
        }

    deg_dict = dict(G.degree())
    wdeg_dict = dict(G.degree(weight="score"))
    betw_dict = nx.betweenness_centrality(G, normalized=True) if n > 2 else {k: 0.0 for k in G.nodes()}
    close_dict = nx.closeness_centrality(G) if n > 1 else {k: 0.0 for k in G.nodes()}
    clust_dict = nx.clustering(G) if G.number_of_edges() > 0 else {k: 0.0 for k in G.nodes()}

    try:
        eigen_dict = nx.eigenvector_centrality_numpy(G, weight="score") if G.number_of_edges() > 0 else {k: 0.0 for k in G.nodes()}
    except Exception:
        try:
            eigen_dict = nx.eigenvector_centrality(G, max_iter=500, weight="score")
        except Exception:
            eigen_dict = {k: 0.0 for k in G.nodes()}

    deg_vals = np.array(list(deg_dict.values()), dtype=float)
    betw_vals = np.array(list(betw_dict.values()), dtype=float)
    hub_threshold = float(np.percentile(deg_vals, 75)) if len(deg_vals) > 0 else 0.0
    if hub_threshold < 2.0 and len(deg_vals) > 0:
        hub_threshold = max(1.0, float(np.mean(deg_vals)))
    betw_threshold = float(np.percentile(betw_vals, 75)) if len(betw_vals) > 0 else 0.0
    if betw_threshold <= 0.0 and len(betw_vals) > 0:
        betw_threshold = max(0.02, float(np.mean(betw_vals)))

    nodes_out: List[Dict[str, Any]] = []
    for node_id in G.nodes():
        attrs = G.nodes[node_id]
        deg = int(deg_dict.get(node_id, 0))
        betw = round(_safe_float(betw_dict.get(node_id, 0.0)), 4)
        is_hub = deg >= hub_threshold and deg >= 2
        is_bottleneck = betw >= betw_threshold and betw > 0.0
        if is_hub and is_bottleneck:
            role = "hub_bottleneck"
        elif is_hub:
            role = "hub"
        elif is_bottleneck:
            role = "bottleneck"
        else:
            role = "peripheral"

        cid = comm_map.get(str(node_id), 0)
        color = COMMUNITY_COLORS[cid % len(COMMUNITY_COLORS)]
        neighbors = sorted(list(G.neighbors(node_id)))

        nodes_out.append(
            {
                "id": str(node_id),
                "label": str(attrs.get("label", node_id)),
                "uniprot": str(attrs.get("uniprot", "")),
                "family": str(attrs.get("family", "Protein")),
                "description_es": str(attrs.get("description_es", "")),
                "description_en": str(attrs.get("description_en", "")),
                "degree": deg,
                "weighted_degree": round(_safe_float(wdeg_dict.get(node_id, 0.0)), 3),
                "betweenness": betw,
                "closeness": round(_safe_float(close_dict.get(node_id, 0.0)), 4),
                "eigenvector": round(_safe_float(eigen_dict.get(node_id, 0.0)), 4),
                "clustering": round(_safe_float(clust_dict.get(node_id, 0.0)), 4),
                "community": cid,
                "color": color,
                "role": role,
                "neighbors": neighbors,
            }
        )

    nodes_out.sort(key=lambda x: (-x["degree"], -x["betweenness"], x["id"]))

    edges_out: List[Dict[str, Any]] = []
    for u, v, d in G.edges(data=True):
        edges_out.append(
            {
                "id": f"{u}__{v}",
                "source": str(u),
                "target": str(v),
                "score": round(_safe_float(d.get("score", 0.5)), 4),
                "dominant_evidence": str(d.get("dominant_evidence", "curated")),
                "evidence": d.get("evidence", {}),
                "interaction_type": str(d.get("interaction_type", "functional")),
            }
        )
    edges_out.sort(key=lambda e: -e["score"])

    # Community summaries
    comm_groups: Dict[int, List[Dict[str, Any]]] = {}
    for nd in nodes_out:
        comm_groups.setdefault(nd["community"], []).append(nd)

    communities_out = []
    for cid, members in sorted(comm_groups.items(), key=lambda kv: -len(kv[1])):
        top_member = members[0]["id"] if members else ""
        communities_out.append(
            {
                "id": cid,
                "color": COMMUNITY_COLORS[cid % len(COMMUNITY_COLORS)],
                "size": len(members),
                "representative": top_member,
                "members": [m["id"] for m in members],
            }
        )

    # Degree distribution
    deg_counts: Dict[int, int] = {}
    for nd in nodes_out:
        deg_counts[nd["degree"]] = deg_counts.get(nd["degree"], 0) + 1
    deg_dist = [
        {"degree": k, "count": deg_counts[k], "fraction": round(deg_counts[k] / n, 4)}
        for k in sorted(deg_counts.keys())
    ]

    top_hubs = [
        {"id": nd["id"], "degree": nd["degree"], "betweenness": nd["betweenness"], "role": nd["role"]}
        for nd in nodes_out[:5]
    ]
    top_bottlenecks = [
        {"id": nd["id"], "betweenness": nd["betweenness"], "degree": nd["degree"], "role": nd["role"]}
        for nd in sorted(nodes_out, key=lambda x: (-x["betweenness"], -x["degree"]))[:5]
    ]

    return {
        "stats": global_stats,
        "nodes": nodes_out,
        "edges": edges_out,
        "communities": communities_out,
        "degree_distribution": deg_dist,
        "top_hubs": top_hubs,
        "top_bottlenecks": top_bottlenecks,
        "thresholds": {
            "hub_degree": round(hub_threshold, 2),
            "bottleneck_betweenness": round(betw_threshold, 4),
        },
    }


def simulate_knockout(
    edges: Sequence[Dict[str, Any]],
    targets: Sequence[str],
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None,
    min_score: float = 0.4,
    evidence_filter: Optional[str] = None,
) -> Dict[str, Any]:
    """Simulate removing target protein(s) in silico and measure topological fragility."""
    base = analyze_ppi_network(
        edges=edges,
        node_meta=node_meta,
        min_score=min_score,
        evidence_filter=evidence_filter,
    )
    perturbed = analyze_ppi_network(
        edges=edges,
        node_meta=node_meta,
        min_score=min_score,
        evidence_filter=evidence_filter,
        removed_nodes=targets,
    )

    b_stats = base["stats"]
    p_stats = perturbed["stats"]

    base_eff = b_stats["global_efficiency"]
    eff_drop_pct = ((base_eff - p_stats["global_efficiency"]) / base_eff * 100.0) if base_eff > 0 else 0.0

    base_gc = b_stats["giant_component_size"]
    gc_drop_pct = ((base_gc - p_stats["giant_component_size"]) / base_gc * 100.0) if base_gc > 0 else 0.0

    edges_lost = max(0, b_stats["edge_count"] - p_stats["edge_count"])
    edges_lost_pct = (edges_lost / b_stats["edge_count"] * 100.0) if b_stats["edge_count"] > 0 else 0.0
    comp_delta = p_stats["connected_components"] - b_stats["connected_components"]

    base_isolated = {nd["id"] for nd in base["nodes"] if nd["degree"] == 0}
    newly_isolated = [
        nd["id"]
        for nd in perturbed["nodes"]
        if nd["degree"] == 0 and nd["id"] not in base_isolated
    ]

    if eff_drop_pct >= 25.0 or comp_delta >= 2 or gc_drop_pct >= 25.0:
        severity = "critical"
    elif eff_drop_pct >= 12.0 or comp_delta >= 1 or edges_lost_pct >= 20.0:
        severity = "high"
    elif eff_drop_pct >= 5.0 or edges_lost_pct >= 10.0:
        severity = "moderate"
    else:
        severity = "low"

    return {
        "targets": list(targets),
        "severity": severity,
        "before": b_stats,
        "after": p_stats,
        "delta": {
            "efficiency_drop_pct": round(eff_drop_pct, 2),
            "giant_component_drop_pct": round(gc_drop_pct, 2),
            "components_delta": comp_delta,
            "edges_lost": edges_lost,
            "edges_lost_pct": round(edges_lost_pct, 2),
            "newly_isolated_nodes": newly_isolated,
        },
        "perturbed_network": perturbed,
    }


def find_shortest_path(
    edges: Sequence[Dict[str, Any]],
    source: str,
    target: str,
    node_meta: Optional[Dict[str, Dict[str, Any]]] = None,
    min_score: float = 0.4,
) -> Dict[str, Any]:
    """Find the highest-confidence shortest path between two proteins."""
    G = build_ppi_graph(edges=edges, node_meta=node_meta, min_score=min_score)
    src_match = _match_node_case(G, source)
    tgt_match = _match_node_case(G, target)
    if not src_match or not tgt_match:
        return {"found": False, "path": [], "hops": 0, "reason": "node_not_found"}
    try:
        path = nx.shortest_path(G, source=src_match, target=tgt_match, weight="distance")
        edge_scores = [G[path[i]][path[i + 1]]["score"] for i in range(len(path) - 1)]
        return {
            "found": True,
            "path": path,
            "hops": len(path) - 1,
            "edge_scores": edge_scores,
            "min_edge_score": round(min(edge_scores), 4) if edge_scores else 0.0,
        }
    except nx.NetworkXNoPath:
        return {"found": False, "path": [], "hops": 0, "reason": "no_path"}
