"""Unit tests for the 3D PDB protein-protein structural interface analyzer."""

from app.core.pdb_interface import analyze_pdb_interface, summarize_pdb_chains
from app.data.tutorials import DEMO_PD1_PDL1_PDB


def test_demo_pdb_has_two_chains_and_rich_interface_chemistry():
    chains = summarize_pdb_chains(DEMO_PD1_PDL1_PDB)
    assert len(chains) == 2
    assert [c["chain"] for c in chains] == ["A", "B"]

    analysis = analyze_pdb_interface(DEMO_PD1_PDL1_PDB, chain_a="A", chain_b="B", cutoff=4.5)
    assert analysis["ok"] is True
    assert analysis["stats"]["total_contacts"] >= 8
    tc = analysis["stats"]["type_counts"]
    assert tc["salt_bridge"] >= 1
    assert tc["hydrogen_bond"] >= 1
    assert tc["pi_stacking"] >= 1
    assert tc["hydrophobic"] >= 1
    assert len(analysis["hotspots"]) >= 4


def test_pdb_bond_filter_isolates_requested_interaction_type():
    salt_only = analyze_pdb_interface(
        DEMO_PD1_PDL1_PDB, chain_a="A", chain_b="B", cutoff=4.5, bond_filter="salt_bridge"
    )
    assert salt_only["ok"] is True
    assert len(salt_only["contacts"]) >= 1
    assert all(c["type"] == "salt_bridge" for c in salt_only["contacts"])
