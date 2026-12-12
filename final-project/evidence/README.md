# Execution and evaluation evidence

These three compact records document actual executions and a correction. Personal paths were replaced with project-relative commands. The financial inputs, result tables and verifier receipts are saved outputs.

| Record | Environment and version | Outcome |
|---|---|---|
| [01 Harbour assessment](01-harbour-workswarm.md) | WorkSwarm chat, Skill v2.1.0, 13 December 2026 in Hong Kong | Both official downloads matched reviewed hashes. The calculation and summary checks passed. The calculation audit checked 108 scenarios and 756 annual rows. |
| [02 Summary correction](02-summary-check.md) | Earlier v2.0 chat error, checked v2.1 rerun | A scenario mixing error led to a checked summary generator. The subsequent v2.1 WorkSwarm run produced the checked summary. |
| [03 Fresh borrower](03-fresh-reuse.md) | v2.1.0 CLI, local self-reproduction | Synthetic Utility B has its own debt schedule. The calculation audit checked 81 scenarios and 513 annual rows. No tested plan passes the required grid. |

Record 01 includes [a screenshot of both checks](harbour/workswarm-checks.png) and [a screenshot of the three delivered files](harbour/workswarm-delivery.png). Both are cropped to the task pane. Record 03 uses the local setup route. Record 02 explains the prior error and how the generated summary addresses it.

Selected outputs include the original analytical tables, dashboards, decision reports and verifier receipts. The copied execution logs replace personal absolute paths with placeholders. To recreate the full run directory and check its manifest, use the README commands.
