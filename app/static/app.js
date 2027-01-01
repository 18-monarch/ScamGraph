const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

const state = {
  user: null,
  incidents: [],
  graph: null,
  audit: [],
  selectedIncidentId: null,
  filter: "all",
  search: "",
  activeView: "overview",
  loading: false
};

const SOURCE_LABELS = {
  sms: "SMS", messaging: "Messaging app", email: "Email", phone: "Phone call",
  social: "Social media", web: "Website", other: "Other"
};
const CATEGORY_LABELS = {
  phishing: "Phishing", payment_request: "Payment request", impersonation: "Impersonation",
  investment: "Investment", other: "Other"
};

function toast(message) {
  const element = $("#toast");
  if (!element) return;
  element.textContent = message;
  element.classList.add("show");
  window.clearTimeout(window.__scamgraphToast);
  window.__scamgraphToast = window.setTimeout(() => element.classList.remove("show"), 3200);
}

/**
 * Resolve the form submitter consistently across pointer, keyboard and
 * assistive-technology submissions. Review defaults to the non-destructive
 * "mark reviewed" action when the browser omits SubmitEvent.submitter.
 */
function resolveSubmitButton(event, fallbackSelector = 'button[type="submit"], input[type="submit"]') {
  const form = event.currentTarget;
  return event.submitter || (form && form.querySelector(fallbackSelector)) || null;
}

function cookie(name) {
  const item = document.cookie.split(";").map((part) => part.trim()).find((part) => part.startsWith(name + "="));
  return item ? decodeURIComponent(item.slice(name.length + 1)) : "";
}

async function getCsrf() {
  const response = await fetch("/api/auth/csrf", {
    credentials: "same-origin",
    cache: "no-store"
  });
  if (!response.ok) throw new Error("Could not initialise the security token. Refresh and try again.");
  const payload = await response.json();
  return payload.csrf_token || cookie("sg_csrf");
}

async function api(path, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers || {});
  if (options.body) headers.set("Content-Type", "application/json");
  if (!["GET", "HEAD", "OPTIONS"].includes(method)) headers.set("X-CSRF-Token", await getCsrf());

  const response = await fetch(path, {
    ...options,
    method,
    headers,
    credentials: "same-origin",
    cache: options.cache || "no-store"
  });
  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    if (response.status === 401) showAuth();
    const message = typeof payload === "string" ? payload : payload.detail;
    throw new Error(message || "Request failed (" + response.status + ")");
  }
  return payload;
}

function escapeHtml(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

function compactDate(value, withTime = false) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en-IN", withTime
    ? { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }
    : { day: "2-digit", month: "short", year: "numeric" }).format(date);
}

function shortDate() {
  return new Intl.DateTimeFormat("en-IN", {
    weekday: "short", day: "2-digit", month: "short", year: "numeric"
  }).format(new Date()).toUpperCase();
}

function initials(name) {
  return String(name || "SG").trim().split(/\s+/).slice(0, 2).map((part) => part[0] || "").join("").toUpperCase();
}

function isAnalyst() {
  return !!state.user && ["analyst", "admin"].includes(state.user.role);
}

function showAuth() {
  state.user = null;
  state.incidents = [];
  state.graph = null;
  state.audit = [];
  $("#auth").classList.remove("hidden");
  $("#workspace").classList.add("hidden");
  $("#login-password").value = "";
  $("#login-msg").textContent = "";
  $("#login-msg").style.color = "";
  $("#reg-msg").textContent = "";
  switchAuthTab("login");
}

function showWorkspace(user) {
  state.user = user;
  $("#auth").classList.add("hidden");
  $("#workspace").classList.remove("hidden");
  $("#profile-avatar").textContent = initials(user.name);
  $("#profile-name").textContent = user.name;
  $("#profile-role").textContent = String(user.role || "reporter").toUpperCase() + " ACCESS";
  $("#workspace-date").textContent = shortDate();
  $("#workspace-health").textContent = "SYSTEM OPERATIONAL";
  $("#investigations-nav-label").textContent = isAnalyst() ? "Investigations" : "My reports";
  $$(".analyst-only").forEach((element) => element.classList.toggle("hidden", !isAnalyst()));
  $$(".reporter-only").forEach((element) => element.classList.toggle("hidden", isAnalyst()));
  $("#analyst-overview").classList.toggle("hidden", !isAnalyst());
  $("#reporter-overview").classList.toggle("hidden", isAnalyst());
  $("#overview-kicker").textContent = isAnalyst() ? "INTELLIGENCE / OVERVIEW" : "REPORTER PORTAL / OVERVIEW";
  $("#welcome-heading").innerHTML = isAnalyst()
    ? "See the signal.<br><em>Follow the evidence.</em>"
    : "Your reports.<br><em>Your contribution.</em>";
  $("#overview-description").textContent = isAnalyst()
    ? "A live view of reported incidents, shared indicators and analyst review."
    : "Keep track of the reports you have submitted to the ScamGraph workspace.";
  $("#case-panel-eyebrow").textContent = isAnalyst() ? "LATEST INTAKE" : "YOUR SUBMISSIONS";
  $("#case-panel-title").textContent = isAnalyst() ? "Recent investigations" : "Your recent reports";
  $("#case-panel-description").textContent = isAnalyst()
    ? "The latest incident reports entering the workspace."
    : "Reports submitted from your account.";
  $("#investigations-heading").innerHTML = isAnalyst() ? "Incident <em>register.</em>" : "Your <em>reports.</em>";
  $("#investigations-subtitle").textContent = isAnalyst()
    ? "A structured view of submitted reports and their evidence."
    : "Review the status and details of incidents submitted from your account.";
  $("#export-csv").classList.toggle("hidden", !isAnalyst());
  $("#new-report-list").classList.toggle("hidden", isAnalyst());
  $$(".analyst-nav").forEach((element) => element.classList.toggle("hidden", !isAnalyst()));
  state.filter = "all";
  state.search = "";
  $("#search").value = "";
  switchView("overview");
  refreshData();
}

function switchAuthTab(name) {
  $$(".auth-tab").forEach((button) => {
    const active = button.dataset.tab === name;
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", String(active));
  });
  $("#login-form").classList.toggle("hidden", name !== "login");
  $("#register-form").classList.toggle("hidden", name !== "register");
  $("#auth-heading").innerHTML = name === "login"
    ? "Enter the<br><em>intelligence room.</em>"
    : "Join the<br><em>reporting network.</em>";
  $("#auth-subheading").textContent = name === "login"
    ? "Sign in to review reports and explore evidence-backed connections."
    : "Create a reporter account to submit and track suspicious digital interactions.";
}

function switchView(view) {
  if (!isAnalyst() && ["network", "activity"].includes(view)) view = "investigations";
  state.activeView = view;
  $$("[data-view-panel]").forEach((panel) => panel.classList.toggle("hidden", panel.dataset.viewPanel !== view));
  $$(".nav-item[data-view]").forEach((button) => button.classList.toggle("active", button.dataset.view === view));
  const labels = {
    overview: "Overview", investigations: isAnalyst() ? "Investigations" : "My reports",
    network: "Relationship map", activity: "Audit activity"
  };
  $("#breadcrumb-current").textContent = labels[view] || "Overview";
  if (view === "network") renderGraph("#network-graph", true);
  if (view === "activity") renderAudit();
  if (view === "investigations") renderRegister();
}

function openReportModal() {
  $("#report-msg").textContent = "";
  $("#report-form").reset();
  $("#report-modal").classList.remove("hidden");
  window.setTimeout(() => $("#r-title").focus(), 50);
}

function closeReportModal() {
  $("#report-modal").classList.add("hidden");
}

function closeIncidentDrawer() {
  $("#incident-drawer").classList.add("hidden");
  state.selectedIncidentId = null;
}

function updateNavigationCounts() {
  const count = state.incidents.length;
  $("#nav-case-count").textContent = String(count).padStart(2, "0");
  $("#filter-all-count").textContent = count;
  $("#filter-submitted-count").textContent = state.incidents.filter((item) => item.status === "submitted").length;
  $("#filter-reviewed-count").textContent = state.incidents.filter((item) => item.status === "reviewed").length;
  $("#filter-rejected-count").textContent = state.incidents.filter((item) => item.status === "rejected").length;
}

async function refreshData() {
  if (!state.user || state.loading) return;
  state.loading = true;
  const refreshButton = $("#refresh");
  if (refreshButton) refreshButton.disabled = true;
  try {
    const incidentPayload = await api("/api/incidents?limit=150");
    state.incidents = incidentPayload.incidents || [];
    updateNavigationCounts();
    renderRecentIncidents();
    renderRegister();
    if (isAnalyst()) {
      const [summary, graph, audit] = await Promise.all([
        api("/api/analytics/summary"),
        api("/api/graph"),
        api("/api/audit?limit=100")
      ]);
      state.graph = graph;
      state.audit = audit.events || [];
      $("#s-total").textContent = summary.total_incidents ?? 0;
      $("#s-pending").textContent = summary.submitted ?? 0;
      $("#s-indicators").textContent = summary.unique_indicators ?? 0;
      $("#s-shared").textContent = summary.shared_indicators ?? 0;
      renderGraph("#graph", false);
      renderSharedSignals();
      if (state.activeView === "network") renderGraph("#network-graph", true);
      if (state.activeView === "activity") renderAudit();
    } else {
      $("#register-count").textContent = "Showing " + state.incidents.length + " reports";
    }
  } catch (error) {
    toast(error.message);
  } finally {
    state.loading = false;
    if (refreshButton) refreshButton.disabled = false;
  }
}

function statusPill(status) {
  const label = status === "submitted" ? "Awaiting review" : status === "reviewed" ? "Reviewed" : "Rejected";
  return '<span class="status-pill ' + escapeHtml(status) + '">' + label + "</span>";
}

function caseRow(incident) {
  const count = Array.isArray(incident.indicators) ? incident.indicators.length : 0;
  const id = Number(incident.id);
  const category = CATEGORY_LABELS[incident.category] || incident.category || "Other";
  const source = SOURCE_LABELS[incident.source_channel] || incident.source_channel || "Other";
  return '<tr>' +
    '<td><div class="case-title-cell"><span class="case-id">#' + String(id).padStart(3, "0") + '</span><div class="case-title-copy"><b>' +
      escapeHtml(incident.title) + '</b><span>' + escapeHtml(category) + (incident.reporter ? " · " + escapeHtml(incident.reporter) : "") + '</span></div></div></td>' +
    '<td>' + count + (count === 1 ? " indicator" : " indicators") + '</td>' +
    '<td>' + escapeHtml(source) + '</td>' +
    '<td>' + escapeHtml(compactDate(incident.created_at)) + '</td>' +
    '<td>' + statusPill(incident.status) + '</td>' +
    '<td><button type="button" class="row-open" data-open-incident="' + id + '" aria-label="Open incident ' + id + '" title="Open record">↗</button></td>' +
  "</tr>";
}

function attachIncidentOpeners(container) {
  container.querySelectorAll("[data-open-incident]").forEach((button) => {
    button.addEventListener("click", () => openIncident(Number(button.dataset.openIncident)));
  });
}

function renderRecentIncidents() {
  const host = $("#recent-incidents");
  const rows = state.incidents.slice(0, 6);
  host.innerHTML = rows.length
    ? rows.map(caseRow).join("")
    : '<tr><td colspan="6" class="table-loading">No reports have been submitted yet.</td></tr>';
  attachIncidentOpeners(host);
}

function filteredIncidents() {
  const query = state.search.trim().toLowerCase();
  return state.incidents.filter((item) => {
    const matchesStatus = state.filter === "all" || item.status === state.filter;
    const searchable = [
      item.title, item.description, item.category, item.source_channel,
      ...(item.indicators || []).map((indicator) => indicator.value)
    ].join(" ").toLowerCase();
    return matchesStatus && (!query || searchable.includes(query));
  });
}

function renderRegister() {
  const host = $("#all-incidents");
  if (!host) return;
  const rows = filteredIncidents();
  host.innerHTML = rows.length
    ? rows.map(caseRow).join("")
    : '<tr><td colspan="6" class="table-loading">No reports match this view.</td></tr>';
  attachIncidentOpeners(host);
  $("#register-empty").classList.toggle("hidden", rows.length > 0);
  $("#register-count").textContent = "Showing " + rows.length + " of " + state.incidents.length + " reports";
  if (!isAnalyst()) {
    $$(".filter-tab").forEach((button) => button.classList.toggle("hidden", button.dataset.filter !== "all"));
  } else {
    $$(".filter-tab").forEach((button) => button.classList.remove("hidden"));
  }
}

function renderGraph(selector, expanded = false) {
  const host = $(selector);
  if (!host) return;
  const graph = state.graph;
  if (!graph || !graph.nodes || !graph.nodes.length) {
    host.innerHTML = '<div class="loading-state">No relationship data is available yet.</div>';
    updateGraphSummary(expanded);
    return;
  }

  const width = 900;
  const height = expanded ? 500 : 300;
  const incidentLimit = expanded ? 18 : 9;
  const indicatorLimit = expanded ? 18 : 9;
  const incidents = graph.nodes.filter((node) => node.kind === "incident").slice(0, incidentLimit);
  const indicators = graph.nodes.filter((node) => node.kind !== "incident")
    .sort((a, b) => (b.incident_count || 0) - (a.incident_count || 0))
    .slice(0, indicatorLimit);
  const visibleIds = new Set([...incidents, ...indicators].map((node) => node.id));
  const points = new Map();
  const spaced = (items, x) => items.forEach((node, index) => {
    const y = items.length === 1 ? height / 2 : 45 + index * ((height - 90) / (items.length - 1));
    points.set(node.id, { x, y });
  });
  spaced(incidents, 190);
  spaced(indicators, 700);

  const visibleEdges = graph.edges.filter((edge) => visibleIds.has(edge.source) && visibleIds.has(edge.target));
  const defs = '<defs>' +
    '<filter id="graphGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>' +
    '<linearGradient id="graphLink" x1="0" x2="1"><stop offset="0" stop-color="#74dfd0" stop-opacity=".5"/><stop offset="1" stop-color="#e7b66f" stop-opacity=".48"/></linearGradient>' +
    '</defs>';
  let svg = '<svg viewBox="0 0 ' + width + " " + height + '" role="img" aria-label="Evidence graph showing incident and indicator nodes">' + defs;
  svg += '<path class="graph-corner" d="M16 35V16H35 M865 16H884V35 M16 ' + (height - 35) + 'V' + (height - 16) + 'H35 M865 ' + (height - 16) + 'H884V' + (height - 35) + '"/>';
  svg += '<text x="190" y="18" fill="#607b7b" font-size="8" font-family="DM Mono" text-anchor="middle" letter-spacing="2">INCIDENTS</text>';
  svg += '<text x="700" y="18" fill="#87765e" font-size="8" font-family="DM Mono" text-anchor="middle" letter-spacing="2">INDICATORS</text>';

  visibleEdges.filter((edge) => edge.kind === "contains").forEach((edge) => {
    const start = points.get(edge.source);
    const end = points.get(edge.target);
    if (!start || !end) return;
    const bend = (start.x + end.x) / 2;
    svg += '<path class="graph-edge" d="M' + start.x + " " + start.y + " C" + bend + " " + start.y + " " + bend + " " + end.y + " " + end.x + " " + end.y + '"/>';
  });
  visibleEdges.filter((edge) => edge.kind === "related").forEach((edge) => {
    const start = points.get(edge.source);
    const end = points.get(edge.target);
    if (!start || !end) return;
    const mid = (start.y + end.y) / 2;
    const curve = Math.max(28, Math.abs(end.y - start.y) * .25);
    svg += '<path class="graph-edge related" d="M' + (start.x + 10) + " " + start.y + " C" + (start.x + 145) + " " + (mid - curve) + " " + (start.x + 145) + " " + (mid + curve) + " " + (start.x + 10) + " " + end.y + '"/>';
  });

  incidents.forEach((node, index) => {
    const point = points.get(node.id);
    const label = "CASE #" + node.id.slice(2);
    svg += '<g class="graph-node incident" data-graph-node="' + escapeHtml(node.id) + '" tabindex="0" role="button" aria-label="Open ' + label + '">';
    svg += '<circle class="node-halo" cx="' + point.x + '" cy="' + point.y + '" r="19"/><circle class="node-core" cx="' + point.x + '" cy="' + point.y + '" r="7"/>';
    svg += '<text class="node-label" x="' + point.x + '" y="' + (point.y + 31) + '">' + label + "</text>";
    svg += '<text class="node-sub" x="' + point.x + '" y="' + (point.y + 42) + '">' + escapeHtml(String(node.status || "submitted").toUpperCase()) + "</text>";
    svg += "</g>";
  });

  indicators.forEach((node) => {
    const point = points.get(node.id);
    const value = String(node.label || "");
    const label = value.length > 24 ? value.slice(0, 21) + "…" : value;
    const kind = String(node.kind || "indicator").toUpperCase();
    svg += '<g class="graph-node indicator" data-graph-node="' + escapeHtml(node.id) + '" tabindex="0" role="button" aria-label="Filter by ' + escapeHtml(kind + " " + value) + '">';
    svg += '<circle class="node-halo" cx="' + point.x + '" cy="' + point.y + '" r="19"/><circle class="node-core" cx="' + point.x + '" cy="' + point.y + '" r="7"/>';
    svg += '<text class="node-tag" x="' + point.x + '" y="' + (point.y - 18) + '">' + escapeHtml(kind) + "</text>";
    svg += '<text class="node-label" x="' + point.x + '" y="' + (point.y + 31) + '">' + escapeHtml(label) + "</text>";
    svg += '<text class="node-sub" x="' + point.x + '" y="' + (point.y + 42) + '">' + String(node.incident_count || 0) + " REPORTS</text>";
    svg += "</g>";
  });
  svg += "</svg>";
  host.innerHTML = svg;
  host.querySelectorAll("[data-graph-node]").forEach((element) => {
    const activate = () => activateGraphNode(element.dataset.graphNode);
    element.addEventListener("click", activate);
    element.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        activate();
      }
    });
  });
  updateGraphSummary(expanded);
}

function updateGraphSummary(expanded) {
  const graph = state.graph;
  const summary = graph ? graph.summary || {} : {};
  const count = graph && graph.nodes ? graph.nodes.length : 0;
  const relationships = summary.relationship_count ?? 0;
  const text = (summary.incident_count ?? 0) + " CASES  ·  " +
    (summary.indicator_count ?? 0) + " INDICATORS  ·  " + relationships + " LINKS";
  const target = expanded ? "#network-summary" : "#graph-summary";
  if ($(target)) $(target).textContent = text;
  if (expanded) $("#network-total").textContent = count + " NODES";
}

function activateGraphNode(nodeId) {
  if (nodeId.startsWith("i:")) {
    openIncident(Number(nodeId.slice(2)));
    return;
  }
  const parts = nodeId.split(":");
  const value = parts.slice(2).join(":");
  state.search = value;
  $("#search").value = value;
  state.filter = "all";
  $$(".filter-tab").forEach((button) => button.classList.toggle("active", button.dataset.filter === "all"));
  switchView("investigations");
  renderRegister();
  toast("Showing reports containing this exact indicator.");
}

function sharedIndicatorNodes() {
  if (!state.graph || !Array.isArray(state.graph.nodes)) return [];
  return state.graph.nodes
    .filter((node) => node.kind !== "incident" && (node.incident_count || 0) > 1)
    .sort((a, b) => (b.incident_count || 0) - (a.incident_count || 0));
}

function renderSharedSignals() {
  const nodes = sharedIndicatorNodes();
  const count = String(nodes.length).padStart(2, "0");
  $("#shared-signal-count").textContent = count;
  const markup = nodes.length ? nodes.slice(0, 5).map((node) =>
    '<button type="button" class="signal-item" data-signal-node="' + escapeHtml(node.id) + '">' +
      '<span class="signal-info"><span class="signal-type">' + escapeHtml(node.kind) + '</span>' +
      '<span class="signal-value">' + escapeHtml(node.label) + "</span></span>" +
      '<span class="signal-count">' + node.incident_count + "×</span></button>"
  ).join("") : '<div class="empty-inline">No repeated indicators found in the current reports.</div>';
  $("#shared-signals").innerHTML = markup;
  $("#shared-signals").querySelectorAll("[data-signal-node]").forEach((button) => {
    button.addEventListener("click", () => activateGraphNode(button.dataset.signalNode));
  });

  const evidence = $("#network-evidence");
  if (evidence) {
    evidence.innerHTML = nodes.length ? nodes.map((node) =>
      '<button class="evidence-card" type="button" data-signal-node="' + escapeHtml(node.id) + '">' +
        '<span class="signal-type">' + escapeHtml(node.kind) + '</span>' +
        '<strong>' + escapeHtml(node.label) + '</strong>' +
        '<small>Appears in ' + node.incident_count + " incidents · inspect reports ↗</small></button>"
    ).join("") : '<div class="empty-inline">No repeated indicators found.</div>';
    evidence.querySelectorAll("[data-signal-node]").forEach((button) => {
      button.addEventListener("click", () => activateGraphNode(button.dataset.signalNode));
    });
  }
}

async function openIncident(id) {
  try {
    const incident = await api("/api/incidents/" + encodeURIComponent(id));
    state.selectedIncidentId = id;
    $("#detail-title").textContent = "Case #" + String(incident.id).padStart(3, "0") + " · " + incident.title;
    const indicators = (incident.indicators || []).length
      ? incident.indicators.map((item) =>
        '<span class="detail-chip">' + escapeHtml(item.type) + " · " + escapeHtml(item.value) + "</span>"
      ).join("")
      : '<span class="detail-note">No indicators extracted from this report.</span>';
    $("#detail-body").innerHTML =
      '<div class="detail-block"><div class="detail-label">RECORD STATUS</div><div class="detail-meta">' +
        statusPill(incident.status) + '<span class="detail-chip">' + escapeHtml(CATEGORY_LABELS[incident.category] || incident.category) + '</span>' +
        '<span class="detail-chip">' + escapeHtml(SOURCE_LABELS[incident.source_channel] || incident.source_channel) + "</span></div></div>" +
      '<div class="detail-block"><div class="detail-label">REPORTED</div><div class="detail-value">' + escapeHtml(compactDate(incident.created_at, true)) +
        (incident.reporter ? " · " + escapeHtml(incident.reporter) : "") + "</div></div>" +
      '<div class="detail-block"><div class="detail-label">INCIDENT DESCRIPTION</div><div class="detail-value">' + escapeHtml(incident.description) + "</div></div>" +
      '<div class="detail-block"><div class="detail-label">EXTRACTED INDICATORS (' + (incident.indicators || []).length + ')</div><div class="detail-meta">' + indicators + "</div></div>" +
      '<div class="detail-block"><div class="detail-label">ANALYST REVIEW NOTE</div><div class="detail-note">' +
        escapeHtml(incident.review_note || "No review note has been recorded.") + "</div></div>" +
      '<div class="detail-block"><div class="detail-label">EVIDENCE STANDARD</div><div class="detail-note">An indicator match is an investigative lead. It does not prove identity, ownership, intent or wrongdoing.</div></div>';

    const canReview = isAnalyst() && incident.status === "submitted";
    $("#review-form").classList.toggle("hidden", !canReview);
    $("#review-note").value = "";
    $("#incident-drawer").classList.remove("hidden");
    window.setTimeout(() => $("#close-detail").focus(), 40);
  } catch (error) {
    toast(error.message);
  }
}

function actionLabel(action) {
  const labels = {
    "demo.seeded": "Synthetic demonstration data initialised",
    "incident.created": "Incident report submitted",
    "incident.reviewed": "Incident marked as reviewed",
    "incident.rejected": "Incident report rejected"
  };
  return labels[action] || String(action || "Workspace event").replaceAll(".", " ");
}

function renderAudit() {
  const host = $("#audit-list");
  if (!host) return;
  $("#audit-count").textContent = String(state.audit.length).padStart(2, "0");
  if (!state.audit.length) {
    host.innerHTML = '<div class="empty-state"><span class="empty-symbol">◷</span><b>No activity recorded</b><p>New report and review events will appear here.</p></div>';
    return;
  }
  host.innerHTML = state.audit.map((event) =>
    '<article class="audit-row"><div class="audit-time">' + escapeHtml(compactDate(event.created_at, true)) +
    '</div><div class="audit-main"><b>' + escapeHtml(actionLabel(event.action)) + '</b><p>' +
      (event.incident_id ? "Incident #" + escapeHtml(event.incident_id) + " · " : "") +
      escapeHtml(event.details && event.details.note ? event.details.note : event.details && event.details.indicator_count ? event.details.indicator_count + " indicators recorded" : "Event recorded in the audit history.") +
    '</p></div><div class="audit-actor">' + escapeHtml(event.actor || "System") + "</div></article>"
  ).join("");
}

async function exportCsv() {
  const button = $("#export-csv");
  button.disabled = true;
  try {
    const response = await fetch("/api/reports/export.csv", { credentials: "same-origin", cache: "no-store" });
    if (!response.ok) {
      if (response.status === 401) showAuth();
      const payload = await response.json().catch(() => ({}));
      throw new Error(payload.detail || "CSV export failed.");
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "scamgraph-incidents.csv";
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    toast("Incident register exported.");
  } catch (error) {
    toast(error.message);
  } finally {
    button.disabled = false;
  }
}

async function start() {
  try {
    await getCsrf();
    const healthResponse = await fetch("/api/health", { cache: "no-store" });
    const health = await healthResponse.json();
    $("#health").textContent = health.status === "ok" ? "SYSTEM OPERATIONAL" : "SYSTEM CHECK";
    const session = await api("/api/auth/me");
    showWorkspace(session.user);
  } catch {
    showAuth();
  }
}

// Authentication
$$(".auth-tab").forEach((button) => button.addEventListener("click", () => switchAuthTab(button.dataset.tab)));

$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = resolveSubmitButton(event);
  if (!button) return;
  button.disabled = true;
  $("#login-msg").textContent = "";
  $("#login-msg").style.color = "";
  try {
    const payload = await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: $("#login-email").value.trim(),
        password: $("#login-password").value
      })
    });
    showWorkspace(payload.user);
    toast("Workspace access granted.");
  } catch (error) {
    $("#login-msg").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

$("#register-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = resolveSubmitButton(event);
  if (!button) return;
  button.disabled = true;
  $("#reg-msg").textContent = "";
  try {
    const email = $("#reg-email").value.trim();
    await api("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({
        name: $("#reg-name").value.trim(),
        email,
        password: $("#reg-password").value
      })
    });
    $("#register-form").reset();
    $("#login-email").value = email;
    switchAuthTab("login");
    $("#login-msg").textContent = "Account created. You can now sign in.";
    $("#login-msg").style.color = "var(--green)";
    toast("Reporter account created.");
  } catch (error) {
    $("#reg-msg").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

async function signOut() {
  const buttons = [$("#logout"), $("#mobile-logout")].filter(Boolean);
  buttons.forEach((button) => { button.disabled = true; });
  try {
    await api("/api/auth/logout", { method: "POST" });
  } catch {
    // Local UI is reset even if the session has already expired server-side.
  } finally {
    buttons.forEach((button) => { button.disabled = false; });
  }
  closeIncidentDrawer();
  closeReportModal();
  showAuth();
  toast("You have signed out.");
}

$("#logout").addEventListener("click", signOut);
$("#mobile-logout").addEventListener("click", signOut);

// Navigation and workspace controls
$$("[data-view]").forEach((button) => button.addEventListener("click", () => switchView(button.dataset.view)));
$$("[data-view-link]").forEach((link) => link.addEventListener("click", (event) => {
  event.preventDefault();
  switchView("overview");
}));
$("#refresh").addEventListener("click", refreshData);
$("#search").addEventListener("input", (event) => {
  state.search = event.target.value;
  renderRegister();
});
$$(".filter-tab").forEach((button) => button.addEventListener("click", () => {
  state.filter = button.dataset.filter;
  $$(".filter-tab").forEach((item) => item.classList.toggle("active", item === button));
  renderRegister();
}));
$("#export-csv").addEventListener("click", exportCsv);

// Reporter intake and analyst review
$("#new-report").addEventListener("click", openReportModal);
$("#new-report-hero").addEventListener("click", openReportModal);
$("#new-report-list").addEventListener("click", openReportModal);
$("#close-report").addEventListener("click", closeReportModal);
$("#report-modal").addEventListener("click", (event) => {
  if (event.target === $("#report-modal")) closeReportModal();
});
$("#close-detail").addEventListener("click", closeIncidentDrawer);
$("#incident-drawer").addEventListener("click", (event) => {
  if (event.target === $("#incident-drawer")) closeIncidentDrawer();
});

$("#report-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = resolveSubmitButton(event);
  if (!button) return;
  button.disabled = true;
  $("#report-msg").textContent = "";
  try {
    await api("/api/incidents", {
      method: "POST",
      body: JSON.stringify({
        title: $("#r-title").value.trim(),
        description: $("#r-description").value.trim(),
        category: $("#r-category").value,
        source_channel: $("#r-source").value,
        indicators: []
      })
    });
    closeReportModal();
    toast("Your incident report has been submitted.");
    await refreshData();
    switchView("investigations");
  } catch (error) {
    $("#report-msg").textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

$("#review-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = resolveSubmitButton(event, 'button[name="decision"][value="reviewed"]');
  const incidentId = state.selectedIncidentId;
  if (!incidentId || !button) return;
  button.disabled = true;
  try {
    await api("/api/incidents/" + encodeURIComponent(incidentId) + "/review", {
      method: "POST",
      body: JSON.stringify({ decision: button.value, note: $("#review-note").value.trim() })
    });
    toast(button.value === "reviewed" ? "Review decision recorded." : "Report marked as rejected.");
    closeIncidentDrawer();
    await refreshData();
    if (isAnalyst()) switchView("activity");
  } catch (error) {
    toast(error.message);
  } finally {
    button.disabled = false;
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    closeReportModal();
    closeIncidentDrawer();
  }
});

window.addEventListener("resize", () => {
  if (!state.graph || !state.user || !isAnalyst()) return;
  renderGraph("#graph", false);
  if (state.activeView === "network") renderGraph("#network-graph", true);
});

start();