# Model and evaluation

## Financial ledger

Let B be the new bond face amount, f the upfront fee fraction, P the face principal of whole facilities refinanced immediately, and F the minimum new funding need. Require:

`B * (1 - f) - P >= F`.

All remaining net new money is spent immediately, so initial unrestricted cash is unchanged. The model does not optimise investment returns from the use of funds. It assumes no prepayment premium.

For each year t:

`interest_t = sum(opening principal_i * annual cash coupon_i)`

`closing_cash_t = opening_cash_t + CFADS_t - interest_t - principal_due_t`

`net_leverage_t = max(opening_gross_debt_t - max(opening_cash_t, 0), 0) / EBITDA_t`

`interest_cover_t = EBITDA_t / interest_t`

`DSCR_t = CFADS_t / (interest_t + principal_due_t)`.

Zero interest/debt service is represented by a null ratio, not infinity. A positive EBITDA with no interest passes the interest test. Negative cash remains an unfunded diagnostic deficit, never an automatic loan. Cash must meet the minimum floor at both annual opening and closing checkpoints.

Debt is a set of bullet facilities; selected refinanced facilities are removed from the complete old maturity schedule. New debt is a fixed-coupon bullet. An explicitly selected pre-issuance rate shock raises its locked coupon and reprices existing floating facilities. Existing fixed coupons are unchanged. The horizon is the latest maturity of all remaining facilities.

Each stress has separately supplied EBITDA and CFADS declines. The example uses flat stressed annual amounts; these are planning assumptions, not forecasts or fitted default probabilities. Required and optional stress flags are explicit management policy choices.

## Pricing and rating evidence

Select only structurally reviewed, same-currency, similar-tenor observations whose rating agency, grade and global/national scale match a confirmed, sourced and dated borrower issuer rating. Do not infer that rating from leverage. Detailed agency-adjusted credit analysis remains outside this model.

The supported reference inputs are observed issue yields, secondary yields to maturity or indicative new-issue coupons. These have different economic meanings: the range is a financing discussion aid, not an executable primary-market quote. Issue discount, liquidity, new-issue concession, guarantee and hedging differences still require arranging-bank review. A historic coupon or spread alone does not qualify as a current yield.

The seed contains no eligible live yield observations. Missing fields, old ratings, ordinary calls, SLB step-ups, unknown structure and source publication dates after the analysis date cause explicit exclusions. The seed database is not a claim of complete market coverage.

Each group's eligible rates are averaged, then the min/max of group means is reported. This avoids counting several bonds from one group as independent borrowers. It is not a statistical interval. Exact agency grades are deliberately conservative; cross-agency grade mapping is not implemented.

## Decision rules

A candidate must meet the funding need and pass all required stresses at all assumed grid rates. A market-supported conditional candidate additionally needs eligible reference evidence and must pass required stresses at the high end of that range. Without evidence, report `pricing_evidence_pending`; if financial conditions fail, report `fails_required_stress`.

Candidate ranking is smallest qualifying amount, then lifetime undiscounted coupon at the highest assumed grid rate plus fee. This favours meeting an explicit minimum funding requirement and prevents the trivial zero-issuance answer. It does not calculate NPV, optimise a continuous capital structure, or predict future rating changes.

## Independent evaluation

- `verify_extension.py` does not call the production simulator. It reconstructs every annual row with Decimal and verifies covenants using cross-multiplied inequalities.
- It checks the full Cartesian scenario key set, funding sufficiency, annual horizon, cash, gross debt, principal, interest, leverage, cover, DSCR and summary decisions.
- Input, peer snapshot, generated outputs and script hashes support local integrity; they do not independently certify the truth of a public disclosure.
- Tests include exact cash thresholds, refinancing, delayed existing maturities, principal shortfalls despite high interest coverage, monotonic rate sensitivity, invalid inputs, stale/future observations, rating scales, group duplicates and corrupted outputs.
- Public-data evaluation is a small page-reviewed seed, not a statistically measured extraction benchmark. Automatically extracted candidates are unconfirmed until reviewed.


## Restricted source universe

Only SEC and HKEX may supply external comparison evidence. An agency grade quoted inside a filing remains issuer-reported historical information, not an independently refreshed agency feed. SEC US GAAP operating income/interest expense are not renamed covenant EBITDA/cash interest. Cross-currency, cross-country and mismatched-period comparisons remain descriptive rather than pooled pricing evidence.
