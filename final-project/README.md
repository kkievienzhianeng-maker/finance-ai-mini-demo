# Company Bond Precheck

**Zeng Yixiang | Finance with AI Agents | WorkSwarm Skill v2.1.2**

This tool helps a CFO or treasury team screen a proposed fixed-rate senior unsecured bullet bond before speaking with an arranging bank. It compares issue sizes and maturities, highlights cash shortfalls and covenant pressure, and checks whether dated comparable disclosures support an indicative reference. The borrower decides which financing objective and limits to test.

## First run

The core uses the Python 3.10+ standard library. The recorded environment was Windows with Python 3.13.9 and WorkSwarm using deepseek-v4-flash-0731. The WorkSwarm version was unavailable in the saved execution record. A configured WorkSwarm model is needed for chat use. Official source retrieval needs network access to SEC and HKEX. Optional PDF candidate extraction needs the dependencies in `company-bond-precheck/requirements-extraction.txt`.

Import the `company-bond-precheck/` folder under WorkSwarm **Skills > Import Local Skill** and enable it. Start a fresh chat, select a writable workspace and send:

> Use company-bond-precheck with the saved Harbour Utilities profile. Assess a HKD 180 million, four-year bond issue.

For another company, tell the Skill to start with a new borrower. It will request the missing inputs. The [intake reference](company-bond-precheck/references/intake.md) documents the field definitions. Use a confirmed JSON file for a direct command-line run. Keep financial inputs in one currency and million-unit scale. The assessment needs annual EBITDA, CFADS before debt service, unrestricted cash, existing debt, funding need, fees, structure, limits and a stress grid. A missing rating blocks market-supported pricing while the financial screen can proceed.

For a quick reproducible check without internet access, run the saved snapshot from `final-project/` with Python 3.10 or later.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --offline --workspace demo-offline
```

For live retrieval of the two designated disclosures and the full test suite, run the following commands from the same directory.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --workspace demo-workspace
python company-bond-precheck/scripts/run_precheck.py --profile fresh --workspace fresh-workspace
python -m unittest discover -s company-bond-precheck/tests -v
```

For your own case, replace `--profile harbour` with `--input path/to/confirmed_case.json`. Each command makes a new case directory. If network access is unavailable and a reviewed snapshot is acceptable, add `--offline` and identify the output as snapshot-based. A changed source hash stops live analysis until the evidence is reviewed. See the [source policy](company-bond-precheck/docs/SOURCE_POLICY.md) and [execution guide](company-bond-precheck/references/execution.md).

## Change one assumption

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --funding-need 80 --offline --workspace funding-80
```

An issue of 160 leaves 78.4 after the 1% fee and 80 refinancing. Raising the minimum net funding from 70 to 80 rules out every 160 plan. The first-ranked tested plan changes from 160 over five years to 180 over five years. Amounts are HKD million. Both plans still lack sufficient pricing evidence.

## Read and check the outputs

Open `analysis/dashboard.html` and read `analysis/cfo_summary.md`. The summary binds each cash figure to the same amount, term, scenario, coupon and year. `analysis/decision_report.md` and `peer_audit.json` show source selection. `execution.json` records command exit codes. Both `analysis/verification.json` and `analysis/summary_verification.json` must show `all_pass: true` for a checked v2.1 assessment. The first checks calculation results with independent Decimal arithmetic. The second checks generated summary facts and wording against saved artifacts. Free-form chat is outside the summary check.

Harbour Utilities is synthetic. Its requested HKD 180m four-year plan has a worst required cash gap of HKD 53m. The HKD 160m five-year plan ranks first among passing candidates and has a HKD 43m gap under the optional severe grid. Synthetic Utility B uses a different debt schedule. Its proposed HKD 160m five-year plan has a worst required cash gap of HKD 119.38m. None of its tested plans passes. Pricing evidence is insufficient for both borrowers. See the [execution and evaluation index](evidence/README.md).

## Version and evidence

Skill v2.1.2 uses the assessment date to filter peer financial facts and issuer ratings. Company Facts uses the original SEC filing date, and static disclosures use their publication date. The report labels the full source register as catalog provenance. The yield screen excludes bonds maturing on or before assessment and requires an exact maturity. `peer_audit.json` records both tenor measures in years using calendar days divided by 365.25. The tenor match uses the assessment-date measure.

Reproduce the historical case with `python company-bond-precheck/scripts/run_precheck.py --profile harbour --as-of 2026-01-01 --offline --workspace demo-historical`. When running in WorkSwarm, use `--workswarm-version` with the application version shown in the installation or About screen to record it in the execution receipt.

See the [v2.1.2 validation record](evidence/release/v2.1.2.md) for the regression tests and the two unchanged example results.

On 14 December 2026, WorkSwarm ran the [Harbour assessment](evidence/01-harbour-workswarm.md) with the project-local Skill v2.1.1. Three screenshots show the request, financial result and verification receipts. [Separate command-line checks](evidence/release/README.md) cover both borrowers with the same version.

The checks cover issuer-defined debt IDs, opening cash shortfalls at year 0, exclusion after a failed upper reference-rate test and independent recalculation of the ranking. See [the regression tests](company-bond-precheck/tests/test_boundaries.py). This maintenance release leaves the supplied borrowers' financial results unchanged.

## Scope and attribution

The model uses annual cash checkpoints and assumes whole-facility refinancing, immediate spending of net new proceeds and no automatic future refinancing. It does not determine a credit rating, establish intrayear liquidity or produce an executable quote. Official SEC and HKEX records are real historical context. Borrower numbers and planning coupon assumptions are synthetic. Source files retain legal entity, period, currency, identifiers and page references. The source ZIP contains reviewed factual metadata and acquisition commands. Raw disclosure files are retrieved separately.

The HKUST Finance with AI Agents tutorials informed the evidence capture, agent prompting and versioning. This final project adds a corporate debt-service ledger, a maturity and amount screen, comparable disclosure checks and independently checked CFO summaries. WorkSwarm was used for actual retrieval, computation, verification and artifact delivery. Codex substantially assisted with implementation, testing, report writing and packaging. Refer to the [MIT Skill license](company-bond-precheck/LICENSE) and the inherited tutorial repository license.

Framework and community contribution target: [openJiuwen / JiuwenSwarm](https://github.com/openJiuwen-ai/jiuwenswarm).
