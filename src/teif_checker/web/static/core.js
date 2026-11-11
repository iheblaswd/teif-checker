// Core: page state, API calls, events and view switching.
// Each feature lives in its own file and subscribes with TEIF.on(event, fn):
//   "invoices" the list changed      "detail"  the open invoice changed
//   "finding"  a problem was selected "view"   invoices / audit / clients
//   "lang"     the language changed
(function () {
  const state = (TEIF.state = {
    view: "invoices", filter: null, search: "", invoices: [], counts: {}, current: null,
    selected: null, history: [], mode: null,
  });
  const listeners = {};
  TEIF.on = (event, fn) => (listeners[event] = listeners[event] || []).push(fn);
  TEIF.emit = (event) => (listeners[event] || []).forEach((fn) => fn(state));
  const $ = (TEIF.$ = (id) => document.getElementById(id));

  TEIF.el = function (tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text; // never innerHTML: invoice content is untrusted
    return node;
  };

  TEIF.api = async function (path, options) {
    const response = await fetch(path, options);
    if (!response.ok) {
      const error = new Error("HTTP " + response.status);
      error.status = response.status;
      throw error;
    }
    return response.json();
  };

  TEIF.money = function (total, currency) {
    const value = Number(total);
    if (!total || Number.isNaN(value)) return "";
    const digits = currency === "TND" ? 3 : 2;
    const text = value.toLocaleString(TEIF.lang === "en" ? "en-GB" : "fr-FR",
      { minimumFractionDigits: digits, maximumFractionDigits: digits });
    return currency ? text + " " + currency : text;
  };

  TEIF.date = function (iso) {
    if (!iso) return "";
    const parsed = new Date(iso + "T00:00:00");
    return Number.isNaN(parsed.getTime()) ? "" : parsed.toLocaleDateString(
      TEIF.lang === "en" ? "en-GB" : "fr-FR", { day: "numeric", month: "long", year: "numeric" });
  };

  TEIF.refresh = async function () {
    const query = state.filter ? "?status=" + state.filter : "";
    const body = await TEIF.api("/api/invoices" + query);
    state.invoices = body.invoices;
    state.counts = body.counts;
    TEIF.emit("invoices");
  };

  TEIF.open = async function (id) {
    try {
      state.current = await TEIF.api("/api/invoices/" + id + "?lang=" + TEIF.lang);
    } catch (error) {
      state.current = null; // deleted meanwhile
    }
    state.selected = null;
    state.history = [];
    showDetail();
    TEIF.emit("detail");
    TEIF.emit("invoices");
  };

  TEIF.close = function () {
    state.current = null;
    state.selected = null;
    showDetail();
    TEIF.emit("detail");
  };

  TEIF.selectFinding = function (id) {
    state.selected = state.selected === id ? null : id;
    TEIF.emit("finding");
  };

  function showDetail() {
    $("detail").hidden = !state.current;
    $("detail-empty").hidden = Boolean(state.current);
  }

  TEIF.setView = function (view) {
    state.view = view;
    const invoices = view === "invoices";
    $("list-pane").hidden = !invoices;
    $("detail-pane").hidden = !invoices;
    ["audit", "clients"].forEach((name) => {
      const pane = $(name + "-pane");
      if (pane) pane.hidden = view !== name;
    });
    document.querySelectorAll(".nav-item").forEach((item) => {
      if (item.dataset.view === view) item.setAttribute("aria-current", "page");
      else item.removeAttribute("aria-current");
    });
    TEIF.emit("view");
  };

  TEIF.applyStrings = function () {
    document.documentElement.lang = TEIF.lang;
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      node.textContent = TEIF.t(node.dataset.i18n);
    });
    const mode = $("agent-mode");
    if (mode) mode.textContent = state.mode ? TEIF.t(state.mode === "ai" ? "modeAi" : "modeOffline") : "";
  };

  document.querySelectorAll(".nav-item").forEach((item) => {
    item.addEventListener("click", () => TEIF.setView(item.dataset.view));
  });

  const lang = $("lang");
  if (lang) {
    lang.addEventListener("change", () => {
      TEIF.lang = lang.value;
      TEIF.applyStrings();
      TEIF.emit("lang");
      TEIF.emit("invoices");
      if (state.current) TEIF.open(state.current.invoice.id); // findings are written in one language
      TEIF.emit("view");
    });
  }

  TEIF.applyStrings();
  TEIF.api("/api/health").then((health) => {
    state.mode = health.agent;
    TEIF.applyStrings();
  }).catch(() => {});

  // Once every feature file has registered, load the workspace and open the
  // most recent invoice so the page never starts empty when there is data.
  window.addEventListener("DOMContentLoaded", async () => {
    try {
      await TEIF.refresh();
      if (state.invoices.length && !state.current) TEIF.open(state.invoices[0].id);
    } catch (error) { /* the list stays empty; importing will report the problem */ }
  });
})();
