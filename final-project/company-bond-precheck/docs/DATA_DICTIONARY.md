# Data dictionary and update procedure

## Borrower input

- `as_of`: ISO analysis date; not a model estimate.
- `currency`, `unit`: one currency and `million`. Confirm conversions before running.
- `data_type`: label real reviewed borrower inputs or synthetic teaching assumptions honestly.
- `company.ebitda`: annual covenant EBITDA after confirming its definition.
- `company.cfads`: annual cash available for debt service after operating costs, taxes, maintenance capex and working capital, before interest/principal.
- `company.cash`: unrestricted cash available to the same borrower.
- `company.existing_debt`: unique facility ID, principal, annual coupon, fixed/floating type, integer maturity-year bucket.
- `company.rating`: null if unknown; otherwise agency, grade, global/national scale, ISO `as_of`, `source_url` and `confirmed: true`. Do not enter a desired or inferred rating as an actual rating.
- `plan`: requested amount/tenor, candidate amounts/tenors/rates, minimum new funding, fee fraction and whole facilities to refinance.
- `limits`: confirmed leverage/interest-cover limits and minimum cash. They are company policy or confirmed simplified covenants, not agency rating boundaries.
- `stress_scenarios` specifies EBITDA decline, CFADS decline and the pre-issuance rate shock. Supply distinct nonempty text IDs, an unshocked baseline and at least one required scenario.

## Reading the screen

The initial cash balance is year 0. Annual `external_cash_needed` measures the year-end shortfall against the minimum cash balance. The scenario peak and the plan-level gaps also include any initial shortfall. These are peak funding gaps, never sums of carry-forward deficits.

The funding and stress screen tests the declared planning coupons. Where a comparable range is available, the upper end must also pass for the plan to receive a rank. A failed upper-end test gives `fails_reference_high_end`. A grid pass with no eligible range gives `pricing_evidence_pending`. The latter can appear as a planning alternative without a market-supported price.

## Public catalog

`sources`: ID, official URL, title, publication date, actual retrieved SHA-256. A hash is a local snapshot identifier, not external certification.

`issuers`: legal/guarantor entity profile, economic group, sector, country, historical issuer-reported ratings and financial observations. Each observation retains legal entity, metric definition, period, unit and evidence page. Country is a coarse research filter; it does not replace country-risk analysis. CLP group financial observations do not become CLP Power standalone EBITDA.

`bonds`: financing SPV, credit obligor/profile ID, currency, disclosed nominal amount, coupon, maturity, structure, guarantee, ordinary call and coupon step-up status. Unknown optionality is null and is excluded. Maturity may be a year only; do not invent a full date. Coupon is a decimal fraction (0.033 = 3.30%). Issue size is not assumed to be currently outstanding amount.

`evidence`: source ID, **one-based physical PDF pages** or a structured SEC JSON locator, reviewed fields and review status. Source facts are manually checked against the original; extraction candidates do not approve themselves.

## Add a reviewed market observation

1. Retrieve the official document and save its real snapshot hash in a new catalog source record. Observe document distribution rights; do not redistribute cached PDFs by default.
2. Resolve any missing structural or rating fields from the new evidence, preserving historical sources and recording which fields the new source supports.
3. Create an observations JSON containing the following shape. The strings below are placeholders, not market data:

```json
{
  "observations": [
    {
      "bond_id": "EXISTING_BOND_ID",
      "observation": {
        "as_of": "YYYY-MM-DD",
        "kind": "secondary_ytm",
        "rate": 0.05,
        "tenor_years": 5.0,
        "source_id": "REGISTERED_REVIEWED_SOURCE_ID",
        "source_url": "https://www.hkexnews.hk/REVIEWED_SOURCE.pdf",
        "locator": "Physical PDF page and table/row",
        "reviewed": true,
        "reviewer": "REVIEWER_NAME",
        "rating_at_observation": {"agency": "S&P", "grade": "A-", "scale": "global"}
      }
    }
  ]
}
```

The numeric values above illustrate the schema only. Do not copy them into a factual source record.

```sh
python scripts/update_observations.py --catalog data/reviewed_catalog.json --observations data/reviewed_observations.json --output data/updated_catalog.json
python scripts/issuance_research.py --input examples/utility_main.json --peers data/updated_catalog.json --output runs/updated-01
python scripts/verify_extension.py --run runs/updated-01
```

The public seed has `market_observation: null` for every bond. Fresh evidence may be unavailable publicly, particularly for executable dealer quotes. Missing evidence must remain a request for information, not a model-generated price.

SEC structured-data locators specify facts.us-gaap.TAG.units.USD plus accession, end date and filing date. API amounts in USD are divided by 1,000,000 for the million-unit presentation. Only records filed on or before the analysis date can be selected. The API snapshot capture date is distinct from each financial fact's filing date and reporting period.
