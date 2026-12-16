/* InteractoTutor AI — Interactive Bilingual PIP/PPI + 3D Structural Workbench */

const state = {
  lang: localStorage.getItem("it_lang") || "es",
  level: localStorage.getItem("it_level") || "intermediate",
  activeTab: "network",
  datasetTitle: "",
  tutorials: [],
  activeTutorial: null,
  activeStepIdx: 0,
  speciesMap: {},
  rawEdges: [],
  nodeMeta: {},
  network: null,
  enrichment: [],
  enrichmentCategory: "ALL",
  selectedNode: null,
  selectedEdge: null,
  isolateNode: null,
  knockoutSelection: new Set(),
  knockoutResult: null,
  pdbPayload: null,
  pdbBondFilter: "all",
  selectedContact: null,
  cy: null,
  viewer3d: null,
  chatHistory: [],
  aiSettings: {
    provider: localStorage.getItem("it_ai_provider") || "heuristic",
    apiKey: localStorage.getItem("it_ai_key") || "",
    model: localStorage.getItem("it_ai_model") || "",
    ollamaUrl: localStorage.getItem("it_ai_ollama") || "http://localhost:11434",
  },
};

function t(key) {
  return (window.I18N[state.lang] && window.I18N[state.lang][key]) || key;
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window._toastTimer);
  window._toastTimer = setTimeout(() => el.classList.remove("show"), 3200);
}

/* ---------- Bilingual i18n ---------- */

function setLanguage(lang) {
  state.lang = lang === "en" ? "en" : "es";
  localStorage.setItem("it_lang", state.lang);
  document.documentElement.lang = state.lang;
  document.getElementById("btnLangEs").classList.toggle("active", state.lang === "es");
  document.getElementById("btnLangEn").classList.toggle("active", state.lang === "en");

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (window.I18N[state.lang][k]) el.textContent = window.I18N[state.lang][k];
  });

  document.getElementById("proteinInput").placeholder = t("proteinsPlaceholder");
  document.getElementById("chatInput").placeholder = t("chatPlaceholder");

  renderSpeciesSelect();
  renderTutorialList();
  renderGuidedBanner();
  if (state.network) {
    renderTopologyCharts();
    renderEnrichment();
    if (state.selectedNode) renderNodeInspector(state.selectedNode);
    if (state.knockoutResult) renderKnockoutCharts();
  }
  if (state.pdbPayload) renderPdbPlots();
  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

/* ---------- Initialization ---------- */

async function initApp() {
  document.getElementById("levelSelect").value = state.level;
  updateAiBadge();

  const metaResp = await fetch("/api/metadata");
  const meta = await metaResp.json();
  state.speciesMap = meta.species || {};
  state.tutorials = meta.tutorials || [];

  setLanguage(state.lang);
  appendAiMessage(t("welcomeMsg"));
  await loadTutorial("p53_apoptosis");
  await loadDemoPdb(false);
}

function renderSpeciesSelect() {
  const sel = document.getElementById("speciesSelect");
  const prev = sel.value || "9606";
  sel.innerHTML = "";
  Object.entries(state.speciesMap).forEach(([tax, labels]) => {
    const opt = document.createElement("option");
    opt.value = tax;
    opt.textContent = labels[state.lang] || labels.en;
    sel.appendChild(opt);
  });
  sel.value = prev;
}

function renderTutorialList() {
  const box = document.getElementById("tutorialList");
  box.innerHTML = "";
  state.tutorials.forEach((tut) => {
    const div = document.createElement("div");
    div.className = "tutorial-item" + (state.activeTutorial && state.activeTutorial.id === tut.id ? " active" : "");
    const title = state.lang === "es" ? tut.title_es : tut.title_en;
    const sub = state.lang === "es" ? tut.subtitle_es : tut.subtitle_en;
    div.innerHTML = `<div class="tutorial-name">${title}</div><div class="tutorial-sub">${sub}</div>`;
    div.onclick = () => loadTutorial(tut.id);
    box.appendChild(div);
  });
}

function renderGuidedBanner() {
  const banner = document.getElementById("guidedBanner");
  if (!state.activeTutorial || !state.activeTutorial.guided_steps || !state.activeTutorial.guided_steps.length) {
    banner.style.display = "none";
    return;
  }
  banner.style.display = "flex";
  const steps = state.activeTutorial.guided_steps;
  const activeStep = steps[state.activeStepIdx] || steps[0];
  const title = state.lang === "es" ? activeStep.title_es : activeStep.title_en;
  const hint = state.lang === "es" ? activeStep.hint_es : activeStep.hint_en;
  document.getElementById("guidedHintText").innerHTML = `<strong>${t("stepPrefix")} ${activeStep.step}: ${title}</strong> — ${hint}`;

  const pills = document.getElementById("guidedStepsPills");
  pills.innerHTML = "";
  steps.forEach((s, idx) => {
    const btn = document.createElement("button");
    btn.className = "step-pill" + (idx === state.activeStepIdx ? " active" : "");
    btn.textContent = `${t("stepPrefix")} ${s.step}`;
    btn.onclick = () => {
      state.activeStepIdx = idx;
      renderGuidedBanner();
      if (s.tab) switchTab(s.tab);
    };
    pills.appendChild(btn);
  });
}

/* ---------- Data Loading ---------- */

async function loadTutorial(tutorialId) {
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");
  const resp = await fetch(`/api/tutorials/${tutorialId}?min_score=${minScore}`);
  if (!resp.ok) return showToast("Error loading tutorial");
  const data = await resp.json();

  state.activeTutorial = data.tutorial;
  state.activeStepIdx = 0;
  state.datasetTitle = state.lang === "es" ? data.tutorial.title_es : data.tutorial.title_en;
  state.rawEdges = data.raw_edges || [];
  state.nodeMeta = data.node_meta || {};
  state.enrichment = data.enrichment || [];
  state.isolateNode = null;
  state.selectedNode = null;
  state.selectedEdge = null;
  state.knockoutResult = null;
  state.knockoutSelection.clear();

  setNetworkData(data.network);
  renderTutorialList();
  renderGuidedBanner();

  if (data.structure) {
    state.pdbPayload = data.structure;
    renderPdbAll();
  }
  if (data.tutorial.recommended_tab) {
    switchTab(data.tutorial.recommended_tab);
  }
  showToast(state.lang === "es" ? `Cargado: ${data.tutorial.title_es}` : `Loaded: ${data.tutorial.title_en}`);
}

async function fetchFromString() {
  const raw = document.getElementById("proteinInput").value.trim();
  if (!raw) return showToast(state.lang === "es" ? "Ingresa al menos una proteína" : "Enter at least one protein");
  const proteins = raw.split(/[\s,;]+/).filter(Boolean);
  const species = parseInt(document.getElementById("speciesSelect").value || "9606", 10);
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");
  const addNodes = parseInt(document.getElementById("addNodesInput").value || "5", 10);

  showToast(state.lang === "es" ? "Consultando STRING DB y UniProt..." : "Querying STRING DB & UniProt...");
  try {
    const resp = await fetch("/api/ppi/string", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ proteins, species, min_score: minScore, add_nodes: addNodes }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "STRING API error");

    state.activeTutorial = null;
    state.datasetTitle = `STRING: ${proteins.slice(0, 4).join(", ")}`;
    state.rawEdges = data.raw_edges || [];
    state.nodeMeta = data.node_meta || {};
    state.enrichment = data.enrichment || [];
    state.isolateNode = null;
    state.selectedNode = null;
    state.knockoutResult = null;
    state.knockoutSelection.clear();

    renderTutorialList();
    renderGuidedBanner();
    setNetworkData(data.network);
    switchTab("network");
    showToast(state.lang === "es" ? `Red STRING cargada (${data.network.stats.node_count} proteínas)` : `STRING network loaded (${data.network.stats.node_count} proteins)`);
  } catch (err) {
    showToast(String(err.message || err));
  }
}

async function uploadPpiFile(event) {
  const file = event.target.files[0];
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");

  try {
    const resp = await fetch(`/api/ppi/upload?min_score=${minScore}`, { method: "POST", body: form });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "Upload failed");

    state.activeTutorial = null;
    state.datasetTitle = file.name;
    state.rawEdges = data.raw_edges || [];
    state.nodeMeta = data.node_meta || {};
    state.enrichment = [];
    state.isolateNode = null;
    state.selectedNode = null;
    state.knockoutResult = null;
    state.knockoutSelection.clear();

    renderTutorialList();
    renderGuidedBanner();
    setNetworkData(data.network);
    switchTab("network");
    showToast(`${file.name} (${data.network.stats.node_count} nodes)`);
  } catch (err) {
    showToast(String(err.message || err));
  } finally {
    event.target.value = "";
  }
}

/* ---------- Network Filters & Rendering ---------- */

function onScoreSlider(val) {
  document.getElementById("scoreValLabel").textContent = parseFloat(val).toFixed(2);
}

async function applyFilters() {
  if (!state.rawEdges.length) return;
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");
  const evidence = document.getElementById("evidenceSelect").value || "all";

  const resp = await fetch("/api/ppi/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      edges: state.rawEdges,
      node_meta: state.nodeMeta,
      min_score: minScore,
      evidence_filter: evidence,
      isolate_node: state.isolateNode,
    }),
  });
  const network = await resp.json();
  setNetworkData(network);
}

async function resetAllFilters() {
  document.getElementById("minScoreRange").value = "0.40";
  document.getElementById("scoreValLabel").textContent = "0.40";
  document.getElementById("evidenceSelect").value = "all";
  state.isolateNode = null;
  state.selectedNode = null;
  await applyFilters();
  showToast(state.lang === "es" ? "Filtros restablecidos" : "Filters reset");
}

function setNetworkData(network) {
  state.network = network;
  const s = network.stats || {};
  document.getElementById("kpiNodes").textContent = s.node_count ?? 0;
  document.getElementById("kpiEdges").textContent = s.edge_count ?? 0;
  document.getElementById("kpiModules").textContent = (network.communities || []).length;
  document.getElementById("kpiEff").textContent = (s.global_efficiency ?? 0).toFixed(2);
  document.getElementById("kpiClust").textContent = (s.avg_clustering ?? 0).toFixed(2);

  renderCytoscape();
  renderPathSelectors();
  renderTopologyCharts();
  renderEnrichment();
  renderKnockoutChips();
  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

function renderCytoscape() {
  if (!window.cytoscape || !state.network) return;
  const nodes = state.network.nodes || [];
  const edges = state.network.edges || [];
  const maxDeg = Math.max(1, ...nodes.map((n) => n.degree));

  const elements = [
    ...nodes.map((n) => ({
      data: {
        id: n.id,
        label: n.id,
        color: n.color,
        size: 26 + (n.degree / maxDeg) * 30,
        borderColor: n.role === "hub_bottleneck" ? "#f43f5e" : n.role === "bottleneck" ? "#fbbf24" : "#0f172a",
        borderWidth: n.role === "hub_bottleneck" ? 3.5 : n.role === "bottleneck" ? 2.5 : 1.5,
        nodeObj: n,
      },
    })),
    ...edges.map((e) => ({
      data: {
        id: e.id,
        source: e.source,
        target: e.target,
        score: e.score,
        width: 1.2 + e.score * 3.4,
        edgeObj: e,
      },
    })),
  ];

  if (state.cy) state.cy.destroy();
  state.cy = cytoscape({
    container: document.getElementById("cy"),
    elements,
    style: [
      {
        selector: "node",
        style: {
          "background-color": "data(color)",
          label: "data(label)",
          width: "data(size)",
          height: "data(size)",
          color: "#f8fafc",
          "font-size": "11px",
          "font-weight": "700",
          "text-valign": "center",
          "text-halign": "center",
          "text-outline-width": 2,
          "text-outline-color": "#0b1120",
          "border-color": "data(borderColor)",
          "border-width": "data(borderWidth)",
        },
      },
      {
        selector: "edge",
        style: {
          width: "data(width)",
          "line-color": "rgba(148, 163, 184, 0.45)",
          "curve-style": "bezier",
        },
      },
      {
        selector: ".highlighted",
        style: {
          "border-color": "#38bdf8",
          "border-width": 4.5,
          "line-color": "#38bdf8",
          "z-index": 99,
        },
      },
      {
        selector: ".dimmed",
        style: { opacity: 0.18 },
      },
    ],
    layout: getLayoutConfig(),
  });

  state.cy.on("tap", "node", (evt) => {
    const nd = evt.target.data("nodeObj");
    selectNode(nd);
  });

  state.cy.on("tap", "edge", (evt) => {
    const ed = evt.target.data("edgeObj");
    state.selectedEdge = ed;
    state.selectedNode = null;
    renderEdgeInspector(ed);
    updateLiveContextPill();
  });

  state.cy.on("tap", (evt) => {
    if (evt.target === state.cy) {
      state.cy.elements().removeClass("highlighted dimmed");
      state.selectedNode = null;
      state.selectedEdge = null;
      document.getElementById("nodeInspector").innerHTML = `<span style="color:var(--text-muted);">${t("inspectorEmpty")}</span>`;
      updateLiveContextPill();
      renderQuickPrompts(defaultQuickPrompts());
    }
  });
}

function getLayoutConfig() {
  const mode = document.getElementById("layoutSelect").value || "cose";
  if (mode === "concentric") {
    return {
      name: "concentric",
      animate: true,
      concentric: (node) => (node.data("nodeObj") ? node.data("nodeObj").degree : 1),
      levelWidth: () => 2,
    };
  }
  if (mode === "circle") return { name: "circle", animate: true };
  if (mode === "breadthfirst") return { name: "breadthfirst", animate: true, directed: false };
  return { name: "cose", animate: true, nodeRepulsion: 9000, idealEdgeLength: 90 };
}

function applyGraphLayout() {
  if (state.cy) state.cy.layout(getLayoutConfig()).run();
}

function selectNode(nd) {
  state.selectedNode = nd;
  state.selectedEdge = null;
  if (state.cy) {
    state.cy.elements().removeClass("highlighted dimmed");
    const el = state.cy.getElementById(nd.id);
    if (el.length) {
      const hood = el.closedNeighborhood();
      state.cy.elements().not(hood).addClass("dimmed");
      hood.addClass("highlighted");
    }
  }
  renderNodeInspector(nd);
  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

function renderNodeInspector(nd) {
  const desc = state.lang === "es" ? nd.description_es : nd.description_en;
  document.getElementById("nodeInspector").innerHTML = `
    <div style="flex:1;min-width:220px;">
      <strong>${nd.id}</strong> <span class="badge badge-${nd.role}">${nd.role}</span>
      <span style="color:var(--text-muted);font-size:11.5px;margin-left:6px;">Degree: <b>${nd.degree}</b> · Betweenness: <b>${nd.betweenness}</b> · Clustering: <b>${nd.clustering}</b></span>
      <div style="font-size:11.5px;color:var(--text-muted);margin-top:3px;">${desc || nd.family || ""}</div>
    </div>
    <div class="row-inline">
      <button class="btn btn-sm" onclick="isolateNodeNeighborhood('${nd.id}')">${t("btnIsolateNode")}</button>
      <button class="btn btn-sm btn-rose" onclick="quickKnockoutSingle('${nd.id}')">${t("btnKnockoutNode")}</button>
      <button class="btn btn-sm btn-primary" onclick="explainActiveChart()">${t("btnAskNode")}</button>
    </div>
  `;
}

function renderEdgeInspector(ed) {
  document.getElementById("nodeInspector").innerHTML = `
    <div>
      <strong>${ed.source} ↔ ${ed.target}</strong>
      <span class="badge badge-hub" style="margin-left:6px;">Score ${ed.score}</span>
      <span style="color:var(--text-muted);font-size:11.5px;margin-left:6px;">Evidence: <b>${ed.dominant_evidence}</b></span>
    </div>
    <button class="btn btn-sm btn-primary" onclick="explainActiveChart()">${t("btnAskNode")}</button>
  `;
}

async function isolateNodeNeighborhood(nodeId) {
  state.isolateNode = nodeId;
  await applyFilters();
  showToast(state.lang === "es" ? `Subred aislada: ${nodeId}` : `Isolated subnetwork: ${nodeId}`);
}

function highlightRole(role, topK = 5) {
  if (!state.cy || !state.network) return;
  switchTab("network");
  state.cy.elements().removeClass("highlighted dimmed");
  const list = role === "bottleneck" ? state.network.top_bottlenecks : state.network.top_hubs;
  const ids = new Set((list || []).slice(0, topK).map((x) => x.id));
  state.cy.nodes().forEach((n) => {
    if (ids.has(n.id())) n.addClass("highlighted");
    else n.addClass("dimmed");
  });
  showToast(`${role.toUpperCase()}: ${Array.from(ids).join(", ")}`);
}

function saveNetworkPng() {
  if (!state.cy) return;
  const png64 = state.cy.png({ bg: "#0b1120", scale: 2, full: true });
  const a = document.createElement("a");
  a.href = png64;
  a.download = "InteractoTutor_PPI_Network.png";
  a.click();
}

function renderPathSelectors() {
  const nodes = (state.network && state.network.nodes) || [];
  const f = document.getElementById("pathFromSelect");
  const to = document.getElementById("pathToSelect");
  f.innerHTML = "";
  to.innerHTML = "";
  nodes.forEach((n, i) => {
    const o1 = new Option(n.id, n.id);
    const o2 = new Option(n.id, n.id);
    f.add(o1);
    to.add(o2);
    if (i === 0) f.value = n.id;
    if (i === Math.min(nodes.length - 1, 4)) to.value = n.id;
  });
}

async function runShortestPath() {
  const src = document.getElementById("pathFromSelect").value;
  const tgt = document.getElementById("pathToSelect").value;
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");
  if (!src || !tgt || src === tgt) return;

  const resp = await fetch("/api/ppi/path", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ edges: state.rawEdges, source: src, target: tgt, min_score: minScore }),
  });
  const res = await resp.json();
  if (!res.found) {
    showToast(state.lang === "es" ? "No existe ruta conectada entre esas proteínas" : "No connected path found");
    return;
  }
  if (state.cy) {
    state.cy.elements().removeClass("highlighted dimmed").addClass("dimmed");
    res.path.forEach((pid) => state.cy.getElementById(pid).removeClass("dimmed").addClass("highlighted"));
    for (let i = 0; i < res.path.length - 1; i++) {
      const u = res.path[i], v = res.path[i + 1];
      state.cy.edges().filter((e) => (e.source().id() === u && e.target().id() === v) || (e.source().id() === v && e.target().id() === u))
        .removeClass("dimmed").addClass("highlighted");
    }
  }
  showToast(`Path (${res.hops} hops): ${res.path.join(" → ")}`);
}

/* ---------- Topology Plots ---------- */

function renderTopologyCharts() {
  if (!window.Plotly || !state.network) return;
  const nodes = state.network.nodes || [];
  const th = state.network.thresholds || { hub_degree: 2, bottleneck_betweenness: 0.05 };

  // 1. Hubs vs Bottlenecks Scatter
  const scatterTrace = {
    x: nodes.map((n) => n.degree),
    y: nodes.map((n) => n.betweenness),
    text: nodes.map((n) => n.id),
    mode: "markers+text",
    textposition: "top center",
    textfont: { color: "#e2e8f0", size: 10 },
    marker: {
      size: nodes.map((n) => 10 + n.degree * 1.4),
      color: nodes.map((n) => n.color),
      line: { width: 1.5, color: "#0b1120" },
    },
    hovertemplate: "<b>%{text}</b><br>Degree: %{x}<br>Betweenness: %{y:.4f}<extra></extra>",
  };

  Plotly.newPlot(
    "plotHubsScatter",
    [scatterTrace],
    {
      paper_bgcolor: "transparent",
      plot_bgcolor: "#0f172a",
      font: { color: "#cbd5e1", size: 11 },
      margin: { t: 18, r: 16, b: 42, l: 48 },
      xaxis: { title: "Degree (Hubs →)", gridcolor: "#1e293b" },
      yaxis: { title: "Betweenness (Bottlenecks ↑)", gridcolor: "#1e293b" },
      shapes: [
        { type: "line", x0: th.hub_degree, x1: th.hub_degree, y0: 0, y1: 1, yref: "paper", line: { color: "#38bdf8", dash: "dot", width: 1.5 } },
        { type: "line", x0: 0, x1: 1, xref: "paper", y0: th.bottleneck_betweenness, y1: th.bottleneck_betweenness, line: { color: "#fbbf24", dash: "dot", width: 1.5 } },
      ],
    },
    { responsive: true, displaylogo: false }
  );

  document.getElementById("plotHubsScatter").on("plotly_click", (evt) => {
    if (evt.points && evt.points[0]) {
      const pid = evt.points[0].text;
      const nd = nodes.find((x) => x.id === pid);
      if (nd) {
        state.selectedNode = nd;
        updateLiveContextPill();
        renderQuickPrompts(defaultQuickPrompts());
        showToast(`${nd.id} (${nd.role})`);
      }
    }
  });

  // 2. Degree Distribution
  const dist = state.network.degree_distribution || [];
  Plotly.newPlot(
    "plotDegreeDist",
    [
      {
        x: dist.map((d) => d.degree),
        y: dist.map((d) => d.count),
        type: "bar",
        marker: { color: "#38bdf8", opacity: 0.85 },
      },
    ],
    {
      paper_bgcolor: "transparent",
      plot_bgcolor: "#0f172a",
      font: { color: "#cbd5e1", size: 11 },
      margin: { t: 18, r: 16, b: 42, l: 44 },
      xaxis: { title: "Degree (k)", gridcolor: "#1e293b" },
      yaxis: { title: state.lang === "es" ? "Número de proteínas" : "Protein count", gridcolor: "#1e293b" },
    },
    { responsive: true, displaylogo: false }
  );

  // 3. Centrality Table
  const tbody = document.getElementById("centralityTableBody");
  tbody.innerHTML = "";
  nodes.forEach((n) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${n.id}</strong></td>
      <td><span class="badge badge-${n.role}">${n.role}</span></td>
      <td>${n.degree}</td>
      <td>${n.betweenness}</td>
      <td>${n.closeness}</td>
      <td>${n.clustering}</td>
      <td><span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${n.color};margin-right:4px;"></span>C${n.community}</td>
    `;
    tr.onclick = () => {
      selectNode(n);
      switchTab("network");
    };
    tbody.appendChild(tr);
  });
}

/* ---------- Functional Enrichment ---------- */

function filterEnrichment(cat) {
  state.enrichmentCategory = cat;
  renderEnrichment();
}

function renderEnrichment() {
  const allTerms = state.enrichment || [];
  const terms = state.enrichmentCategory === "ALL" ? allTerms : allTerms.filter((x) => x.category === state.enrichmentCategory);
  const tbody = document.getElementById("enrichmentTableBody");
  tbody.innerHTML = "";

  if (!terms.length) {
    if (window.Plotly) {
      Plotly.purge("plotEnrichment");
      document.getElementById("plotEnrichment").innerHTML = `<div style="padding:32px;text-align:center;color:var(--text-muted);">${state.lang === "es" ? "Sin términos de enriquecimiento en esta categoría." : "No enrichment terms in this category."}</div>`;
    }
    return;
  }

  const top = terms.slice(0, 15).reverse();
  const labels = top.map((x) => {
    const d = state.lang === "es" ? x.description_es : x.description_en;
    return `${x.category}: ${d.length > 42 ? d.slice(0, 42) + "…" : d}`;
  });
  const negLogFdr = top.map((x) => Number((-Math.log10(Math.max(x.fdr, 1e-30))).toFixed(2)));
  const counts = top.map((x) => x.gene_count);

  if (window.Plotly) {
    Plotly.newPlot(
      "plotEnrichment",
      [
        {
          x: negLogFdr,
          y: labels,
          mode: "markers",
          marker: {
            size: counts.map((c) => Math.max(10, Math.min(34, 8 + c * 1.9))),
            color: negLogFdr,
            colorscale: "Viridis",
            showscale: true,
            colorbar: { title: "-log10(FDR)", thickness: 12 },
          },
          hovertemplate: "<b>%{y}</b><br>-log10(FDR): %{x}<br>Genes: %{customdata}<extra></extra>",
          customdata: top.map((x) => `${x.gene_count} (${(x.genes || []).slice(0, 6).join(", ")})`),
        },
      ],
      {
        paper_bgcolor: "transparent",
        plot_bgcolor: "#0f172a",
        font: { color: "#cbd5e1", size: 11 },
        margin: { t: 16, r: 30, b: 42, l: 255 },
        xaxis: { title: "-log10(FDR)", gridcolor: "#1e293b" },
        yaxis: { automargin: true, gridcolor: "#1e293b" },
      },
      { responsive: true, displaylogo: false }
    );
  }

  terms.slice(0, 20).forEach((x) => {
    const tr = document.createElement("tr");
    const desc = state.lang === "es" ? x.description_es : x.description_en;
    tr.innerHTML = `
      <td><span class="badge badge-hub">${x.category}</span></td>
      <td><code>${x.term_id}</code></td>
      <td>${desc}</td>
      <td>${x.gene_count}</td>
      <td>${Number(x.fdr).toExponential(2)}</td>
    `;
    tbody.appendChild(tr);
  });
}

/* ---------- In Silico Knockout ---------- */

function renderKnockoutChips() {
  const pool = document.getElementById("knockoutChipPool");
  pool.innerHTML = "";
  const nodes = (state.network && state.network.nodes) || [];
  nodes.forEach((n) => {
    const chip = document.createElement("button");
    chip.className = "node-chip" + (state.knockoutSelection.has(n.id) ? " selected" : "");
    chip.textContent = `${n.id} (${n.degree})`;
    chip.onclick = () => {
      if (state.knockoutSelection.has(n.id)) state.knockoutSelection.delete(n.id);
      else state.knockoutSelection.add(n.id);
      chip.classList.toggle("selected");
    };
    pool.appendChild(chip);
  });
}

async function quickKnockoutSingle(nodeId) {
  state.knockoutSelection = new Set([nodeId]);
  renderKnockoutChips();
  switchTab("knockout");
  await executeKnockout();
}

async function knockoutTopHub() {
  if (!state.network || !state.network.top_hubs.length) return;
  await quickKnockoutSingle(state.network.top_hubs[0].id);
}

async function executeKnockout() {
  const targets = Array.from(state.knockoutSelection);
  if (!targets.length) {
    showToast(state.lang === "es" ? "Selecciona al menos una proteína para eliminar" : "Select at least one protein to knock out");
    return;
  }
  const minScore = parseFloat(document.getElementById("minScoreRange").value || "0.4");
  const evidence = document.getElementById("evidenceSelect").value || "all";

  const resp = await fetch("/api/ppi/knockout", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      edges: state.rawEdges,
      node_meta: state.nodeMeta,
      targets,
      min_score: minScore,
      evidence_filter: evidence,
    }),
  });
  state.knockoutResult = await resp.json();
  renderKnockoutCharts();
  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

function renderKnockoutCharts() {
  const ko = state.knockoutResult;
  if (!ko) return;
  document.getElementById("koEffDrop").textContent = `-${ko.delta.efficiency_drop_pct}%`;
  document.getElementById("koEdgesLost").textContent = `${ko.delta.edges_lost} (${ko.delta.edges_lost_pct}%)`;
  document.getElementById("koCompDelta").textContent = `+${ko.delta.components_delta}`;
  document.getElementById("koSeverity").textContent = ko.severity.toUpperCase();

  if (window.Plotly) {
    const metrics = state.lang === "es"
      ? ["Eficiencia Global", "Fracción Componente Gigante", "Clustering Medio"]
      : ["Global Efficiency", "Giant Component Fraction", "Avg Clustering"];
    Plotly.newPlot(
      "plotKnockoutCompare",
      [
        {
          name: state.lang === "es" ? "Antes (Red intacta)" : "Before (Wild-type)",
          x: metrics,
          y: [ko.before.global_efficiency, ko.before.giant_component_fraction, ko.before.avg_clustering],
          type: "bar",
          marker: { color: "#38bdf8" },
        },
        {
          name: `Knockout (${ko.targets.join(", ")})`,
          x: metrics,
          y: [ko.after.global_efficiency, ko.after.giant_component_fraction, ko.after.avg_clustering],
          type: "bar",
          marker: { color: "#f43f5e" },
        },
      ],
      {
        barmode: "group",
        paper_bgcolor: "transparent",
        plot_bgcolor: "#0f172a",
        font: { color: "#cbd5e1", size: 11 },
        margin: { t: 24, r: 16, b: 40, l: 46 },
        yaxis: { range: [0, 1.05], gridcolor: "#1e293b" },
      },
      { responsive: true, displaylogo: false }
    );
  }
}

/* ---------- 3D PDB Structural Interface ---------- */

async function loadDemoPdb(switchToTab = true) {
  const resp = await fetch("/api/pdb/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ pdb_id: "DEMO_4ZQK", cutoff: 4.5 }),
  });
  if (!resp.ok) return;
  state.pdbPayload = await resp.json();
  state.pdbBondFilter = "all";
  state.selectedContact = null;
  renderPdbAll();
  if (switchToTab) switchTab("structure3d");
}

async function loadPdbById() {
  const pdbId = document.getElementById("pdbIdInput").value.trim().toUpperCase();
  if (!pdbId) return loadDemoPdb(true);
  const cutoff = parseFloat(document.getElementById("pdbCutoffInput").value || "4.5");
  showToast(state.lang === "es" ? `Descargando PDB ${pdbId} desde RCSB...` : `Fetching PDB ${pdbId} from RCSB...`);
  try {
    const resp = await fetch("/api/pdb/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pdb_id: pdbId, cutoff }),
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "PDB load error");
    state.pdbPayload = data;
    state.pdbBondFilter = "all";
    state.selectedContact = null;
    renderPdbAll();
    switchTab("structure3d");
    showToast(`PDB ${data.pdb_id} analyzed`);
  } catch (err) {
    showToast(String(err.message || err));
  }
}

async function uploadPdbFile(event) {
  const file = event.target.files[0];
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  const cutoff = parseFloat(document.getElementById("pdbCutoffInput").value || "4.5");
  try {
    const resp = await fetch(`/api/pdb/upload?cutoff=${cutoff}`, { method: "POST", body: form });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || "PDB upload error");
    state.pdbPayload = data;
    state.pdbBondFilter = "all";
    state.selectedContact = null;
    renderPdbAll();
    switchTab("structure3d");
  } catch (err) {
    showToast(String(err.message || err));
  } finally {
    event.target.value = "";
  }
}

async function reanalyzePdb() {
  if (!state.pdbPayload) return;
  const chainA = document.getElementById("chainASelect").value;
  const chainB = document.getElementById("chainBSelect").value;
  const cutoff = parseFloat(document.getElementById("pdbCutoffInput").value || "4.5");
  const resp = await fetch("/api/pdb/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      pdb_id: state.pdbPayload.pdb_id,
      pdb_text: state.pdbPayload.pdb_text,
      chain_a: chainA,
      chain_b: chainB,
      cutoff,
      bond_filter: state.pdbBondFilter,
    }),
  });
  if (!resp.ok) return;
  state.pdbPayload = await resp.json();
  renderPdbAll();
}

async function filterPdbBonds(bondType) {
  state.pdbBondFilter = bondType;
  await reanalyzePdb();
}

function renderPdbAll() {
  if (!state.pdbPayload || !state.pdbPayload.analysis) return;
  const an = state.pdbPayload.analysis;

  const selA = document.getElementById("chainASelect");
  const selB = document.getElementById("chainBSelect");
  selA.innerHTML = "";
  selB.innerHTML = "";
  (an.chains || []).forEach((c) => {
    selA.add(new Option(`${c.chain} (${c.residue_count})`, c.chain));
    selB.add(new Option(`${c.chain} (${c.residue_count})`, c.chain));
  });
  selA.value = an.chain_a;
  selB.value = an.chain_b;

  const title = state.lang === "es"
    ? (state.pdbPayload.title_es || state.pdbPayload.title || state.pdbPayload.pdb_id)
    : (state.pdbPayload.title_en || state.pdbPayload.title || state.pdbPayload.pdb_id);
  document.getElementById("pdbTitleLabel").textContent = title;
  document.getElementById("pdbBsaBadge").textContent = `${an.stats.total_contacts} contacts · ~${an.stats.estimated_bsa_a2} Å²`;

  render3DViewer();
  renderPdbPlots();
  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

function render3DViewer() {
  if (!window.$3Dmol || !state.pdbPayload) return;
  const el = document.getElementById("viewer3d");
  el.innerHTML = "";
  const viewer = $3Dmol.createViewer(el, { backgroundColor: "#0a101f" });
  const an = state.pdbPayload.analysis;

  viewer.addModel(state.pdbPayload.pdb_text, "pdb");
  viewer.setStyle({}, { cartoon: { color: "#475569", opacity: 0.45 } });
  viewer.setStyle({ chain: an.chain_a }, { cartoon: { color: "#38bdf8" } });
  viewer.setStyle({ chain: an.chain_b }, { cartoon: { color: "#a78bfa" } });

  if (an.interface_resseqs.chain_a.length) {
    viewer.addStyle({ chain: an.chain_a, resi: an.interface_resseqs.chain_a }, { stick: { colorscheme: "cyanCarbon", radius: 0.16 } });
  }
  if (an.interface_resseqs.chain_b.length) {
    viewer.addStyle({ chain: an.chain_b, resi: an.interface_resseqs.chain_b }, { stick: { colorscheme: "magentaCarbon", radius: 0.16 } });
  }

  // Draw dashed cylinders for key interface contacts
  (an.contacts || []).slice(0, 40).forEach((c) => {
    viewer.addCylinder({
      start: { x: c.coord_a[0], y: c.coord_a[1], z: c.coord_a[2] },
      end: { x: c.coord_b[0], y: c.coord_b[1], z: c.coord_b[2] },
      radius: c.type === "salt_bridge" ? 0.14 : 0.09,
      dashed: true,
      color: c.color,
    });
  });

  viewer.zoomTo();
  viewer.render();
  state.viewer3d = viewer;
}

function renderPdbPlots() {
  if (!state.pdbPayload || !state.pdbPayload.analysis) return;
  const an = state.pdbPayload.analysis;
  const contacts = an.contacts || [];

  // 2D Contact Map
  if (window.Plotly) {
    const byType = {};
    contacts.forEach((c) => {
      if (!byType[c.type]) byType[c.type] = [];
      byType[c.type].push(c);
    });

    const traces = Object.entries(byType).map(([itype, list]) => ({
      name: itype.replace("_", " "),
      x: list.map((c) => c.resseq_a),
      y: list.map((c) => c.resseq_b),
      text: list.map((c) => `${c.res_a} ↔ ${c.res_b} (${c.distance} Å)`),
      customdata: list,
      mode: "markers",
      marker: {
        size: itype === "salt_bridge" ? 13 : itype === "pi_stacking" ? 12 : 10,
        color: list[0].color,
        line: { width: 1, color: "#0b1120" },
      },
      hovertemplate: "<b>%{text}</b><br>Type: " + itype + "<extra></extra>",
    }));

    Plotly.newPlot(
      "plotContactMap",
      traces,
      {
        paper_bgcolor: "transparent",
        plot_bgcolor: "#0f172a",
        font: { color: "#cbd5e1", size: 11 },
        margin: { t: 18, r: 16, b: 42, l: 50 },
        xaxis: { title: `Chain ${an.chain_a} Residue #`, gridcolor: "#1e293b" },
        yaxis: { title: `Chain ${an.chain_b} Residue #`, gridcolor: "#1e293b" },
        legend: { orientation: "h", y: 1.12 },
      },
      { responsive: true, displaylogo: false }
    );

    document.getElementById("plotContactMap").on("plotly_click", (evt) => {
      if (evt.points && evt.points[0] && evt.points[0].customdata) {
        state.selectedContact = evt.points[0].customdata;
        updateLiveContextPill();
        renderQuickPrompts(defaultQuickPrompts());
        showToast(`${state.selectedContact.res_a} ↔ ${state.selectedContact.res_b} (${state.selectedContact.distance} Å)`);
      }
    });
  }

  // Hotspots table
  const tbody = document.getElementById("hotspotsTableBody");
  tbody.innerHTML = "";
  (an.hotspots || []).forEach((h) => {
    const tr = document.createElement("tr");
    const badges = h.interaction_types.map((it) => `<span class="badge badge-${it}">${it}</span>`).join(" ");
    tr.innerHTML = `
      <td><strong>${h.res_id}</strong></td>
      <td>${h.chain}</td>
      <td>${h.contact_count}</td>
      <td><strong>${h.hotspot_score}</strong></td>
      <td>${badges}</td>
      <td style="font-size:11px;color:var(--text-muted);">${h.partners.slice(0, 4).join(", ")}</td>
    `;
    tr.onclick = () => {
      const c = contacts.find((x) => x.res_a === h.res_id || x.res_b === h.res_id);
      if (c) {
        state.selectedContact = c;
        updateLiveContextPill();
        explainActiveChart();
      }
    };
    tbody.appendChild(tr);
  });
}

/* ---------- Tabs ---------- */

function switchTab(tabId) {
  state.activeTab = tabId;
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabId));
  document.querySelectorAll(".tab-content").forEach((c) => c.classList.toggle("active", c.id === `tab-${tabId}`));

  setTimeout(() => {
    if (tabId === "network" && state.cy) state.cy.resize();
    if (tabId === "topology") renderTopologyCharts();
    if (tabId === "enrichment") renderEnrichment();
    if (tabId === "knockout" && state.knockoutResult) renderKnockoutCharts();
    if (tabId === "structure3d" && state.pdbPayload) {
      render3DViewer();
      renderPdbPlots();
    }
  }, 50);

  updateLiveContextPill();
  renderQuickPrompts(defaultQuickPrompts());
}

/* ---------- Real-Time AI Tutor & Copilot ---------- */

function buildLiveContextSnapshot() {
  const net = state.network || {};
  const st = state.pdbPayload && state.pdbPayload.analysis ? state.pdbPayload.analysis : null;
  return {
    language: state.lang,
    level: state.level,
    active_tab: state.activeTab,
    dataset_title: state.datasetTitle,
    filters: {
      min_score: parseFloat(document.getElementById("minScoreRange").value || "0.4"),
      evidence: document.getElementById("evidenceSelect").value || "all",
      isolate_node: state.isolateNode,
    },
    network_stats: net.stats || {},
    top_hubs: net.top_hubs || [],
    top_bottlenecks: net.top_bottlenecks || [],
    communities: net.communities || [],
    available_nodes: (net.nodes || []).map((n) => n.id),
    selected_node: state.selectedNode,
    selected_edge: state.selectedEdge,
    enrichment_top: (state.enrichment || []).slice(0, 6),
    knockout: state.knockoutResult
      ? {
          targets: state.knockoutResult.targets,
          severity: state.knockoutResult.severity,
          delta: state.knockoutResult.delta,
        }
      : null,
    structure: st
      ? {
          pdb_id: state.pdbPayload.pdb_id,
          chain_a: st.chain_a,
          chain_b: st.chain_b,
          cutoff: st.cutoff,
          stats: st.stats,
          hotspots: (st.hotspots || []).slice(0, 6),
        }
      : null,
    selected_contact: state.selectedContact,
  };
}

function updateLiveContextPill() {
  const tabNames = {
    es: { network: "Red PPI", topology: "Topología", enrichment: "Enriquecimiento GO/KEGG", knockout: "Knockout In Silico", structure3d: "Interfaz 3D" },
    en: { network: "PPI Network", topology: "Topology", enrichment: "GO/KEGG Enrichment", knockout: "In Silico Knockout", structure3d: "3D Interface" },
  };
  let detail = tabNames[state.lang][state.activeTab] || state.activeTab;
  if (state.activeTab === "structure3d" && state.selectedContact) {
    detail += ` · ${state.selectedContact.res_a} ↔ ${state.selectedContact.res_b}`;
  } else if (state.selectedNode) {
    detail += ` · ${state.selectedNode.id}`;
  } else if (state.selectedEdge) {
    detail += ` · ${state.selectedEdge.source}↔${state.selectedEdge.target}`;
  }
  document.getElementById("liveContextPill").textContent = `${t("watchingPrefix")}: ${detail}`;
}

function onLevelChange() {
  state.level = document.getElementById("levelSelect").value;
  localStorage.setItem("it_level", state.level);
}

function defaultQuickPrompts() {
  if (state.lang === "es") {
    if (state.selectedNode) {
      const id = state.selectedNode.id;
      return [`¿Por qué ${id} es clave?`, `Haz knockout de ${id}`, `Aísla la vecindad de ${id}`];
    }
    if (state.activeTab === "structure3d") return ["Explícame esta interfaz 3D", "Muestra solo puentes salinos", "¿Qué son los hotspots?"];
    if (state.activeTab === "enrichment") return ["Cómo leer el Dotplot", "¿Qué significa FDR?", "Siguiente análisis"];
    if (state.activeTab === "topology") return ["Hubs vs. Bottlenecks", "¿Es scale-free?", "Resalta los 3 hubs"];
    return ["Explícame este gráfico", "Filtra score > 0.9", "Resalta los bottlenecks", "Sugiéreme el siguiente análisis"];
  }
  if (state.selectedNode) {
    const id = state.selectedNode.id;
    return [`Why is ${id} key?`, `Simulate knockout of ${id}`, `Isolate ${id} neighborhood`];
  }
  if (state.activeTab === "structure3d") return ["Explain this 3D interface", "Show only salt bridges", "What are hotspots?"];
  if (state.activeTab === "enrichment") return ["How to read Dotplot", "What does FDR mean?", "Suggest next analysis"];
  if (state.activeTab === "topology") return ["Hubs vs. Bottlenecks", "Is it scale-free?", "Highlight top 3 hubs"];
  return ["Explain this chart", "Filter score > 0.9", "Highlight bottlenecks", "Suggest next analysis"];
}

function renderQuickPrompts(prompts) {
  const box = document.getElementById("quickPrompts");
  box.innerHTML = "";
  (prompts || []).slice(0, 4).forEach((p) => {
    const btn = document.createElement("button");
    btn.className = "quick-chip";
    btn.textContent = p;
    btn.onclick = () => {
      document.getElementById("chatInput").value = p;
      sendChatMessage();
    };
    box.appendChild(btn);
  });
}

function renderSimpleMarkdown(md) {
  let html = md
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/^### (.*)$/gm, "<h3>$1</h3>")
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/^- (.*)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>)/gs, "<ul>$1</ul>");
  html = html.replace(/\n/g, "<br/>");
  return html;
}

function appendUserMessage(text) {
  const box = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = "msg msg-user";
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function appendAiMessage(text, actions = []) {
  const box = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = "msg msg-ai";
  div.innerHTML = renderSimpleMarkdown(text);

  if (actions && actions.length) {
    const wrap = document.createElement("div");
    wrap.className = "action-chips";
    actions.forEach((act) => {
      const btn = document.createElement("button");
      btn.className = "action-chip";
      btn.textContent = `▶ ${act.label || act.type}`;
      btn.onclick = () => runCopilotAction(act);
      wrap.appendChild(btn);
    });
    div.appendChild(wrap);
  }

  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

async function runCopilotAction(act) {
  const p = act.params || {};
  if (act.type === "set_min_score") {
    document.getElementById("minScoreRange").value = p.min_score;
    onScoreSlider(p.min_score);
    await applyFilters();
  } else if (act.type === "set_evidence_filter") {
    document.getElementById("evidenceSelect").value = p.evidence;
    await applyFilters();
  } else if (act.type === "isolate_node") {
    await isolateNodeNeighborhood(p.node);
  } else if (act.type === "run_knockout") {
    state.knockoutSelection = new Set(p.targets || []);
    renderKnockoutChips();
    switchTab("knockout");
    await executeKnockout();
  } else if (act.type === "highlight_role") {
    highlightRole(p.role || "hub", p.top_k || 5);
  } else if (act.type === "switch_tab") {
    switchTab(p.tab);
  } else if (act.type === "filter_3d_bonds") {
    switchTab("structure3d");
    await filterPdbBonds(p.bond_type);
  } else if (act.type === "reset_filters") {
    await resetAllFilters();
  }
  showToast(`✓ ${act.label || act.type}`);
}

async function explainActiveChart() {
  const ctx = buildLiveContextSnapshot();
  const label = state.lang === "es" ? "Explícame este gráfico" : "Explain this chart";
  appendUserMessage(label);
  const resp = await fetch("/api/tutor/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: label,
      mode: "explain",
      context: ctx,
      provider: state.aiSettings.provider,
      api_key: state.aiSettings.apiKey || null,
      model: state.aiSettings.model || null,
      ollama_url: state.aiSettings.ollamaUrl,
    }),
  });
  const data = await resp.json();
  appendAiMessage(data.reply, data.actions || []);
  if (data.quick_prompts) renderQuickPrompts(data.quick_prompts);
}

async function sendChatMessage(evt) {
  if (evt) evt.preventDefault();
  const input = document.getElementById("chatInput");
  const msg = input.value.trim();
  if (!msg) return;
  input.value = "";

  appendUserMessage(msg);
  state.chatHistory.push({ role: "user", content: msg });

  const ctx = buildLiveContextSnapshot();
  const resp = await fetch("/api/tutor/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: msg,
      mode: "chat",
      context: ctx,
      provider: state.aiSettings.provider,
      api_key: state.aiSettings.apiKey || null,
      model: state.aiSettings.model || null,
      ollama_url: state.aiSettings.ollamaUrl,
      history: state.chatHistory.slice(-6),
    }),
  });
  const data = await resp.json();
  state.chatHistory.push({ role: "assistant", content: data.reply });
  appendAiMessage(data.reply, data.actions || []);
  if (data.quick_prompts) renderQuickPrompts(data.quick_prompts);

  // Auto-execute unambiguous direct Copilot commands smoothly
  if (data.actions && data.actions.length === 1) {
    await runCopilotAction(data.actions[0]);
  }
}

async function requestSocraticQuiz() {
  const ctx = buildLiveContextSnapshot();
  const resp = await fetch("/api/tutor/quiz", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ context: ctx }),
  });
  const q = await resp.json();

  const box = document.getElementById("chatMessages");
  const div = document.createElement("div");
  div.className = "msg msg-ai";
  div.innerHTML = `<h3>🎯 ${q.title}</h3><div>${renderSimpleMarkdown(q.question)}</div><div style="font-size:11px;color:var(--text-muted);margin-top:4px;">${q.hint}</div>`;

  const optsDiv = document.createElement("div");
  optsDiv.className = "quiz-options";
  const feedback = document.createElement("div");
  feedback.style.marginTop = "6px";
  feedback.style.fontSize = "12px";

  (q.options || []).forEach((opt) => {
    const b = document.createElement("button");
    b.className = "quiz-opt-btn";
    b.textContent = `${opt.key}) ${opt.text}`;
    b.onclick = () => {
      optsDiv.querySelectorAll("button").forEach((x) => (x.disabled = true));
      b.classList.add(opt.correct ? "correct" : "wrong");
      const prefix = opt.correct
        ? (state.lang === "es" ? "✅ ¡Correcto! " : "✅ Correct! ")
        : (state.lang === "es" ? "❌ No exactamente. " : "❌ Not quite. ");
      feedback.innerHTML = renderSimpleMarkdown(prefix + q.explanation);
    };
    optsDiv.appendChild(b);
  });

  div.appendChild(optsDiv);
  div.appendChild(feedback);
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

/* ---------- AI Settings Modal ---------- */

function openAiModal() {
  document.getElementById("aiProviderSelect").value = state.aiSettings.provider;
  document.getElementById("aiApiKeyInput").value = state.aiSettings.apiKey;
  document.getElementById("aiModelInput").value = state.aiSettings.model;
  document.getElementById("aiOllamaInput").value = state.aiSettings.ollamaUrl;
  document.getElementById("aiModal").classList.add("open");
}

function closeAiModal() {
  document.getElementById("aiModal").classList.remove("open");
}

function saveAiSettings() {
  state.aiSettings.provider = document.getElementById("aiProviderSelect").value;
  state.aiSettings.apiKey = document.getElementById("aiApiKeyInput").value.trim();
  state.aiSettings.model = document.getElementById("aiModelInput").value.trim();
  state.aiSettings.ollamaUrl = document.getElementById("aiOllamaInput").value.trim() || "http://localhost:11434";

  localStorage.setItem("it_ai_provider", state.aiSettings.provider);
  localStorage.setItem("it_ai_key", state.aiSettings.apiKey);
  localStorage.setItem("it_ai_model", state.aiSettings.model);
  localStorage.setItem("it_ai_ollama", state.aiSettings.ollamaUrl);

  updateAiBadge();
  closeAiModal();
  showToast(state.lang === "es" ? "Configuración de IA guardada" : "AI settings saved");
}

function updateAiBadge() {
  const labels = {
    heuristic: "Offline Bio Tutor",
    gemini: "Google Gemini",
    openai: "OpenAI",
    ollama: "Ollama Local",
  };
  document.getElementById("aiProviderBadge").textContent = labels[state.aiSettings.provider] || "Offline Bio Tutor";
}

/* ---------- Exports ---------- */

async function exportFile(format) {
  const payload = {
    title: state.datasetTitle || "InteractoTutor_Analysis",
    language: state.lang,
    format,
    min_score: parseFloat(document.getElementById("minScoreRange").value || "0.4"),
    network: state.network,
    raw_edges: state.rawEdges,
    enrichment: state.enrichment,
    knockout: state.knockoutResult,
    structure: state.pdbPayload ? state.pdbPayload.analysis : null,
  };
  const resp = await fetch("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!resp.ok) return showToast("Export failed");
  const blob = await resp.blob();
  const ext = format === "excel" ? "xlsx" : format === "python" ? "py" : "md";
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `InteractoTutor_${state.lang}.${ext}`;
  a.click();
  URL.revokeObjectURL(url);
}

window.addEventListener("DOMContentLoaded", initApp);
