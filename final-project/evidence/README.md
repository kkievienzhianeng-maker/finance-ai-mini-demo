# Execution and evaluation evidence

Records 01 and 03 document two v2.1.0 runs. Record 02 explains a correction to the main case. The [release checks](release/README.md) document the v2.1.1 command-line reruns separately.

| Record | Environment and version | Outcome |
|---|---|---|
| [01 Harbour assessment](01-harbour-workswarm.md) | WorkSwarm chat, Skill v2.1.0, 13 December 2026 in Hong Kong | Both official downloads matched reviewed hashes. The calculation and summary checks passed. The calculation audit checked 108 scenarios and 756 annual rows. |
| [02 Summary correction](02-summary-check.md) | Earlier v2.0 chat error, checked v2.1 rerun | A scenario mixing error led to a checked summary generator. The subsequent v2.1 WorkSwarm run produced the checked summary. |
| [03 Fresh borrower](03-fresh-reuse.md) | v2.1.0 CLI, local self-reproduction | Synthetic Utility B has its own debt schedule. The calculation audit checked 81 scenarios and 513 annual rows. No tested plan passes the required grid. |

Record 01 includes [a screenshot of both checks](harbour/workswarm-checks.png) and [a screenshot of the three delivered files](harbour/workswarm-delivery.png). Both are cropped to the task pane. Record 03 uses the local setup route. Record 02 explains the prior error and how the generated summary addresses it.

The historical case folders contain selected outputs, both verifier receipts and the five logs named in each execution record. Personal paths use placeholders. Each case folder corresponds to `<CASE>` with selected analysis files and the source receipt at the top level. The original execution directory also held temporary downloads and a generated database. Run the README commands in a new workspace to recreate a full run and obtain its own manifest. A new run has a different timestamp and may use updated source bytes.
