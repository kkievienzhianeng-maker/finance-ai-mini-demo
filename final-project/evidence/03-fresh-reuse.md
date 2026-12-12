# 03. Different borrower from a clean setup

Self-reproduction used an isolated source extraction, Python 3.13.9 and a new output folder. The saved `fresh` profile is Synthetic Utility B, with EBITDA 80, CFADS 42, cash 20 and a requested 160m five-year issue. It differs from the Harbour Utilities profile in both borrower finances and proposed issue. All case amounts are HKD million.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile fresh --workspace fresh-workspace
```

Both official downloads matched the reviewed hashes. Retrieval, analysis, the independent calculation verifier, summary generation and the summary verifier all exited 0. The independent audit checked 81 scenarios and 567 annual rows with zero errors. The proposed plan has a 206.60m worst required stress cash gap and a 258.70m worst all-stress gap. No tested plan passes the required grid. Market pricing evidence remains insufficient.

See the [input](fresh/input.json), [candidate comparison](fresh/candidate_plans.csv), [annual cash flows](fresh/annual_cashflows.csv), [source download record](fresh/retrieval-manifest.json), [calculation verification](fresh/verification.json), [summary](fresh/cfo_summary.md) and [summary verification](fresh/summary_verification.json). This is a clean local setup execution. The WorkSwarm chat proof is in Record 01.
