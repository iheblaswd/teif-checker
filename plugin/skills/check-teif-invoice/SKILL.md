---
name: check-teif-invoice
description: Checks a Tunisian electronic invoice (TEIF XML for TTN El Fatoora) and explains each problem in plain business language with its fix. Use when the user asks to check, validate, verify or fix a TEIF invoice, an El Fatoora or TTN e-invoice, a "facture électronique" XML, or asks why TTN rejected an invoice.
---

# Check a TEIF invoice

Check one TEIF XML invoice with the bundled engine, then report the result to
someone who runs a business, not to a developer.

## 1. Run the engine

The engine is the `engine` folder at this plugin's root (two levels above this
skill's folder). It needs Python 3.10+ with `lxml` and `xmlschema`; install
them with `pip install lxml xmlschema` if the import fails.

```bash
PYTHONPATH=<plugin root>/engine python3 -m teif_checker.cli <invoice.xml> --json --lang fr
```

Use `--lang en` when the user writes in English. Exit code 0 means no blocking
error, 1 means TTN would reject the file, 2 means the file was not found.

Never judge a TEIF file by reading it yourself. The format has rules a reader
cannot check by eye (schema order, code lists, the matricule fiscal control
key). Always run the engine and report what it returns. If the engine cannot
run, say so and stop; do not substitute your own review.

## 2. Read the result

Each finding has a `code`, a `severity`, a `message`, a `line`, a `source` and
an `inferred` flag.

- `error`: TTN will reject the invoice. These come first.
- `warning`: TTN accepts the file but something is probably wrong (a tax
  amount, a customer mention, a typo in a matricule). Present them as points
  to review, never as rejections.
- `info`: context only, for example an invoice that is not signed yet.
- `inferred: true`: a coherence check derived from the official definitions.
  No text mandates it. Say so when you report it, and never call it a legal
  requirement.

For the business explanation and the fix of each code, run the same command
with `--explain` instead of `--json`, or read
`references/reading-findings.md`.

## 3. Report

Open with the verdict in one sentence: would TTN accept this invoice or not,
and how many things need attention.

Then, for each problem, most serious first:

1. what is wrong, in the user's words (the invoice number, the customer's
   matricule, the VAT amount), with the value found;
2. why it matters for them (rejection, lost VAT deduction, wrong declaration);
3. the fix, as an action in their invoicing software when possible.

Group identical problems instead of repeating them per line. Leave out XML
element names unless the user is the developer of the generating software; in
that case give the path and line too.

Do not present the tax checks (`W_FISC_*`) as tax advice. They flag what
looks unusual; exemptions and special regimes exist. Suggest confirming with
their accountant when a tax point is at stake.

## 4. If the user asks for a corrected file

Only fix what is mechanical and unambiguous: decimal commas, a date written in
the wrong format when the intended date is clear, a slash in the invoice
number, swapped I-177/I-178 amounts. Write the corrected file next to the
original under a new name, run the engine on it, and show the before/after
verdict.

Never invent a value: a missing matricule, address, customer or amount must
come from the user. Never touch a signed invoice: any change invalidates the
signature, so the fix must be made in the source system and the invoice
signed again.

## Limits to state when relevant

- The signature check covers structure only. Digests and the certificate chain
  are verified by TTN on receipt.
- The engine validates against TEIF 1.8.8. A newer TTN schema needs an engine
  update.
- A file that passes here can still be refused by TTN for reasons outside the
  file (subscription, certificate validity, duplicate invoice number).
