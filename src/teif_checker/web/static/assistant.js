// The assistant: a conversation about the open invoice, scoped to the selected problem.
(function () {
  const el = TEIF.el;
  const $ = TEIF.$;
  let busy = false;

  function build() {
    const box = $("assistant");
    const title = el("h3", "", TEIF.t("assistant"));
    const scope = el("p", "note");
    scope.id = "assistant-scope";
    const messages = el("div", "messages");
    messages.id = "messages";
    messages.setAttribute("aria-live", "polite");
    const suggestions = el("div", "suggestions");
    suggestions.id = "suggestions";
    const form = el("form", "ask");
    const label = el("label", "visually-hidden", TEIF.t("yourQuestion"));
    label.htmlFor = "question";
    const input = el("input");
    input.id = "question";
    input.type = "text";
    input.autocomplete = "off";
    input.maxLength = 1000;
    input.placeholder = TEIF.t("askPlaceholder");
    const send = el("button", "button primary", TEIF.t("send"));
    send.id = "send";
    send.type = "submit";
    form.append(label, input, send);
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const text = input.value;
      input.value = "";
      ask(text);
    });
    box.replaceChildren(title, scope, messages, suggestions, form);
  }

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
    if (!$("question")) return;
    $("question").disabled = busy;
    $("send").disabled = busy;
    $("assistant-scope").textContent = TEIF.t(state.selected === null ? "assistantAll" : "assistantSelected");
    const box = $("suggestions");
    box.replaceChildren(...TEIF.t(state.selected === null ? "suggestAll" : "suggestSelected").map((text) => {
      const button = el("button", "button", text);
      button.type = "button";
      button.disabled = busy;
      button.addEventListener("click", () => ask(text));
      return button;
    }));
  }

  async function ask(question) {
    const state = TEIF.state;
    question = question.trim();
    if (!question || !state.current || busy) return;
    busy = true;
    bubble("user", question);
    const pending = bubble("assistant-reply", TEIF.t("thinking"), true);
    refresh(state);
    try {
      const reply = await TEIF.api("/api/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question, report: state.current.report, selected: state.selected,
          history: state.history.slice(-8), lang: TEIF.lang,
        }),
      });
      pending.textContent = reply.answer;
      pending.classList.remove("pending");
      toBottom();
      if (state.mode !== reply.mode) {
        state.mode = reply.mode;
        TEIF.applyStrings();
      }
      state.history.push({ role: "user", content: question }, { role: "assistant", content: reply.answer });
    } catch (error) {
      pending.textContent = TEIF.t("askFailed");
    }
    busy = false;
    refresh(state);
    $("question").focus();
  }

  TEIF.on("detail", (state) => {
    build(); // another invoice starts another conversation
    refresh(state);
  });
  TEIF.on("finding", refresh);
})();
