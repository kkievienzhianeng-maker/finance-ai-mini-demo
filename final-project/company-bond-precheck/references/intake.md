# Conversational intake

Ask for missing data in three small groups. Keep follow-up questions targeted; do not restart the questionnaire when the user supplied usable values.

1. **Plan:** company/industry/country, currency and amount unit, assessment date and financial period, proposed issue amount/tenor, refinancing facilities, and minimum net new funding AFTER repayment and fees.
2. **Financial capacity:** annual covenant EBITDA; CFADS after operating costs, taxes, maintenance capex and working-capital needs but BEFORE interest/principal; unrestricted cash; each existing facility's ID, principal, coupon, fixed/floating status and years to maturity. CFADS is not EBITDA. If unknown, explain the missing input and stop numerical feasibility conclusions.
3. **Definitions and assumptions:** leverage and interest-cover limits, minimum cash, fee rate, guarantee/ranking and fixed bullet structure, whether all net new funds are spent immediately, stress/coupon and alternative amount/tenor grids. Ask whether limits are actual contract terms or planning limits. Request an actual rating only if available; unknown is acceptable and blocks pricing.

For a real company, confirmation flags stay false until the user confirms definitions, cash flows, one-currency million-unit convention and immediate spending assumption. Supported calculations require positive annual EBITDA and CFADS. Mixed currencies, amortising/callable new debt, partial-facility refinancing or retention of proceeds require an explicit model extension, not guessed normalisation.

Offer the following only as clearly labelled teaching/planning assumptions if the user has none: 1% fee; leverage ceiling 4x; interest-cover floor 3x; minimum cash 5 million; coupons 3.5%/5%/6.5%; required baseline and moderate stress (15% EBITDA/CFADS decline, +100 bp pre-issue shock); optional severe stress (30% decline, +200 bp). Obtain acceptance before using these for a new company. Alternative sizes and maturities should reflect the user's objective, with the requested plan included. Do not imply they are universally appropriate.

Save a complete, English JSON as a new workspace file. `examples/company_intake_template.json` exposes the engine's schema. `examples/harbour_utilities.json` illustrates a complete synthetic profile. Do not re-date financial statements or existing maturities when changing the assessment date. When reusing a saved profile, state its date and ask for an update if the user means current financials rather than historical/synthetic analysis.

Suggested first reply to "Help me assess a bond issue":

> Are we using a saved company profile or a new company? For a new company, please start with the industry, currency, proposed bond amount and term, and how the proceeds will be used. I will ask for the remaining financial information next.

Suggested reply to "Use Harbour Utilities and assess 180 million for four years":

> I will use the saved synthetic Harbour Utilities profile in HKD million, dated 11 December 2026, and its disclosed planning assumptions. I will compare the requested 180 million/four-year issue with the saved alternatives and report whether both financial capacity and pricing evidence are sufficient.
