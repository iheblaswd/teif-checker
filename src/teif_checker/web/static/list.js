// The invoice list: one row per invoice with its verdict.
(function () {
  const el = TEIF.el;

  function row(invoice, current) {
    const button = el("button", "invoice");
    button.type = "button";
    if (current) button.setAttribute("aria-current", "true");
    button.addEventListener("click", () => TEIF.open(invoice.id));

    const top = el("span", "top");
    top.append(el("span", "number", invoice.number || invoice.name || TEIF.t("noNumber")),
      el("span", "chip " + invoice.status, TEIF.t("status")[invoice.status]));
    const details = [invoice.customer, TEIF.money(invoice.total, invoice.currency)].filter(Boolean).join(" · ");
    button.append(top);
    if (details) button.append(el("span", "muted", details));
    return button;
  }

  TEIF.on("invoices", (state) => {
    const currentId = state.current ? state.current.invoice.id : null;
    TEIF.$("invoice-list").replaceChildren(...state.invoices.map((invoice) => row(invoice, invoice.id === currentId)));
    TEIF.$("list-empty").hidden = state.invoices.length > 0 || Boolean(state.counts.all);
  });
})();
