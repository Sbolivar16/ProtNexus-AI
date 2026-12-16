"""Unit tests for the bilingual (ES/EN) AI Tutor, action copilot, and Socratic quizzes."""

from app.core.network_engine import analyze_ppi_network
from app.data.tutorials import get_tutorial
from app.tutor.action_executor import extract_actions_from_message
from app.tutor.ai_tutor import AITutorService


def _sample_context(lang: str = "es", tab: str = "network", level: str = "intermediate"):
    tut = get_tutorial("p53_apoptosis")
    net = analyze_ppi_network(edges=tut["edges"], node_meta=tut["node_meta"])
    return {
        "language": lang,
        "level": level,
        "active_tab": tab,
        "dataset_title": tut["title_es"] if lang == "es" else tut["title_en"],
        "network_stats": net["stats"],
        "top_hubs": net["top_hubs"],
        "top_bottlenecks": net["top_bottlenecks"],
        "communities": net["communities"],
        "available_nodes": [n["id"] for n in net["nodes"]],
        "enrichment_top": tut["enrichment"][:5],
    }


def test_bilingual_explain_across_es_and_en():
    tutor = AITutorService()
    res_es = tutor.chat(message="Explícame este gráfico", raw_context=_sample_context("es"), mode="explain", provider="heuristic")
    res_en = tutor.chat(message="Explain this chart", raw_context=_sample_context("en"), mode="explain", provider="heuristic")

    assert res_es["provider_used"] == "heuristic"
    assert "TP53" in res_es["reply"]
    assert "nodos" in res_es["reply"].lower() or "proteínas" in res_es["reply"].lower()

    assert res_en["provider_used"] == "heuristic"
    assert "TP53" in res_en["reply"]
    assert "nodes" in res_en["reply"].lower() or "proteins" in res_en["reply"].lower()


def test_copilot_action_extraction_in_spanish_and_english():
    ctx_es = _sample_context("es")
    acts_es = extract_actions_from_message("Filtra score > 0.85 y haz knockout de TP53", ctx_es)
    types_es = {a["type"] for a in acts_es}
    assert "set_min_score" in types_es
    assert "run_knockout" in types_es

    ctx_en = _sample_context("en")
    acts_en = extract_actions_from_message("Isolate TP53 neighborhood and show experimental evidence only", ctx_en)
    types_en = {a["type"] for a in acts_en}
    assert "isolate_node" in types_en
    assert "set_evidence_filter" in types_en


def test_socratic_quiz_generation_bilingual():
    tutor = AITutorService()
    q_es = tutor.quiz(_sample_context("es", tab="topology"))
    q_en = tutor.quiz(_sample_context("en", tab="topology"))

    assert q_es["correct_key"] in ("A", "B", "C")
    assert len(q_es["options"]) >= 2
    assert "Betweenness" in q_es["question"]
    assert "Betweenness" in q_en["question"]
