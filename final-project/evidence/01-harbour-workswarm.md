# 01. Harbour Utilities in WorkSwarm

In a new conversation on 13 December 2026 Hong Kong time, the user selected the saved Harbour Utilities synthetic profile, requested HKD 180 million for four years and authorized a new run in the chat workspace. WorkSwarm loaded the installed Skill v2.1.0 and ran the following equivalent command with full paths.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --amount 180 --tenor 4 --funding-need 70 --workspace demo-workspace
```

| Recorded stage | Actual tool and result |
|---|---|
| Retrieval | `disclosures.py collect` downloaded `hke_2026` and `duke_sec_facts`. Both matched the reviewed public snapshot hashes. Exit 0. |
| Analysis | `issuance_research.py` wrote case outputs including the dashboard, decision report and annual ledger. Exit 0. |
| Verification | `verify_extension.py` checked 108 scenarios and 756 annual rows with zero errors. Exit 0. |
| Summary generation | `cfo_summary.py generate` generated the structured facts and Markdown. Exit 0. |
| Summary verification | `cfo_summary.py verify` checked both summary outputs against the saved evidence. Exit 0. |
| Delivery | The WorkSwarm file tool reported successful delivery of CFO summary, dashboard and decision report. |

The case date in the inputs is 11 December 2026. The model shown in the chat was deepseek-v4-flash-0731 and WorkSwarm reported Python 3.13.9.

See the [verification screenshot](harbour/workswarm-checks.png), [delivery screenshot](harbour/workswarm-delivery.png), [execution receipt](harbour/execution.json), [source download record](harbour/retrieval-manifest.json), [calculation receipt](harbour/verification.json) and [summary receipt](harbour/summary_verification.json). The [dashboard](harbour/dashboard.html), [decision report](harbour/decision_report.md) and [CFO summary](harbour/cfo_summary.md) are the actual generated files.
