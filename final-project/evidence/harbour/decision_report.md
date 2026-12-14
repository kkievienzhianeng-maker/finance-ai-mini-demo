# Bond issuance decision-support report

Case: synthetic_harbour_utilities | As of: 2026-12-11 | Amounts: HKD million

Borrower inputs: **synthetic_teaching_borrower**. External peer records: reviewed public disclosures.

## Decision

Requested issue: 180 for 4 years. Status: **fails_required_stress**.
Pricing evidence status: **insufficient_evidence**.
Preferred conditional screening candidate: 160 for 5 years; pricing_evidence_pending.
A screening candidate is conditional on the stated financial inputs and scenarios, not a recommendation to execute an issue.

Required stresses determine the screen. Optional severe stresses are still reported and can show substantial cash shortfalls even for a conditionally passing plan.

Plan gaps include opening cash and all annual closing balances. An available reference rate adds a separate upper-bound test. A failed reference test excludes the plan from ranking even if it passes the planning grid.

## Financial assumptions and use of proceeds

Minimum net new funding: 70; fee: 1.00%; full facilities retired: loan_2027.
All net proceeds after fees and specified refinancing are spent immediately. Initial unrestricted cash is unchanged. Existing principal is removed only when its facility is explicitly refinanced.
CFADS means cash available after operating costs, taxes, maintenance capex and working-capital changes, before interest and principal. It is supplied separately from EBITDA.

## Peer evidence and financing cost

| Tenor | Eligible independent groups | Reference rate range | Status |
|---|---:|---|---|
| 3 | 0 | not available | insufficient_evidence |
| 4 | 0 | not available | insufficient_evidence |
| 5 | 0 | not available | insufficient_evidence |
| 7 | 0 | not available | insufficient_evidence |

The reference range is min/max of group mean observed yields or indicative coupons. It is not a statistical confidence interval. At-par coupon approximation is used for cash planning; issue discount, hedging, underwriting and tax effects require separate modelling.
Historical coupons and issue spreads are retained as context only. They are never relabelled as current yields. See peer_audit.json for every inclusion/exclusion.

## Peer financial definitions and ratings

| Entity | Platform | Reported metric or rating | Value and currency | Period / definition |
|---|---|---|---|---|
| CLP Power Hong Kong Limited | HKEX | S&P issuer/guarantor rating | A+ (global) | 2025-05; historical issuer report, not a current rating feed |
| CLP Power Hong Kong Limited | HKEX | Moody's issuer/guarantor rating | A1 (global) | 2025-08-08; historical issuer report, not a current rating feed |
| CLP Power Hong Kong Limited | HKEX | S&P issuer/guarantor rating | A+ (global) | 2026-05; historical issuer report, not a current rating feed |
| Castle Peak Power Company Limited | HKEX | S&P issuer/guarantor rating | AA- (global) | 2025-05; historical issuer report, not a current rating feed |
| Castle Peak Power Company Limited | HKEX | Moody's issuer/guarantor rating | A1 (global) | 2025-08-08; historical issuer report, not a current rating feed |
| Castle Peak Power Company Limited | HKEX | S&P issuer/guarantor rating | AA- (global) | 2026-05; historical issuer report, not a current rating feed |
| CLP Holdings Limited | HKEX | consolidated_EBITDAF_excluding_items_affecting_comparability | 12404 HKD million | 2025-01-01/2025-06-30; CLP Holdings consolidated group; Includes share of results of joint ventures and associates; not covenant EBITDA. |
| CLP Holdings Limited | HKEX | FFO_interest_cover | 8  times | 2025-01-01/2025-06-30; CLP Holdings consolidated group; Cash inflow from operations / (interest charges + capitalised interest). Not EBITDA interest cover. |
| CLP Holdings Limited | HKEX | consolidated_EBITDAF_excluding_items_affecting_comparability | 13575 HKD million | 2026-01-01/2026-06-30; CLP Holdings consolidated group; Includes share of results of joint ventures and associates; not covenant EBITDA. |
| CLP Holdings Limited | HKEX | S&P issuer/guarantor rating | A (global) | 2025-05; historical issuer report, not a current rating feed |
| CLP Holdings Limited | HKEX | S&P issuer/guarantor rating | A (global) | 2026-05; historical issuer report, not a current rating feed |
| The Hongkong Electric Company, Limited | HKEX | reported_EBITDA | 3979 HKD million | 2025-01-01/2025-06-30; HK Electric Investments consolidated group, not the finance SPV; Issuer-reported HKEI EBITDA. Do not transfer this group figure to another legal borrower. |
| The Hongkong Electric Company, Limited | HKEX | net_debt | 51341 HKD million | 2025-06-30; HK Electric Investments Trust Group; Reported net debt; not divided by half-year EBITDA. |
| The Hongkong Electric Company, Limited | HKEX | S&P issuer/guarantor rating | A- (global) | 2025-03-30; historical issuer report, not a current rating feed |
| Towngas Smart Energy Company Limited | HKEX | reported_borrowings | 16230 HKD million | 2025-06-30; Towngas Smart Energy consolidated group; Reported borrowings; see separate related-party amounts in source. |
| Towngas Smart Energy Company Limited | HKEX | cash_time_and_restricted_deposits | 3343 HKD million | 2025-06-30; Towngas Smart Energy consolidated group; Includes restricted deposits; NOT unrestricted cash. |
| Towngas Smart Energy Company Limited | HKEX | S&P issuer/guarantor rating | BBB+ (global) | 2025-06-30; historical issuer report, not a current rating feed |
| Towngas Smart Energy Company Limited | HKEX | Moody's issuer/guarantor rating | Baa1 (global) | 2025-06-30; historical issuer report, not a current rating feed |
| Duke Energy Corporation | SEC | reported_operating_income | 8626.0 USD million | 2025-01-01/2025-12-31; Duke Energy CORP consolidated; US GAAP OperatingIncomeLoss. Reported accounting figure; not covenant EBITDA or annual cash interest. |
| Duke Energy Corporation | SEC | reported_interest_expense | 3634.0 USD million | 2025-01-01/2025-12-31; Duke Energy CORP consolidated; US GAAP InterestExpense. Reported accounting figure; not covenant EBITDA or annual cash interest. |
| Duke Energy Corporation | SEC | reported_cash_and_cash_equivalents | 245.0 USD million | 2025-12-31; Duke Energy CORP consolidated; US GAAP CashAndCashEquivalentsAtCarryingValue. Reported accounting figure; not covenant EBITDA or annual cash interest. |

Missing covenant EBITDA or like-for-like interest coverage remains unknown. No cross-entity leverage or coverage ranking is computed from incompatible metrics.

## Candidate plans

| Amount | Years | Funding/stress screen | Required-stress cash gap | All-scenario cash gap | Status |
|---:|---:|---|---:|---:|---|
| 160 | 3 | False | 15.000 | 70.800 | fails_required_stress |
| 160 | 4 | False | 27.000 | 84.400 | fails_required_stress |
| 160 | 5 | True | 0.000 | 43.000 | pricing_evidence_pending |
| 160 | 7 | True | 0.000 | 60.200 | pricing_evidence_pending |
| 180 | 3 | False | 39.500 | 95.900 | fails_required_stress |
| 180 | 4 | False | 53.000 | 111.200 | fails_required_stress |
| 180 | 5 | True | 0.000 | 71.500 | pricing_evidence_pending |
| 180 | 7 | True | 0.000 | 92.100 | pricing_evidence_pending |
| 200 | 3 | False | 64.000 | 121.000 | fails_required_stress |
| 200 | 4 | False | 79.000 | 138.000 | fails_required_stress |
| 200 | 5 | False | 26.250 | 100.000 | fails_required_stress |
| 200 | 7 | False | 20.750 | 124.000 | fails_required_stress |

## Credit interpretation

Leverage and interest cover are financial indicators, not a credit rating model. The program does not infer a formal rating or promise that an existing rating will be maintained.
Issuer, guarantor, group and bond ratings are separate fields. FFO interest cover, EBIT interest cover and EBITDA/cash-interest cover are not interchangeable. Half-year figures are not automatically annualised.

## Next actions before a financing decision

1. Confirm the actual borrower rating or obtain a credit assessment; do not substitute a benchmark rating for the borrower.
2. Obtain dated same-currency, similar-tenor and comparable-structure dealer or market indications from independent groups.
3. Review peer_audit.json, reconcile financial definitions, and rerun with the reviewed inputs.
4. Check the debt maturity calendar, year-by-year cash floor and the largest funding gap. No future refinancing is assumed.
5. Have treasury, legal and the arranging bank review terms, intrayear liquidity, covenants, fees, tax and execution.

## Source register

- hke_2026: [HK Electric 2026 offering circular and pricing supplement](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0113/2026011300137.pdf); published 2026-01-13; SHA-256 26dcafa7c9b4b62362b28a29d94b9317c842db268eb165c2bf4748ee17957d97.
- clp_2025: [CLP Holdings Interim Report 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0808/2025080800361.pdf); published 2025-08-08; SHA-256 1135b91e54675de3c62948895dbd454973317a196f8d3a08ffc660b37406e835.
- Towngas_2022: [Towngas Smart Energy sustainability-linked note terms](https://www1.hkexnews.hk/listedco/listconews/sehk/2022/0427/2022042700273.pdf); published 2022-04-27; SHA-256 89b930ccbd7b2a3bd07ebe1a22665d20cc37a01d253ffbe48ab8e801df0e24aa.
- Towngas_2025: [Towngas Smart Energy Interim Report 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0916/2025091600762.pdf); published 2025-09-16; SHA-256 cc021274bca1785fbd510f8ec33eed23732f9b4bebe0a6385c7cf2166d9cd625.
- hke_2025: [HK Electric Investments Interim Report 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0826/2025082600381.pdf); published 2025-08-26; SHA-256 3bf6836a047ed5b9649204d8632094c7ed45d83fa1ce4c1bcc488bde554ce486.
- clp_2026: [CLP Holdings Interim Report 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0812/2026081200350.pdf); published 2026-08-12; SHA-256 a98aa513b08df0ad03f1ef670dfee66ec7d01043d9aff978cd9a58aa8c59977a.
- duke_sec_facts: [SEC EDGAR Company Facts: Duke Energy Corporation, CIK 1326160](https://data.sec.gov/api/xbrl/companyfacts/CIK0001326160.json); snapshot captured 2026-12-11; SHA-256 d4ba5f503c8ca958712e56729c5ef5620fe84e189f6bd3eec97d16e1659c28b5.

## Model boundary

Issuer decision support. No automatic credit rating, underwriting commitment, live quote, default probability, or legal covenant opinion. Annual timing only; no automatic refinancing or intrayear liquidity claim.

Required scenarios are management-selected stresses, not probabilities. Negative model cash represents an unfunded gap; carrying the deficit forward is diagnostic and does not create a financing facility.
Opening gross debt and cash determine the conservative annual leverage checkpoint; annual debt service is paid at year-end. Maturity-year interest is a full year. The horizon extends through every remaining maturity.
