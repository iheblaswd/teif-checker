// Deleting the open invoice, with a second click to confirm (no browser dialog).
(function () {
  const el = TEIF.el;

  function render(state, confirming) {
    const box = TEIF.$("detail-actions");
    if (!state.current) return box.replaceChildren();
    if (!confirming) {
      const remove = el("button", "button quiet", TEIF.t("remove"));
      remove.type = "button";
      remove.addEventListener("click", () => render(state, true));
      return box.replaceChildren(remove);
    }
    const confirm = el("button", "button danger", TEIF.t("removeConfirm"));
    confirm.type = "button";
    confirm.addEventListener("click", async () => {
      const id = state.current.invoice.id;
      try {
        await TEIF.api("/api/invoices/" + id, { method: "DELETE" });
      } catch (error) { /* already gone: refresh below shows the truth */ }
      TEIF.close();
      await TEIF.refresh();
      if (state.invoices.length) TEIF.open(state.invoices[0].id);
    });
    const cancel = el("button", "button", TEIF.t("cancel"));
    cancel.type = "button";
    cancel.addEventListener("click", () => render(state, false));
    box.replaceChildren(confirm, cancel);
    confirm.focus();
  }

  TEIF.on("detail", (state) => render(state, false));
})();
