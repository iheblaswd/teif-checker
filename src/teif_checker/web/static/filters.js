// Filter buttons with the number of invoices per verdict.
(function () {
  const el = TEIF.el;

  function button(label, count, value, state) {
    const node = el("button", "button", label + " " + (count || 0));
    node.type = "button";
    node.setAttribute("aria-pressed", String(state.filter === value));
    node.addEventListener("click", () => {
      state.filter = value;
      TEIF.refresh();
    });
    return node;
  }

  TEIF.on("invoices", (state) => {
    const box = TEIF.$("filters");
    if (!state.counts.all) return box.replaceChildren();
    box.replaceChildren(
      button(TEIF.t("filterAll"), state.counts.all, null, state),
      ...["rejected", "review", "compliant"].map(
        (status) => button(TEIF.t("filter")[status], state.counts[status], status, state)),
    );
  });
})();
