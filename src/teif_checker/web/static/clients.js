// The customers view: who you invoice, and which customer records need fixing.
(function () {
  const el = TEIF.el;
  const SHOWN = 8;

  function invoiceLinks(client) {
    const box = el("div", "links");
    client.invoices.slice(0, SHOWN).forEach((invoice) => {
      const link = el("button", "link", invoice.label);
      link.type = "button";
      link.addEventListener("click", () => {
        TEIF.setView("invoices");
        TEIF.open(invoice.id);
      });
      box.append(link, el("span", "chip " + invoice.status, TEIF.t("status")[invoice.status]));
    });
    if (client.count > SHOWN) box.append(el("span", "note", TEIF.t("more", { n: client.count - SHOWN })));
    return box;
  }

  function record(client) {
    const cell = el("td");
    if (!client.issues.length) {
      cell.append(el("span", "muted", TEIF.t("recordOk")));
      return cell;
    }
    client.issues.forEach((issue) => {
      const block = el("div", "issue");
      block.append(el("span", "chip " + issue.severity, TEIF.t("severity")[issue.severity]),
        el("div", "title", issue.message), el("div", "", issue.fix));
      cell.append(block);
    });
    return cell;
  }

  function table(clients) {
    const wrap = el("div", "table-wrap");
    const tableNode = el("table");
    const head = el("tr");
    ["colClient", "colInvoices", "colTotal", "colRecord"].forEach((key) => {
      const th = el("th", "", TEIF.t(key));
      th.scope = "col";
      head.append(th);
    });
    const thead = el("thead");
    thead.append(head);
    const body = el("tbody");
    clients.forEach((client) => {
      const row = el("tr");
      const who = el("td");
      who.append(el("div", "title", client.name || TEIF.t("unknownClient")),
        el("div", "note", client.identifier || TEIF.t("noIdentifier")));
      const invoices = el("td");
      invoices.append(el("strong", "", String(client.count)), invoiceLinks(client));
      const total = el("td", "", client.totals.map((t) => TEIF.money(t.total, t.currency)).join(" + "));
      row.append(who, invoices, total, record(client));
      body.append(row);
    });
    tableNode.append(thead, body);
    wrap.append(tableNode);
    return wrap;
  }

  async function render(state) {
    if (state.view !== "clients") return;
    const pane = TEIF.$("clients-pane");
    let data;
    try {
      data = await TEIF.api("/api/clients?lang=" + TEIF.lang);
    } catch (error) {
      return pane.replaceChildren(el("p", "status error", TEIF.t("askFailed")));
    }
    const title = el("div");
    title.append(el("h1", "", TEIF.t("clientsTitle")), el("p", "muted", TEIF.t("clientsLead")));
    if (!data.clients.length) return pane.replaceChildren(title, el("p", "", TEIF.t("clientsEmpty")));
    const summary = el("p", data.to_fix ? "status error" : "status",
      data.to_fix ? TEIF.t("clientsToFix", { n: data.to_fix }) : TEIF.t("clientsAllGood"));
    pane.replaceChildren(title, summary, table(data.clients));
  }

  TEIF.on("view", render);
})();
