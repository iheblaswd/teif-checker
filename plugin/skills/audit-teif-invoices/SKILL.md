---
name: audit-teif-invoices
description: Audits a folder or batch of Tunisian TEIF e-invoices and reports which would be rejected by TTN and what to fix first. Use when the user asks to audit, check or review several TEIF or El Fatoora invoices, a whole export from their ERP or invoicing software, or to assess whether their software is ready for TTN e-invoicing.
---

# Audit a batch of TEIF invoices

Check every invoice in a folder and tell the user where to spend their effort.

## 1. Run the audit

The engine is the `engine` folder at this plugin's root. It needs Python 3.10+
with `lxml` and `xmlschema` (`pip install lxml xmlschema`).

```bash
PYTHONPATH=<plugin root>/engine python3 -m teif_checker.cli <folder> --audit --json --lang fr
```

Folders are searched recursively for `.xml` files. The JSON gives the number
of files that are compliant, to review and rejected, a `ranking` of problem
codes by the number of files they affect (errors first), and the full result
per file. Replace `--json` with `--out audit.md` to get a ready-made Markdown
report.

Always run the engine; never estimate compliance from a sample you read
yourself.

## 2. Find the root causes

The ranking is the point of an audit. Read it this way:

- A code present on most files is a **setting or a defect in the software**
  that generates the invoices. One correction fixes every future invoice.
  Name it as such and say who must act (the software vendor, the integrator,
  or the user in a settings screen).
- A code present on a few files is **data**: a customer record with a bad
  matricule, a product with an old VAT rate. List the files and the records
  to correct.
- Group codes that share a cause. A decimal comma produces `E_XSD_005` on
  every amount; a wrong date format produces `E_DATE_001` on every date.

## 3. Report

Lead with three numbers: files checked, files TTN would reject, files to
review. Then the root causes in order of files affected, each with the fix
and who makes it. Put the per-file table last, or in a file if it is long.

When the user asks whether their software is ready for El Fatoora, answer
plainly from the numbers: ready, ready after the listed fixes, or not ready.
Mention that the audit covers the file format and coherence, not the TTN
subscription, the certificate or the transmission.

Apply the same cautions as the `check-teif-invoice` skill: inferred checks
are not legal requirements, tax warnings are not tax advice, and signed
invoices must not be edited.
