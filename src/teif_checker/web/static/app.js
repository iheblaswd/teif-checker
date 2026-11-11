// Shell: loading an invoice, calling the API, keeping the page state.
// report.js and agent.js plug into TEIF.onReport / TEIF.onSelect.
(function () {
  const MAX_BYTES = 2 * 1024 * 1024;
  const state = (TEIF.state = { xml: null, name: "", report: null, selected: null, history: [], mode: null });
  const listeners = { report: [], select: [], lang: [] };
  TEIF.on = (event, fn) => listeners[event].push(fn);
  const emit = (event) => listeners[event].forEach((fn) => fn(state));

  const $ = (id) => document.getElementById(id);
  TEIF.el = function (tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text; // never innerHTML: invoice content is untrusted
    return node;
  };

  function showError(key) {
    const box = $("error");
    if (!box) return;
    box.textContent = key ? TEIF.t(key) : "";
    box.hidden = !key;
  }

  TEIF.applyStrings = function () {
    document.documentElement.lang = TEIF.lang;
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      node.textContent = TEIF.t(node.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
      node.placeholder = TEIF.t(node.dataset.i18nPlaceholder);
    });
  };

  TEIF.check = async function (xml, name) {
    if (new Blob([xml]).size > MAX_BYTES) return showError("tooLarge");
    showError(null);
    $("file-name").textContent = TEIF.t("checking");
    try {
      const response = await fetch("/api/check?lang=" + TEIF.lang, {
        method: "POST", headers: { "Content-Type": "application/xml" }, body: xml,
      });
      if (!response.ok) throw new Error(response.status === 413 ? "tooLarge" : "failed");
      Object.assign(state, { xml, name, report: await response.json(), selected: null, history: [] });
      $("file-name").textContent = name;
      emit("report");
      emit("select");
    } catch (error) {
      $("file-name").textContent = state.name;
      showError(error.message === "tooLarge" ? "tooLarge" : "failed");
    }
  };

  TEIF.select = function (id) {
    state.selected = state.selected === id ? null : id;
    emit("select");
  };

  async function readFile(file) {
    if (!file) return;
    if (file.size > MAX_BYTES) return showError("tooLarge");
    TEIF.check(await file.text(), file.name);
  }

  $("file").addEventListener("change", (event) => {
    readFile(event.target.files[0]);
    event.target.value = ""; // allow re-selecting the same file after a fix
  });
  $("sample").addEventListener("click", async () => {
    try {
      const response = await fetch("/api/sample");
      if (!response.ok) throw new Error();
      TEIF.check(await response.text(), "exemple-FA-2026-00042.xml");
    } catch (error) {
      showError("failed");
    }
  });

  const report = $("report");
  report.addEventListener("dragover", (event) => {
    event.preventDefault();
    const zone = $("dropzone");
    if (zone) zone.classList.add("over");
  });
  report.addEventListener("dragleave", () => {
    const zone = $("dropzone");
    if (zone) zone.classList.remove("over");
  });
  report.addEventListener("drop", (event) => {
    event.preventDefault();
    readFile(event.dataTransfer.files[0]);
  });

  const lang = $("lang");
  if (lang) {
    lang.addEventListener("change", () => {
      TEIF.lang = lang.value;
      TEIF.applyStrings();
      emit("lang");
      // Findings are written by the engine in one language: check again.
      if (state.xml) TEIF.check(state.xml, state.name);
    });
  }

  fetch("/api/health").then((r) => r.json()).then((health) => {
    state.mode = health.agent;
    emit("lang");
  }).catch(() => {});

  TEIF.applyStrings();
})();
