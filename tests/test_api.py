"""End-to-end FastAPI endpoint tests for InteractoTutor AI."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_metadata_and_frontend_serving():
    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_meta = client.get("/api/metadata")
    assert r_meta.status_code == 200
    data = r_meta.json()
    assert len(data["tutorials"]) == 3
    assert "9606" in data["species"]

    r_index = client.get("/")
    assert r_index.status_code == 200
    assert "ProtNexus AI" in r_index.text


def test_tutorial_knockout_pdb_tutor_and_exports():
    tut_resp = client.get("/api/tutorials/pd1_pdl1_immune")
    assert tut_resp.status_code == 200
    tut = tut_resp.json()
    assert tut["network"]["stats"]["node_count"] == 14
    assert tut["structure"]["analysis"]["ok"] is True

    # Knockout
    ko_resp = client.post(
        "/api/ppi/knockout",
        json={"edges": tut["raw_edges"], "node_meta": tut["node_meta"], "targets": ["PDCD1"]},
    )
    assert ko_resp.status_code == 200
    ko = ko_resp.json()
    assert ko["delta"]["edges_lost"] > 0

    # Tutor chat (EN)
    chat_resp = client.post(
        "/api/tutor/chat",
        json={
            "message": "Filter score > 0.9",
            "mode": "chat",
            "provider": "heuristic",
            "context": {
                "language": "en",
                "level": "student",
                "active_tab": "network",
                "network_stats": tut["network"]["stats"],
                "top_hubs": tut["network"]["top_hubs"],
                "available_nodes": [n["id"] for n in tut["network"]["nodes"]],
            },
        },
    )
    assert chat_resp.status_code == 200
    chat = chat_resp.json()
    assert any(a["type"] == "set_min_score" for a in chat["actions"])

    # Exports: Markdown, Excel, Python
    for fmt, expected_ct in (
        ("markdown", "text/markdown"),
        ("excel", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
        ("python", "text/x-python"),
        ("sif", "text/plain"),
    ):
        exp = client.post(
            "/api/export",
            json={
                "title": "PD1_Test",
                "language": "es",
                "format": fmt,
                "network": tut["network"],
                "raw_edges": tut["raw_edges"],
                "enrichment": tut["enrichment"],
                "knockout": ko,
                "structure": tut["structure"]["analysis"],
            },
        )
        assert exp.status_code == 200
        assert expected_ct in exp.headers["content-type"]
        assert len(exp.content) > 100
