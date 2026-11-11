// The open invoice: who, how much, its verdict, and where it stands on the way to TTN.
(function () {
  const el = TEIF.el;

  function head(invoice) {
    const box = TEIF.$("detail-head");
    box.className = "detail-head";
    const who = [invoice.customer, TEIF.date(invoice.issued)].filter(Boolean).join(" · ");
    const line = el("div", "line");
    line.append(el("h2", "", invoice.number || invoice.name || TEIF.t("noNumber")),
      el("span", "chip " + invoice.status, TEIF.t("status")[invoice.status]));
    const total = TEIF.money(invoice.total, invoice.currency);
    box.replaceChildren(...[
      who ? el("div", "muted", who) : null, line,
      total ? el("div", "total", total) : null, el("div", "note", invoice.name),
    ].filter(Boolean));
  }

  function journey(steps, invoice) {
    TEIF.$("journey").replaceChildren(...steps.map((step) => {
      const label = step.state === "blocked"
        ? TEIF.t("blocked", { n: invoice.errors }) : TEIF.t("journey")[step.step];
      return el("li", step.state, label);
    }));
  }

  TEIF.on("detail", (state) => {
    if (!state.current) return;
    head(state.current.invoice);
    journey(state.current.journey, state.current.invoice);
  });
})();
