// The problems found on the open invoice, most serious first.
(function () {
  const el = TEIF.el;
  const ORDER = { error: 0, warning: 1, info: 2 };

  function card(finding, selected) {
    const button = el("button", "finding");
    button.type = "button";
    button.setAttribute("aria-pressed", String(selected));
    button.addEventListener("click", () => TEIF.selectFinding(finding.id));

    const meta = el("div", "meta");
    meta.append(el("span", "chip " + finding.severity, TEIF.t("severity")[finding.severity] || finding.severity));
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
    const box = TEIF.$("findings");
    if (!state.current) return box.replaceChildren();
    const findings = state.current.report.findings.slice().sort(
      (a, b) => ORDER[a.severity] - ORDER[b.severity] || a.id - b.id);
    const nodes = findings.map((finding) => card(finding, finding.id === state.selected));
    if (!findings.some((finding) => finding.severity !== "info")) nodes.unshift(el("p", "", TEIF.t("nothing")));
    box.replaceChildren(...nodes);
  }

  TEIF.on("detail", render);
  TEIF.on("finding", render);
})();
