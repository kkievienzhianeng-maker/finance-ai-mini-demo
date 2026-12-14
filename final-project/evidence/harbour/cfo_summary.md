# CFO summary

Company: Harbour Utilities Ltd. Case: synthetic_harbour_utilities.
Assessment date: 2026-12-11. Currency/unit: HKD million.

## Requested plan

180 million / 4 years: **fails_required_stress**.
Peak scheduled principal is 280.00 in year 4.
Principal concentration is a risk indicator; the stress decision also checks funding, covenants and cash.

Worst required-stress cash checkpoint: year 4, scenario `moderate`, assumed coupon 6.50% (effective after pricing shock 7.50%). Closing cash -48.00; cash floor 5.00; cash gap 53.00.

Worst cash checkpoint across all tested stresses: year 4, scenario `severe`, assumed coupon 6.50% (effective after pricing shock 8.50%). Closing cash -106.20; cash floor 5.00; cash gap 111.20.

### Requested-plan cash at peak principal year 4

| Assumed coupon | Effective coupon | Scenario | Required | Closing cash | Cash floor | Cash gap |
|---:|---:|---|---|---:|---:|---:|
| 3.50% | 3.50% | base | True | 31.80 | 5.00 | 0.00 |
| 3.50% | 4.50% | moderate | True | -26.40 | 5.00 | 31.40 |
| 3.50% | 5.50% | severe | False | -84.60 | 5.00 | 89.60 |
| 5.00% | 5.00% | base | True | 21.00 | 5.00 | 0.00 |
| 5.00% | 6.00% | moderate | True | -37.20 | 5.00 | 42.20 |
| 5.00% | 7.00% | severe | False | -95.40 | 5.00 | 100.40 |
| 6.50% | 6.50% | base | True | 10.20 | 5.00 | 0.00 |
| 6.50% | 7.50% | moderate | True | -48.00 | 5.00 | 53.00 |
| 6.50% | 8.50% | severe | False | -106.20 | 5.00 | 111.20 |

## Compare plans on the same stress basis

| Tested plan | Worst required-stress cash gap | Worst all-stress cash gap | Decision status |
|---|---:|---:|---|
| 160 million / 3 years | 15.00 | 70.80 | fails_required_stress |
| 160 million / 4 years | 27.00 | 84.40 | fails_required_stress |
| 160 million / 5 years | 0.00 | 43.00 | pricing_evidence_pending |
| 160 million / 7 years | 0.00 | 60.20 | pricing_evidence_pending |
| 180 million / 3 years | 39.50 | 95.90 | fails_required_stress |
| 180 million / 4 years | 53.00 | 111.20 | fails_required_stress |
| 180 million / 5 years | 0.00 | 71.50 | pricing_evidence_pending |
| 180 million / 7 years | 0.00 | 92.10 | pricing_evidence_pending |
| 200 million / 3 years | 64.00 | 121.00 | fails_required_stress |
| 200 million / 4 years | 79.00 | 138.00 | fails_required_stress |
| 200 million / 5 years | 26.25 | 100.00 | fails_required_stress |
| 200 million / 7 years | 20.75 | 124.00 | fails_required_stress |

First-ranked tested screening candidate: **160 million / 5 years**, pricing_evidence_pending.
This is a ranking under the stated rule, not the only feasible plan or a global optimum.
The engine first prefers sufficiently evidenced conditional candidates; it then orders by smallest qualifying issue amount and undiscounted lifetime assumed coupon plus fee.
First-ranked plan's lifetime coupon at the maximum UNSHOCKED planning rate: 52.00; issue fee 1.60. These are not current market financing quotes.

Plans passing the required planning grid: 160 million / 5 years, 160 million / 7 years, 180 million / 5 years, 180 million / 7 years.

Required-stress passage does not imply passage of optional severe stress. Leverage and interest cover are financial indicators, not formal credit ratings; interest affordability does not prove principal repayment capacity.

## Evidence and pricing

Borrower data type: `synthetic_teaching_borrower`. Borrower inputs and planning assumptions are separate from external peer evidence.
Peer evidence consists of real historical SEC/HKEX public disclosures. It is not synthetic borrower data and historical coupons are not current executable yields.
Evidence mode: `official_retrieval`. Pricing status: **insufficient_evidence**.
- Tenor 3: 0 eligible independent groups; insufficient_evidence.
- Tenor 4: 0 eligible independent groups; insufficient_evidence.
- Tenor 5: 0 eligible independent groups; insufficient_evidence.
- Tenor 7: 0 eligible independent groups; insufficient_evidence.

See peer_audit.json for each inclusion/exclusion. Missing pricing evidence must stay missing; do not assign a borrower rating, invent a yield, or treat this screening as an executable issuance recommendation.

## Verification and limits

Calculation audit: passed; 108 scenarios, 756 independently checked annual rows, 0 errors.
Summary consistency must also pass summary_verification.json. That check covers these generated JSON/Markdown artifacts, not arbitrary model-written chat text.
Annual checkpoints only; no automatic refinancing, intrayear liquidity proof, formal rating, underwriting commitment or legal opinion. Before execution, confirm borrower definitions/rating, eligible dated pricing evidence where available from the permitted sources, and treasury/legal/bank review of liquidity and terms.
Source hashes establish local artifact integrity only.
