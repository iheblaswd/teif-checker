# Schemas

| File | Origin |
|---|---|
| `facture_INVOIC_V1.8.8_withoutSig.xsd` | Tunisie TradeNet (TTN), TEIF 1.8.8, unmodified |
| `facture_INVOIC_V1.8.8_withSig.xsd` | Tunisie TradeNet (TTN), TEIF 1.8.8, unmodified |
| `xmldsig-core-schema.xsd` | W3C XML Signature schema (W3C Software License), DOCTYPE removed so it loads offline |

The TTN schemas are written in XSD 1.1 and belong to Tunisie TradeNet. They are
included so validation runs offline against exactly what the platform uses.
The copies here were taken from the MIT-licensed project
[ayoubgaouet/tn-einvoice-validator](https://github.com/ayoubgaouet/tn-einvoice-validator),
which ships them byte-for-byte. Replace them with a fresh download from TTN
when a new TEIF version is published.
