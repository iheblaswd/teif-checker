# teif-checker plugin

Two skills for Claude:

- **check-teif-invoice**: check one Tunisian e-invoice (TEIF XML) and get each
  problem explained in business language, with the fix.
- **audit-teif-invoices**: check a whole folder and learn what to fix first.

The skills run the `teif_checker` engine bundled in `engine/` by
`scripts/build_plugin.sh`. Requirements on the machine running it: Python
3.10+, `pip install lxml xmlschema`.

Try: "Vérifie cette facture TEIF et dis-moi pourquoi TTN la rejette."
