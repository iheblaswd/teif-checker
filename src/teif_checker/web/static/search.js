// Search box: narrows the list to the invoices matching every word typed,
// in the invoice number, the customer name or the file name.
(function () {
  const el = TEIF.el;
  const fold = (text) => (text || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");

  // list.js asks this for each invoice; with no search every invoice matches.
  TEIF.matches = function (invoice) {
    const words = fold(TEIF.state.search).split(/\s+/).filter(Boolean);
    if (!words.length) return true;
    const haystack = fold([invoice.number, invoice.customer, invoice.name].join(" "));
    return words.every((word) => haystack.includes(word));
  };

  function build() {
    const box = TEIF.$("search");
    const previous = TEIF.$("search-input");
    const label = el("label", "visually-hidden", TEIF.t("searchLabel"));
    label.htmlFor = "search-input";
    const input = el("input");
    input.id = "search-input";
    input.type = "search";
    input.autocomplete = "off";
    input.placeholder = TEIF.t("searchPlaceholder");
    input.value = previous ? previous.value : "";
    input.addEventListener("input", () => {
      TEIF.state.search = input.value;
      TEIF.emit("invoices");
    });
    box.replaceChildren(label, input);
  }

  TEIF.on("invoices", (state) => {
    TEIF.$("search").hidden = !state.counts.all; // nothing to search in an empty workspace
  });
  TEIF.on("lang", build);
  build();
})();
