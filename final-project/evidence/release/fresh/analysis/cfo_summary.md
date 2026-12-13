# CFO summary

Company: Synthetic Utility B. Case: synthetic_utility_issuance_B.
Assessment date: 2026-12-11. Currency/unit: HKD million.

## Requested plan

160 million / 5 years: **fails_required_stress**.
Peak scheduled principal is 160.00 in year 5.
Principal concentration is a risk indicator; the stress decision also checks funding, covenants and cash.

Worst required-stress cash checkpoint: year 6, scenario `moderate`, assumed coupon 6.50% (effective after pricing shock 7.50%). Closing cash -114.38; cash floor 5.00; cash gap 119.38.

Worst cash checkpoint across all tested stresses: year 6, scenario `severe`, assumed coupon 6.50% (effective after pricing shock 8.50%). Closing cash -162.13; cash floor 5.00; cash gap 167.13.

### Requested-plan cash at peak principal year 5

| Assumed coupon | Effective coupon | Scenario | Required | Closing cash | Cash floor | Cash gap |
|---:|---:|---|---|---:|---:|---:|
| 3.50% | 3.50% | base | True | -42.91 | 5.00 | 47.91 |
| 3.50% | 4.50% | moderate | True | -84.36 | 5.00 | 89.36 |
| 3.50% | 5.50% | severe | False | -125.81 | 5.00 | 130.81 |
| 5.00% | 5.00% | base | True | -54.91 | 5.00 | 59.91 |
| 5.00% | 6.00% | moderate | True | -96.36 | 5.00 | 101.36 |
| 5.00% | 7.00% | severe | False | -137.81 | 5.00 | 142.81 |
| 6.50% | 6.50% | base | True | -66.91 | 5.00 | 71.91 |
| 6.50% | 7.50% | moderate | True | -108.36 | 5.00 | 113.36 |
| 6.50% | 8.50% | severe | False | -149.81 | 5.00 | 154.81 |

## Compare plans on the same stress basis

| Tested plan | Worst required-stress cash gap | Worst all-stress cash gap | Decision status |
|---|---:|---:|---|
| 140 million / 3 years | 132.82 | 157.87 | fails_required_stress |
| 140 million / 5 years | 91.88 | 138.63 | fails_required_stress |
| 140 million / 7 years | 77.18 | 133.03 | fails_required_stress |
| 160 million / 3 years | 157.32 | 182.97 | fails_required_stress |
| 160 million / 5 years | 119.38 | 167.13 | fails_required_stress |
| 160 million / 7 years | 107.68 | 164.93 | fails_required_stress |
| 180 million / 3 years | 181.82 | 208.07 | fails_required_stress |
| 180 million / 5 years | 146.88 | 195.63 | fails_required_stress |
| 180 million / 7 years | 138.18 | 196.83 | fails_required_stress |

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

Calculation audit: passed; 81 scenarios, 513 independently checked annual rows, 0 errors.
Summary consistency must also pass summary_verification.json. That check covers these generated JSON/Markdown artifacts, not arbitrary model-written chat text.
Annual checkpoints only; no automatic refinancing, intrayear liquidity proof, formal rating, underwriting commitment or legal opinion. Before execution, confirm borrower definitions/rating, eligible dated pricing evidence where available from the permitted sources, and treasury/legal/bank review of liquidity and terms.
Source hashes establish local artifact integrity only.
