# teif-checker

Checks Tunisian e-invoices (TEIF, the format of TTN's El Fatoora platform)
before they are sent, and explains every problem in plain business language:
what is wrong, why it matters, how to fix it.

It is a Python engine with a command line, packaged as a plugin for Claude so
an accountant or a business owner can ask "why was this invoice rejected?" and
get an answer they can act on.

## Why

Tunisia requires VAT-registered businesses to issue invoices as signed TEIF
XML through El Fatoora, and the 2026 finance law (article 53) extended the
obligation to services. Check the current status of the timetable and
penalties before relying on this summary: both were still being debated in
2026.

Three things make TEIF files hard to get right:

- TTN publishes its schema in XSD 1.1, which most toolchains cannot run, and a
  bare schema validator stops at the first error.
- A large part of the specification lives in the implementation Guide and not
  in the schema: payment codes, date formats, the signature structure. A file
  can be schema-valid and still wrong.
- Some mistakes are invisible to TTN altogether: a tax base and tax amount
  swapped, a typo in the customer's matricule fiscal, a date written
  year-first. The file is accepted and the error surfaces later, in a VAT
  return or a tax audit.

## What it checks

| Layer | Codes | Examples |
|---|---|---|
| File | `E_XML_*` | damaged file, empty file, encoding other than UTF-8 |
| Official schema (TEIF 1.8.8) | `E_XSD_*` | missing section, unknown code, decimal comma, value too long |
| Tax identifiers | `E_MF_*`, `W_MF_*` | matricule with slashes, forfaitaire regime rejected by the schema, typo caught by the control key |
| Code lists | `E_REF_*`, `W_SPEC_*` | unknown payment code, code the Guide defines but the schema rejects |
| Dates | `E_DATE_*`, `W_DATE_*` | wrong format, impossible date, period reversed, due date before issue date |
| Amounts | `E_NUM_*`, `W_AMT_*` | total ≠ pre-tax + taxes, tax ≠ base × rate, base and tax swapped |
| Tunisian tax | `W_FISC_*` | VAT rate not in force, stamp duty missing or wrong |
| Parties | `E_STRUCT_*`, `W_PARTY_*`, `W_DOC_*` | no customer, customer without address, sender ≠ seller |
| Signature | `E_SIG_*` | wrong algorithm, missing transform, missing certificate |

51 rules in all. Each one names its source (schema, Guide section, tax code).
Errors (`E_`) mean TTN will reject the file. Warnings (`W_`) mean the file
goes through but something is probably wrong. Checks that no official text
mandates are flagged as *inferred* and are never errors.

## Install

```bash
pip install -e .
```

Python 3.10 or later. Dependencies: `lxml`, `xmlschema`.

## Use

```bash
teif-check invoice.xml                 # verdict and findings
teif-check invoice.xml --explain       # why it matters and how to fix it
teif-check invoice.xml --json          # for other programs
teif-check exports/ --audit            # a whole folder: what to fix first
teif-check exports/ --audit --out audit.md
teif-check invoice.xml --lang en       # French by default
```

Exit code 0: no blocking error. 1: TTN would reject at least one file. 2: file
not found.

Example of `--explain` on an invoice with a decimal comma and a typo in the
customer's matricule:

```text
**1 erreur(s) bloquante(s), 2 point(s) à vérifier.**

### Bloquant : TTN rejettera la facture

**La valeur « 800,000 » n'a pas le format attendu (nombre avec un point décimal, sans espace ni virgule).**
`E_XSD_005`
- Où : ligne 74
- Pourquoi c'est important : Un montant ou une valeur n'est pas écrit comme TTN l'attend. […]
- Comment corriger : Écrivez les montants avec un point et sans espace ni séparateur de milliers : 1250.500.

### À vérifier

**La clé de contrôle de « 7654312CAM000 » devrait être « B » et non « C » : le matricule contient probablement une faute de saisie.** (2 fois)
`W_MF_003`
```

From Python:

```python
from pathlib import Path
from teif_checker.engine import check

result = check(Path("invoice.xml"), lang="fr")
result.valid            # False if TTN would reject it
for finding in result.findings:
    print(finding.code, finding.line, finding.message)
```

## The web interface

A workspace for a small business: every imported invoice with its verdict,
the detail of one invoice with an assistant that answers questions about it,
and an audit across all of them.

![The workspace: invoice list, check of one invoice, assistant](docs/interface.png)

```bash
pip install -e ".[web]"
teif-web                         # http://127.0.0.1:8000
```

If your computer blocks the `teif-web` launcher, run
`python -m teif_checker.web.app` instead.

What it does:

- **Import** one or several TEIF files, or a ZIP of them, by button or drag
  and drop. To try it without real data, load five fictitious invoices with
  `curl -X POST http://127.0.0.1:8000/api/invoices/sample`.
- **List** the invoices with their verdict (rejected, to review, compliant)
  filter by verdict, and search by number, customer or file name.
- **Open** an invoice: customer, amount, where it stands on the way to TTN
  (generated, checked, signed, filed), and each problem with its explanation
  and fix. Signing and filing are read from the file itself.
- **Ask** the assistant about the invoice or about one selected problem.
- **Audit**: problems ranked by the number of invoices they touch, with links
  to those invoices.
- **Customers**: the customers found on the invoices, with their number of
  invoices, the amount invoiced, and the customer records to fix (wrong
  matricule, missing address) listed first.
- **Delete** one invoice or all of them, each with a second click to confirm.
- French and English.

What to know before using it with real data:

- **One workspace, no accounts.** Anyone who can reach the page sees every
  invoice. The server listens on 127.0.0.1 only by default; do not expose it
  on a network as it is.
- **Invoices are stored** in a SQLite file under `TEIF_DATA_DIR` (default
  `~/.teif-checker`) until you delete them from the page. Nothing is sent
  anywhere unless the AI assistant is enabled.
- **The assistant.** The engine decides what is wrong; the assistant only
  explains. With `ANTHROPIC_API_KEY` set, answers are written by Claude (model
  `claude-haiku-5-5` by default, `TEIF_AGENT_MODEL` to change it): each
  question is billed to that key, and the findings plus a few lines of the
  invoice are sent to Anthropic's API. Without a key it replies from the
  explanation catalogue, says so, and cannot answer a free question.
- **ZIP archives** are read in memory with limits on the number and size of
  entries; entry names are never used as file paths.

What is tested: the API, the storage, the ZIP limits, the prompt the model
receives and its fallback, and the page in a real browser in catalogue mode
(import, filter, ZIP, audit, delete, English, phone width). The live call to
Claude was not exercised during development (no key was available), so try it
with your own key before a demo.

## The Claude plugin

`plugin/` holds two skills: `check-teif-invoice` and `audit-teif-invoices`.
Build the installable file with:

```bash
./scripts/build_plugin.sh        # writes teif-checker.plugin
```

The skills make Claude run the engine instead of judging the file by eye,
separate what TTN rejects from what merely looks wrong, and never present an
inferred check as a legal requirement.

## How well it works

```bash
python -m eval.evaluate
```

The evaluation takes two clean reference invoices, injects one defect at a
time (51 defects covering 46 of the 51 rules) and checks that the expected
code is raised.

- Seeded defects detected: 51 of 51.
- Errors or warnings raised on the two clean invoices: 0.

Read these numbers for what they are: the defects were written by the author
of the rules, so this measures that the rules do what they were designed to
do, not how the tool behaves on invoices from real software. As an outside
check, the engine was also run once on the 55 fixtures of
[tn-einvoice-validator](https://github.com/ayoubgaouet/tn-einvoice-validator)
and gave the same accept/reject verdict on all of them (43 rejected, 12
accepted). A first real invoice, from an invoicing package, exposed two
defects the seeded corpus could not: a false rejection of TEIF 1.8.9 and the
same problem reported four times. Both are fixed and covered by tests. The
next step is a corpus of real invoices from several
invoicing packages.

## Limits

- The signature check covers structure only. Digests are not recomputed and
  the certificate chain is not verified; TTN does both on receipt.
- The schema is TEIF 1.8.8. Software vendors already generate TEIF 1.8.9, whose
  official schema is not bundled yet. A 1.8.9 file is checked with the 1.8.8
  rules and gets a warning saying so instead of a rejection; the verdict may
  differ from TTN's until the 1.8.9 schema is added.
- Tax checks are sanity checks, not tax advice. Rates and the stamp duty live
  in `src/teif_checker/data/fiscal_tn.json` and must be reviewed after each
  finance law. The stamp duty amount in particular should be confirmed with
  an accountant.
- The matricule control key formula (weighted sum modulo 23) was verified on
  three real identifiers, not against an official text. It is reported as an
  inferred warning for that reason.
- A file that passes can still be refused by TTN for reasons outside the
  file: subscription, certificate validity, duplicate number.

## Credits

The TEIF schemas belong to Tunisie TradeNet. The rule inventory for the
schema, Guide and signature layers follows the specification reading
documented by Ayoub Gaouet's MIT-licensed
[tn-einvoice-validator](https://github.com/ayoubgaouet/tn-einvoice-validator)
(PHP). This project is an independent Python implementation that adds the
control-key, date-plausibility, swap-detection, tax and party checks, the
business-language explanations, the batch audit and the Claude plugin.

## License

MIT. See `LICENSE`. Schema files keep their owners' terms; see
`src/teif_checker/schemas/README.md`.
