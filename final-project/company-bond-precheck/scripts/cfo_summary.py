"""Generate a scenario-bound CFO summary and check it against saved CSV evidence.

The financial engine is checked by the separate Decimal audit. This layer checks
the generated summary artifacts, not arbitrary chat text written by a model.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from disclosures import read_json, write_json, validate_catalog
from verify_extension import audit

SUMMARY_VERSION = '2.1.1'
PLAN_FIELDS = ('amount', 'tenor', 'status', 'passes_required_assumption_grid',
               'worst_required_cash_gap', 'worst_cash_gap',
               'estimated_lifetime_coupon_at_grid_max', 'issue_fee', 'screening_rank')


def csv_records(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        records = list(csv.DictReader(stream))
    for row in records:
        for key, value in list(row.items()):
            if key == 'scenario':
                continue  # Numeric-looking IDs still refer to named scenarios.
            if value == '':
                row[key] = None
            elif value in ('True', 'False'):
                row[key] = value == 'True'
            else:
                try:
                    row[key] = float(value)
                except ValueError:
                    pass
    return records


def plan_record(row):
    return {key: row.get(key) for key in PLAN_FIELDS}


def checkpoint(row, config):
    scenarios = {s['id']: s for s in config['stress_scenarios']}
    scenario = scenarios[row['scenario']]
    coupon = row['coupon']
    return {'scenario': row['scenario'], 'required': scenario['required'],
            'assumed_coupon': coupon,
            'effective_coupon': coupon + scenario['rate_shock_bps'] / 10000,
            'year': row['year'], 'closing_cash': row['closing_cash'],
            'cash_floor': config['limits']['minimum_cash'],
            'cash_gap': row['external_cash_needed'], 'principal_due': row['principal_due']}


def project(config, decisions, rows):
    amount, tenor = config['plan']['requested_amount'], config['plan']['requested_tenor']
    scenarios = {s['id']: s for s in config['stress_scenarios']}
    selected = [r for r in rows if r['amount'] == amount and r['tenor'] == tenor]
    required = [r for r in selected if scenarios[r['scenario']]['required']]
    # Ties keep the earliest recorded year/scenario/coupon. The selected context
    # always travels with the value; a zero gap is not called a binding failure.
    worst_required = max(required, key=lambda r: r['external_cash_needed']) if required else None
    worst_all = max(selected, key=lambda r: r['external_cash_needed'])

    def worst_checkpoint(row):
        if row is None:
            return None
        # The opening balance predates every pricing and operating scenario.
        initial = config['company']['cash']
        floor = config['limits']['minimum_cash']
        if floor - initial > row['external_cash_needed']:
            return {'year': 0, 'opening_cash': initial, 'cash_floor': floor,
                    'cash_gap': floor - initial, 'scenario': None,
                    'assumed_coupon': None, 'effective_coupon': None,
                    'closing_cash': None, 'principal_due': None}
        return checkpoint(row, config)

    maturity_peak = max(selected, key=lambda r: r['principal_due'])
    peak_year = maturity_peak['year']
    requested = next(d for d in decisions if d['amount'] == amount and d['tenor'] == tenor)
    passing = [d for d in decisions if d['passes_required_assumption_grid']]
    ranked = sorted((d for d in passing if d.get('screening_rank') is not None),
                    key=lambda d: d['screening_rank'])
    return {
        'requested_plan': plan_record(requested),
        'preferred_plan': plan_record(ranked[0]) if ranked else None,
        'tested_passing_plans': [plan_record(d) for d in passing],
        'comparison': [plan_record(d) for d in decisions],
        'worst_required_cash_checkpoint': worst_checkpoint(worst_required),
        'worst_all_cash_checkpoint': worst_checkpoint(worst_all),
        'peak_principal_year': peak_year,
        'peak_principal_due': maturity_peak['principal_due'],
        'requested_cash_checkpoints': [checkpoint(r, config) for r in selected if r['year'] == peak_year],
    }


def source_hashes(run):
    names = ['input.json', 'results.json', 'annual_cashflows.csv', 'candidate_plans.csv',
             'peer_snapshot.json', 'peer_audit.json', 'verification.json', 'manifest.json']
    paths = [Path(run) / name for name in names]
    retrieval = Path(run).parent / 'sources/retrieval-manifest.json'
    if retrieval.exists():
        paths.append(retrieval)
    return {str(p.relative_to(Path(run).parent)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def build(run, use_csv=False):
    run = Path(run)
    config, result = read_json(run / 'input.json'), read_json(run / 'results.json')
    catalog = read_json(run / 'peer_snapshot.json')
    validate_catalog(catalog)
    core = read_json(run / 'verification.json')
    if core.get('all_pass') is not True:
        raise ValueError('A passing saved calculation audit is required before a CFO summary')
    if use_csv:
        rows = csv_records(run / 'annual_cashflows.csv')
        decisions = csv_records(run / 'candidate_plans.csv')
    else:
        rows = [dict(row, amount=scenario['amount'], tenor=scenario['tenor'],
                     coupon=scenario['coupon_assumption'], scenario=scenario['scenario'])
                for scenario in result['scenario_runs'] for row in scenario['annual_rows']]
        decisions = result['decisions']
    summary = project(config, decisions, rows)
    retrieval_path = run.parent / 'sources/retrieval-manifest.json'
    retrieval = read_json(retrieval_path) if retrieval_path.exists() else None
    if retrieval is not None and (not retrieval.get('sources') or any(
            s.get('downloaded') is not True or s.get('matches_reviewed_snapshot') is not True
            for s in retrieval['sources'])):
        raise ValueError('Fresh retrieval has failed or changed sources; review before summarising')
    summary.update(
        schema_version=1, summary_version=SUMMARY_VERSION,
        case_id=config['case_id'], company=config['company']['name'], as_of=config['as_of'],
        currency=config['currency'], unit=config['unit'],
        borrower_data_type=config['data_type'],
        peer_data_type='reviewed_historical_public_disclosure',
        pricing_status=result['pricing_status'],
        peer_groups=[{'tenor': c['tenor'], 'independent_groups': c['independent_groups'],
                      'status': c['status']} for c in result['peer_comparisons']],
        evidence_mode='official_retrieval' if retrieval is not None else 'reviewed_snapshot_only',
        retrieved_sources=retrieval['sources'] if retrieval is not None else [],
        calculation_verification={k: core[k] for k in ('all_pass', 'scenario_count', 'annual_rows_independently_checked', 'error_count')},
        source_sha256=source_hashes(run))
    return summary


def number(value):
    return 'n/a' if value is None else f'{value:.2f}'


def plan_label(plan):
    return f"{plan['amount']:g} million / {plan['tenor']:g} years"


def clean(value):
    return str(value).replace('|', '/').replace('\n', ' ').replace('\r', ' ')


def render(summary):
    requested = summary['requested_plan']
    lines = ['# CFO summary', '',
             f"Company: {clean(summary['company'])}. Case: {clean(summary['case_id'])}.",
             f"Assessment date: {summary['as_of']}. Currency/unit: {summary['currency']} {summary['unit']}.", '',
             '## Requested plan', '',
             f"{plan_label(requested)}: **{requested['status']}**.",
             f"Peak scheduled principal is {number(summary['peak_principal_due'])} in year {summary['peak_principal_year']:g}.",
             'Principal concentration is a risk indicator; the stress decision also checks funding, covenants and cash.', '']
    for key, label in [('worst_required_cash_checkpoint', 'Worst required-stress cash checkpoint'),
                       ('worst_all_cash_checkpoint', 'Worst cash checkpoint across all tested stresses')]:
        row = summary[key]
        if row is None:
            lines += [label + ': no required scenario was provided; do not interpret this as passing.', '']
            continue
        if row['year'] == 0:
            lines += [f"{label}: year 0, before any scenario. Opening cash {number(row['opening_cash'])}, "
                      f"cash floor {number(row['cash_floor'])}, cash gap {number(row['cash_gap'])}.", '']
            continue
        lines += [f"{label}: year {row['year']:g}, scenario `{clean(row['scenario'])}`, "
                  f"assumed coupon {100*row['assumed_coupon']:.2f}% "
                  f"(effective after pricing shock {100*row['effective_coupon']:.2f}%). "
                  f"Closing cash {number(row['closing_cash'])}; cash floor {number(row['cash_floor'])}; "
                  f"cash gap {number(row['cash_gap'])}.", '']
    lines += [f"### Requested-plan cash at peak principal year {summary['peak_principal_year']:g}", '',
              '| Assumed coupon | Effective coupon | Scenario | Required | Closing cash | Cash floor | Cash gap |',
              '|---:|---:|---|---|---:|---:|---:|']
    for row in summary['requested_cash_checkpoints']:
        lines.append(f"| {100*row['assumed_coupon']:.2f}% | {100*row['effective_coupon']:.2f}% | "
                     f"{clean(row['scenario'])} | {row['required']} | {number(row['closing_cash'])} | "
                     f"{number(row['cash_floor'])} | {number(row['cash_gap'])} |")
    lines += ['', '## Compare plans on the same stress basis', '',
              '| Tested plan | Worst required-stress cash gap | Worst all-stress cash gap | Decision status |',
              '|---|---:|---:|---|']
    for plan in summary['comparison']:
        lines.append(f"| {plan_label(plan)} | {number(plan['worst_required_cash_gap'])} | "
                     f"{number(plan['worst_cash_gap'])} | {plan['status']} |")
    preferred = summary['preferred_plan']
    if preferred:
        lines += ['', f"First-ranked tested screening candidate: **{plan_label(preferred)}**, {preferred['status']}.",
                  'This is a ranking under the stated rule, not the only feasible plan or a global optimum.',
                  'The engine first prefers sufficiently evidenced conditional candidates; it then orders by smallest '
                  'qualifying issue amount and undiscounted lifetime assumed coupon plus fee.',
                  f"First-ranked plan's lifetime coupon at the maximum UNSHOCKED planning rate: "
                  f"{number(preferred['estimated_lifetime_coupon_at_grid_max'])}; issue fee {number(preferred['issue_fee'])}. "
                  'These are not current market financing quotes.']
    elif not summary['tested_passing_plans']:
        lines += ['', 'No tested plan passes the required grid. Do not infer an untested feasible alternative.']
    else:
        lines += ['', 'No plan passing the planning grid clears the additional reference-rate test.']
    if summary['tested_passing_plans']:
        lines += ['', 'Plans passing the required planning grid: ' +
                  ', '.join(plan_label(p) for p in summary['tested_passing_plans']) + '.']
        rejected = [p for p in summary['tested_passing_plans'] if p['status'] == 'fails_reference_high_end']
        if rejected:
            lines.append('Excluded from ranking after a failed upper reference-rate test: ' +
                         ', '.join(plan_label(p) for p in rejected) + '.')
    lines += ['', 'Required-stress passage does not imply passage of optional severe stress. '
              'Leverage and interest cover are financial indicators, not formal credit ratings; '
              'interest affordability does not prove principal repayment capacity.', '',
              '## Evidence and pricing', '',
              f"Borrower data type: `{summary['borrower_data_type']}`. "
              'Borrower inputs and planning assumptions are separate from external peer evidence.',
              'Peer evidence consists of real historical SEC/HKEX public disclosures. It is not synthetic borrower data '
              'and historical coupons are not current executable yields.',
              f"Evidence mode: `{summary['evidence_mode']}`. Pricing status: **{summary['pricing_status']}**."]
    for peer in summary['peer_groups']:
        lines.append(f"- Tenor {peer['tenor']:g}: {peer['independent_groups']} eligible independent groups; {peer['status']}.")
    lines += ['', 'See peer_audit.json for each inclusion/exclusion. Missing pricing evidence must stay missing; '
              'do not assign a borrower rating, invent a yield, or treat this screening as an executable issuance recommendation.', '',
              '## Verification and limits', '']
    verified = summary['calculation_verification']
    lines += [f"Calculation audit: passed; {verified['scenario_count']} scenarios, "
              f"{verified['annual_rows_independently_checked']} independently checked annual rows, "
              f"{verified['error_count']} errors.",
              'Summary consistency must also pass summary_verification.json. That check covers these generated '
              'JSON/Markdown artifacts, not arbitrary model-written chat text.',
              'Annual checkpoints only; no automatic refinancing, intrayear liquidity proof, formal rating, underwriting '
              'commitment or legal opinion. Before execution, confirm borrower definitions/rating, eligible dated pricing '
              'evidence where available from the permitted sources, and treasury/legal/bank review of liquidity and terms.',
              'Source hashes establish local artifact integrity only.', '']
    return '\n'.join(lines)


def generate(run):
    run = Path(run)
    targets = [run / 'cfo_summary.json', run / 'cfo_summary.md']
    if any(p.exists() for p in targets):
        raise ValueError('Summary exists; preserve it and use a new assessment directory')
    summary = build(run)
    write_json(targets[0], summary)
    targets[1].write_text(render(summary), encoding='utf-8')
    return summary


def verify(run):
    run = Path(run)
    errors = []
    try:
        core = audit(run)
        if core['all_pass'] is not True:
            errors.append('Underlying independent calculation audit failed')
        actual = read_json(run / 'cfo_summary.json')
        for key in ('all_pass', 'scenario_count', 'annual_rows_independently_checked', 'error_count'):
            if actual.get('calculation_verification', {}).get(key) != core[key]:
                errors.append('Saved calculation-audit receipt differs from fresh audit: ' + key)
        # JSON-generated facts are checked against the separately saved CSV
        # projection, whose integrity is covered by the core manifest/audit.
        expected = build(run, use_csv=True)
        if actual != expected:
            errors.append('Summary facts or context differ from CSV/evidence projection')
        if (run / 'cfo_summary.md').read_text(encoding='utf-8') != render(actual):
            errors.append('Summary prose differs from the checked renderer; do not deliver it')
    except Exception as exc:
        errors.append(type(exc).__name__ + ': ' + str(exc))
    return {'all_pass': not errors, 'errors': errors,
            'scope': 'Generated cfo_summary.json and cfo_summary.md consistency; not free-form chat validation',
            'method': 'Independent Decimal core audit, JSON-to-CSV context comparison, source hashes and exact Markdown rendering'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['generate', 'verify'])
    parser.add_argument('--run', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'generate':
        generate(args.run)
        print('Generated scenario-bound CFO summary: ' + str(args.run / 'cfo_summary.md'))
    else:
        checked = verify(args.run)
        write_json(args.run / 'summary_verification.json', checked)
        print(json.dumps(checked, indent=2))
        raise SystemExit(0 if checked['all_pass'] else 1)


if __name__ == '__main__':
    main()
