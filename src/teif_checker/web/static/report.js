// The compliance report: verdict, counters and one selectable card per finding.
(function () {
  const el = TEIF.el;
  const ORDER = { error: 0, warning: 1, info: 2 };

  function kpi(value, label, kind) {
    const box = el("div", "kpi" + (kind ? " " + kind : ""));
    box.append(el("strong", "", String(value)), el("span", "muted", label));
    return box;
  }

  function card(finding, selected) {
    const button = el("button", "finding");
    button.type = "button";
    button.setAttribute("aria-pressed", String(selected));
    button.addEventListener("click", () => TEIF.select(finding.id));

    const meta = el("div", "meta");
    meta.append(el("span", "pill " + finding.severity, TEIF.t("severity")[finding.severity] || finding.severity));
    const lines = (finding.lines || []).join(", ");
    const where = lines ? " · " + TEIF.t("line") + " " + lines : "";
    const times = finding.count > 1 ? " · " + finding.count + " " + TEIF.t("times") : "";
    meta.append(el("span", "note", finding.code + where + times));
    button.append(meta, el("div", "title", finding.message));
    if (finding.why) button.append(el("div", "muted", finding.why));
    if (finding.fix) {
      const fix = el("div", "fix");
      fix.append(el("b", "", TEIF.t("fix")), document.createTextNode(finding.fix));
      button.append(fix);
    }
    if (finding.inferred) button.append(el("div", "note", TEIF.t("inferred")));
    return button;
  }

  function render(state) {
    const root = document.getElementById("report");
    const report = state.report;
    if (!report) return;
    root.replaceChildren();

    const verdict = !report.valid ? ["notCompliant", "error"] : report.warnings ? ["toReview", "warning"] : ["compliant", "ok"];
    const heading = el("div", "heading");
    heading.append(el("h1", "", TEIF.t("reportTitle")), el("span", "pill " + verdict[1], TEIF.t(verdict[0])));

    const kpis = el("div", "kpis");
    kpis.append(
      kpi(report.errors, TEIF.t("errors"), report.errors ? "error" : ""),
      kpi(report.warnings, TEIF.t("warnings"), report.warnings ? "warning" : ""),
      kpi(TEIF.t(report.signed ? "signed" : "unsigned"), TEIF.t(report.signed ? "signedHint" : "unsignedHint"), ""),
    );
    root.append(heading, kpis);

    const findings = report.findings.slice().sort(
      (a, b) => ORDER[a.severity] - ORDER[b.severity] || (a.line || 0) - (b.line || 0));
    if (!findings.some((f) => f.severity !== "info")) root.append(el("p", "", TEIF.t("nothing")));
    findings.forEach((finding) => root.append(card(finding, finding.id === state.selected)));
  }

  TEIF.on("report", render);
  TEIF.on("select", render);
})();
