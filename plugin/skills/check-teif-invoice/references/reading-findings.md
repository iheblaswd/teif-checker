# Reading the findings

## Code families

| Family | What it covers | Typical cause |
|---|---|---|
| `E_XML_*` | The file cannot be read (damaged, empty, wrong encoding) | Interrupted export, hand editing |
| `E_XSD_*` | The file breaks TTN's official schema | Generator defect, wrong setting |
| `E_MF_*`, `W_MF_*` | Matricule fiscal, CIN, carte de séjour | Copied with slashes, typo, forfaitaire regime |
| `E_REF_*`, `W_SPEC_*` | Payment codes; codes the Guide defines but the schema rejects | Free text where a code is expected |
| `E_DATE_*`, `W_DATE_*` | Date format, impossible dates, implausible dates | ISO or year-first dates instead of ddMMyy |
| `E_NUM_*`, `W_AMT_*` | Numbers, totals, tax = base × rate | Rounding, forgotten stamp duty, swapped codes |
| `W_FISC_*` | Tunisian tax sanity: VAT rate in force, stamp duty | Old rate left on a product |
| `E_STRUCT_*`, `W_STRUCT_*`, `W_DOC_*`, `W_PARTY_*` | Who invoices whom, mandatory mentions | Incomplete customer record |
| `E_SIG_*`, `I_SIG_000` | Structure of the supplier signature | Signing tool misconfigured |

## The matricule fiscal

Thirteen characters, no separator: `1234567RAM000`.

| Part | Example | Meaning |
|---|---|---|
| 7 digits | `1234567` | identifier |
| key | `R` | control letter computed from the digits (never I, O or U) |
| VAT code | `A` | A, B, D, N or P in the schema |
| category | `M` | C, M, N or P in the schema |
| establishment | `000` | only 000 is accepted by the schema |

On paper it is usually printed `1234567R/A/M/000`. The slashes must be
removed in the file. That is the most common matricule error.

The Guide also allows VAT code F (forfaitaire) and category E with an
establishment number other than 000, but the schema rejects them. In that
case the user did nothing wrong: tell them it is an inconsistency between
TTN's own documents and that they should contact TTN support.

## Amount codes

| Code | Meaning |
|---|---|
| I-171 | line total excluding tax |
| I-176 | invoice total excluding tax |
| I-177 | tax base |
| I-178 | tax amount |
| I-180 | invoice total including tax |

I-177 and I-178 are often transposed by generators. The schema accepts the
swap, so the invoice goes through with a VAT amount equal to the pre-tax
total. `W_AMT_004` names this case.

## Dates

`ddMMyy` (021126 = 2 November 2026), `ddMMyyHHmm`, or `ddMMyy-ddMMyy` for a
period. No separators inside a date. A year-first date such as 261102 is
still a real date (26 November 2002), which is why only the plausibility
check `W_DATE_005` can catch it.

## Document types

I-11 invoice, I-12 credit note, I-13 fee note, I-14 public-contract
statement, I-15 export invoice, I-16 purchase order.
