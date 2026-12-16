"""Curated bilingual (ES/EN) scientific tutorials and embedded 3D PDB complex."""

from __future__ import annotations

import math
from typing import Any, Dict, List


def _build_demo_pd1_pdl1_pdb() -> str:
    """Generate a geometrically realistic 2-chain PDB interface (PD-1 / PD-L1 demo complex).

    Contains clean N-CA-C-O protein backbones (so 3Dmol.js renders cartoon ribbons smoothly)
    plus side-chain heavy atoms arranged across a genuine ~3-5 A protein-protein interface
    featuring salt bridges, hydrogen bonds, aromatic pi-stacking, and hydrophobic packing.
    """
    lines: List[str] = [
        "HEADER    IMMUNE SYSTEM                           15-DEC-26   DEMO",
        "TITLE     PD-1 / PD-L1 INTERFACE COMPLEX (CURATED EDUCATIONAL MODEL)",
        "REMARK    CHAIN A: PD-1 INTERFACE DOMAIN | CHAIN B: PD-L1 INTERFACE DOMAIN",
    ]
    serial = 1

    def add_atom(name: str, resname: str, chain: str, resseq: int, x: float, y: float, z: float, elem: str) -> None:
        nonlocal serial
        aname = f" {name:<3s}" if len(name) < 4 else f"{name:<4s}"
        lines.append(
            f"ATOM  {serial:5d} {aname} {resname:>3s} {chain}{resseq:4d}    "
            f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00 20.00          {elem:>2s}"
        )
        serial += 1

    # Chain A: 18-residue beta-strand/loop segment facing +X toward Chain B
    chain_a_seq = [
        (60, "VAL"), (61, "ASN"), (62, "THR"), (63, "TYR"), (64, "ILE"),
        (65, "GLU"), (66, "ASP"), (67, "LEU"), (68, "TYR"), (69, "GLN"),
        (70, "LYS"), (71, "PHE"), (72, "ILE"), (73, "SER"), (74, "ARG"),
        (75, "ALA"), (76, "GLU"), (77, "VAL"),
    ]
    # Chain B: 18-residue complementary interface facing -X toward Chain A
    chain_b_seq = [
        (110, "LEU"), (111, "GLN"), (112, "SER"), (113, "TYR"), (114, "VAL"),
        (115, "ARG"), (116, "LYS"), (117, "ILE"), (118, "PHE"), (119, "ASN"),
        (120, "ASP"), (121, "TYR"), (122, "LEU"), (123, "THR"), (124, "GLU"),
        (125, "MET"), (126, "ARG"), (127, "ALA"),
    ]

    def emit_chain(seq: List[tuple], chain_id: str, x_base: float, dir_x: float) -> None:
        for idx, (resseq, resname) in enumerate(seq):
            # Gentle helical/beta wave backbone along Z axis (3.4 A step)
            z = idx * 3.45
            y = 2.1 * math.sin(idx * 0.65)
            x = x_base + 0.55 * math.cos(idx * 0.7)

            # Backbone atoms (N, CA, C, O)
            add_atom("N", resname, chain_id, resseq, x - dir_x * 0.7, y - 0.6, z - 1.15, "N")
            add_atom("CA", resname, chain_id, resseq, x, y, z, "C")
            add_atom("C", resname, chain_id, resseq, x - dir_x * 0.5, y + 0.5, z + 1.25, "C")
            add_atom("O", resname, chain_id, resseq, x - dir_x * 1.4, y + 1.1, z + 1.55, "O")

            # Side chain directed toward interface (+dir_x)
            cb_x = x + dir_x * 1.45
            cb_y = y + 0.15
            add_atom("CB", resname, chain_id, resseq, cb_x, cb_y, z, "C")

            if resname == "GLU":
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.2, cb_y, z + 0.2, "C")
                add_atom("CD", resname, chain_id, resseq, cb_x + dir_x * 2.3, cb_y, z + 0.1, "C")
                add_atom("OE1", resname, chain_id, resseq, cb_x + dir_x * 2.95, cb_y + 0.6, z + 0.2, "O")
                add_atom("OE2", resname, chain_id, resseq, cb_x + dir_x * 2.95, cb_y - 0.6, z - 0.1, "O")
            elif resname == "ASP":
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.4, cb_y, z, "C")
                add_atom("OD1", resname, chain_id, resseq, cb_x + dir_x * 2.45, cb_y + 0.55, z + 0.15, "O")
                add_atom("OD2", resname, chain_id, resseq, cb_x + dir_x * 2.45, cb_y - 0.55, z - 0.15, "O")
            elif resname == "ARG":
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.1, cb_y, z, "C")
                add_atom("CD", resname, chain_id, resseq, cb_x + dir_x * 2.1, cb_y, z, "C")
                add_atom("NE", resname, chain_id, resseq, cb_x + dir_x * 2.7, cb_y + 0.2, z, "N")
                add_atom("CZ", resname, chain_id, resseq, cb_x + dir_x * 3.1, cb_y, z, "C")
                add_atom("NH1", resname, chain_id, resseq, cb_x + dir_x * 3.45, cb_y + 0.55, z + 0.1, "N")
                add_atom("NH2", resname, chain_id, resseq, cb_x + dir_x * 3.45, cb_y - 0.55, z - 0.1, "N")
            elif resname == "LYS":
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.0, cb_y, z, "C")
                add_atom("CD", resname, chain_id, resseq, cb_x + dir_x * 1.9, cb_y, z, "C")
                add_atom("CE", resname, chain_id, resseq, cb_x + dir_x * 2.7, cb_y, z, "C")
                add_atom("NZ", resname, chain_id, resseq, cb_x + dir_x * 3.35, cb_y + 0.1, z, "N")
            elif resname in ("TYR", "PHE"):
                cx = cb_x + dir_x * 2.2
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.15, cb_y, z, "C")
                add_atom("CD1", resname, chain_id, resseq, cx - dir_x * 0.45, cb_y + 0.9, z + 0.5, "C")
                add_atom("CD2", resname, chain_id, resseq, cx - dir_x * 0.45, cb_y - 0.9, z - 0.5, "C")
                add_atom("CE1", resname, chain_id, resseq, cx + dir_x * 0.45, cb_y + 0.9, z + 0.5, "C")
                add_atom("CE2", resname, chain_id, resseq, cx + dir_x * 0.45, cb_y - 0.9, z - 0.5, "C")
                add_atom("CZ", resname, chain_id, resseq, cx + dir_x * 0.95, cb_y, z, "C")
                if resname == "TYR":
                    add_atom("OH", resname, chain_id, resseq, cx + dir_x * 1.85, cb_y, z, "O")
            elif resname in ("GLN", "ASN"):
                add_atom("CG", resname, chain_id, resseq, cb_x + dir_x * 1.4, cb_y, z, "C")
                add_atom("OE1" if resname == "GLN" else "OD1", resname, chain_id, resseq, cb_x + dir_x * 2.65, cb_y + 0.5, z, "O")
                add_atom("NE2" if resname == "GLN" else "ND2", resname, chain_id, resseq, cb_x + dir_x * 2.65, cb_y - 0.5, z, "N")
            elif resname in ("SER", "THR"):
                add_atom("OG" if resname == "SER" else "OG1", resname, chain_id, resseq, cb_x + dir_x * 1.95, cb_y + 0.25, z, "O")
            elif resname in ("ILE", "LEU", "VAL", "MET"):
                add_atom("CG1", resname, chain_id, resseq, cb_x + dir_x * 1.45, cb_y + 0.55, z + 0.3, "C")
                add_atom("CG2", resname, chain_id, resseq, cb_x + dir_x * 1.45, cb_y - 0.55, z - 0.3, "C")
                if resname in ("ILE", "LEU"):
                    add_atom("CD1", resname, chain_id, resseq, cb_x + dir_x * 2.45, cb_y + 0.2, z + 0.2, "C")

    emit_chain(chain_a_seq, "A", x_base=0.0, dir_x=1.0)
    lines.append("TER")
    emit_chain(chain_b_seq, "B", x_base=10.6, dir_x=-1.0)
    lines.append("TER")
    lines.append("END")
    return "\n".join(lines) + "\n"


DEMO_PD1_PDL1_PDB = _build_demo_pd1_pdl1_pdb()


TUTORIAL_DATASETS: Dict[str, Dict[str, Any]] = {
    "p53_apoptosis": {
        "id": "p53_apoptosis",
        "title_es": "Vía p53: Daño al ADN y Apoptosis",
        "title_en": "p53 Pathway: DNA Damage & Apoptosis",
        "subtitle_es": "Ideal para aprender Hubs, Bottlenecks y simulación de Knockout",
        "subtitle_en": "Ideal for learning Hubs, Bottlenecks, and Knockout simulation",
        "species": 9606,
        "recommended_tab": "network",
        "guided_steps": [
            {
                "step": 1,
                "tab": "network",
                "title_es": "Explora la red y sus módulos funcionales",
                "title_en": "Explore the network and its functional modules",
                "hint_es": "Haz clic en TP53 (nodo más grande) y pulsa 'Explícame este gráfico' en el Tutor IA.",
                "hint_en": "Click TP53 (largest node) and press 'Explain this chart' in the AI Tutor.",
            },
            {
                "step": 2,
                "tab": "topology",
                "title_es": "Distingue Hubs vs. Bottlenecks",
                "title_en": "Distinguish Hubs vs. Bottlenecks",
                "hint_es": "Observa en el cuadrante superior derecho qué proteínas conectan el sensor de daño (ATM/BRCA1) con la apoptosis (BAX/CASP3).",
                "hint_en": "Check the upper-right quadrant to see which proteins bridge DNA damage sensing (ATM/BRCA1) to apoptosis (BAX/CASP3).",
            },
            {
                "step": 3,
                "tab": "knockout",
                "title_es": "Simula un Knockout In Silico de TP53",
                "title_en": "Simulate an In Silico TP53 Knockout",
                "hint_es": "Elimina TP53 y compara la caída de eficiencia global frente a eliminar una proteína periférica como PMAIP1.",
                "hint_en": "Remove TP53 and compare the global efficiency drop against removing a peripheral node like PMAIP1.",
            },
        ],
        "node_meta": {
            "TP53": {"label": "TP53", "uniprot": "P04637", "family": "Transcription Factor", "description_es": "Guardián del genoma; integra señales de estrés celular para inducir arresto del ciclo celular o apoptosis.", "description_en": "Guardian of the genome; integrates cellular stress signals to trigger cell-cycle arrest or apoptosis."},
            "MDM2": {"label": "MDM2", "uniprot": "Q00987", "family": "E3 Ubiquitin Ligase", "description_es": "Regulador negativo principal de TP53 que marca a p53 para degradación proteasomal.", "description_en": "Primary negative regulator of TP53 targeting p53 for proteasomal degradation."},
            "ATM": {"label": "ATM", "uniprot": "Q13315", "family": "PIKK Kinase", "description_es": "Quinasa sensora de roturas de doble cadena en el ADN que activa CHEK2 y TP53.", "description_en": "DNA double-strand break sensor kinase that phosphorylates and activates CHEK2 and TP53."},
            "CHEK2": {"label": "CHEK2", "uniprot": "O96017", "family": "Checkpoint Kinase", "description_es": "Quinasa efectora de punto de control que estabiliza a TP53 tras daño genómico.", "description_en": "Checkpoint effector kinase that stabilizes TP53 following genomic damage."},
            "BRCA1": {"label": "BRCA1", "uniprot": "P38398", "family": "DNA Repair", "description_es": "Supresor tumoral esencial para la reparación del ADN por recombinación homóloga.", "description_en": "Tumor suppressor essential for homologous recombination DNA repair."},
            "CDKN1A": {"label": "CDKN1A", "uniprot": "P38936", "family": "CDK Inhibitor (p21)", "description_es": "Inhibidor p21 inducido por p53 que bloquea complejos CDK2 para detener el ciclo celular.", "description_en": "p53-induced p21 inhibitor that blocks CDK2 complexes to halt cell cycle progression."},
            "CDK2": {"label": "CDK2", "uniprot": "P24941", "family": "Cyclin-Dependent Kinase", "description_es": "Quinasa clave para la transición G1/S que fosforila a RB1.", "description_en": "Key kinase driving the G1/S transition by phosphorylating RB1."},
            "RB1": {"label": "RB1", "uniprot": "P06400", "family": "Tumor Suppressor", "description_es": "Retinoblastoma 1; controla el punto de restricción G1 inhibiendo factores E2F.", "description_en": "Retinoblastoma 1; controls the G1 restriction point by repressing E2F transcription factors."},
            "EP300": {"label": "EP300", "uniprot": "Q09472", "family": "Acetyltransferase", "description_es": "Coactivador transcripcional que acetila y potencia la actividad de TP53.", "description_en": "Transcriptional coactivator that acetylates and boosts TP53 activity."},
            "SIRT1": {"label": "SIRT1", "uniprot": "Q96EB6", "family": "Deacetylase", "description_es": "Desacetilasa dependiente de NAD+ que modula negativamente la actividad de TP53.", "description_en": "NAD+-dependent deacetylase that negatively modulates TP53 activity."},
            "BAX": {"label": "BAX", "uniprot": "Q07812", "family": "Pro-apoptotic BCL2", "description_es": "Proteína pro-apoptótica que permeabiliza la membrana mitocondrial liberando citocromo c.", "description_en": "Pro-apoptotic effector that permeabilizes the outer mitochondrial membrane to release cytochrome c."},
            "BCL2": {"label": "BCL2", "uniprot": "P10415", "family": "Anti-apoptotic BCL2", "description_es": "Inhibidor de la apoptosis que secuestra a BAX y previene la salida de citocromo c.", "description_en": "Apoptosis inhibitor that sequesters BAX and prevents mitochondrial cytochrome c release."},
            "BBC3": {"label": "BBC3", "uniprot": "Q9BXH1", "family": "BH3-only (PUMA)", "description_es": "PUMA; mediador pro-apoptótico activado por TP53 que neutraliza a BCL2.", "description_en": "PUMA; p53-induced pro-apoptotic mediator that neutralizes BCL2."},
            "PMAIP1": {"label": "PMAIP1", "uniprot": "Q13794", "family": "BH3-only (NOXA)", "description_es": "NOXA; sensibilizador pro-apoptótico inducible por daño al ADN.", "description_en": "NOXA; DNA-damage-inducible pro-apoptotic sensitizer."},
            "CYCS": {"label": "CYCS", "uniprot": "P99999", "family": "Mitochondrial Electron Carrier", "description_es": "Citocromo c; al liberarse al citosol ensambla el apoptosoma junto a APAF1.", "description_en": "Cytochrome c; upon cytosolic release, assembles the apoptosome with APAF1."},
            "APAF1": {"label": "APAF1", "uniprot": "O14727", "family": "Apoptosome Scaffold", "description_es": "Factor activador de proteasas apoptóticas que recluta y activa a CASP9.", "description_en": "Apoptotic protease activating factor that recruits and activates CASP9."},
            "CASP9": {"label": "CASP9", "uniprot": "P55211", "family": "Initiator Caspase", "description_es": "Caspasa iniciadora activada por el apoptosoma que escinde a CASP3.", "description_en": "Initiator caspase activated by the apoptosome to cleave and activate CASP3."},
            "CASP3": {"label": "CASP3", "uniprot": "P42574", "family": "Executioner Caspase", "description_es": "Caspasa ejecutora central responsable de la proteólisis apoptótica.", "description_en": "Central executioner caspase driving apoptotic proteolysis."},
        },
        "edges": [
            {"source": "TP53", "target": "MDM2", "score": 0.999, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.99}},
            {"source": "TP53", "target": "ATM", "score": 0.995, "evidence": {"experimental": 0.94, "database": 0.90, "textmining": 0.97}},
            {"source": "TP53", "target": "CHEK2", "score": 0.988, "evidence": {"experimental": 0.92, "database": 0.90, "textmining": 0.95}},
            {"source": "TP53", "target": "BRCA1", "score": 0.972, "evidence": {"experimental": 0.88, "database": 0.85, "textmining": 0.92}},
            {"source": "TP53", "target": "CDKN1A", "score": 0.998, "evidence": {"experimental": 0.96, "database": 0.95, "coexpression": 0.82}},
            {"source": "TP53", "target": "EP300", "score": 0.991, "evidence": {"experimental": 0.95, "database": 0.90, "textmining": 0.94}},
            {"source": "TP53", "target": "SIRT1", "score": 0.968, "evidence": {"experimental": 0.91, "database": 0.80, "textmining": 0.93}},
            {"source": "TP53", "target": "BAX", "score": 0.984, "evidence": {"experimental": 0.85, "database": 0.90, "coexpression": 0.74}},
            {"source": "TP53", "target": "BBC3", "score": 0.978, "evidence": {"experimental": 0.82, "database": 0.90, "textmining": 0.95}},
            {"source": "TP53", "target": "PMAIP1", "score": 0.941, "evidence": {"experimental": 0.76, "database": 0.85, "textmining": 0.88}},
            {"source": "TP53", "target": "BCL2", "score": 0.965, "evidence": {"experimental": 0.89, "database": 0.80, "textmining": 0.92}},
            {"source": "ATM", "target": "CHEK2", "score": 0.996, "evidence": {"experimental": 0.96, "database": 0.95, "textmining": 0.94}},
            {"source": "ATM", "target": "BRCA1", "score": 0.994, "evidence": {"experimental": 0.95, "database": 0.90, "textmining": 0.93}},
            {"source": "ATM", "target": "MDM2", "score": 0.935, "evidence": {"experimental": 0.86, "database": 0.80, "textmining": 0.82}},
            {"source": "CHEK2", "target": "BRCA1", "score": 0.979, "evidence": {"experimental": 0.91, "database": 0.85, "textmining": 0.87}},
            {"source": "MDM2", "target": "EP300", "score": 0.912, "evidence": {"experimental": 0.84, "database": 0.75, "textmining": 0.80}},
            {"source": "MDM2", "target": "RB1", "score": 0.885, "evidence": {"experimental": 0.82, "database": 0.70, "textmining": 0.78}},
            {"source": "CDKN1A", "target": "CDK2", "score": 0.997, "evidence": {"experimental": 0.98, "database": 0.95, "coexpression": 0.65}},
            {"source": "CDK2", "target": "RB1", "score": 0.992, "evidence": {"experimental": 0.95, "database": 0.92, "textmining": 0.90}},
            {"source": "CDKN1A", "target": "RB1", "score": 0.874, "evidence": {"experimental": 0.72, "database": 0.80, "textmining": 0.81}},
            {"source": "EP300", "target": "SIRT1", "score": 0.862, "evidence": {"experimental": 0.78, "database": 0.65, "textmining": 0.75}},
            {"source": "BAX", "target": "BCL2", "score": 0.996, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.96}},
            {"source": "BBC3", "target": "BCL2", "score": 0.981, "evidence": {"experimental": 0.94, "database": 0.90, "textmining": 0.88}},
            {"source": "BBC3", "target": "BAX", "score": 0.945, "evidence": {"experimental": 0.86, "database": 0.85, "textmining": 0.83}},
            {"source": "PMAIP1", "target": "BCL2", "score": 0.892, "evidence": {"experimental": 0.81, "database": 0.78, "textmining": 0.75}},
            {"source": "BAX", "target": "CYCS", "score": 0.952, "evidence": {"experimental": 0.83, "database": 0.88, "textmining": 0.91}},
            {"source": "BCL2", "target": "CYCS", "score": 0.918, "evidence": {"experimental": 0.79, "database": 0.82, "textmining": 0.85}},
            {"source": "CYCS", "target": "APAF1", "score": 0.995, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.94}},
            {"source": "APAF1", "target": "CASP9", "score": 0.997, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.95}},
            {"source": "CASP9", "target": "CASP3", "score": 0.996, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.96}},
            {"source": "BCL2", "target": "CASP3", "score": 0.825, "evidence": {"experimental": 0.68, "database": 0.72, "textmining": 0.84}},
            {"source": "MDM2", "target": "CDKN1A", "score": 0.764, "evidence": {"experimental": 0.65, "database": 0.55, "coexpression": 0.62}},
        ],
        "enrichment": [
            {"category": "KEGG", "term_id": "hsa04115", "description_en": "p53 signaling pathway", "description_es": "Vía de señalización de p53", "fdr": 1.2e-18, "p_value": 1.0e-20, "gene_count": 11, "background_count": 73, "genes": ["TP53", "MDM2", "ATM", "CHEK2", "CDKN1A", "CDK2", "BAX", "BBC3", "PMAIP1", "APAF1", "CASP9", "CASP3"]},
            {"category": "GO:BP", "term_id": "GO:0006977", "description_en": "DNA damage response, signal transduction by p53", "description_es": "Respuesta al daño del ADN mediada por p53", "fdr": 3.8e-16, "p_value": 2.4e-18, "gene_count": 10, "background_count": 98, "genes": ["TP53", "ATM", "CHEK2", "BRCA1", "CDKN1A", "MDM2", "BBC3", "PMAIP1", "EP300", "SIRT1"]},
            {"category": "GO:BP", "term_id": "GO:0097193", "description_en": "Intrinsic apoptotic signaling pathway", "description_es": "Vía intrínseca de señalización apoptótica", "fdr": 9.4e-15, "p_value": 7.1e-17, "gene_count": 9, "background_count": 164, "genes": ["TP53", "BAX", "BCL2", "BBC3", "PMAIP1", "CYCS", "APAF1", "CASP9", "CASP3"]},
            {"category": "Reactome", "term_id": "HSA-3700989", "description_en": "Transcriptional Regulation by TP53", "description_es": "Regulación transcripcional por TP53", "fdr": 4.2e-14, "p_value": 3.5e-16, "gene_count": 12, "background_count": 359, "genes": ["TP53", "MDM2", "ATM", "CHEK2", "BRCA1", "CDKN1A", "EP300", "SIRT1", "BAX", "BBC3", "PMAIP1", "APAF1"]},
            {"category": "KEGG", "term_id": "hsa04210", "description_en": "Apoptosis", "description_es": "Apoptosis", "fdr": 2.1e-12, "p_value": 1.9e-14, "gene_count": 8, "background_count": 136, "genes": ["TP53", "BAX", "BCL2", "BBC3", "PMAIP1", "CYCS", "APAF1", "CASP9", "CASP3"]},
            {"category": "GO:BP", "term_id": "GO:0007050", "description_en": "Cell cycle arrest", "description_es": "Arresto del ciclo celular", "fdr": 6.5e-08, "p_value": 9.2e-10, "gene_count": 6, "background_count": 172, "genes": ["TP53", "CDKN1A", "RB1", "CDK2", "CHEK2", "BRCA1"]},
            {"category": "GO:MF", "term_id": "GO:0004674", "description_en": "Protein serine/threonine kinase activity", "description_es": "Actividad proteína serina/treonina quinasa", "fdr": 1.8e-04, "p_value": 3.2e-06, "gene_count": 3, "background_count": 410, "genes": ["ATM", "CHEK2", "CDK2"]},
        ],
    },
    "egfr_cancer": {
        "id": "egfr_cancer",
        "title_es": "Señalización EGFR / PI3K-AKT / MAPK en Cáncer",
        "title_en": "EGFR / PI3K-AKT / MAPK Signaling in Cancer",
        "subtitle_es": "Explora rutas paralelas, redundancia y dianas terapéuticas en oncología",
        "subtitle_en": "Explore parallel pathways, redundancy, and oncology drug targets",
        "species": 9606,
        "recommended_tab": "network",
        "guided_steps": [
            {
                "step": 1,
                "tab": "network",
                "title_es": "Identifica los dos ejes oncogénicos",
                "title_en": "Identify the two oncogenic axes",
                "hint_es": "Fíjate cómo EGFR se bifurca hacia el módulo MAPK (KRAS-BRAF-MAPK1) y el módulo PI3K-AKT-MTOR.",
                "hint_en": "Notice how EGFR bifurcates into the MAPK module (KRAS-BRAF-MAPK1) and the PI3K-AKT-MTOR module.",
            },
            {
                "step": 2,
                "tab": "enrichment",
                "title_es": "Interpreta el Dotplot de Enriquecimiento",
                "title_en": "Interpret the Enrichment Dotplot",
                "hint_es": "Compara el tamaño del punto (conteo de genes) y el color (-log10 FDR) para priorizar rutas.",
                "hint_en": "Compare dot size (gene count) and color (-log10 FDR) to prioritize biological pathways.",
            },
            {
                "step": 3,
                "tab": "knockout",
                "title_es": "Prueba bloqueo simple vs. terapia combinada",
                "title_en": "Test single blockade vs. combination therapy",
                "hint_es": "Simula knockout de EGFR solo vs. EGFR + AKT1 para comprender la resistencia por rutas paralelas.",
                "hint_en": "Simulate knockout of EGFR alone vs. EGFR + AKT1 to understand bypass resistance.",
            },
        ],
        "node_meta": {
            "EGFR": {"label": "EGFR", "uniprot": "P00533", "family": "Receptor Tyrosine Kinase", "description_es": "Receptor del factor de crecimiento epidérmico; diana clave en cáncer de pulmón y colon.", "description_en": "Epidermal growth factor receptor; major therapeutic target in lung and colorectal cancer."},
            "ERBB2": {"label": "ERBB2", "uniprot": "P04626", "family": "Receptor Tyrosine Kinase (HER2)", "description_es": "HER2; forma heterodímeros potentes con EGFR amplificando señales mitogénicas.", "description_en": "HER2; forms potent heterodimers with EGFR amplifying mitogenic signaling."},
            "GRB2": {"label": "GRB2", "uniprot": "P62993", "family": "SH2/SH3 Adaptor", "description_es": "Proteína adaptadora puente entre receptores tirosina quinasa y la cascada RAS.", "description_en": "Adaptor protein bridging receptor tyrosine kinases to the RAS signaling cascade."},
            "SOS1": {"label": "SOS1", "uniprot": "Q07889", "family": "GEF Activator", "description_es": "Factor intercambiador de nucleótidos de guanina que activa a KRAS.", "description_en": "Guanine nucleotide exchange factor that activates KRAS."},
            "KRAS": {"label": "KRAS", "uniprot": "P01116", "family": "Small GTPase", "description_es": "Interruptor molecular frecuentemente mutado en cáncer que activa RAF y PI3K.", "description_en": "Frequently mutated molecular switch activating both RAF-MAPK and PI3K pathways."},
            "BRAF": {"label": "BRAF", "uniprot": "P15056", "family": "Ser/Thr Kinase", "description_es": "Quinasa efectora de KRAS que fosforila MAP2K1 (MEK1).", "description_en": "KRAS effector kinase that phosphorylates MAP2K1 (MEK1)."},
            "MAP2K1": {"label": "MAP2K1", "uniprot": "Q02750", "family": "MEK1 Kinase", "description_es": "Quinasa dual que activa específicamente a MAPK1 (ERK2).", "description_en": "Dual-specificity kinase that specifically activates MAPK1 (ERK2)."},
            "MAPK1": {"label": "MAPK1", "uniprot": "P28482", "family": "ERK2 Kinase", "description_es": "Efector terminal de la vía MAPK que promueve proliferación vía MYC y CCND1.", "description_en": "Terminal MAPK effector promoting proliferation via MYC and CCND1."},
            "PIK3CA": {"label": "PIK3CA", "uniprot": "P42336", "family": "Lipid Kinase (PI3K)", "description_es": "Subunidad catalítica de PI3K que genera PIP3 para activar AKT1.", "description_en": "Catalytic subunit of PI3K generating PIP3 to recruit and activate AKT1."},
            "PTEN": {"label": "PTEN", "uniprot": "P60484", "family": "Lipid Phosphatase", "description_es": "Supresor tumoral que antagoniza a PIK3CA desfosforilando PIP3.", "description_en": "Tumor suppressor antagonizing PIK3CA by dephosphorylating PIP3."},
            "AKT1": {"label": "AKT1", "uniprot": "P31749", "family": "Ser/Thr Kinase", "description_es": "Nodo maestro de supervivencia celular, metabolismo y activación de MTOR.", "description_en": "Master signaling node controlling cell survival, metabolism, and MTOR activation."},
            "MTOR": {"label": "MTOR", "uniprot": "P42345", "family": "PIKK Kinase", "description_es": "Regulador central de síntesis proteica, crecimiento celular y angiogénesis.", "description_en": "Central regulator of protein synthesis, cell growth, and angiogenesis."},
            "SRC": {"label": "SRC", "uniprot": "P12931", "family": "Non-receptor Tyrosine Kinase", "description_es": "Proto-oncogén quinasa que coopera con EGFR y STAT3 en invasión tumoral.", "description_en": "Proto-oncogene tyrosine kinase cooperating with EGFR and STAT3 in tumor invasion."},
            "JAK2": {"label": "JAK2", "uniprot": "O60674", "family": "Janus Kinase", "description_es": "Tirosina quinasa asociada a receptores que fosforila y activa a STAT3.", "description_en": "Receptor-associated tyrosine kinase phosphorylating and activating STAT3."},
            "STAT3": {"label": "STAT3", "uniprot": "P40763", "family": "Transcription Factor", "description_es": "Factor de transcripción oncogénico que induce CCND1, MYC y VEGFA.", "description_en": "Oncogenic transcription factor driving CCND1, MYC, and VEGFA expression."},
            "MYC": {"label": "MYC", "uniprot": "P01106", "family": "Transcription Factor", "description_es": "Regulador maestro de la proliferación celular y reprogramación metabólica.", "description_en": "Master transcription factor driving cell proliferation and metabolic reprogramming."},
            "CCND1": {"label": "CCND1", "uniprot": "P24385", "family": "Cyclin D1", "description_es": "Ciclina D1; impulsa la progresión G1/S del ciclo celular.", "description_en": "Cyclin D1; drives G1/S cell cycle progression."},
            "HIF1A": {"label": "HIF1A", "uniprot": "Q16665", "family": "Hypoxia Factor", "description_es": "Factor inducible por hipoxia regulado por MTOR que activa a VEGFA.", "description_en": "Hypoxia-inducible transcription factor regulated by MTOR that activates VEGFA."},
            "VEGFA": {"label": "VEGFA", "uniprot": "P15692", "family": "Growth Factor", "description_es": "Factor de crecimiento endotelial vascular clave para la angiogénesis tumoral.", "description_en": "Vascular endothelial growth factor essential for tumor angiogenesis."},
        },
        "edges": [
            {"source": "EGFR", "target": "ERBB2", "score": 0.998, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.98}},
            {"source": "EGFR", "target": "GRB2", "score": 0.999, "evidence": {"experimental": 0.99, "database": 0.95, "textmining": 0.97}},
            {"source": "EGFR", "target": "SRC", "score": 0.991, "evidence": {"experimental": 0.95, "database": 0.90, "textmining": 0.94}},
            {"source": "EGFR", "target": "PIK3CA", "score": 0.962, "evidence": {"experimental": 0.87, "database": 0.90, "textmining": 0.91}},
            {"source": "EGFR", "target": "STAT3", "score": 0.955, "evidence": {"experimental": 0.88, "database": 0.85, "textmining": 0.92}},
            {"source": "EGFR", "target": "JAK2", "score": 0.892, "evidence": {"experimental": 0.78, "database": 0.80, "textmining": 0.84}},
            {"source": "ERBB2", "target": "GRB2", "score": 0.975, "evidence": {"experimental": 0.92, "database": 0.90, "textmining": 0.88}},
            {"source": "ERBB2", "target": "PIK3CA", "score": 0.958, "evidence": {"experimental": 0.89, "database": 0.90, "textmining": 0.89}},
            {"source": "ERBB2", "target": "SRC", "score": 0.934, "evidence": {"experimental": 0.85, "database": 0.82, "textmining": 0.86}},
            {"source": "GRB2", "target": "SOS1", "score": 0.999, "evidence": {"experimental": 0.99, "database": 0.95, "textmining": 0.96}},
            {"source": "SOS1", "target": "KRAS", "score": 0.996, "evidence": {"experimental": 0.96, "database": 0.95, "textmining": 0.94}},
            {"source": "KRAS", "target": "BRAF", "score": 0.998, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.98}},
            {"source": "KRAS", "target": "PIK3CA", "score": 0.985, "evidence": {"experimental": 0.94, "database": 0.90, "textmining": 0.95}},
            {"source": "BRAF", "target": "MAP2K1", "score": 0.999, "evidence": {"experimental": 0.99, "database": 0.95, "textmining": 0.97}},
            {"source": "MAP2K1", "target": "MAPK1", "score": 0.999, "evidence": {"experimental": 0.99, "database": 0.95, "textmining": 0.98}},
            {"source": "MAPK1", "target": "MYC", "score": 0.971, "evidence": {"experimental": 0.91, "database": 0.85, "textmining": 0.93}},
            {"source": "MAPK1", "target": "CCND1", "score": 0.918, "evidence": {"experimental": 0.78, "database": 0.82, "textmining": 0.89}},
            {"source": "MAPK1", "target": "STAT3", "score": 0.884, "evidence": {"experimental": 0.79, "database": 0.75, "textmining": 0.85}},
            {"source": "PIK3CA", "target": "PTEN", "score": 0.991, "evidence": {"experimental": 0.92, "database": 0.95, "textmining": 0.96}},
            {"source": "PIK3CA", "target": "AKT1", "score": 0.995, "evidence": {"experimental": 0.95, "database": 0.95, "textmining": 0.97}},
            {"source": "PTEN", "target": "AKT1", "score": 0.989, "evidence": {"experimental": 0.91, "database": 0.95, "textmining": 0.96}},
            {"source": "AKT1", "target": "MTOR", "score": 0.998, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.98}},
            {"source": "AKT1", "target": "CCND1", "score": 0.902, "evidence": {"experimental": 0.77, "database": 0.80, "textmining": 0.87}},
            {"source": "AKT1", "target": "SRC", "score": 0.865, "evidence": {"experimental": 0.78, "database": 0.72, "textmining": 0.81}},
            {"source": "MTOR", "target": "HIF1A", "score": 0.954, "evidence": {"experimental": 0.86, "database": 0.88, "textmining": 0.92}},
            {"source": "HIF1A", "target": "VEGFA", "score": 0.996, "evidence": {"experimental": 0.94, "database": 0.95, "coexpression": 0.81}},
            {"source": "SRC", "target": "STAT3", "score": 0.978, "evidence": {"experimental": 0.93, "database": 0.90, "textmining": 0.91}},
            {"source": "JAK2", "target": "STAT3", "score": 0.997, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.96}},
            {"source": "STAT3", "target": "MYC", "score": 0.942, "evidence": {"experimental": 0.85, "database": 0.84, "textmining": 0.90}},
            {"source": "STAT3", "target": "CCND1", "score": 0.938, "evidence": {"experimental": 0.83, "database": 0.85, "textmining": 0.91}},
            {"source": "STAT3", "target": "VEGFA", "score": 0.949, "evidence": {"experimental": 0.84, "database": 0.85, "textmining": 0.92}},
            {"source": "MYC", "target": "CCND1", "score": 0.924, "evidence": {"experimental": 0.81, "database": 0.80, "coexpression": 0.74}},
        ],
        "enrichment": [
            {"category": "KEGG", "term_id": "hsa01521", "description_en": "EGFR tyrosine kinase inhibitor resistance", "description_es": "Resistencia a inhibidores tirosina quinasa de EGFR", "fdr": 2.1e-24, "p_value": 1.1e-26, "gene_count": 15, "background_count": 79, "genes": ["EGFR", "ERBB2", "GRB2", "SOS1", "KRAS", "BRAF", "MAP2K1", "MAPK1", "PIK3CA", "PTEN", "AKT1", "MTOR", "SRC", "JAK2", "STAT3"]},
            {"category": "KEGG", "term_id": "hsa04012", "description_en": "ErbB signaling pathway", "description_es": "Vía de señalización ErbB", "fdr": 4.8e-20, "p_value": 2.9e-22, "gene_count": 13, "background_count": 85, "genes": ["EGFR", "ERBB2", "GRB2", "SOS1", "KRAS", "BRAF", "MAP2K1", "MAPK1", "PIK3CA", "AKT1", "MTOR", "SRC", "MYC"]},
            {"category": "KEGG", "term_id": "hsa04151", "description_en": "PI3K-Akt signaling pathway", "description_es": "Vía de señalización PI3K-Akt", "fdr": 1.5e-14, "p_value": 1.4e-16, "gene_count": 12, "background_count": 354, "genes": ["EGFR", "ERBB2", "KRAS", "PIK3CA", "PTEN", "AKT1", "MTOR", "JAK2", "MYC", "CCND1", "VEGFA", "MAPK1"]},
            {"category": "GO:BP", "term_id": "GO:0007173", "description_en": "Epidermal growth factor receptor signaling pathway", "description_es": "Vía de señalización del receptor EGF", "fdr": 5.3e-13, "p_value": 4.9e-15, "gene_count": 9, "background_count": 72, "genes": ["EGFR", "ERBB2", "GRB2", "SOS1", "KRAS", "PIK3CA", "SRC", "AKT1", "MAPK1"]},
            {"category": "Reactome", "term_id": "HSA-177929", "description_en": "Signaling by EGFR", "description_es": "Señalización mediada por EGFR", "fdr": 8.6e-12, "p_value": 9.1e-14, "gene_count": 10, "background_count": 118, "genes": ["EGFR", "ERBB2", "GRB2", "SOS1", "KRAS", "BRAF", "MAP2K1", "MAPK1", "PIK3CA", "SRC"]},
            {"category": "GO:BP", "term_id": "GO:0001525", "description_en": "Angiogenesis", "description_es": "Angiogénesis", "fdr": 3.2e-06, "p_value": 6.4e-08, "gene_count": 5, "background_count": 312, "genes": ["VEGFA", "HIF1A", "STAT3", "AKT1", "MTOR"]},
        ],
    },
    "pd1_pdl1_immune": {
        "id": "pd1_pdl1_immune",
        "title_es": "Checkpoints Inmunes PD-1 / PD-L1 (Red + Interfaz 3D)",
        "title_en": "PD-1 / PD-L1 Immune Checkpoints (Network + 3D Interface)",
        "subtitle_es": "Combina red inmunológica PPI con análisis atómico 3D de la interfaz proteína-proteína",
        "subtitle_en": "Combines PPI immune network with 3D atomic protein-protein interface analysis",
        "species": 9606,
        "recommended_tab": "structure3d",
        "pdb_demo": {
            "pdb_id": "DEMO_4ZQK",
            "title_es": "Complejo de Interfaz PD-1 (Cadena A) / PD-L1 (Cadena B) — Modelo Curado",
            "title_en": "PD-1 (Chain A) / PD-L1 (Chain B) Interface Complex — Curated Model",
            "chain_a": "A",
            "chain_b": "B",
            "pdb_text": DEMO_PD1_PDL1_PDB,
        },
        "guided_steps": [
            {
                "step": 1,
                "tab": "structure3d",
                "title_es": "Inspecciona la interfaz 3D PD-1 / PD-L1",
                "title_en": "Inspect the 3D PD-1 / PD-L1 interface",
                "hint_es": "Observa los puentes salinos (rojo), enlaces de hidrógeno (cian) y apilamiento pi (violeta) entre Cadena A y Cadena B.",
                "hint_en": "Inspect salt bridges (red), hydrogen bonds (cyan), and pi-stacking (violet) between Chain A and Chain B.",
            },
            {
                "step": 2,
                "tab": "structure3d",
                "title_es": "Identifica los residuos Hotspot",
                "title_en": "Identify Hotspot residues",
                "hint_es": "Haz clic en un contacto del Mapa de Contactos 2D o en un hotspot para que el Tutor IA explique su relevancia farmacológica.",
                "hint_en": "Click a contact in the 2D Contact Map or a hotspot residue so the AI Tutor explains its drug-targeting relevance.",
            },
            {
                "step": 3,
                "tab": "network",
                "title_es": "Conecta la interfaz 3D con la red inmune",
                "title_en": "Connect the 3D interface to the immune network",
                "hint_es": "Cambia a la pestaña de Red PPI para ver cómo PDCD1 (PD-1) recluta a PTPN11 (SHP2) e inhibe la cascada LCK/ZAP70.",
                "hint_en": "Switch to the PPI Network tab to see how PDCD1 (PD-1) recruits PTPN11 (SHP2) to suppress LCK/ZAP70 signaling.",
            },
        ],
        "node_meta": {
            "PDCD1": {"label": "PDCD1 (PD-1)", "uniprot": "Q15116", "family": "Immune Checkpoint Receptor", "description_es": "Receptor inhibidor PD-1 en linfocitos T; al unirse a PD-L1 frena la respuesta antitumoral.", "description_en": "Inhibitory T-cell receptor PD-1; binding PD-L1 suppresses antitumor T-cell activation."},
            "CD274": {"label": "CD274 (PD-L1)", "uniprot": "Q9NZQ7", "family": "Immune Checkpoint Ligand", "description_es": "Ligando PD-L1 expresado en células tumorales e inmunes que activa a PD-1.", "description_en": "PD-L1 ligand expressed on tumor and immune cells that engages PD-1."},
            "PDCD1LG2": {"label": "PDCD1LG2 (PD-L2)", "uniprot": "Q9BQ51", "family": "Immune Checkpoint Ligand", "description_es": "Segundo ligando de PD-1 implicado en tolerancia inmunológica.", "description_en": "Second ligand for PD-1 involved in immune tolerance."},
            "PTPN11": {"label": "PTPN11 (SHP2)", "uniprot": "Q06124", "family": "Tyrosine Phosphatase", "description_es": "Fosfatasa SHP2 reclutada por PD-1 que desfosforila a CD28 y ZAP70.", "description_en": "SHP2 phosphatase recruited by PD-1 to dephosphorylate CD28 and ZAP70."},
            "CTLA4": {"label": "CTLA4", "uniprot": "P16410", "family": "Immune Checkpoint Receptor", "description_es": "Receptor inhibidor que compite con CD28 por CD80 y CD86.", "description_en": "Inhibitory checkpoint receptor competing with CD28 for CD80 and CD86."},
            "CD28": {"label": "CD28", "uniprot": "P10747", "family": "Costimulatory Receptor", "description_es": "Receptor coestimulador esencial para la activación completa de linfocitos T.", "description_en": "Costimulatory receptor essential for full T-cell activation."},
            "CD80": {"label": "CD80", "uniprot": "P33681", "family": "B7 Ligand", "description_es": "Ligando coestimulador en células presentadoras de antígeno que interactúa con CD28, CTLA4 y PD-L1.", "description_en": "Costimulatory ligand on APCs binding CD28, CTLA4, and PD-L1."},
            "CD86": {"label": "CD86", "uniprot": "P42081", "family": "B7 Ligand", "description_es": "Ligando B7-2 que regula la coestimulación T a través de CD28 y CTLA4.", "description_en": "B7-2 ligand regulating T-cell costimulation via CD28 and CTLA4."},
            "LCK": {"label": "LCK", "uniprot": "P06239", "family": "Src Family Kinase", "description_es": "Tirosina quinasa iniciadora de la señalización del receptor de células T (TCR).", "description_en": "Initiator tyrosine kinase of T-cell receptor (TCR) signaling."},
            "ZAP70": {"label": "ZAP70", "uniprot": "P43403", "family": "Syk Family Kinase", "description_es": "Quinasa crítica aguas abajo del TCR fosforilada por LCK.", "description_en": "Critical TCR downstream kinase phosphorylated by LCK."},
            "CD3E": {"label": "CD3E", "uniprot": "P07766", "family": "TCR Complex Subunit", "description_es": "Subunidad épsilon del complejo CD3/TCR que transduce la señal antigénica.", "description_en": "Epsilon subunit of the CD3/TCR complex transducing antigen recognition."},
            "IFNG": {"label": "IFNG", "uniprot": "P01579", "family": "Cytokine", "description_es": "Interferón gamma; induce la expresión de PD-L1 mediante JAK1/STAT1.", "description_en": "Interferon-gamma; induces PD-L1 expression via the JAK1/STAT1 axis."},
            "JAK1": {"label": "JAK1", "uniprot": "P23458", "family": "Janus Kinase", "description_es": "Quinasa activada por IFNG que fosforila a STAT1.", "description_en": "IFNG-activated kinase phosphorylating STAT1."},
            "STAT1": {"label": "STAT1", "uniprot": "P42224", "family": "Transcription Factor", "description_es": "Factor de transcripción que activa la transcripción de CD274 (PD-L1).", "description_en": "Transcription factor activating transcription of CD274 (PD-L1)."},
        },
        "edges": [
            {"source": "PDCD1", "target": "CD274", "score": 0.999, "evidence": {"experimental": 0.99, "database": 0.95, "textmining": 0.99}},
            {"source": "PDCD1", "target": "PDCD1LG2", "score": 0.991, "evidence": {"experimental": 0.95, "database": 0.95, "textmining": 0.94}},
            {"source": "PDCD1", "target": "PTPN11", "score": 0.986, "evidence": {"experimental": 0.94, "database": 0.90, "textmining": 0.93}},
            {"source": "PDCD1", "target": "LCK", "score": 0.892, "evidence": {"experimental": 0.82, "database": 0.80, "textmining": 0.84}},
            {"source": "CD274", "target": "CD80", "score": 0.964, "evidence": {"experimental": 0.91, "database": 0.88, "textmining": 0.90}},
            {"source": "CD274", "target": "STAT1", "score": 0.915, "evidence": {"experimental": 0.78, "database": 0.82, "coexpression": 0.84}},
            {"source": "PTPN11", "target": "CD28", "score": 0.948, "evidence": {"experimental": 0.88, "database": 0.85, "textmining": 0.89}},
            {"source": "PTPN11", "target": "ZAP70", "score": 0.932, "evidence": {"experimental": 0.85, "database": 0.82, "textmining": 0.86}},
            {"source": "CTLA4", "target": "CD80", "score": 0.998, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.97}},
            {"source": "CTLA4", "target": "CD86", "score": 0.997, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.96}},
            {"source": "CD28", "target": "CD80", "score": 0.998, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.97}},
            {"source": "CD28", "target": "CD86", "score": 0.996, "evidence": {"experimental": 0.97, "database": 0.95, "textmining": 0.96}},
            {"source": "CD28", "target": "LCK", "score": 0.962, "evidence": {"experimental": 0.91, "database": 0.88, "textmining": 0.89}},
            {"source": "LCK", "target": "ZAP70", "score": 0.997, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.96}},
            {"source": "LCK", "target": "CD3E", "score": 0.989, "evidence": {"experimental": 0.95, "database": 0.92, "textmining": 0.91}},
            {"source": "ZAP70", "target": "CD3E", "score": 0.992, "evidence": {"experimental": 0.96, "database": 0.95, "textmining": 0.93}},
            {"source": "IFNG", "target": "JAK1", "score": 0.978, "evidence": {"experimental": 0.91, "database": 0.95, "textmining": 0.92}},
            {"source": "JAK1", "target": "STAT1", "score": 0.998, "evidence": {"experimental": 0.98, "database": 0.95, "textmining": 0.97}},
            {"source": "IFNG", "target": "STAT1", "score": 0.969, "evidence": {"experimental": 0.89, "database": 0.92, "textmining": 0.95}},
            {"source": "IFNG", "target": "CD274", "score": 0.934, "evidence": {"experimental": 0.81, "database": 0.80, "coexpression": 0.86}},
        ],
        "enrichment": [
            {"category": "KEGG", "term_id": "hsa05235", "description_en": "PD-L1 expression and PD-1 checkpoint pathway in cancer", "description_es": "Expresión de PD-L1 y vía de checkpoint PD-1 en cáncer", "fdr": 4.1e-18, "p_value": 2.1e-20, "gene_count": 10, "background_count": 89, "genes": ["PDCD1", "CD274", "PTPN11", "CD28", "LCK", "ZAP70", "CD3E", "IFNG", "JAK1", "STAT1"]},
            {"category": "Reactome", "term_id": "HSA-389948", "description_en": "PD-1 signaling", "description_es": "Señalización de PD-1", "fdr": 1.2e-13, "p_value": 8.0e-16, "gene_count": 7, "background_count": 23, "genes": ["PDCD1", "CD274", "PDCD1LG2", "PTPN11", "LCK", "ZAP70", "CD3E"]},
            {"category": "GO:BP", "term_id": "GO:0042110", "description_en": "T cell activation", "description_es": "Activación de linfocitos T", "fdr": 3.5e-12, "p_value": 2.9e-14, "gene_count": 10, "background_count": 486, "genes": ["PDCD1", "CD274", "CTLA4", "CD28", "CD80", "CD86", "LCK", "ZAP70", "CD3E", "IFNG"]},
            {"category": "KEGG", "term_id": "hsa04660", "description_en": "T cell receptor signaling pathway", "description_es": "Vía de señalización del receptor de células T", "fdr": 7.8e-09, "p_value": 1.2e-10, "gene_count": 6, "background_count": 104, "genes": ["PDCD1", "CTLA4", "CD28", "LCK", "ZAP70", "CD3E"]},
        ],
    },
}


def list_tutorials() -> List[Dict[str, Any]]:
    """Return lightweight metadata list of available curated tutorials."""
    return [
        {
            "id": t["id"],
            "title_es": t["title_es"],
            "title_en": t["title_en"],
            "subtitle_es": t["subtitle_es"],
            "subtitle_en": t["subtitle_en"],
            "node_count": len(t["node_meta"]),
            "edge_count": len(t["edges"]),
            "has_3d_demo": "pdb_demo" in t,
            "recommended_tab": t.get("recommended_tab", "network"),
            "guided_steps": t.get("guided_steps", []),
        }
        for t in TUTORIAL_DATASETS.values()
    ]


def get_tutorial(tutorial_id: str) -> Dict[str, Any]:
    if tutorial_id not in TUTORIAL_DATASETS:
        raise KeyError(f"Unknown tutorial dataset: {tutorial_id}")
    return TUTORIAL_DATASETS[tutorial_id]
