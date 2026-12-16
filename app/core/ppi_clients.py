"""Bioinformatics API clients (STRING DB, UniProt, RCSB PDB) and custom table parsers."""

from __future__ import annotations

import csv
import io
import json
from typing import Any, Dict, List, Optional, Sequence, Tuple

import requests

from app.core.cache import BioCache


SPECIES_TAXONS = {
    "9606": {"en": "Homo sapiens (Human)", "es": "Homo sapiens (Humano)"},
    "10090": {"en": "Mus musculus (Mouse)", "es": "Mus musculus (Ratón)"},
    "10116": {"en": "Rattus norvegicus (Rat)", "es": "Rattus norvegicus (Rata)"},
    "4932": {"en": "Saccharomyces cerevisiae (Yeast)", "es": "Saccharomyces cerevisiae (Levadura)"},
    "511145": {"en": "Escherichia coli", "es": "Escherichia coli"},
    "3702": {"en": "Arabidopsis thaliana", "es": "Arabidopsis thaliana"},
    "7955": {"en": "Danio rerio (Zebrafish)", "es": "Danio rerio (Pez cebra)"},
    "7227": {"en": "Drosophila melanogaster", "es": "Drosophila melanogaster"},
}

STRING_BASE = "https://string-db.org/api/json"
UNIPROT_SEARCH = "https://rest.uniprot.org/uniprotkb/search"
RCSB_DOWNLOAD = "https://files.rcsb.org/download"
RCSB_ENTRY = "https://data.rcsb.org/rest/v1/core/entry"

_cache = BioCache()


def fetch_string_network(
    proteins: Sequence[str],
    species: int = 9606,
    min_score: float = 0.4,
    add_nodes: int = 5,
    timeout: int = 18,
) -> Dict[str, Any]:
    """Fetch PPI interactions and functional enrichment from STRING DB REST API."""
    cleaned = [p.strip() for p in proteins if p and p.strip()]
    if not cleaned:
        raise ValueError("Provide at least one gene or protein identifier.")

    cache_key = json.dumps(
        {"proteins": sorted(set(cleaned)), "species": species, "min_score": round(min_score, 2), "add_nodes": add_nodes},
        sort_keys=True,
    )
    cached = _cache.get("string_network", cache_key)
    if cached is not None:
        cached["from_cache"] = True
        return cached

    identifiers = "\r".join(cleaned)
    params = {
        "identifiers": identifiers,
        "species": species,
        "required_score": int(max(150, min(999, round(min_score * 1000)))),
        "add_nodes": int(max(0, min(25, add_nodes))),
        "caller_identity": "InteractoTutorAI",
    }

    resp = requests.post(f"{STRING_BASE}/network", data=params, timeout=timeout)
    resp.raise_for_status()
    raw_edges = resp.json()

    edges: List[Dict[str, Any]] = []
    seen_nodes: set = set()
    for item in raw_edges:
        u = str(item.get("preferredName_A") or item.get("stringId_A", "")).strip()
        v = str(item.get("preferredName_B") or item.get("stringId_B", "")).strip()
        if not u or not v or u == v:
            continue
        seen_nodes.add(u)
        seen_nodes.add(v)
        evidence = {
            "experimental": round(float(item.get("escore", 0.0)), 3),
            "database": round(float(item.get("dscore", 0.0)), 3),
            "coexpression": round(float(item.get("ascore", 0.0)), 3),
            "textmining": round(float(item.get("tscore", 0.0)), 3),
            "neighborhood": round(float(item.get("nscore", 0.0)), 3),
            "fusion": round(float(item.get("fscore", 0.0)), 3),
            "cooccurence": round(float(item.get("pscore", 0.0)), 3),
        }
        edges.append(
            {
                "source": u,
                "target": v,
                "score": round(float(item.get("score", 0.4)), 4),
                "evidence": evidence,
                "interaction_type": "physical" if evidence["experimental"] > 0.3 else "functional",
            }
        )

    # Fetch functional enrichment from STRING
    enrichment = fetch_string_enrichment(sorted(seen_nodes or set(cleaned)), species=species, timeout=timeout)
    node_meta = fetch_uniprot_annotations(sorted(seen_nodes or set(cleaned)), species=species, timeout=12)

    result = {
        "source": "STRING DB",
        "species": species,
        "query_proteins": cleaned,
        "edges": edges,
        "node_meta": node_meta,
        "enrichment": enrichment,
        "from_cache": False,
    }
    _cache.set("string_network", cache_key, result)
    return result


def fetch_string_enrichment(
    proteins: Sequence[str],
    species: int = 9606,
    timeout: int = 18,
) -> List[Dict[str, Any]]:
    """Query STRING functional enrichment endpoint (GO Process, KEGG, Reactome)."""
    cleaned = [p.strip() for p in proteins if p and p.strip()]
    if len(cleaned) < 2:
        return []

    cache_key = json.dumps({"proteins": sorted(set(cleaned)), "species": species}, sort_keys=True)
    cached = _cache.get("string_enrichment", cache_key)
    if cached is not None:
        return cached

    try:
        resp = requests.post(
            f"{STRING_BASE}/enrichment",
            data={
                "identifiers": "\r".join(cleaned),
                "species": species,
                "caller_identity": "InteractoTutorAI",
            },
            timeout=timeout,
        )
        resp.raise_for_status()
        raw = resp.json()
    except Exception:
        return []

    allowed = {"Process", "Component", "Function", "KEGG", "RCTM"}
    label_map = {
        "Process": "GO:BP",
        "Component": "GO:CC",
        "Function": "GO:MF",
        "KEGG": "KEGG",
        "RCTM": "Reactome",
    }

    terms: List[Dict[str, Any]] = []
    for row in raw:
        cat = str(row.get("category", ""))
        if cat not in allowed:
            continue
        fdr = float(row.get("fdr", 1.0))
        if fdr > 0.05:
            continue
        genes = row.get("preferredNames") or row.get("inputGenes") or []
        if isinstance(genes, str):
            genes = [g.strip() for g in genes.split(",") if g.strip()]
        terms.append(
            {
                "category": label_map.get(cat, cat),
                "term_id": str(row.get("term", "")),
                "description_en": str(row.get("description", "")),
                "description_es": str(row.get("description", "")),
                "fdr": fdr,
                "p_value": float(row.get("p_value", fdr)),
                "gene_count": int(row.get("number_of_genes", len(genes))),
                "background_count": int(row.get("number_of_genes_in_background", 100)),
                "genes": list(genes),
            }
        )

    terms.sort(key=lambda t: (t["fdr"], -t["gene_count"]))
    trimmed = terms[:30]
    _cache.set("string_enrichment", cache_key, trimmed)
    return trimmed


def fetch_uniprot_annotations(
    proteins: Sequence[str],
    species: int = 9606,
    timeout: int = 12,
) -> Dict[str, Dict[str, Any]]:
    """Fetch brief UniProt protein names and accessions for a list of genes."""
    cleaned = [p.strip() for p in proteins if p and p.strip()][:35]
    if not cleaned:
        return {}

    cache_key = json.dumps({"proteins": sorted(set(cleaned)), "species": species}, sort_keys=True)
    cached = _cache.get("uniprot_meta", cache_key)
    if cached is not None:
        return cached

    meta: Dict[str, Dict[str, Any]] = {
        p: {"label": p, "uniprot": "", "family": "Protein", "description_en": "", "description_es": ""}
        for p in cleaned
    }
    try:
        gene_query = " OR ".join(f"gene_exact:{p}" for p in cleaned[:20])
        query = f"({gene_query}) AND organism_id:{species} AND reviewed:true"
        resp = requests.get(
            UNIPROT_SEARCH,
            params={
                "query": query,
                "fields": "accession,gene_primary,protein_name,cc_function",
                "format": "json",
                "size": 50,
            },
            timeout=timeout,
        )
        if resp.ok:
            data = resp.json()
            for item in data.get("results", []):
                acc = item.get("primaryAccession", "")
                genes = item.get("genes", [])
                gname = ""
                if genes and genes[0].get("geneName"):
                    gname = genes[0]["geneName"].get("value", "")
                if not gname:
                    continue
                pname = (
                    item.get("proteinDescription", {})
                    .get("recommendedName", {})
                    .get("fullName", {})
                    .get("value", "")
                )
                func_text = ""
                for c in item.get("comments", []):
                    if c.get("commentType") == "FUNCTION" and c.get("texts"):
                        func_text = c["texts"][0].get("value", "")
                        break
                summary = pname
                if func_text:
                    short_fn = func_text.split(".")[0].strip()
                    summary = f"{pname}. {short_fn}." if pname else f"{short_fn}."
                # Match case-insensitively to requested names
                for key in list(meta.keys()):
                    if key.upper() == gname.upper():
                        meta[key] = {
                            "label": key,
                            "uniprot": acc,
                            "family": pname[:42] if pname else "Protein",
                            "description_en": summary[:280],
                            "description_es": summary[:280],
                        }
    except Exception:
        pass

    _cache.set("uniprot_meta", cache_key, meta)
    return meta


def fetch_rcsb_pdb(pdb_id: str, timeout: int = 20) -> Dict[str, Any]:
    """Download PDB text and entry metadata from RCSB PDB with local caching."""
    clean_id = pdb_id.strip().upper()
    if len(clean_id) != 4 or not clean_id.isalnum():
        raise ValueError("PDB ID must be a 4-character alphanumeric code (e.g., 4ZQK, 1BRS, 1PPF).")

    cached = _cache.get("rcsb_pdb", clean_id)
    if cached is not None:
        cached["from_cache"] = True
        return cached

    pdb_resp = requests.get(f"{RCSB_DOWNLOAD}/{clean_id}.pdb", timeout=timeout)
    pdb_resp.raise_for_status()
    pdb_text = pdb_resp.text

    title = f"RCSB PDB {clean_id}"
    resolution = None
    method = ""
    try:
        meta_resp = requests.get(f"{RCSB_ENTRY}/{clean_id}", timeout=10)
        if meta_resp.ok:
            m = meta_resp.json()
            title = m.get("struct", {}).get("title") or title
            exptl = m.get("exptl", [])
            if exptl:
                method = exptl[0].get("method", "")
            res_list = m.get("rcsb_entry_info", {}).get("resolution_combined", [])
            if res_list:
                resolution = round(float(res_list[0]), 2)
    except Exception:
        pass

    payload = {
        "pdb_id": clean_id,
        "title": title,
        "method": method,
        "resolution": resolution,
        "pdb_text": pdb_text,
        "from_cache": False,
    }
    _cache.set("rcsb_pdb", clean_id, payload)
    return payload


def parse_custom_ppi_table(content: str, filename: str = "upload.csv") -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, Any]]]:
    """Parse uploaded CSV, TSV, or Cytoscape SIF files into normalized PPI edges."""
    text = content.strip()
    if not text:
        raise ValueError("Uploaded file is empty.")

    edges: List[Dict[str, Any]] = []
    nodes: Dict[str, Dict[str, Any]] = {}

    # Cytoscape SIF format: NodeA interaction_type NodeB
    if filename.lower().endswith(".sif"):
        for line in text.splitlines():
            parts = line.strip().split()
            if len(parts) < 3:
                continue
            src, itype = parts[0], parts[1]
            for tgt in parts[2:]:
                edges.append(
                    {
                        "source": src,
                        "target": tgt,
                        "score": 0.75,
                        "evidence": {"database": 0.75},
                        "interaction_type": itype,
                    }
                )
                nodes.setdefault(src, {"label": src, "family": "Custom"})
                nodes.setdefault(tgt, {"label": tgt, "family": "Custom"})
        return edges, nodes

    # Detect delimiter (tab, semicolon, or comma)
    sample = "\n".join(text.splitlines()[:5])
    delimiter = "\t" if "\t" in sample else (";" if sample.count(";") > sample.count(",") else ",")
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError("Could not detect header columns in file.")

    lower_fields = {f.strip().lower(): f for f in reader.fieldnames if f}
    src_candidates = ("source", "protein1", "protein_a", "gene_a", "node1", "from", "interactor_a", "preferredname_a")
    tgt_candidates = ("target", "protein2", "protein_b", "gene_b", "node2", "to", "interactor_b", "preferredname_b")
    score_candidates = ("score", "combined_score", "weight", "confidence", "probability")

    src_col = next((lower_fields[c] for c in src_candidates if c in lower_fields), reader.fieldnames[0])
    tgt_col = next((lower_fields[c] for c in tgt_candidates if c in lower_fields), reader.fieldnames[1] if len(reader.fieldnames) > 1 else None)
    score_col = next((lower_fields[c] for c in score_candidates if c in lower_fields), None)

    if not tgt_col:
        raise ValueError("File needs at least two columns representing interacting proteins.")

    for row in reader:
        u = str(row.get(src_col, "")).strip()
        v = str(row.get(tgt_col, "")).strip()
        if not u or not v or u == v:
            continue
        raw_score = row.get(score_col, "0.75") if score_col else "0.75"
        try:
            score = float(str(raw_score).replace(",", "."))
        except ValueError:
            score = 0.75
        if score > 1.0:
            score = round(score / 1000.0, 4)
        score = max(0.05, min(1.0, score))

        edges.append(
            {
                "source": u,
                "target": v,
                "score": round(score, 4),
                "evidence": {"experimental": round(score, 3)},
                "interaction_type": "uploaded",
            }
        )
        nodes.setdefault(u, {"label": u, "family": "Uploaded"})
        nodes.setdefault(v, {"label": v, "family": "Uploaded"})

    if not edges:
        raise ValueError("No valid protein-protein interactions were found in the file.")
    return edges, nodes
