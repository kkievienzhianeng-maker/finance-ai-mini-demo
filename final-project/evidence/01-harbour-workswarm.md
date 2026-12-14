# 01. Harbour Utilities in WorkSwarm

On 14 December 2026 in Hong Kong, the user asked WorkSwarm to assess a four-year HKD 180 million bond for the synthetic Harbour Utilities profile. The user authorized live SEC and HKEX retrieval and requested both checks. WorkSwarm used the project-local Skill v2.1.1 with the saved assumptions. To repeat the assessment in a new workspace, run the following command from `final-project/`.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --workspace demo-workspace
```

| Recorded stage | Actual tool and result |
|---|---|
| Retrieval | `disclosures.py collect` downloaded `hke_2026` and `duke_sec_facts`. Both matched the reviewed public snapshot hashes. Exit 0. |
| Analysis | `issuance_research.py` wrote case outputs including the dashboard, decision report and annual ledger. Exit 0. |
| Verification | `verify_extension.py` checked 108 scenarios and 756 annual rows with zero errors. Exit 0. |
| Summary generation | `cfo_summary.py generate` generated the structured facts and Markdown. Exit 0. |
| Summary verification | `cfo_summary.py verify` checked both summary outputs against the saved evidence. Exit 0. |
| Delivery | The WorkSwarm file tool reported successful delivery of CFO summary, dashboard and decision report. |

## WorkSwarm screenshots

1. [User request and three delivered files](harbour/workswarm-delivery.png)
2. [Skill version, financing decision and cash gaps](harbour/workswarm-result.png)
3. [Five stage exit codes, two source checks and both audit results](harbour/workswarm-checks.png)

## Matching records

The saved profile is dated 11 December 2026. The chat used deepseek-v4-flash-0731. The execution receipt records a start time of 06:29 UTC on 14 December, or 14:29 in Hong Kong. The case folder shown in the last screenshot is `synthetic_harbour_utilities-c9a2433428e7`. The shared receipts use `<CASE>`, `<SKILL_ROOT>` and `python` in place of local absolute paths.

See the [execution receipt](harbour/execution.json), [source download record](harbour/retrieval-manifest.json), [calculation receipt](harbour/verification.json) and [summary receipt](harbour/summary_verification.json). The [dashboard](harbour/dashboard.html), [decision report](harbour/decision_report.md) and [CFO summary](harbour/cfo_summary.md) are the actual generated files.
