(() => {
  "strict";

  const API_BASE = (() => {
    if (window.location.protocol === "file:") return "http://127.0.0.1:8000";
    if (window.location.pathname.startsWith("/ui")) return "";
    if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
      return window.location.port === "8000" ? "" : "http://127.0.0.1:8000";
    }
    return "";
  })();

  const state = {
    documents: [],
    records: [],
    logs: [],
    messages: [],
    crm: [],
    reasoning: [],
    providers: null,
    activeJob: null,
    pollTimer: null,
    documentFilter: "ALL",
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  async function api(path, options = {}) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), options.timeout || 15000);
    try {
      const response = await fetch(`${API_BASE}${path}`, {
        ...options,
        signal: controller.signal,
        headers: options.headers,
      });
      const text = await response.text();
      let payload = null;
      try { payload = text ? JSON.parse(text) : null; } catch { payload = text; }
      if (!response.ok) {
        const detail = payload?.detail || payload?.message || `Request failed (${response.status})`;
        throw new Error(typeof detail === "string" ? detail : "Request failed");
      }
      return payload;
    } finally {
      clearTimeout(timeout);
    }
  }

  function toast(message, type = "") {
    const node = document.createElement("div");
    node.className = `toast ${type}`;
    node.textContent = message;
    $("#toast-region").appendChild(node);
    setTimeout(() => node.remove(), 4200);
  }

  function statusClass(value) {
    return String(value || "unknown").toLowerCase().replaceAll(" ", "_");
  }

  function statusName(value) {
    return String(value || "Unknown").replaceAll("_", " ");
  }

  function confidence(value) {
    const number = Number(value);
    if (!Number.isFinite(number)) return "—";
    const percent = number <= 1 ? number * 100 : number;
    return `${Math.round(percent)}%`;
  }

  function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return String(value);
    return date.toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
  }

  function renderStats() {
    const grid = $("#stats-grid");
    const healthcare = state.documents.filter(d =>
      String(d.document_category || "").toUpperCase() === "HEALTHCARE"
    ).length;
    const rejected = state.documents.filter(d =>
      String(d.document_category || "").toUpperCase() === "NON_HEALTHCARE"
    ).length;
    const manual = state.documents.filter(d =>
      d.status === "MANUAL_REVIEW" || d.status === "REVIEW_REQUIRED"
    ).length;
    const failed = state.documents.filter(d => d.status === "FAILED").length;
    const stats = [
      ["▤", state.documents.length, "Documents analyzed", "All PDF intake", ""],
      ["✓", state.records.length, "Patient records", "Existing CRM records", ""],
      ["!", manual, "Manual review", "Awaiting validation", "REVIEW_REQUIRED"],
      ["×", failed + rejected, "Rejected or failed", "Rejection or technical failure", "REJECTED,FAILED"],
    ];
    grid.innerHTML = stats.map(([icon, value, label, note, filter]) => `
      <article class="stat-card ${filter ? "clickable" : ""}" ${filter ? `data-document-filter="${filter}"` : ""}>
        <div class="stat-top"><small>${escapeHtml(label)}</small><span class="stat-icon">${icon}</span></div>
        <strong>${value}</strong><small>${escapeHtml(note)}</small>
      </article>
    `).join("");
    $$("[data-document-filter]", grid).forEach(card => {
      card.addEventListener("click", () => openDocumentFilter(card.dataset.documentFilter));
    });
  }

  function documentTable(documents, includeSha = false) {
    if (!documents.length) {
      return `<tr><td colspan="${includeSha ? 7 : 6}" class="table-loading">No documents found.</td></tr>`;
    }
    return documents.map(doc => {
      const category = doc.document_category || "—";
      const confidenceValue = doc.confidence == null ? null : Number(doc.confidence);
      const percent = confidenceValue == null ? 0 : Math.round(confidenceValue <= 1 ? confidenceValue * 100 : confidenceValue);
      const sha = doc.sha256 ? `${String(doc.sha256).slice(0, 12)}…` : "—";
      return `
        <tr class="document-row" data-document-id="${escapeHtml(doc.id)}" style="cursor:pointer">
          <td><strong>${escapeHtml(doc.filename || "Untitled PDF")}</strong></td>
          <td>${escapeHtml(category.replaceAll("_", " "))}</td>
          <td>${escapeHtml(doc.document_type || "—")}</td>
          <td><span class="status-pill ${statusClass(doc.status)}">${escapeHtml(statusName(doc.status))}</span></td>
          <td><div class="confidence"><span>${Number.isFinite(percent) ? percent : 0}%</span><span class="confidence-bar"><i style="width:${Math.min(percent, 100)}%"></i></span></div></td>
          ${includeSha ? `<td title="${escapeHtml(doc.sha256 || "")}">${escapeHtml(sha)}</td>` : ""}
          <td>${escapeHtml(formatDate(doc.created_at))}</td>
        </tr>`;
    }).join("");
  }

  function renderDocuments() {
    $("#recent-documents").innerHTML = documentTable(state.documents.slice(0, 8));
    $("#all-documents").innerHTML = documentTable(state.documents, true);
    $$(".document-row").forEach(row => {
      row.addEventListener("click", () => openDocumentDetail(row.dataset.documentId));
    });
  }

  function openDocumentFilter(filter) {
    state.documentFilter = filter;
    showView("documents");
    $("#document-page-title").textContent =
      filter === "REJECTED,FAILED"
        ? "Rejected & Failed Documents"
        : filter === "REVIEW_REQUIRED"
          ? "Review Required Documents"
          : "Document history";
    $("#clear-document-filter").classList.toggle(
      "hidden",
      filter === "ALL",
    );
    $$(".filter-pill").forEach(pill => {
      pill.classList.toggle(
        "active",
        filter === "ALL"
          ? pill.dataset.documentFilter === "ALL"
          : pill.dataset.documentFilter === filter,
      );
    });
    const statuses = filter === "ALL"
      ? null
      : filter.split(",");
    const query = ($("#document-search")?.value || "").trim().toLowerCase();
    const filtered = state.documents.filter(doc => {
      const statusMatches = !statuses || statuses.includes(String(doc.status || "").toUpperCase());
      const searchMatches = !query || Object.values(doc).some(value =>
        String(value ?? "").toLowerCase().includes(query)
      );
      return statusMatches && searchMatches;
    });
    $("#all-documents").innerHTML = documentTable(filtered, true);
    $$(".document-row").forEach(row => {
      row.addEventListener("click", () => openDocumentDetail(row.dataset.documentId));
    });
  }

  async function openDocumentDetail(documentId) {
    if (!documentId) return;
    $("#detail-drawer").classList.add("open");
    $("#detail-drawer").setAttribute("aria-hidden", "false");
    $("#drawer-content").innerHTML = `<p class="table-loading">Loading document details...</p>`;
    try {
      const detail = await api(`/documents/${encodeURIComponent(documentId)}`, { timeout: 10000 });
      $("#drawer-title").textContent = detail.filename || "Document details";
      const classification = detail.classification || {};
      const extraction = detail.extraction || {};
      const failure = detail.status === "FAILED"
        ? (classification && Object.keys(classification).length ? classification : null)
        : null;
      $("#drawer-content").innerHTML = `
        <div class="result-summary">
          <div class="result-item"><span>Status</span><strong>${escapeHtml(statusName(detail.status))}</strong></div>
          <div class="result-item"><span>Confidence</span><strong>${escapeHtml(confidence(detail.confidence))}</strong></div>
          <div class="result-item"><span>Category</span><strong>${escapeHtml(detail.document_category || "—")}</strong></div>
          <div class="result-item"><span>Document type</span><strong>${escapeHtml(detail.document_type || "—")}</strong></div>
        </div>
        ${detail.status === "FAILED" && failure ? `
          <div class="extraction-block">
            <strong>Failure explanation</strong>
            <pre>${escapeHtml(JSON.stringify({
              document_name: detail.filename,
              processing_stage: failure.processing_stage || "Document processing",
              failure_category: failure.failure_category || "PROCESSING_FAILURE",
              reason: failure.reason || "The document could not be processed.",
              provider: failure.provider || "—",
              timestamp: failure.timestamp || detail.created_at,
              suggested_next_action: failure.suggested_next_action || "Retry after resolving the issue.",
            }, null, 2))}</pre>
          </div>` : ""}
        ${classification.rejection_reason ? `<div class="extraction-block"><strong>Rejection reason</strong><pre>${escapeHtml(classification.rejection_reason)}</pre></div>` : ""}
        ${extraction.fields ? `<div class="extraction-block"><strong>Extracted fields</strong><pre>${escapeHtml(JSON.stringify(extraction.fields, null, 2))}</pre></div>` : ""}
        ${detail.timings ? `<div class="extraction-block"><strong>Processing timings</strong><pre>${escapeHtml(JSON.stringify(detail.timings, null, 2))}</pre></div>` : ""}
        ${detail.linked_outputs?.crm_payload || detail.linked_outputs?.generated_message ? `<div class="extraction-block"><strong>CRM & generated message</strong><pre>${escapeHtml(JSON.stringify(detail.linked_outputs, null, 2))}</pre></div>` : ""}
        ${detail.processing_history?.length ? `<div class="extraction-block"><strong>Processing history</strong><pre>${escapeHtml(detail.processing_history.map(item => `${item.created_at || ""} | ${item.step_name || "Processing"} | ${item.status || ""} | ${item.message || ""}`).join("\n"))}</pre></div>` : ""}
        ${detail.status === "FAILED" || detail.status === "REVIEW_REQUIRED" ? `<button class="primary-button" id="retry-document">Retry analysis</button>` : ""}
      `;
      $("#retry-document")?.addEventListener("click", () => retryDocument(detail.sha256));
    } catch (error) {
      $("#drawer-content").innerHTML = `<div class="extraction-block"><strong>Unable to load details</strong><pre>${escapeHtml(error.message)}</pre></div>`;
    }
  }

  function retryDocument(sha256) {
    toast("Controlled retry is available by re-uploading the original PDF.", "success");
  }

  function renderRecords() {
    const query = ($("#record-search")?.value || "").trim().toLowerCase();
    const records = state.records.filter(record =>
      !query || Object.values(record).some(value => String(value ?? "").toLowerCase().includes(query))
    );
    $("#records-table").innerHTML = records.length ? records.map(record => `
      <tr>
        <td><strong>${escapeHtml(record.full_name || [record.first_name, record.last_name].filter(Boolean).join(" ") || "Unnamed")}</strong></td>
        <td>${escapeHtml(record.source || "—")}</td>
        <td>${escapeHtml(record.classification || "Pending")}</td>
        <td>${escapeHtml(record.priority || "—")}</td>
        <td><span class="status-pill ${record.validation_passed ? "success" : "processing"}">${record.validation_passed ? "Validated" : "Review"}</span></td>
        <td>${escapeHtml(formatDate(record.created_at))}</td>
      </tr>
    `).join("") : `<tr><td colspan="6" class="table-loading">No records found.</td></tr>`;
  }

  function renderActivity() {
    const container = $("#activity-list");
    if (!state.logs.length) {
      container.innerHTML = `<p class="table-loading">No processing activity yet.</p>`;
      return;
    }
    container.innerHTML = state.logs.slice(0, 100).map(log => {
      let message = log.message || log.status || "";
      if (/429|resource_exhausted|quota|api[_ -]?key|stack trace/i.test(message)) {
        message = "AI provider temporarily unavailable. Fallback or retry may be available.";
      }
      return `
      <div class="activity-item">
        <time>${escapeHtml(formatDate(log.created_at))}</time>
        <div><strong>${escapeHtml(log.step_name || "Processing")}</strong><p>${escapeHtml(message)}</p></div>
      </div>
    `}).join("");
  }

  function renderMessages() {
    const table = $("#messages-table");
    if (!table) return;
    table.innerHTML = state.messages.length ? state.messages.slice(0, 100).map(item => `
      <tr><td>${escapeHtml(item.channel || "—")}</td><td>${escapeHtml(item.subject || "—")}</td><td><span class="status-pill ${statusClass(item.status)}">${escapeHtml(statusName(item.status))}</span></td><td>${escapeHtml(formatDate(item.created_at))}</td></tr>
    `).join("") : `<tr><td colspan="4" class="table-loading">No generated messages found.</td></tr>`;
  }

  function renderCrm() {
    const table = $("#crm-table");
    if (!table) return;
    table.innerHTML = state.crm.length ? state.crm.slice(0, 100).map(item => `
      <tr><td>${escapeHtml(item.record_id || "—")}</td><td>${escapeHtml(item.endpoint || "—")}</td><td><span class="status-pill ${statusClass(item.status)}">${escapeHtml(statusName(item.status))}</span></td><td>${escapeHtml(item.response_code || "—")}</td><td>${escapeHtml(formatDate(item.created_at))}</td></tr>
    `).join("") : `<tr><td colspan="5" class="table-loading">No CRM output found.</td></tr>`;
  }

  function renderPipeline() {
    const container = $("#pipeline-list");
    if (!container) return;
    const events = state.reasoning.length ? state.reasoning : state.logs;
    if (!events.length) {
      container.innerHTML = `<p class="table-loading">No agent pipeline activity yet.</p>`;
      return;
    }
    container.innerHTML = events.slice(0, 100).map(item => {
      const title = item.llm_provider ? `Reasoning agent · ${item.llm_provider}` : (item.step_name || "Agent execution");
      let detail = item.reasoning || item.message || item.decision || item.status || "";
      if (/429|resource_exhausted|quota|api[_ -]?key/i.test(detail)) {
        detail = "AI provider temporarily unavailable. Processing will use fallback or remain available for retry.";
      }
      return `<div class="activity-item"><time>${escapeHtml(formatDate(item.created_at))}</time><div><strong>${escapeHtml(title)}</strong><p>${escapeHtml(detail)}</p></div></div>`;
    }).join("");
  }

  function renderProviders() {
    const status = state.providers;
    if (!status) return;
    [["primary", "primary-provider"], ["fallback", "fallback-provider"]].forEach(([key, prefix]) => {
      const provider = status[key];
      $(`#${prefix}-name`).textContent = provider.name;
      const unavailable = provider.temporarily_unavailable;
      $(`#${prefix}-status`).textContent = !provider.configured ? "Not configured" : (unavailable ? "Temporarily unavailable" : "Configured");
      $(`#${prefix}-status`).className = `badge ${unavailable || !provider.configured ? "warning" : "success"}`;
      $(`#${prefix}-details`).textContent = provider.configured
        ? (unavailable ? "The provider is paused after a temporary failure." : "Available for document analysis.")
        : "Credentials are not configured.";
    });
  }

  async function loadDashboard(force = false) {
    if (!force && state.documents.length) return;
    try {
      $("#api-status").textContent = "Loading data...";
      const [documents, records, logs, health, messages, crm, reasoning, providers] = await Promise.allSettled([
        api("/documents", { timeout: 10000 }),
        api("/records", { timeout: 10000 }),
        api("/logs/", { timeout: 10000 }),
        api("/health/", { timeout: 5000 }),
        api("/messages/", { timeout: 10000 }),
        api("/crm/", { timeout: 10000 }),
        api("/reasoning/", { timeout: 10000 }),
        api("/providers/status", { timeout: 5000 }),
      ]);
      state.documents = documents.status === "fulfilled" && Array.isArray(documents.value) ? documents.value : [];
      state.records = records.status === "fulfilled" && Array.isArray(records.value) ? records.value : [];
      state.logs = logs.status === "fulfilled" && Array.isArray(logs.value) ? logs.value : [];
      state.messages = messages.status === "fulfilled" && Array.isArray(messages.value) ? messages.value : [];
      state.crm = crm.status === "fulfilled" && Array.isArray(crm.value) ? crm.value : [];
      state.reasoning = reasoning.status === "fulfilled" && Array.isArray(reasoning.value) ? reasoning.value : [];
      state.providers = providers.status === "fulfilled" ? providers.value : null;
      renderStats();
      renderDocuments();
      renderRecords();
      renderActivity();
      renderMessages();
      renderCrm();
      renderPipeline();
      renderProviders();
      $("#api-status").textContent = health.status === "fulfilled" ? "API connected" : "Limited connectivity";
      if (documents.status === "rejected" || records.status === "rejected") {
        toast("Some dashboard data could not be loaded.", "error");
      }
    } catch (error) {
      $("#api-status").textContent = "API unavailable";
      toast(error.message, "error");
    }
  }

  function showView(viewName) {
    $$(".view").forEach(view => view.classList.remove("active"));
    $$(".nav-item").forEach(item => item.classList.toggle("active", item.dataset.view === viewName));
    $(`#${viewName}-view`)?.classList.add("active");
    $("#sidebar").classList.remove("open");
    const titles = {
      dashboard: "Intelligence overview",
      documents: "Document history",
      records: "Patient & lead records",
      activity: "Processing activity",
      pipeline: "Agent Pipeline",
      messages: "Generated Messages",
      crm: "CRM Output",
      providers: "AI Providers",
    };
    $("#page-title").textContent = titles[viewName] || "Intelligence overview";
  }

  function setUploadProgress(percent, message, name) {
    $("#upload-progress").classList.remove("hidden");
    $("#progress-percent").textContent = `${percent}%`;
    $("#progress-bar").style.width = `${percent}%`;
    $("#progress-message").textContent = message;
    if (name) $("#progress-name").textContent = name;
  }

  function renderJobResult(job) {
    const result = job.result;
    const classification = result?.classification || {};
    const status = job.status || classification.document_category || "COMPLETED";
    const statusEl = $("#result-status");
    statusEl.textContent = statusName(status);
    statusEl.className = `badge ${statusClass(status)}`;

    $("#result-empty").classList.add("hidden");
    $("#result-content").classList.remove("hidden");
    $("#result-content").innerHTML = `
      <div class="result-summary">
        <div class="result-item"><span>Document type</span><strong>${escapeHtml(classification.document_type || "—")}</strong></div>
        <div class="result-item"><span>Confidence</span><strong>${escapeHtml(confidence(classification.confidence))}</strong></div>
        <div class="result-item"><span>Category</span><strong>${escapeHtml(classification.document_category || "—")}</strong></div>
        <div class="result-item"><span>Manual review</span><strong>${classification.requires_manual_review ? "Required" : "Not required"}</strong></div>
      </div>
      ${classification.rejection_reason ? `<div class="extraction-block"><strong>Rejection reason</strong><pre>${escapeHtml(classification.rejection_reason)}</pre></div>` : ""}
      ${job.duplicate ? `<div class="extraction-block"><strong>Duplicate detected</strong><pre>Duplicate detected — previous analysis retrieved. No AI tokens consumed.</pre></div>` : ""}
      ${result?.extraction ? `<div class="extraction-block"><strong>Extracted fields</strong><pre>${escapeHtml(JSON.stringify(result.extraction.fields || {}, null, 2))}</pre></div>` : ""}
      ${result?.timings_ms ? `<div class="extraction-block"><strong>Processing timings</strong><pre>${escapeHtml(JSON.stringify(result.timings_ms, null, 2))}</pre></div>` : ""}
      ${result?.linked_outputs?.crm || result?.linked_outputs?.message ? `<div class="extraction-block"><strong>Linked outputs</strong><pre>${escapeHtml(JSON.stringify(result.linked_outputs, null, 2))}</pre></div>` : ""}
    `;
  }

  async function pollJob(jobId) {
    clearTimeout(state.pollTimer);
    try {
      const payload = await api(`/jobs/${encodeURIComponent(jobId)}`, { timeout: 8000 });
      const job = payload.data;
      const processing = job.status === "PROCESSING";
      setUploadProgress(
        job.progress || (processing ? 55 : 100),
        job.message || (processing ? "Analyzing document..." : "Processing complete"),
      );
      if (processing) {
        state.pollTimer = setTimeout(() => pollJob(jobId), 2500);
        return;
      }
      clearTimeout(state.pollTimer);
      state.activeJob = job;
      if (job.status === "FAILED") {
        setUploadProgress(100, job.message || "Processing failed");
        $("#result-status").textContent = "Failed";
        $("#result-status").className = "badge danger";
        const failure = job.failure || {};
        $("#result-empty").classList.add("hidden");
        $("#result-content").classList.remove("hidden");
        $("#result-content").innerHTML = `
          <div class="extraction-block">
            <strong>Processing failure</strong>
            <pre>${escapeHtml(JSON.stringify({
              document_name: failure.document_name || "Uploaded PDF",
              processing_stage: failure.processing_stage || "Document processing",
              failure_category: failure.failure_category || "PROCESSING_FAILURE",
              reason: failure.reason || "The document could not be processed.",
              provider: failure.provider || "—",
              timestamp: failure.timestamp || new Date().toISOString(),
              suggested_next_action: failure.suggested_next_action || "Retry the upload.",
            }, null, 2))}</pre>
          </div>
        `;
        toast("Processing failed — see the detailed AI Result.", "error");
      } else {
        setUploadProgress(100, "Analysis complete");
        if (job.result) renderJobResult(job);
        toast(job.duplicate ? "Duplicate detected — previous analysis retrieved. No AI tokens consumed." : "Document analysis complete.", "success");
      }
      await loadDashboard(true);
    } catch (error) {
      toast(error.message, "error");
      setUploadProgress(0, "Unable to read job status");
    }
  }

  async function uploadPdf(file) {
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      toast("Only PDF files are accepted.", "error");
      return;
    }
    const form = new FormData();
    form.append("file", file);
    setUploadProgress(8, "Uploading securely...", file.name);
    try {
      const payload = await api("/pipeline/upload-pdf", {
        method: "POST",
        body: form,
        timeout: 30000,
      });
      setUploadProgress(35, "PDF accepted; analysis started...", file.name);
      pollJob(payload.job_id);
    } catch (error) {
      setUploadProgress(0, "Upload failed");
      toast(error.message, "error");
    }
  }

  function setupUpload() {
    const dropzone = $("#dropzone");
    const input = $("#pdf-input");
    dropzone.addEventListener("click", () => input.click());
    dropzone.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") input.click();
    });
    input.addEventListener("change", () => uploadPdf(input.files[0]));
    ["dragenter", "dragover"].forEach(name => dropzone.addEventListener(name, event => {
      event.preventDefault();
      dropzone.classList.add("dragover");
    }));
    ["dragleave", "drop"].forEach(name => dropzone.addEventListener(name, event => {
      event.preventDefault();
      dropzone.classList.remove("dragover");
    }));
    dropzone.addEventListener("drop", event => uploadPdf(event.dataTransfer.files[0]));
  }

  function setupNavigation() {
    $$(".nav-item").forEach(button => button.addEventListener("click", () => showView(button.dataset.view)));
    $$("[data-view-link]").forEach(button => button.addEventListener("click", () => showView(button.dataset.viewLink)));
    $("#open-upload").addEventListener("click", () => {
      showView("dashboard");
      $("#dropzone").scrollIntoView({ behavior: "smooth", block: "center" });
    });
    $("#menu-button").addEventListener("click", () => $("#sidebar").classList.toggle("open"));
    $("#refresh-button").addEventListener("click", async () => {
      await loadDashboard(true);
      toast("Dashboard refreshed.", "success");
    });
    $("#close-drawer").addEventListener("click", closeDocumentDetail);
    $("#drawer-backdrop").addEventListener("click", closeDocumentDetail);
  }

  function closeDocumentDetail() {
    $("#detail-drawer").classList.remove("open");
    $("#detail-drawer").setAttribute("aria-hidden", "true");
  }

  function exportDocumentsCsv() {
    const headers = [
      "filename",
      "document_category",
      "document_type",
      "status",
      "confidence",
      "sha256",
      "created_at",
    ];
    const rows = state.documents.map(doc => [
      doc.filename,
      doc.document_category,
      doc.document_type,
      doc.status,
      doc.confidence,
      doc.sha256,
      doc.created_at,
    ].map(value => `"${String(value ?? "").replaceAll('"', '""')}"`).join(","));
    const csv = [headers.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "medintel_documents.csv";
    link.click();
    URL.revokeObjectURL(url);
  }

  function setupSearch() {
    $("#document-search").addEventListener("input", event => {
      openDocumentFilter(state.documentFilter);
    });
    $$(".filter-pill").forEach(pill => {
      pill.addEventListener("click", () => openDocumentFilter(pill.dataset.documentFilter));
    });
    $("#clear-document-filter").addEventListener("click", () => openDocumentFilter("ALL"));
    $("#export-documents").addEventListener("click", exportDocumentsCsv);
    $$(".text-button[data-view-link]").forEach(button => {
      button.addEventListener("click", () => openDocumentFilter("ALL"));
    });
    $("#record-search").addEventListener("input", renderRecords);
  }

  setupNavigation();
  setupUpload();
  setupSearch();
  loadDashboard();
})();
