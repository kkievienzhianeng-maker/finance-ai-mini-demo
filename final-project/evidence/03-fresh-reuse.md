# 03. Different borrower from a clean setup

Self-reproduction used a local source checkout, Python 3.13.9 and a new output folder. Synthetic Utility B has EBITDA 80, CFADS 42, cash 20 and a requested 160m five-year issue. It refinances a 55m fixed bridge and retains a 65m floating-rate facility due in year 3 and a 40m fixed-rate note due in year 6. Amounts are HKD million.

```sh
python company-bond-precheck/scripts/run_precheck.py --profile fresh --workspace fresh-workspace
```

Both official downloads matched the reviewed hashes. All five stages in the [execution record](fresh/execution.json) exited 0. The independent audit checked 81 scenarios and 513 annual rows with zero errors. The proposed plan has a 119.38m worst required stress cash gap and a 167.13m worst all-stress gap. Both occur in year 6. No tested plan passes the required grid. Market pricing evidence remains insufficient.

See the [input](fresh/input.json), [candidate comparison](fresh/candidate_plans.csv), [annual cash flows](fresh/annual_cashflows.csv), [source download record](fresh/retrieval-manifest.json), [calculation verification](fresh/verification.json), [summary](fresh/cfo_summary.md) and [summary verification](fresh/summary_verification.json). This record is a local CLI execution. Record 01 covers the WorkSwarm conversation.
