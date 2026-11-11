// Deleting every invoice of the workspace, with a second click that states
// how many will go (no browser dialog).
(function () {
  const el = TEIF.el;
  let confirming = false;

  function render(state) {
    const box = TEIF.$("list-actions");
    const total = state.counts.all || 0;
    if (!total) {
      confirming = false;
      return box.replaceChildren();
    }
    if (!confirming) {
      const clear = el("button", "button quiet", TEIF.t("clearAll"));
      clear.type = "button";
      clear.addEventListener("click", () => {
        confirming = true;
        render(state);
      });
      return box.replaceChildren(clear);
    }
    const confirm = el("button", "button danger", TEIF.t("clearConfirm", { n: total }));
    confirm.type = "button";
    confirm.addEventListener("click", async () => {
      confirming = false;
      try {
        await TEIF.api("/api/invoices?confirm=all", { method: "DELETE" });
      } catch (error) { /* the refresh below shows what is really left */ }
      state.filter = null;
      TEIF.close();
      await TEIF.refresh();
    });
    const cancel = el("button", "button", TEIF.t("cancel"));
    cancel.type = "button";
    cancel.addEventListener("click", () => {
      confirming = false;
      render(state);
    });
    box.replaceChildren(el("p", "note", TEIF.t("clearWarning")), confirm, cancel);
    confirm.focus();
  }

  TEIF.on("invoices", render);
})();
