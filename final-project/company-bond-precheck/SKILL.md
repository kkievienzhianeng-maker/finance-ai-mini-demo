---
name: company-bond-precheck
description: Guide a company CFO or treasury team through a fixed-rate bond issuance or refinancing assessment. Collect missing inputs conversationally, retrieve SEC/HKEX disclosures, run annual cash-flow and covenant stress tests, compare tested amounts and maturities, and deliver scenario-bound CFO summaries checked against saved evidence. Use for issuer financing prechecks, not trading or formal credit ratings.
metadata:
  version: "2.1.2"
---

# Company bond precheck

Use one WorkSwarm Agent and the self-contained tools in THIS skill. Resolve the skill directory from the location of this file; never assume the chat's current directory contains the scripts. All created input files, reports, code comments and explanations must be English. Users may ask questions in another language.

## Start with the user's financing question

Accept short requests such as "Assess a 180 million, four-year issue using Harbour Utilities' saved profile." Do not ask users to write JSON, commands, file paths or a six-part engineering prompt. Ask only for information that is missing, in small related groups. Read [references/intake.md](references/intake.md) when collecting a new company or changing a saved profile.

- **Saved company:** search the selected project's confirmed input files if a specific saved profile was requested. Identify company, case ID, period, currency, unit and data type before using it. For the Harbour Utilities demo, use bundled `examples/harbour_utilities.json`; `utility_main.json` and `utility_fresh.json` are other synthetic teaching cases. Explicitly label every demo synthetic. A previous chat is not a saved company profile.
- **New company:** collect financials, existing debt and financing needs first. Use `examples/company_intake_template.json` as a schema, not as completed data. Explain CFADS in plain language. Never copy synthetic numbers or confirmation flags into a real company's intake.
- **Assumptions:** expose the selected stress/coupon grid, fees, limits, cash treatment and whole-facility refinancing before using them. Existing profile assumptions may be reused when the user requests that profile; new-company assumptions need the user's acceptance. Do not present teaching thresholds as actual contractual limits. A missing rating remains null and blocks market-supported pricing, not internal stress arithmetic.

Use a selected project or user-selected writable workspace for case files and results. In a generic new chat with no writable workspace selected, ask once where to save the assessment. Do not write cases into the installed skill or silently select Desktop/Downloads. Once data and assumptions are established, the user's request to assess the issue authorizes ordinary retrieval and calculation; do not add a per-URL permission gate to publicly accessible SEC/HKEX documents already within scope.

## Execute the assessment

The preferred launcher is `scripts/run_precheck.py`. Use absolute paths and one plain command per tool call. Do not append shell echo suffixes. Substitute actual resolved paths for SKILL_ROOT and WORKSPACE below.

```text
python "SKILL_ROOT/scripts/run_precheck.py" --profile harbour --amount 180 --tenor 4 --funding-need 70 --workspace "WORKSPACE"
```

Profiles: `harbour`, `main`, `fresh`. For a confirmed new/custom company, save a NEW complete JSON in the workspace and pass `--input "ABSOLUTE_INPUT_JSON"` instead of `--profile`. The launcher adds the requested amount/tenor to the saved comparison grid, preserves the original profile, chooses a unique case directory, retrieves `hke_2026` and `duke_sec_facts`, calculates and independently verifies. It records actual commands, exit codes and logs in `execution.json`. See [references/execution.md](references/execution.md) for changing grids, reviewing new evidence, or a manual fallback.

The default run retrieves official sources. Use `--offline` only when the user explicitly requests/accepts analysis using the bundled reviewed snapshot; clearly label it snapshot-based, not a fresh retrieval. A retrieval failure or changed hash stops the launcher before analysis. Inspect the saved retrieval log, report the problem and review changed source facts before rerunning. Never turn failed downloads into successful live research. Do not keep blindly retrying.

## External evidence: SEC and HKEX only

Allow only official HTTPS hosts enforced by `scripts/disclosures.py`: `www.sec.gov`, `sec.gov`, `data.sec.gov`, `www.hkexnews.hk`, `www1.hkexnews.hk`, `www.hkex.com.hk`. This applies to discovery, downloads, redirects, ratings and market observations. Do not use issuer websites, SFC, FINRA, Treasury or commercial sites. If official evidence is unavailable, report the gap; do not expand sources.

The bundled `data/public_peers.json` contains reviewed historical evidence. Retrieval refreshes document bytes; it does not automatically validate new extracted financial facts. New/changed facts require checking original pages or SEC taxonomy tags, entity, unit, reporting period, filing date and accession, then saving a separate reviewed catalog. Use `--peers` for that catalog. Never edit the bundled catalog during an assessment. Read `docs/SOURCE_REVIEW.md` or `docs/DATA_DICTIONARY.md` only when checking specific peer definitions or adding reviewed evidence.

## Interpret and deliver

The launcher generates `cfo_summary.json` and `cfo_summary.md` after the calculation audit, then checks them against CSV evidence and exact Markdown rendering. Before delivery, inspect both `verification.json` and `summary_verification.json`; both commands must exit 0 with `all_pass` true. On either failure, stop recommendations and report the saved errors. Hashes prove local integrity only.

Deliver the checked `cfo_summary.md` as the authoritative numerical CFO summary, together with `dashboard.html` and `decision_report.md`. In chat, either reproduce the checked summary verbatim or give a short nonnumerical introduction linking the artifacts. Do not write a separate numerical CFO summary from memory. Further numerical user questions must identify the exact amount/tenor/coupon/scenario/year and quote the corresponding checked row. Put execution evidence in run-local `agent-review.md`; reference `execution.json` and both verification files. Use the available WorkSwarm file-delivery tool when supported; otherwise provide actual file paths and state that preview was unavailable. Do not claim delivery without a successful tool result.

When explaining results, keep assumed coupon distinct from the effective coupon after the pricing shock. Compare required-stress gaps with required-stress gaps and all-stress gaps with all-stress gaps. A gap must belong to the same scenario/year as the stated cash and cash floor. Describe the first-ranked candidate as one tested option under the ranking rule; retain all passing alternatives, including plans that preserve the requested amount. Borrower financials may be synthetic; reviewed public SEC/HKEX peer evidence is historical real disclosure data. Never label both datasets synthetic.

- Leverage and interest cover do not determine an agency rating. Strong interest cover does not establish principal repayment capacity.
- A financially passing plan with insufficient peer evidence is `pricing_evidence_pending`, not an executable quote. Historical coupons are not current yields. Do not pool currencies, rating scales, guarantee/ranking structures, or incompatible accounting definitions. Do not silently annualise interim figures.
- The engine models annual checkpoints, fixed-rate senior unsecured bullet bonds, whole-facility refinancing and immediate spending of remaining net proceeds. It assumes no automatic refinancing or intrayear liquidity. Explain unsupported requests rather than forcing them into this model.
- Preserve existing inputs, code and previous runs. Never install packages, change credentials, publish, or run Git writes as part of an ordinary assessment. Do not put private company inputs into public searches.

Version 2.1.1 includes any initial cash shortfall at year 0. Annual ledger gaps still refer to year-end balances. Existing facility names never affect interest. A plan marked `fails_reference_high_end` passes the planning grid but fails the additional upper reference-rate test and cannot be ranked. Keep that outcome separate from missing market evidence. At least one required scenario is necessary.

For a historical assessment, use only peer financial facts and ratings available by the requested date. The report uses original SEC filing dates for Company Facts and publication dates for static disclosures. Use the remaining tenor at assessment for yield selection and report the remaining tenor at observation separately. Bonds at or beyond maturity on the assessment date, and bonds without an exact maturity, are excluded from the yield sample.

The summary verifier checks generated files. It cannot certify free-form chat or real-world feasibility. Do not invoke legacy `company_workflow.py`, `verify_workflow.py` or `bond_pricing.py` from earlier installations or other project folders.
