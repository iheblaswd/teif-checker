// The audit view: what to fix first across every imported invoice.
(function () {
  const el = TEIF.el;
  const SHOWN = 6;

  function kpi(value, label, kind) {
    const box = el("div", "kpi " + kind);
    box.append(el("strong", "", String(value)), el("span", "muted", label));
    return box;
  }

  function invoiceLinks(problem) {
    const box = el("div", "links");
    problem.invoices.slice(0, SHOWN).forEach((invoice) => {
      const link = el("button", "link", invoice.label);
      link.type = "button";
      link.addEventListener("click", () => {
        TEIF.setView("invoices");
        TEIF.open(invoice.id);
      });
      box.append(link);
    });
    if (problem.files > SHOWN) box.append(el("span", "note", TEIF.t("more", { n: problem.files - SHOWN })));
    return box;
  }

  function table(ranking) {
    const wrap = el("div", "table-wrap");
    const tableNode = el("table");
    const head = el("tr");
    ["colProblem", "colInvoices", "colFix"].forEach((key) => {
      const th = el("th", "", TEIF.t(key));
      th.scope = "col";
      head.append(th);
    });
    const thead = el("thead");
    thead.append(head);
    const body = el("tbody");
    ranking.forEach((problem) => {
      const row = el("tr");
      const what = el("td");
      what.append(el("span", "chip " + problem.severity, TEIF.t("severity")[problem.severity]),
        el("div", "title", problem.message), el("div", "note", problem.code));
      const count = el("td");
      count.append(el("strong", "", String(problem.files)), invoiceLinks(problem));
      row.append(what, count, el("td", "", problem.fix));
      body.append(row);
    });
    tableNode.append(thead, body);
    wrap.append(tableNode);
    return wrap;
  }

  async function render(state) {
    if (state.view !== "audit") return;
    const pane = TEIF.$("audit-pane");
    let audit;
    try {
      audit = await TEIF.api("/api/audit?lang=" + TEIF.lang);
    } catch (error) {
      return pane.replaceChildren(el("p", "status error", TEIF.t("askFailed")));
    }
    const title = el("div");
    title.append(el("h1", "", TEIF.t("auditTitle")), el("p", "muted", TEIF.t("auditLead")));
    if (!audit.files) return pane.replaceChildren(title, el("p", "", TEIF.t("auditEmpty")));
    const kpis = el("div", "kpis");
    const labels = TEIF.t("kpi");
    kpis.append(kpi(audit.files, labels.files, ""), kpi(audit.compliant, labels.compliant, "compliant"),
      kpi(audit.review, labels.review, "review"), kpi(audit.rejected, labels.rejected, "rejected"));
    pane.replaceChildren(title, kpis,
      audit.ranking.length ? table(audit.ranking) : el("p", "", TEIF.t("auditClean")));
  }

  TEIF.on("view", render);
})();
