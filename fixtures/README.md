# Fixtures

Both invoices are fictitious: the companies, identifiers and amounts were made
up for testing.

- `valid-invoice.xml`: a clean, unsigned invoice. It produces no error and no
  warning.
- `signed-invoice.xml`: the same invoice with a supplier signature block that
  has the right *structure*. Its digest, signature and certificate values are
  placeholders, so it is not cryptographically valid and must never be sent to
  TTN.

Broken invoices are not stored: `eval/mutations.py` derives them from these
two files, one defect at a time.
