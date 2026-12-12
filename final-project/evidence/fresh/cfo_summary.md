# CFO summary

Company: Synthetic Utility B. Case: synthetic_utility_issuance_B.
Assessment date: 2026-12-11. Currency/unit: HKD million.

## Requested plan

160 million / 5 years: **fails_required_stress**.
Peak scheduled principal is 160.00 in year 5.
Principal concentration is a risk indicator; the stress decision also checks funding, covenants and cash.

Worst required-stress cash checkpoint: year 7, scenario `moderate`, assumed coupon 6.50% (effective after pricing shock 7.50%). Closing cash -201.60; cash floor 5.00; cash gap 206.60.

Worst cash checkpoint across all tested stresses: year 7, scenario `severe`, assumed coupon 6.50% (effective after pricing shock 8.50%). Closing cash -253.70; cash floor 5.00; cash gap 258.70.

### Requested-plan cash at peak principal year 5

| Assumed coupon | Effective coupon | Scenario | Required | Closing cash | Cash floor | Cash gap |
|---:|---:|---|---|---:|---:|---:|
| 3.50% | 3.50% | base | True | -100.50 | 5.00 | 105.50 |
| 3.50% | 4.50% | moderate | True | -140.00 | 5.00 | 145.00 |
| 3.50% | 5.50% | severe | False | -179.50 | 5.00 | 184.50 |
| 5.00% | 5.00% | base | True | -112.50 | 5.00 | 117.50 |
| 5.00% | 6.00% | moderate | True | -152.00 | 5.00 | 157.00 |
| 5.00% | 7.00% | severe | False | -191.50 | 5.00 | 196.50 |
| 6.50% | 6.50% | base | True | -124.50 | 5.00 | 129.50 |
| 6.50% | 7.50% | moderate | True | -164.00 | 5.00 | 169.00 |
| 6.50% | 8.50% | severe | False | -203.50 | 5.00 | 208.50 |

## Compare plans on the same stress basis

| Tested plan | Worst required-stress cash gap | Worst all-stress cash gap | Decision status |
|---|---:|---:|---|
| 140 million / 3 years | 158.10 | 206.40 | fails_required_stress |
| 140 million / 5 years | 179.10 | 230.20 | fails_required_stress |
| 140 million / 7 years | 200.10 | 254.00 | fails_required_stress |
| 160 million / 3 years | 182.60 | 231.50 | fails_required_stress |
| 160 million / 5 years | 206.60 | 258.70 | fails_required_stress |
| 160 million / 7 years | 230.60 | 285.90 | fails_required_stress |
| 180 million / 3 years | 207.10 | 256.60 | fails_required_stress |
| 180 million / 5 years | 234.10 | 287.20 | fails_required_stress |
| 180 million / 7 years | 261.10 | 317.80 | fails_required_stress |

No tested plan passes the required grid. Do not infer an untested feasible alternative.

Required-stress passage does not imply passage of optional severe stress. Leverage and interest cover are financial indicators, not formal credit ratings; interest affordability does not prove principal repayment capacity.

## Evidence and pricing

Borrower data type: `synthetic_teaching_borrower`. Borrower inputs and planning assumptions are separate from external peer evidence.
Peer evidence consists of real historical SEC/HKEX public disclosures. It is not synthetic borrower data and historical coupons are not current executable yields.
Evidence mode: `official_retrieval`. Pricing status: **insufficient_evidence**.
- Tenor 3: 0 eligible independent groups; insufficient_evidence.
- Tenor 5: 0 eligible independent groups; insufficient_evidence.
- Tenor 7: 0 eligible independent groups; insufficient_evidence.

See peer_audit.json for each inclusion/exclusion. Missing pricing evidence must stay missing; do not assign a borrower rating, invent a yield, or treat this screening as an executable issuance recommendation.

## Verification and limits

Calculation audit: passed; 81 scenarios, 567 independently checked annual rows, 0 errors.
Summary consistency must also pass summary_verification.json. That check covers these generated JSON/Markdown artifacts, not arbitrary model-written chat text.
Annual checkpoints only; no automatic refinancing, intrayear liquidity proof, formal rating, underwriting commitment or legal opinion. Before execution, confirm borrower definitions/rating, eligible dated pricing evidence where available from the permitted sources, and treasury/legal/bank review of liquidity and terms.
Source hashes establish local artifact integrity only.
