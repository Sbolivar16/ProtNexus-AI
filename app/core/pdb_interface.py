"""Pure-NumPy 3D Protein-Protein Structural Interface Analyzer for PDB files."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


STANDARD_AA = {
    "ALA", "ARG", "ASN", "ASP", "CYS", "GLN", "GLU", "GLY", "HIS", "ILE",
    "LEU", "LYS", "MET", "PHE", "PRO", "SER", "THR", "TRP", "TYR", "VAL",
}

HYDROPHOBIC_AA = {"ALA", "VAL", "ILE", "LEU", "MET", "PHE", "TRP", "PRO", "TYR"}
AROMATIC_AA = {"PHE", "TYR", "TRP", "HIS"}
AROMATIC_RING_ATOMS = {
    "PHE": {"CG", "CD1", "CD2", "CE1", "CE2", "CZ"},
    "TYR": {"CG", "CD1", "CD2", "CE1", "CE2", "CZ"},
    "TRP": {"CG", "CD1", "CD2", "NE1", "CE2", "CE3", "CZ2", "CZ3", "CH2"},
    "HIS": {"CG", "ND1", "CD2", "CE1", "NE2"},
}

ACIDIC_ATOMS = {
    "ASP": {"OD1", "OD2"},
    "GLU": {"OE1", "OE2"},
}
BASIC_ATOMS = {
    "LYS": {"NZ"},
    "ARG": {"NE", "NH1", "NH2"},
    "HIS": {"ND1", "NE2"},
}

INTERACTION_PRIORITY = {
    "disulfide": 6,
    "salt_bridge": 5,
    "hydrogen_bond": 4,
    "pi_stacking": 3,
    "hydrophobic": 2,
    "vdw": 1,
}

INTERACTION_WEIGHTS = {
    "disulfide": 4.0,
    "salt_bridge": 3.0,
    "pi_stacking": 2.2,
    "hydrogen_bond": 2.0,
    "hydrophobic": 1.2,
    "vdw": 0.5,
}

INTERACTION_COLORS = {
    "salt_bridge": "#ef4444",
    "hydrogen_bond": "#38bdf8",
    "pi_stacking": "#a78bfa",
    "hydrophobic": "#f59e0b",
    "disulfide": "#eab308",
    "vdw": "#94a3b8",
}


def parse_pdb_atoms(pdb_text: str) -> List[Dict[str, Any]]:
    """Parse ATOM records from a PDB string into structured dictionaries."""
    atoms: List[Dict[str, Any]] = []
    for line in pdb_text.splitlines():
        if not line.startswith("ATOM"):
            continue
        if len(line) < 54:
            continue
        resname = line[17:20].strip().upper()
        if resname not in STANDARD_AA:
            continue
        atom_name = line[12:16].strip().upper()
        alt_loc = line[16:17].strip()
        if alt_loc not in ("", "A", "1"):
            continue
        chain = line[21:22].strip() or "A"
        try:
            resseq = int(line[22:26].strip())
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())
        except ValueError:
            continue
        element = line[76:78].strip().upper() if len(line) >= 78 else ""
        if not element:
            element = "".join(c for c in atom_name if c.isalpha())[:1]
        if element == "H":
            continue
        atoms.append(
            {
                "chain": chain,
                "resname": resname,
                "resseq": resseq,
                "res_id": f"{chain}:{resname}{resseq}",
                "atom_name": atom_name,
                "element": element,
                "coord": [x, y, z],
            }
        )
    return atoms


def summarize_pdb_chains(pdb_text: str) -> List[Dict[str, Any]]:
    """List available protein chains with residue and heavy-atom counts."""
    atoms = parse_pdb_atoms(pdb_text)
    by_chain_res: Dict[str, set] = defaultdict(set)
    by_chain_atoms: Dict[str, int] = defaultdict(int)
    for a in atoms:
        by_chain_res[a["chain"]].add(a["resseq"])
        by_chain_atoms[a["chain"]] += 1

    chains = []
    for cid in sorted(by_chain_res.keys()):
        chains.append(
            {
                "chain": cid,
                "residue_count": len(by_chain_res[cid]),
                "atom_count": by_chain_atoms[cid],
            }
        )
    return chains


def _classify_atomic_contact(a: Dict[str, Any], b: Dict[str, Any], dist: float) -> Optional[str]:
    """Classify the non-covalent interaction between two heavy atoms."""
    # Disulfide bridge
    if a["resname"] == "CYS" and b["resname"] == "CYS" and a["atom_name"] == "SG" and b["atom_name"] == "SG" and dist <= 2.5:
        return "disulfide"

    # Salt bridge
    a_acid = a["atom_name"] in ACIDIC_ATOMS.get(a["resname"], set())
    b_acid = b["atom_name"] in ACIDIC_ATOMS.get(b["resname"], set())
    a_basic = a["atom_name"] in BASIC_ATOMS.get(a["resname"], set())
    b_basic = b["atom_name"] in BASIC_ATOMS.get(b["resname"], set())
    if ((a_acid and b_basic) or (a_basic and b_acid)) and dist <= 4.0:
        return "salt_bridge"

    # Hydrogen bond (polar N/O pair within 3.5 A)
    if a["element"] in ("N", "O") and b["element"] in ("N", "O") and dist <= 3.5:
        return "hydrogen_bond"

    # Hydrophobic contact (nonpolar carbons on hydrophobic residues within 4.5 A)
    if (
        a["element"] == "C"
        and b["element"] == "C"
        and a["resname"] in HYDROPHOBIC_AA
        and b["resname"] in HYDROPHOBIC_AA
        and a["atom_name"] not in ("C", "CA")
        and b["atom_name"] not in ("C", "CA")
        and dist <= 4.5
    ):
        return "hydrophobic"

    return "vdw"


def _detect_pi_stacking(
    atoms_a: List[Dict[str, Any]],
    atoms_b: List[Dict[str, Any]],
    cutoff: float = 5.5,
) -> List[Dict[str, Any]]:
    """Detect aromatic ring-centroid pi-stacking contacts between chains."""
    def ring_centroids(atoms: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        grouped: Dict[Tuple[str, str, int], List[List[float]]] = defaultdict(list)
        for at in atoms:
            if at["resname"] in AROMATIC_AA and at["atom_name"] in AROMATIC_RING_ATOMS[at["resname"]]:
                grouped[(at["chain"], at["resname"], at["resseq"])].append(at["coord"])
        out = []
        for (ch, rn, rs), coords in grouped.items():
            if len(coords) >= 3:
                arr = np.array(coords, dtype=float)
                out.append(
                    {
                        "chain": ch,
                        "resname": rn,
                        "resseq": rs,
                        "res_id": f"{ch}:{rn}{rs}",
                        "centroid": arr.mean(axis=0),
                    }
                )
        return out

    rings_a = ring_centroids(atoms_a)
    rings_b = ring_centroids(atoms_b)
    if not rings_a or not rings_b:
        return []

    ca = np.array([r["centroid"] for r in rings_a], dtype=float)
    cb = np.array([r["centroid"] for r in rings_b], dtype=float)
    dmat = np.linalg.norm(ca[:, None, :] - cb[None, :, :], axis=-1)

    contacts = []
    idx_a, idx_b = np.where(dmat <= cutoff)
    for i, j in zip(idx_a.tolist(), idx_b.tolist()):
        ra = rings_a[i]
        rb = rings_b[j]
        dist = float(dmat[i, j])
        contacts.append(
            {
                "res_a": ra["res_id"],
                "res_b": rb["res_id"],
                "chain_a": ra["chain"],
                "chain_b": rb["chain"],
                "resname_a": ra["resname"],
                "resname_b": rb["resname"],
                "resseq_a": ra["resseq"],
                "resseq_b": rb["resseq"],
                "atom_a": "RING",
                "atom_b": "RING",
                "coord_a": [round(float(v), 3) for v in ra["centroid"]],
                "coord_b": [round(float(v), 3) for v in rb["centroid"]],
                "distance": round(dist, 2),
                "type": "pi_stacking",
                "color": INTERACTION_COLORS["pi_stacking"],
            }
        )
    return contacts


def analyze_pdb_interface(
    pdb_text: str,
    chain_a: Optional[str] = None,
    chain_b: Optional[str] = None,
    cutoff: float = 4.5,
    bond_filter: Optional[str] = None,
) -> Dict[str, Any]:
    """Analyze the 3D protein-protein binding interface between two PDB chains."""
    chains_summary = summarize_pdb_chains(pdb_text)
    if len(chains_summary) < 2:
        return {
            "ok": False,
            "error": "needs_two_chains",
            "chains": chains_summary,
        }

    available_ids = [c["chain"] for c in chains_summary]
    ch_a = chain_a if chain_a in available_ids else available_ids[0]
    ch_b = chain_b if (chain_b in available_ids and chain_b != ch_a) else next(c for c in available_ids if c != ch_a)

    atoms = parse_pdb_atoms(pdb_text)
    atoms_a = [a for a in atoms if a["chain"] == ch_a]
    atoms_b = [a for a in atoms if a["chain"] == ch_b]

    coords_a = np.array([a["coord"] for a in atoms_a], dtype=float)
    coords_b = np.array([b["coord"] for b in atoms_b], dtype=float)

    # Bounding-box prefilter for speed on large PDBs
    min_b = coords_b.min(axis=0) - cutoff - 1.0
    max_b = coords_b.max(axis=0) + cutoff + 1.0
    mask_a = np.all((coords_a >= min_b) & (coords_a <= max_b), axis=1)

    min_a = coords_a.min(axis=0) - cutoff - 1.0
    max_a = coords_a.max(axis=0) + cutoff + 1.0
    mask_b = np.all((coords_b >= min_a) & (coords_b <= max_a), axis=1)

    sub_a = [atoms_a[i] for i in np.where(mask_a)[0].tolist()]
    sub_b = [atoms_b[i] for i in np.where(mask_b)[0].tolist()]

    pair_best: Dict[Tuple[str, str], Dict[str, Any]] = {}

    if sub_a and sub_b:
        ca = np.array([a["coord"] for a in sub_a], dtype=float)
        cb = np.array([b["coord"] for b in sub_b], dtype=float)
        # Chunked pairwise distance calculation to keep memory bounded
        chunk_size = 500
        for start in range(0, len(sub_a), chunk_size):
            end = min(start + chunk_size, len(sub_a))
            dmat = np.linalg.norm(ca[start:end, None, :] - cb[None, :, :], axis=-1)
            ia, ib = np.where(dmat <= cutoff)
            for r_i, c_j in zip(ia.tolist(), ib.tolist()):
                a_at = sub_a[start + r_i]
                b_at = sub_b[c_j]
                dist = float(dmat[r_i, c_j])
                itype = _classify_atomic_contact(a_at, b_at, dist)
                if not itype:
                    continue
                pair_key = (a_at["res_id"], b_at["res_id"])
                candidate = {
                    "res_a": a_at["res_id"],
                    "res_b": b_at["res_id"],
                    "chain_a": a_at["chain"],
                    "chain_b": b_at["chain"],
                    "resname_a": a_at["resname"],
                    "resname_b": b_at["resname"],
                    "resseq_a": a_at["resseq"],
                    "resseq_b": b_at["resseq"],
                    "atom_a": a_at["atom_name"],
                    "atom_b": b_at["atom_name"],
                    "coord_a": [round(float(v), 3) for v in a_at["coord"]],
                    "coord_b": [round(float(v), 3) for v in b_at["coord"]],
                    "distance": round(dist, 2),
                    "type": itype,
                    "color": INTERACTION_COLORS[itype],
                }
                prev = pair_best.get(pair_key)
                if prev is None:
                    pair_best[pair_key] = candidate
                else:
                    p_new = INTERACTION_PRIORITY[itype]
                    p_old = INTERACTION_PRIORITY[prev["type"]]
                    if p_new > p_old or (p_new == p_old and dist < prev["distance"]):
                        pair_best[pair_key] = candidate

    # Add pi-stacking interactions (up to max(cutoff, 5.5) A)
    for pi_c in _detect_pi_stacking(atoms_a, atoms_b, cutoff=max(5.5, cutoff)):
        pair_key = (pi_c["res_a"], pi_c["res_b"])
        prev = pair_best.get(pair_key)
        if prev is None or INTERACTION_PRIORITY["pi_stacking"] > INTERACTION_PRIORITY[prev["type"]]:
            pair_best[pair_key] = pi_c

    all_contacts = list(pair_best.values())
    if bond_filter and bond_filter != "all":
        contacts = [c for c in all_contacts if c["type"] == bond_filter]
    else:
        contacts = all_contacts

    contacts.sort(key=lambda c: (-INTERACTION_PRIORITY[c["type"]], c["distance"]))

    # Breakdown counts (always from all_contacts so UI badges stay informative)
    type_counts = {k: 0 for k in ("salt_bridge", "hydrogen_bond", "pi_stacking", "hydrophobic", "disulfide", "vdw")}
    for c in all_contacts:
        type_counts[c["type"]] = type_counts.get(c["type"], 0) + 1

    # Hotspot scoring per residue
    hotspot_map: Dict[str, Dict[str, Any]] = {}
    for c in contacts:
        w = INTERACTION_WEIGHTS[c["type"]]
        for side, ch, rn, rs, partner in (
            (c["res_a"], c["chain_a"], c["resname_a"], c["resseq_a"], c["res_b"]),
            (c["res_b"], c["chain_b"], c["resname_b"], c["resseq_b"], c["res_a"]),
        ):
            entry = hotspot_map.setdefault(
                side,
                {
                    "res_id": side,
                    "chain": ch,
                    "resname": rn,
                    "resseq": rs,
                    "contact_count": 0,
                    "hotspot_score": 0.0,
                    "interaction_types": set(),
                    "partners": set(),
                },
            )
            entry["contact_count"] += 1
            entry["hotspot_score"] += w
            entry["interaction_types"].add(c["type"])
            entry["partners"].add(partner)

    hotspots = []
    for entry in hotspot_map.values():
        hotspots.append(
            {
                "res_id": entry["res_id"],
                "chain": entry["chain"],
                "resname": entry["resname"],
                "resseq": entry["resseq"],
                "contact_count": entry["contact_count"],
                "hotspot_score": round(entry["hotspot_score"], 2),
                "interaction_types": sorted(entry["interaction_types"]),
                "partners": sorted(entry["partners"]),
            }
        )
    hotspots.sort(key=lambda h: (-h["hotspot_score"], -h["contact_count"], h["resseq"]))

    interface_res_a = sorted({c["resseq_a"] for c in contacts})
    interface_res_b = sorted({c["resseq_b"] for c in contacts})

    # Estimated buried surface area proxy (~42 A^2 per unique interface residue)
    est_bsa = round((len(interface_res_a) + len(interface_res_b)) * 42.5, 1)

    return {
        "ok": True,
        "chains": chains_summary,
        "chain_a": ch_a,
        "chain_b": ch_b,
        "cutoff": cutoff,
        "bond_filter": bond_filter or "all",
        "stats": {
            "total_contacts": len(contacts),
            "all_contacts_count": len(all_contacts),
            "interface_residues_a": len(interface_res_a),
            "interface_residues_b": len(interface_res_b),
            "estimated_bsa_a2": est_bsa,
            "type_counts": type_counts,
        },
        "interface_resseqs": {
            "chain_a": interface_res_a,
            "chain_b": interface_res_b,
        },
        "contacts": contacts,
        "hotspots": hotspots[:15],
    }
