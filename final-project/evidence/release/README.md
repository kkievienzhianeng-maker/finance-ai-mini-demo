# Release checks for Skill v2.1.1

Both runs used the local Python 3.13.9 command line in new case folders on 13 December 2026. The [WorkSwarm screenshots](../01-harbour-workswarm.md) document the earlier v2.1.0 interaction. No new chat execution is claimed for the patch.

| Profile | Requested plan in HKD million | Required gap | Gap including severe | Scenarios / annual rows | Evidence |
|---|---|---:|---:|---:|---|
| Harbour | 180 over 4 years | 53.00 | 111.20 | 108 / 756 | [Commands](harbour/execution.json) · [CFO summary](harbour/analysis/cfo_summary.md) · [Source checks](harbour/sources/retrieval-manifest.json) |
| Fresh | 160 over 5 years | 119.38 | 167.13 | 81 / 513 | [Commands](fresh/execution.json) · [CFO summary](fresh/analysis/cfo_summary.md) · [Source checks](fresh/sources/retrieval-manifest.json) |

The two selected SEC and HKEX files matched the reviewed hashes in both runs. Each case has five stage logs, two verification receipts, a summary and a plan table. The scenario results, plan decisions, preferred plan and peer comparisons matched the archived v2.1.0 results. Annual ledgers, plan tables and sensitivities matched after normalizing line endings. See the [Harbour ledger](../harbour/annual_cashflows.csv) and [fresh ledger](../fresh/annual_cashflows.csv).

The [45 tests](tests.log) cover the hand calculation, two borrower profiles, changed funding needs, opening cash, rate shocks, failed reference-rate checks, ranking and summary integrity. The upper reference-rate test uses synthetic fixtures kept outside the public catalog. Both actual cases have zero qualifying groups.

The [SHA-256 list](source_sha256.json) covers the release scripts, tests, inputs and catalog as run. Paths in the receipts are redacted. Run the [README commands](../../README.md) for a complete case directory with the local database, manifest and structured summary. Source documents and database caches are omitted from the submission.
