"""Rich bilingual (ES/EN) heuristic bioinformatics tutor that works 100% offline without an API key."""

from __future__ import annotations

from typing import Any, Dict, List

from app.tutor.action_executor import extract_actions_from_message
from app.tutor.context_builder import suggested_quick_prompts


class RuleTutor:
    """Context-aware pedagogical bioinformatics tutor grounded in live graph & 3D metrics."""

    def explain_current_view(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        lang = ctx["language"]
        level = ctx["level"]
        tab = ctx["active_tab"]

        if tab == "network":
            text = self._explain_network(ctx, lang, level)
        elif tab == "topology":
            text = self._explain_topology(ctx, lang, level)
        elif tab == "enrichment":
            text = self._explain_enrichment(ctx, lang, level)
        elif tab == "knockout":
            text = self._explain_knockout(ctx, lang, level)
        elif tab == "structure3d":
            text = self._explain_structure(ctx, lang, level)
        else:
            text = self._explain_network(ctx, lang, level)

        return {
            "reply": text,
            "provider_used": "heuristic",
            "actions": [],
            "quick_prompts": suggested_quick_prompts(ctx),
        }

    def answer_question(self, message: str, ctx: Dict[str, Any]) -> Dict[str, Any]:
        lang = ctx["language"]
        level = ctx["level"]
        low = message.lower()
        actions = extract_actions_from_message(message, ctx)

        # If user asks to explain the chart/graph directly
        if any(k in low for k in ("explícame", "explicame", "explica este", "explain this", "interpret", "interpreta", "cómo leer", "how to read")):
            if ctx.get("selected_node") and ctx["active_tab"] in ("network", "topology"):
                reply = self._explain_selected_node(ctx, lang, level)
            elif ctx.get("selected_contact") and ctx["active_tab"] == "structure3d":
                reply = self._explain_selected_contact(ctx, lang, level)
            else:
                reply = self.explain_current_view(ctx)["reply"]
        elif any(k in low for k in ("reto", "quiz", "pregúntame", "preguntame", "test me")):
            quiz = self.generate_socratic_quiz(ctx)
            opts_md = "\n".join(f"- **{o['key']}**: {o['text']}" for o in quiz["options"])
            reply = f"### {quiz['title']}\n\n{quiz['question']}\n\n{opts_md}\n\n*{quiz['hint']}*"
        elif any(k in low for k in ("scale-free", "libre de escala", "power law", "ley de potencia")):
            reply = self._explain_scale_free(ctx, lang, level)
        elif any(k in low for k in ("fdr", "p-value", "log10", "enriquec", "enrichment")):
            reply = self._explain_enrichment(ctx, lang, level)
        elif any(k in low for k in ("valid", "experimento", "wet-lab", "assay", "co-ip", "alanina", "alanine", "mutag")):
            reply = self._explain_validation(ctx, lang, level)
        elif any(k in low for k in ("hotspot", "puente salino", "salt bridge", "hidrógeno", "hydrogen", "pi-stacking", "apilamiento")):
            reply = self._explain_structure(ctx, lang, level)
        elif any(k in low for k in ("fármaco", "farmaco", "drug", "diana", "target", "terap")):
            reply = self._explain_drug_targeting(ctx, lang, level)
        elif any(k in low for k in ("siguiente", "next analysis", "qué hago", "que hago", "sugiéreme", "sugiereme", "suggest")):
            reply = self._suggest_next_step(ctx, lang)
        elif ctx.get("selected_node") and any(k in low for k in ("importante", "important", "rol", "role", "por qué", "why")):
            reply = self._explain_selected_node(ctx, lang, level)
        elif actions:
            action_names = ", ".join(a["label"] for a in actions)
            if lang == "es":
                reply = (
                    f"**Acción preparada por el Copiloto:** {action_names}.\n\n"
                    "He aplicado/preparado este cambio sobre tu análisis actual. Observa cómo cambian las conexiones y vuelve a pulsar **Explícame este gráfico** para comparar el antes y el después."
                )
            else:
                reply = (
                    f"**Copilot action ready:** {action_names}.\n\n"
                    "I prepared/applied this transformation on your live analysis. Watch how the structure updates and click **Explain this chart** to interpret what changed."
                )
        else:
            reply = self.explain_current_view(ctx)["reply"]

        if actions and not any(k in low for k in ("acción preparada", "copilot action")):
            if lang == "es":
                reply += "\n\n**Acciones detectadas listas para ejecutar:** " + " · ".join(a["label"] for a in actions)
            else:
                reply += "\n\n**Detected executable actions:** " + " · ".join(a["label"] for a in actions)

        return {
            "reply": reply,
            "provider_used": "heuristic",
            "actions": actions,
            "quick_prompts": suggested_quick_prompts(ctx),
        }

    def generate_socratic_quiz(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        """Create a data-grounded multiple-choice learning challenge from live data."""
        lang = ctx["language"]
        tab = ctx["active_tab"]

        if tab == "structure3d" and ctx.get("structure") and ctx["structure"].get("hotspots"):
            hs = ctx["structure"]["hotspots"]
            top = hs[0]
            others = [h["res_id"] for h in hs[1:4]] or ["A:ALA75", "B:MET125", "A:VAL60"]
            if lang == "es":
                return {
                    "title": "Reto Socrático — Interfaz 3D",
                    "question": f"Según el puntaje energético de contactos en esta interfaz, ¿qué residuo actúa como principal **Hotspot** (mayor contribución a la estabilidad del complejo)?",
                    "options": [
                        {"key": "A", "text": top["res_id"], "correct": True},
                        {"key": "B", "text": others[0], "correct": False},
                        {"key": "C", "text": others[-1], "correct": False},
                    ],
                    "correct_key": "A",
                    "hint": "Pista: revisa el ranking de Hotspots (combina número de contactos y fuerza química: puente salino > H-bond / pi-stacking > hidrofóbico).",
                    "explanation": f"{top['res_id']} lidera con un puntaje hotspot de {top['hotspot_score']} ({top['contact_count']} contactos). Mutarlo a alanina suele reducir drásticamente la afinidad de unión.",
                }
            return {
                "title": "Socratic Challenge — 3D Interface",
                "question": "Based on the weighted interface contact score, which residue acts as the primary **Hotspot** stabilizing this protein-protein complex?",
                "options": [
                    {"key": "A", "text": top["res_id"], "correct": True},
                    {"key": "B", "text": others[0], "correct": False},
                    {"key": "C", "text": others[-1], "correct": False},
                ],
                "correct_key": "A",
                "hint": "Hint: check the Hotspot table combining contact count and chemical bond weights (salt bridge > H-bond / pi-stacking > hydrophobic).",
                "explanation": f"{top['res_id']} ranks #1 with a hotspot score of {top['hotspot_score']} ({top['contact_count']} contacts). Mutating it to alanine typically causes a major drop in binding affinity.",
            }

        hubs = ctx.get("top_hubs") or []
        bottlenecks = ctx.get("top_bottlenecks") or []
        if hubs and bottlenecks:
            top_b = bottlenecks[0]
            distractors = [h["id"] for h in hubs if h["id"] != top_b["id"]][:2]
            while len(distractors) < 2:
                distractors.append("Peripheral_Node")
            if lang == "es":
                return {
                    "title": "Reto Socrático — Topología PPI",
                    "question": f"Si quisieras interrumpir el flujo de información entre distintos módulos de esta red, ¿cuál proteína tiene el mayor **Betweenness Centrality** (cuello de botella principal)?",
                    "options": [
                        {"key": "A", "text": distractors[0], "correct": False},
                        {"key": "B", "text": top_b["id"], "correct": True},
                        {"key": "C", "text": distractors[1], "correct": False},
                    ],
                    "correct_key": "B",
                    "hint": "Pista: un Bottleneck no solo tiene muchas conexiones, sino que se ubica en los caminos más cortos entre módulos distintos.",
                    "explanation": f"**{top_b['id']}** posee el mayor Betweenness ({top_b['betweenness']}). Pruébalo en la pestaña **Knockout In Silico** para comprobar cuánto cae la eficiencia global de la red.",
                }
            return {
                "title": "Socratic Challenge — PPI Topology",
                "question": "If you wanted to disrupt signal flow between different functional modules in this network, which protein has the highest **Betweenness Centrality** (main bottleneck)?",
                "options": [
                    {"key": "A", "text": distractors[0], "correct": False},
                    {"key": "B", "text": top_b["id"], "correct": True},
                    {"key": "C", "text": distractors[1], "correct": False},
                ],
                "correct_key": "B",
                "hint": "Hint: a Bottleneck sits on the shortest paths bridging separate modules, not merely having local neighbors.",
                "explanation": f"**{top_b['id']}** has the highest Betweenness ({top_b['betweenness']}). Try removing it in the **In Silico Knockout** tab to see the drop in global efficiency.",
            }

        if lang == "es":
            return {
                "title": "Reto Rápido",
                "question": "¿Qué mide el coeficiente de agrupamiento (Clustering Coefficient) en una red PPI?",
                "options": [
                    {"key": "A", "text": "La tendencia de los vecinos de una proteína a interactuar también entre sí (formando complejos).", "correct": True},
                    {"key": "B", "text": "La masa molecular en kDa de la proteína.", "correct": False},
                ],
                "correct_key": "A",
                "hint": "Piensa en triángulos cerrados dentro de la red.",
                "explanation": "Un clustering alto indica que la proteína y sus vecinos forman un complejo proteico cohesionado o módulo funcional.",
            }
        return {
            "title": "Quick Quiz",
            "question": "What does the Clustering Coefficient measure in a PPI network?",
            "options": [
                {"key": "A", "text": "How strongly a protein's neighbors also interact with each other (protein complexes).", "correct": True},
                {"key": "B", "text": "The molecular weight of the protein in kDa.", "correct": False},
            ],
            "correct_key": "A",
            "hint": "Think about closed triangles in the graph.",
            "explanation": "High clustering reveals tightly interconnected protein complexes or cooperative functional modules.",
        }

    def _explain_network(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        if ctx.get("selected_node"):
            return self._explain_selected_node(ctx, lang, level)

        s = ctx["network_stats"]
        n = s.get("node_count", 0)
        m = s.get("edge_count", 0)
        comms = ctx.get("communities") or []
        hubs = ctx.get("top_hubs") or []
        hub_names = ", ".join(f"**{h['id']}** (grado {h['degree']})" if lang == "es" else f"**{h['id']}** (deg {h['degree']})" for h in hubs[:3])

        if lang == "es":
            intro = {
                "student": f"### Lectura guiada de tu Red PPI\nEstás viendo un mapa de **{n} proteínas** (círculos/nodos) conectadas por **{m} interacciones** (líneas/aristas). Piensa en esto como el mapa de metro de la célula: los círculos más grandes son estaciones centrales (**Hubs**) y cada color agrupa proteínas que trabajan en el mismo equipo (**módulo funcional**, detectamos **{len(comms)}**).",
                "intermediate": f"### Interpretación de la Red PPI\nLa red contiene **{n} nodos** y **{m} aristas** (densidad `{s.get('density', 0)}`, grado medio `{s.get('avg_degree', 0)}`, modularidad `{s.get('modularity', 0)}`), organizados en **{len(comms)} módulos funcionales** coloreados por comunidad.",
                "researcher": f"### Perfil Topológico de la Red PPI\nGrafo de **{n} nodos / {m} aristas** (`density={s.get('density', 0)}`, `avg_clustering={s.get('avg_clustering', 0)}`, `modularity={s.get('modularity', 0)}`, `global_efficiency={s.get('global_efficiency', 0)}`). El grosor de cada arista refleja el *combined score* de confianza y el color de nodo la partición por modularidad.",
            }[level]
            return (
                f"{intro}\n\n"
                f"- **Nodos más conectados (Hubs):** {hub_names or 'N/A'}.\n"
                f"- **Cohesión local:** El *clustering* promedio (`{s.get('avg_clustering', 0)}`) indica qué tanto forman complejos proteicos cerrados.\n"
                f"- **Siguiente paso sugerido:** Haz clic sobre **{hubs[0]['id'] if hubs else 'un nodo'}** para inspeccionar su función o pasa a **Topología** para ver *Hubs vs. Bottlenecks*."
            )

        intro = {
            "student": f"### Guided Reading of Your PPI Network\nYou are viewing a map of **{n} proteins** (circles/nodes) linked by **{m} interactions** (lines/edges). Think of it as a cellular subway map: bigger circles are central stations (**Hubs**), and each color marks a team of proteins working together (**{len(comms)} functional modules**).",
            "intermediate": f"### PPI Network Interpretation\nThis interactome comprises **{n} nodes** and **{m} edges** (density `{s.get('density', 0)}`, mean degree `{s.get('avg_degree', 0)}`, modularity `{s.get('modularity', 0)}`), partitioned into **{len(comms)} color-coded communities**.",
            "researcher": f"### Topological Summary\nGraph with **{n} nodes / {m} edges** (`density={s.get('density', 0)}`, `avg_clustering={s.get('avg_clustering', 0)}`, `modularity={s.get('modularity', 0)}`, `global_efficiency={s.get('global_efficiency', 0)}`). Edge thickness encodes interaction confidence score; node colors reflect greedy modularity communities.",
        }[level]
        return (
            f"{intro}\n\n"
            f"- **Top connected hubs:** {hub_names or 'N/A'}.\n"
            f"- **Local modularity:** Mean clustering (`{s.get('avg_clustering', 0)}`) quantifies tendency to form multi-protein complexes.\n"
            f"- **Suggested next step:** Click **{hubs[0]['id'] if hubs else 'a node'}** to inspect its biological role or open **Topology** to compare *Hubs vs. Bottlenecks*."
        )

    def _explain_selected_node(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        nd = ctx["selected_node"]
        nid = nd.get("id", "Protein")
        deg = nd.get("degree", 0)
        betw = nd.get("betweenness", 0.0)
        clust = nd.get("clustering", 0.0)
        role = nd.get("role", "peripheral")
        desc = nd.get("description_es") if lang == "es" else nd.get("description_en")
        neighbors = ", ".join((nd.get("neighbors") or [])[:8])

        role_map_es = {
            "hub_bottleneck": "Hub + Bottleneck (maestro integrador y puente crítico)",
            "hub": "Hub (proteína altamente conectada dentro de su módulo)",
            "bottleneck": "Bottleneck (puente estratégico entre módulos)",
            "peripheral": "Nodo periférico / efector especializado",
        }
        role_map_en = {
            "hub_bottleneck": "Hub + Bottleneck (master integrator & critical bridge)",
            "hub": "Hub (highly connected intramodular organizer)",
            "bottleneck": "Bottleneck (strategic bridge between modules)",
            "peripheral": "Peripheral / specialized effector node",
        }

        if lang == "es":
            analogy = ""
            if level == "student":
                analogy = "\n- **Analogía:** *Degree* es cuántos amigos directos tiene la proteína; *Betweenness* mide cuántas conversaciones entre otros grupos tienen que pasar por ella."
            return (
                f"### Proteína seleccionada: {nid}\n"
                f"{desc or 'Proteína de la red analizada.'}\n\n"
                f"- **Rol topológico:** {role_map_es.get(role, role)}\n"
                f"- **Métricas clave:** Grado (*Degree*) = `{deg}`, Intermediación (*Betweenness*) = `{betw}`, Agrupamiento (*Clustering*) = `{clust}`.\n"
                f"- **Vecinos directos:** {neighbors or 'Ninguno'}.{analogy}\n"
                f"- **Prueba ahora:** Escribe *\"Haz knockout de {nid}\"* o *\"Aísla la vecindad de {nid}\"* para analizar su impacto."
            )

        analogy = ""
        if level == "student":
            analogy = "\n- **Analogy:** *Degree* is how many direct partners it has; *Betweenness* measures how many cellular messages must pass through it."
        return (
            f"### Selected Protein: {nid}\n"
            f"{desc or 'Protein within the active interactome.'}\n\n"
            f"- **Topological role:** {role_map_en.get(role, role)}\n"
            f"- **Key metrics:** Degree = `{deg}`, Betweenness = `{betw}`, Clustering = `{clust}`.\n"
            f"- **Direct partners:** {neighbors or 'None'}.{analogy}\n"
            f"- **Try next:** Ask *\"Simulate knockout of {nid}\"* or *\"Isolate {nid} neighborhood\"* to test its structural impact."
        )

    def _explain_topology(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        hubs = ctx.get("top_hubs") or []
        bots = ctx.get("top_bottlenecks") or []
        s = ctx["network_stats"]
        top_h = hubs[0]["id"] if hubs else "N/A"
        top_b = bots[0]["id"] if bots else "N/A"

        if lang == "es":
            return (
                "### Cómo interpretar los Gráficos de Topología\n"
                "1. **Gráfico de dispersión *Degree vs. Betweenness* (arriba):**\n"
                "   - **Cuadrante superior derecho (Hub + Bottleneck):** Proteínas esenciales tanto en conexiones como en comunicación entre vías. Destaca **" + top_b + "**.\n"
                "   - **Cuadrante inferior derecho (Hub puro):** Organizan un solo complejo proteico (ej. **" + top_h + "**).\n"
                "   - **Cuadrante superior izquierdo (Bottleneck puro):** Aunque tienen pocos enlaces, sirven de puente único entre módulos.\n"
                f"2. **Distribución de Grado (abajo):** El ajuste en escala log-log tiene `R² = {s.get('power_law_r2', 0)}`. En biología, muchas proteínas tienen pocos enlaces y muy pocas concentran la mayoría (arquitectura *scale-free*).\n"
                "- **Siguiente paso:** Abre **Knockout In Silico** y elimina **" + top_b + "** para medir la fragilidad de la red."
            )

        return (
            "### How to Read the Topology Charts\n"
            "1. **Degree vs. Betweenness Scatter Plot (top):**\n"
            "   - **Upper-right quadrant (Hub + Bottleneck):** Master nodes controlling both local complexes and inter-module signal flow. Leading node: **" + top_b + "**.\n"
            "   - **Lower-right (Pure Hub):** High local connectivity within one module (e.g., **" + top_h + "**).\n"
            "   - **Upper-left (Pure Bottleneck):** Few edges, yet critical unique bridges between pathways.\n"
            f"2. **Degree Distribution (bottom):** Log-log power-law indicator `R² = {s.get('power_law_r2', 0)}`. Biological networks typically follow a heavy-tailed *scale-free* profile: robust to random failure, vulnerable to targeted hub/bottleneck attacks.\n"
            "- **Next step:** Switch to **In Silico Knockout** and remove **" + top_b + "** to quantify network fragility."
        )

    def _explain_enrichment(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        terms = ctx.get("enrichment_top") or []
        if not terms:
            return (
                "No hay términos de enriquecimiento GO/KEGG cargados para este conjunto (o requiere más proteínas reconocidas en STRING)."
                if lang == "es"
                else "No GO/KEGG enrichment terms are currently loaded for this set (or more recognized gene symbols are needed)."
            )
        t0 = terms[0]
        desc0 = t0.get("description_es") if lang == "es" else t0.get("description_en")
        fdr0 = t0.get("fdr", 0)

        if lang == "es":
            return (
                "### Interpretación del Dotplot de Enriquecimiento (GO / KEGG / Reactome)\n"
                "Este gráfico traduce una lista de proteínas en **procesos biológicos estadísticamente sobrerrepresentados**:\n"
                "- **Eje X (`-log10 FDR`):** Cuanto más a la derecha, menor es la probabilidad de que el hallazgo sea por azar (FDR < 0.05 equivale a `-log10 FDR > 1.3`).\n"
                "- **Tamaño del punto:** Número de proteínas de tu red presentes en esa ruta.\n"
                f"- **Ruta dominante:** **{desc0}** (`{t0.get('category', '')} {t0.get('term_id', '')}`, `{t0.get('gene_count', 0)}` genes, `FDR = {fdr0:.2e}`).\n"
                "- **Consejo metodológico:** Verifica siempre si la ruta está impulsada por un solo módulo de tu grafo o por múltiples módulos cooperativos."
            )

        return (
            "### Interpreting the Functional Enrichment Dotplot (GO / KEGG / Reactome)\n"
            "This plot translates your protein list into **statistically over-represented biological pathways**:\n"
            "- **X-axis (`-log10 FDR`):** Further right means stronger statistical significance after multiple-testing correction (FDR < 0.05 corresponds to `-log10 FDR > 1.3`).\n"
            "- **Dot size:** Number of proteins from your network mapping to that pathway.\n"
            f"- **Top pathway:** **{desc0}** (`{t0.get('category', '')} {t0.get('term_id', '')}`, `{t0.get('gene_count', 0)}` genes, `FDR = {fdr0:.2e}`).\n"
            "- **Methodological tip:** Check whether this pathway is driven by a single tightly clustered community or cross-talk across modules."
        )

    def _explain_knockout(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        ko = ctx.get("knockout")
        if not ko:
            hubs = ctx.get("top_hubs") or []
            rec = hubs[0]["id"] if hubs else "TP53"
            return (
                f"Aún no has ejecutado un knockout. Selecciona **{rec}** (o escribe *\"Haz knockout de {rec}\"*) para ver cómo cambia la fragmentación y la eficiencia de la red."
                if lang == "es"
                else f"You have not run a knockout yet. Pick **{rec}** (or type *\"Simulate knockout of {rec}\"*) to see how network fragmentation and efficiency respond."
            )

        targets = ", ".join(ko.get("targets", []))
        delta = ko.get("delta", {})
        sev = ko.get("severity", "moderate")
        eff_drop = delta.get("efficiency_drop_pct", 0)
        edges_lost = delta.get("edges_lost", 0)
        comp_d = delta.get("components_delta", 0)
        iso = delta.get("newly_isolated_nodes", [])

        if lang == "es":
            sev_txt = {"critical": "CRÍTICO", "high": "ALTO", "moderate": "MODERADO", "low": "BAJO"}.get(sev, sev)
            iso_txt = f" Proteínas que quedaron aisladas: **{', '.join(iso)}**." if iso else ""
            return (
                f"### Interpretación del Knockout In Silico: {targets}\n"
                f"- **Impacto estructural:** **{sev_txt}**.\n"
                f"- **Caída de eficiencia global:** `{eff_drop}%` (mide qué tanto se dificulta la propagación de señales en toda la red).\n"
                f"- **Enlaces perdidos:** `{edges_lost}` (`{delta.get('edges_lost_pct', 0)}%`) y cambio en componentes desconectados: `+{comp_d}`.{iso_txt}\n"
                "- **Significado biológico:** Una caída alta sugiere esencialidad funcional o vulnerabilidad terapéutica (aunque en clínica también alerta sobre posible toxicidad si la proteína es indispensable en células sanas)."
            )

        iso_txt = f" Newly isolated proteins: **{', '.join(iso)}**." if iso else ""
        return (
            f"### In Silico Knockout Interpretation: {targets}\n"
            f"- **Structural impact:** **{sev.upper()}**.\n"
            f"- **Global efficiency drop:** `{eff_drop}%` (measures how severely signal propagation across the network degrades).\n"
            f"- **Lost interactions:** `{edges_lost}` (`{delta.get('edges_lost_pct', 0)}%`), disconnected components change: `+{comp_d}`.{iso_txt}\n"
            "- **Biological meaning:** High topological collapse indicates functional essentiality or candidate drug vulnerability (while low impact indicates pathway redundancy / bypass routes)."
        )

    def _explain_structure(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        if ctx.get("selected_contact"):
            return self._explain_selected_contact(ctx, lang, level)

        st = ctx.get("structure") or {}
        stats = st.get("stats") or {}
        tc = stats.get("type_counts") or {}
        hs = st.get("hotspots") or []
        top_hs = ", ".join(f"**{h['res_id']}** (score {h['hotspot_score']})" for h in hs[:3])

        if lang == "es":
            return (
                f"### Interpretación de la Interfaz Proteína-Proteína 3D ({st.get('chain_a', 'A')} ↔ {st.get('chain_b', 'B')})\n"
                f"Se detectaron **{stats.get('total_contacts', 0)} contactos** entre **{stats.get('interface_residues_a', 0)}** residuos de la Cadena {st.get('chain_a', 'A')} y **{stats.get('interface_residues_b', 0)}** de la Cadena {st.get('chain_b', 'B')} (área enterrada estimada ~`{stats.get('estimated_bsa_a2', 0)} Å²`).\n\n"
                f"- **Química de la unión:** Puentes salinos (rojo): `{tc.get('salt_bridge', 0)}` · Puentes de H (cian): `{tc.get('hydrogen_bond', 0)}` · Apilamiento π (violeta): `{tc.get('pi_stacking', 0)}` · Hidrofóbicos (ámbar): `{tc.get('hydrophobic', 0)}`.\n"
                f"- **Residuos Hotspot clave:** {top_hs or 'N/A'}.\n"
                "- **Cómo leer el Mapa de Contactos 2D:** Cada punto une un residuo de la Cadena A (eje X) con uno de la Cadena B (eje Y). Haz clic en cualquier punto o hotspot para centrarlo y analizar su química."
            )

        return (
            f"### 3D Protein-Protein Interface Interpretation ({st.get('chain_a', 'A')} ↔ {st.get('chain_b', 'B')})\n"
            f"Detected **{stats.get('total_contacts', 0)} contacts** spanning **{stats.get('interface_residues_a', 0)}** residues on Chain {st.get('chain_a', 'A')} and **{stats.get('interface_residues_b', 0)}** on Chain {st.get('chain_b', 'B')} (estimated buried area ~`{stats.get('estimated_bsa_a2', 0)} Å²`).\n\n"
            f"- **Binding chemistry:** Salt bridges (red): `{tc.get('salt_bridge', 0)}` · H-bonds (cyan): `{tc.get('hydrogen_bond', 0)}` · Pi-stacking (violet): `{tc.get('pi_stacking', 0)}` · Hydrophobic (amber): `{tc.get('hydrophobic', 0)}`.\n"
            f"- **Top Hotspot residues:** {top_hs or 'N/A'}.\n"
            "- **Reading the 2D Contact Map:** Each marker maps a Chain A residue (X-axis) to its Chain B partner (Y-axis). Click any contact point or hotspot to inspect its atomic chemistry."
        )

    def _explain_selected_contact(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        c = ctx["selected_contact"]
        ctype = c.get("type", "vdw")
        dist = c.get("distance", 0)
        ra = c.get("res_a", "")
        rb = c.get("res_b", "")

        chem_es = {
            "salt_bridge": "un **puente salino** (atracción electrostática fuerte entre una carga positiva y una negativa). Aporta alta especificidad y estabilidad.",
            "hydrogen_bond": "un **puente de hidrógeno** direccional entre átomos polares (N/O). Es clave para el reconocimiento molecular preciso.",
            "pi_stacking": "una interacción de **apilamiento aromático (π-stacking)** entre anillos aromáticos. Frecuente en *hotspots* de interfaces proteína-proteína.",
            "hydrophobic": "un **contacto hidrofóbico** entre cadenas laterales apolares que excluye agua del núcleo de la interfaz (efecto entrópico favorable).",
            "disulfide": "un **puente disulfuro** covalente (CYS-CYS) de altísima estabilidad.",
            "vdw": "un contacto de **van der Waals** que contribuye al empaquetamiento complementario de la superficie.",
        }
        chem_en = {
            "salt_bridge": "a **salt bridge** (strong electrostatic attraction between oppositely charged side chains), conferring strong binding stability and specificity.",
            "hydrogen_bond": "a directional **hydrogen bond** between polar N/O atoms, essential for precise molecular recognition.",
            "pi_stacking": "an aromatic **pi-stacking** interaction between planar rings—a hallmark of druggable PPI *hotspots*.",
            "hydrophobic": "a **hydrophobic packing** contact burying nonpolar side chains away from water (major entropic driver of affinity).",
            "disulfide": "a covalent **disulfide bond** (CYS-CYS) providing extreme structural stability.",
            "vdw": "a **van der Waals** complementarity contact supporting tight surface packing.",
        }

        if lang == "es":
            return (
                f"### Contacto Seleccionado: {ra} ↔ {rb}\n"
                f"- **Distancia atómica:** `{dist} Å` ({c.get('atom_a', '')} ↔ {c.get('atom_b', '')}).\n"
                f"- **Naturaleza química:** Es {chem_es.get(ctype, ctype)}\n"
                "- **Sugerencia experimental:** Una mutación puntual a Alanina (*alanine scanning*) en alguno de estos dos residuos permitiría confirmar experimentalmente su contribución al ΔΔG de unión."
            )
        return (
            f"### Selected Interface Contact: {ra} ↔ {rb}\n"
            f"- **Atomic distance:** `{dist} Å` ({c.get('atom_a', '')} ↔ {c.get('atom_b', '')}).\n"
            f"- **Chemical nature:** This is {chem_en.get(ctype, ctype)}\n"
            "- **Experimental tip:** Performing *alanine-scanning mutagenesis* on either residue would directly measure its ΔΔG binding contribution via SPR or ITC."
        )

    def _explain_scale_free(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        r2 = ctx["network_stats"].get("power_law_r2", 0)
        if lang == "es":
            return (
                f"### ¿Es esta red libre de escala (*Scale-Free*)?\n"
                f"En tu red actual el indicador log-log es `R² = {r2}`. En redes biológicas grandes (cientos de proteínas), la distribución de grado sigue aproximadamente una ley de potencia: **muchas proteínas tienen 1–3 enlaces y muy pocas (Hubs) acumulan decenas**.\n\n"
                "- **Ventaja evolutiva:** La célula resiste mutaciones aleatorias (la mayoría caen en nodos periféricos).\n"
                "- **Talón de Aquiles:** Si un virus, mutación oncogénica o fármaco ataca a un Hub/Bottleneck, la red colapsa rápidamente."
            )
        return (
            f"### Is This Network Scale-Free?\n"
            f"Your current network shows a log-log fit indicator of `R² = {r2}`. In large biological interactomes, degree distributions typically approximate a power law: **most proteins have few partners while a tiny elite of Hubs holds the network together**.\n\n"
            "- **Evolutionary advantage:** High tolerance to random mutations.\n"
            "- **Vulnerability:** Targeted disruption of Hubs/Bottlenecks rapidly fragments signaling."
        )

    def _explain_validation(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        if lang == "es":
            return (
                "### ¿Cómo validar experimentalmente estos hallazgos computacionales?\n"
                "1. **Confirmar la interacción física PPI:** Co-inmunoprecipitación (**Co-IP**), doble híbrido en levadura (**Y2H**), **FRET/BRET** en célula viva o espectrometría de masas **AP-MS**.\n"
                "2. **Medir afinidad de la interfaz 3D:** Resonancia de Plasmón de Superficie (**SPR**) o Calorimetría de Titulación Isotérmica (**ITC**).\n"
                "3. **Validar residuos Hotspot:** **Mutagénesis dirigida a Alanina** (*alanine scanning*) sobre los 2–3 residuos con mayor puntaje hotspot para verificar si aumenta la $K_d$.\n"
                "4. **Validar predicciones de Knockout:** Ensayos de silenciamiento con **CRISPR-Cas9** o **siRNA** midiendo la vía enriquecida."
            )
        return (
            "### How to Experimentally Validate Computational PPI Findings\n"
            "1. **Confirm physical PPI:** Co-immunoprecipitation (**Co-IP**), Yeast Two-Hybrid (**Y2H**), live-cell **FRET/BRET**, or affinity purification mass spectrometry (**AP-MS**).\n"
            "2. **Quantify 3D interface affinity:** Surface Plasmon Resonance (**SPR**) or Isothermal Titration Calorimetry (**ITC**).\n"
            "3. **Validate Hotspot residues:** **Alanine-scanning mutagenesis** on the top 2–3 hotspot residues to test loss of binding affinity ($\\Delta\\Delta G$).\n"
            "4. **Validate Knockout impact:** **CRISPR-Cas9** or **siRNA** perturbation paired with pathway readouts."
        )

    def _explain_drug_targeting(self, ctx: Dict[str, Any], lang: str, level: str) -> str:
        bots = ctx.get("top_bottlenecks") or []
        cand = bots[0]["id"] if bots else "the top bottleneck"
        if lang == "es":
            return (
                "### Priorización de Dianas Farmacológicas en Redes PPI\n"
                f"- **Candidatos de alto impacto:** Nodos como **{cand}** (alto *Betweenness*) controlan el flujo entre módulos, por lo que inhibirlos interrumpe rutas oncogénicas o inmunes.\n"
                "- **Cuidado con los súper-Hubs esenciales:** Inhibir un Hub universal puede causar toxicidad sistémica; a menudo es mejor atacar una **interfaz proteína-proteína específica** (inhibidor PPI en un *hotspot* 3D) o una **combinación de dos nodos paralelos** para evitar resistencia."
            )
        return (
            "### Drug Target Prioritization from PPI Networks\n"
            f"- **High-leverage targets:** Bottlenecks such as **{cand}** bridge pathways, so modulating them strongly alters signaling.\n"
            "- **Essentiality vs. toxicity trade-off:** Blocking universal hubs can trigger off-target toxicity; targeting a **specific 3D protein-protein interface hotspot** or using **dual-pathway combinations** often yields safer, resistance-proof therapies."
        )

    def _suggest_next_step(self, ctx: Dict[str, Any], lang: str) -> str:
        tab = ctx["active_tab"]
        hubs = ctx.get("top_hubs") or []
        top = hubs[0]["id"] if hubs else "TP53"
        if lang == "es":
            suggestions = {
                "network": f"1) Sube el filtro de confianza a `0.85` para ver solo el núcleo más fiable, 2) ve a **Topología** para separar Hubs de Bottlenecks, y 3) simula un knockout de **{top}**.",
                "topology": f"Ve a **Knockout In Silico** y compara eliminar **{top}** frente a un nodo con bajo grado para verificar la fragilidad de la red.",
                "enrichment": "Regresa a **Red PPI**, haz clic en una proteína de la vía más significativa y exporta el **Script Python reproducible** para documentar tu análisis.",
                "knockout": "Prueba un **knockout doble** (dos proteínas en rutas paralelas) o abre la pestaña **Interfaz 3D** para inspeccionar contactos atómicos de una unión proteína-proteína.",
                "structure3d": "Filtra por **Puentes Salinos** o **Apilamiento π** para aislar los anclajes energéticos más fuertes y exporta el reporte científico en Markdown/Excel.",
            }
            return f"### Siguiente análisis recomendado\n{suggestions.get(tab, suggestions['network'])}"

        suggestions = {
            "network": f"1) Raise the confidence threshold to `0.85` to reveal the high-confidence core, 2) inspect **Topology** to separate Hubs from Bottlenecks, and 3) simulate a knockout of **{top}**.",
            "topology": f"Open **In Silico Knockout** and compare removing **{top}** vs. a low-degree peripheral protein to test network fragility.",
            "enrichment": "Return to **PPI Network**, inspect a gene belonging to the top enriched pathway, and download the **Reproducible Python Script**.",
            "knockout": "Test a **double knockout** (blocking parallel pathways) or switch to **3D Interface** to inspect atomic binding hotspots.",
            "structure3d": "Filter by **Salt Bridges** or **Pi-Stacking** to isolate the strongest energetic anchors, then export your Markdown/Excel report.",
        }
        return f"### Recommended Next Analysis\n{suggestions.get(tab, suggestions['network'])}"
