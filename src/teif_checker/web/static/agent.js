// The agent panel: a conversation about the report, scoped to the selected finding.
(function () {
  const el = TEIF.el;
  const $ = (id) => document.getElementById(id);
  let busy = false;

  function toBottom() {
    const box = $("messages");
    box.scrollTop = box.scrollHeight;
  }

  function bubble(role, text, pending) {
    const node = el("div", "message " + role + (pending ? " pending" : ""), text);
    $("messages").append(node);
    toBottom();
    return node;
  }

  function refresh(state) {
    const ready = Boolean(state.report);
    $("question").disabled = !ready || busy;
    $("send").disabled = !ready || busy;
    $("agent-scope").textContent = TEIF.t(!ready ? "agentIdle" : state.selected === null ? "agentAll" : "agentSelected");
    $("agent-mode").textContent = state.mode ? TEIF.t(state.mode === "ai" ? "modeAi" : "modeOffline") : "";

    const box = $("suggestions");
    box.replaceChildren();
    if (!ready) return;
    TEIF.t(state.selected === null ? "suggestAll" : "suggestSelected").forEach((text) => {
      const button = el("button", "button", text);
      button.type = "button";
      button.disabled = busy;
      button.addEventListener("click", () => ask(text));
      box.append(button);
    });
  }

  async function ask(question) {
    const state = TEIF.state;
    question = question.trim();
    if (!question || !state.report || busy) return;
    busy = true;
    bubble("user", question);
    const pending = bubble("assistant", TEIF.t("thinking"), true);
    refresh(state);
    try {
      const response = await fetch("/api/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question, report: state.report, selected: state.selected,
          history: state.history.slice(-8), lang: TEIF.lang,
        }),
      });
      if (!response.ok) throw new Error();
      const reply = await response.json();
      pending.textContent = reply.answer;
      pending.classList.remove("pending");
      toBottom();
      state.mode = reply.mode;
      state.history.push({ role: "user", content: question }, { role: "assistant", content: reply.answer });
    } catch (error) {
      pending.textContent = TEIF.t("askFailed");
    }
    busy = false;
    refresh(state);
    $("question").focus();
  }

  $("ask").addEventListener("submit", (event) => {
    event.preventDefault();
    const input = $("question");
    const text = input.value;
    input.value = "";
    ask(text);
  });

  TEIF.on("report", (state) => {
    $("messages").replaceChildren(); // a new invoice starts a new conversation
    refresh(state);
  });
  TEIF.on("select", refresh);
  TEIF.on("lang", refresh);
  refresh(TEIF.state);
})();
