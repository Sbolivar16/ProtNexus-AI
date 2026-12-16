"""Unit tests for the NetworkX PPI topological analysis & knockout engine."""

from app.core.network_engine import analyze_ppi_network, find_shortest_path, simulate_knockout
from app.core.ppi_clients import parse_custom_ppi_table
from app.data.tutorials import get_tutorial


def test_p53_network_identifies_tp53_as_primary_hub_bottleneck():
    tut = get_tutorial("p53_apoptosis")
    result = analyze_ppi_network(edges=tut["edges"], node_meta=tut["node_meta"], min_score=0.4)

    assert result["stats"]["node_count"] == 18
    assert result["stats"]["edge_count"] > 25
    assert result["top_hubs"][0]["id"] == "TP53"
    assert result["top_bottlenecks"][0]["id"] == "TP53"

    tp53 = next(n for n in result["nodes"] if n["id"] == "TP53")
    assert tp53["role"] == "hub_bottleneck"
    assert len(result["communities"]) >= 2


def test_score_filter_and_neighborhood_isolation():
    tut = get_tutorial("egfr_cancer")
    full = analyze_ppi_network(edges=tut["edges"], node_meta=tut["node_meta"], min_score=0.4)
    strict = analyze_ppi_network(edges=tut["edges"], node_meta=tut["node_meta"], min_score=0.98)
    assert strict["stats"]["edge_count"] < full["stats"]["edge_count"]

    isolated = analyze_ppi_network(
        edges=tut["edges"], node_meta=tut["node_meta"], min_score=0.4, isolate_node="EGFR"
    )
    isolated_ids = {n["id"] for n in isolated["nodes"]}
    assert "EGFR" in isolated_ids
    assert "GRB2" in isolated_ids
    assert len(isolated_ids) < full["stats"]["node_count"]


def test_knockout_tp53_has_stronger_impact_than_peripheral_node():
    tut = get_tutorial("p53_apoptosis")
    ko_hub = simulate_knockout(edges=tut["edges"], targets=["TP53"], node_meta=tut["node_meta"])
    ko_leaf = simulate_knockout(edges=tut["edges"], targets=["PMAIP1"], node_meta=tut["node_meta"])

    assert ko_hub["delta"]["efficiency_drop_pct"] > ko_leaf["delta"]["efficiency_drop_pct"]
    assert ko_hub["delta"]["edges_lost"] > ko_leaf["delta"]["edges_lost"]
    assert ko_hub["severity"] in ("high", "critical")


def test_shortest_path_and_custom_csv_sif_parsers():
    tut = get_tutorial("p53_apoptosis")
    path_res = find_shortest_path(tut["edges"], source="ATM", target="CASP3")
    assert path_res["found"] is True
    assert path_res["path"][0] == "ATM"
    assert path_res["path"][-1] == "CASP3"

    csv_text = "protein1,protein2,score\nTP53,MDM2,990\nTP53,BAX,0.92\n"
    edges, meta = parse_custom_ppi_table(csv_text, "sample.csv")
    assert len(edges) == 2
    assert edges[0]["score"] == 0.99
    assert "MDM2" in meta

    sif_text = "EGFR pp GRB2 SOS1\n"
    sif_edges, _ = parse_custom_ppi_table(sif_text, "sample.sif")
    assert len(sif_edges) == 2
