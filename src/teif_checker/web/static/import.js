// Importing: several XML files, ZIP archives, drag and drop, and the examples.
(function () {
  const el = TEIF.el;
  const $ = TEIF.$;
  const MAX_XML = 2 * 1024 * 1024;
  const MAX_ZIP = 20 * 1024 * 1024;

  function status(text, isError) {
    const node = $("import-status");
    node.textContent = text || "";
    node.className = "status" + (isError ? " error" : "");
  }

  async function importFiles(files) {
    if (!files.length) return;
    status(TEIF.t("importing"));
    let imported = [];
    const skipped = [];
    for (const file of files) {
      const zip = /\.zip$/i.test(file.name);
      if (file.size > (zip ? MAX_ZIP : MAX_XML)) {
        skipped.push(file.name + " (" + TEIF.t("tooLarge") + ")");
        continue;
      }
      try {
        if (zip) {
          const body = await TEIF.api("/api/invoices/zip?lang=" + TEIF.lang, { method: "POST", body: file });
          imported = imported.concat(body.imported);
          body.skipped.forEach((entry) => skipped.push(entry.name));
        } else {
          const body = await TEIF.api(
            "/api/invoices?lang=" + TEIF.lang + "&name=" + encodeURIComponent(file.name),
            { method: "POST", body: file });
          imported.push(body.invoice);
        }
      } catch (error) {
        skipped.push(file.name + (zip && error.status === 422 ? " (" + TEIF.t("notZip") + ")" : ""));
      }
    }
    await done(imported, skipped);
  }

  async function done(imported, skipped) {
    const parts = [TEIF.t("imported", { n: imported.length })];
    if (skipped.length) parts.push(TEIF.t("skipped", { n: skipped.length, names: skipped.slice(0, 5).join(", ") }));
    status(parts.join(" · "), !imported.length && skipped.length > 0);
    TEIF.state.filter = null; // show what was just imported, whatever its verdict
    await TEIF.refresh();
    if (imported.length) TEIF.open(imported[0].id);
  }

  function build() {
    const box = $("import");
    const input = el("input", "visually-hidden");
    input.type = "file";
    input.id = "file";
    input.multiple = true;
    input.accept = ".xml,.zip,text/xml,application/xml,application/zip";
    input.addEventListener("change", () => {
      importFiles(Array.from(input.files));
      input.value = ""; // allow importing the same file again after a fix
    });
    const label = el("label", "button primary", TEIF.t("importFiles"));
    label.htmlFor = "file";
    const samples = el("button", "button", TEIF.t("loadSamples"));
    samples.type = "button";
    samples.addEventListener("click", async () => {
      status(TEIF.t("importing"));
      try {
        const body = await TEIF.api("/api/invoices/sample?lang=" + TEIF.lang, { method: "POST" });
        await done(body.imported, []);
      } catch (error) {
        status(TEIF.t("importFailed", { name: TEIF.t("loadSamples") }), true);
      }
    });
    box.replaceChildren(input, label, samples);
  }

  const pane = $("list-pane");
  pane.addEventListener("dragover", (event) => {
    event.preventDefault();
    pane.classList.add("over");
  });
  pane.addEventListener("dragleave", () => pane.classList.remove("over"));
  pane.addEventListener("drop", (event) => {
    event.preventDefault();
    pane.classList.remove("over");
    importFiles(Array.from(event.dataTransfer.files));
  });

  TEIF.on("lang", () => {
    status(""); // the last import message was written in the previous language
    build();
  });
  build();
})();
