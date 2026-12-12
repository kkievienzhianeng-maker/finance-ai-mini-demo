# Execution details

Resolve SKILL_ROOT to this installed skill's absolute directory. WORKSPACE is the selected project's directory or the user's chosen writable case folder. It can contain spaces or Unicode characters. Use tool argument fields for working directories where supported. Quote absolute paths; never build shell commands from unquoted company names.

The launcher stores `input.json`, `execution.json`, per-command logs and `sources/` under `WORKSPACE/bond-precheck-cases/<case>-<unique-id>/`. Calculation outputs are in its `analysis/` subdirectory. Original input files and installed examples remain unchanged. Run IDs are unique and existing directories are never overwritten. A failed stage is retained and returned as a nonzero exit.

For additional changes (CFADS, refinanced facilities, grids, stresses, limits), create a complete new input from the confirmed profile and apply only the requested changes. Pass its absolute path with `--input`. `--amount`, `--tenor`, `--funding-need`, and `--as-of` are optional explicit overrides; requested plans are automatically added to the candidate grid. Do not supply `--as-of` merely to make historical financials appear current.

Manual fallback, all paths absolute:

```text
python "SKILL_ROOT/scripts/disclosures.py" collect --catalog "SKILL_ROOT/data/public_peers.json" --output "NEW_CASE/sources" --source-id hke_2026 --source-id duke_sec_facts
python "SKILL_ROOT/scripts/issuance_research.py" --input "CONFIRMED_INPUT_JSON" --peers "SKILL_ROOT/data/public_peers.json" --output "NEW_CASE/analysis"
python "SKILL_ROOT/scripts/verify_extension.py" --run "NEW_CASE/analysis"
python "SKILL_ROOT/scripts/cfo_summary.py" generate --run "NEW_CASE/analysis"
python "SKILL_ROOT/scripts/cfo_summary.py" verify --run "NEW_CASE/analysis"
```

Use a new case directory and record each actual exit code. Both calculation and summary verification must pass before delivering the generated CFO summary. The summary generator refuses to overwrite existing summary artifacts. A failed source retrieval (exit 2) or changed hash (exit 3) stops a fresh-evidence assessment. Do not adopt changed facts without review. An explicitly authorised snapshot-only rerun can use `--offline`; retain the failed attempt separately and label the limitation. Verification success establishes arithmetic and artifact consistency, not real-world model validity or correctness of a model's separate chat paraphrase.

For broader SEC/HKEX discovery, inspect `scripts/disclosures.py --help` and the relevant subcommand help. `discover` works on one official index page; it is not a general search engine. `retrieve` saves a new source as unreviewed. Optional PDF extraction needs PyMuPDF; missing dependencies should be reported rather than silently installed. SEC Company Facts JSON and the core model need only the standard library. Retrieval is not reviewed extraction.

When a reviewed custom catalog contains other relevant source IDs, use launcher `--source-id ID` once per chosen ID. Explicitly choose IDs relevant to the borrower; the default hke_2026/duke_sec_facts retrieval is a teaching demonstration of HKEX and SEC, not automatic comparable selection for every industry. Source hosts and redirects remain allowlisted. For new observations, inspect `scripts/update_observations.py --help` and `docs/DATA_DICTIONARY.md`; never fabricate qualifying yields to force a pricing result.

Run `python -m unittest discover -s "SKILL_ROOT/tests" -v` for development checks. Ordinary users need the per-case independent verification, not a full development suite on every interaction.
