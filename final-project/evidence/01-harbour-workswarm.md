# 01. Harbour Utilities in WorkSwarm

The user selected the saved Harbour Utilities synthetic profile, requested HKD 180 million for four years, kept its financing assumptions and authorized work in the chat workspace. WorkSwarm used the locally installed Skill v2.0.0 and ran the following equivalent command with full paths on 12 December 2026.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile harbour --amount 180 --tenor 4 --funding-need 70 --workspace demo-workspace
```

| Recorded stage | Actual tool and result |
|---|---|
| Retrieval | `disclosures.py collect` downloaded `hke_2026` and `duke_sec_facts`. Both matched the reviewed public snapshot hashes. Exit 0. |
| Analysis | `issuance_research.py` wrote case outputs including the dashboard, decision report and annual ledger. Exit 0. |
| Verification | `verify_extension.py` checked 108 scenarios and 756 annual rows with zero errors. Exit 0. |
| Delivery | The WorkSwarm file tool reported successful delivery of dashboard, decision report and Agent review. |

The case date in the inputs is 11 December 2026. The recorded run date is 12 December 2026. The model shown in the chat was deepseek-v4-flash-0731 and the Python version recorded by the Agent was 3.13.9.

See the [input](harbour/input.json), [candidate comparison](harbour/candidate_plans.csv), [annual cash flows](harbour/annual_cashflows.csv), [source download record](harbour/retrieval-manifest.json), and [calculation verification](harbour/verification.json). The chat contained a numerical paraphrase error. Record 02 documents the correction.
