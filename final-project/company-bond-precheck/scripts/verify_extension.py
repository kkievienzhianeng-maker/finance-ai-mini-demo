"""Independently audit saved annual cash flows using Decimal arithmetic."""
import argparse
import hashlib
import itertools
import json
from decimal import Decimal, localcontext
from pathlib import Path


def D(x):
    return Decimal(str(x))


def audit(run):
    run = Path(run)
    load = lambda name: json.loads((run / name).read_text(encoding='utf-8-sig'))
    config, result, manifest = load('input.json'), load('results.json'), load('manifest.json')
    errors, checked = [], 0
    for name, digest in manifest['files'].items():
        path = run / name
        if path.parent.resolve() != run.resolve() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append('Artifact hash mismatch: ' + name)
    for name, digest in manifest['scripts'].items():
        path = Path(__file__).parent / name
        if path.parent.resolve() != Path(__file__).parent.resolve() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append('Script hash mismatch: ' + name)
    p, c, limits = config['plan'], config['company'], config['limits']
    key = lambda row: (row['amount'], row['tenor'], row['coupon_assumption'], row['scenario'])
    saved = {key(row): row for row in result['scenario_runs']}
    expected_keys = set(itertools.product(p['candidate_amounts'], p['candidate_tenors'], p['rate_assumptions'], [s['id'] for s in config['stress_scenarios']]))
    if set(saved) != expected_keys or len(saved) != len(result['scenario_runs']):
        errors.append('Missing, duplicate or unexpected scenario key')
    scenarios = {s['id']: s for s in config['stress_scenarios']}

    def close(actual, expected, label):
        if expected is None:
            if actual is not None:
                errors.append(label + ': expected null')
        elif actual is None or abs(D(actual) - expected) > D('1e-8') * max(D(1), abs(expected)):
            errors.append(label + ': Decimal mismatch')

    with localcontext() as ctx:
        ctx.prec = 40
        for k in expected_keys & set(saved):
            amount, tenor, rate, scenario_id = k
            row, stress = saved[k], scenarios[scenario_id]
            if row['required'] is not stress['required']:
                errors.append(str(k) + ': required-scenario policy mismatch')
            retired = sum((D(d['principal']) for d in c['existing_debt'] if d['id'] in p['refinance_ids']), D(0))
            funding = D(amount) * (1 - D(p['fee_fraction'])) - retired
            close(row['net_new_money'], funding, str(k) + ' funding')
            funding_pass = funding + D('1e-9') >= D(p['funding_need'])
            facilities = [dict(d) for d in c['existing_debt'] if d['id'] not in p['refinance_ids']]
            facilities.append({'id': 'proposed_bond', 'principal': amount, 'coupon': rate, 'maturity_year': tenor, 'rate_type': 'fixed'})
            horizon = max(d['maturity_year'] for d in facilities)
            if [x['year'] for x in row['annual_rows']] != list(range(1, horizon + 1)):
                errors.append(str(k) + ': annual horizon mismatch')
                continue
            opening, all_years, minimum_cash, max_leverage, covers, gaps, first_failure = D(c['cash']), True, D(c['cash']), D(0), [], [], None
            for t, actual in enumerate(row['annual_rows'], 1):
                gross = due = interest = D(0)
                for facility in facilities:
                    if facility['maturity_year'] < t:
                        continue
                    principal = D(facility['principal'])
                    gross += principal
                    r = D(facility['coupon'])
                    if facility['id'] == 'proposed_bond' or facility['rate_type'] == 'floating':
                        r += D(stress['rate_shock_bps']) / 10000
                    interest += principal * r
                    if facility['maturity_year'] == t:
                        due += principal
                e = D(c['ebitda']) * (1 - D(stress['ebitda_decline']))
                cfads = D(c['cfads']) * (1 - D(stress['cfads_decline']))
                closing = opening + cfads - interest - due
                net = max(gross - max(opening, D(0)), D(0))
                lev, cover = net / e, (e / interest if interest else None)
                # Cross-multiplied conditions form a separate arithmetic path.
                cov_pass = net <= e * (D(limits['max_net_leverage']) + D('1e-9')) and (interest == 0 or e >= interest * (D(limits['min_interest_cover']) - D('1e-9')))
                liquid = min(opening, closing) + D('1e-9') >= D(limits['minimum_cash'])
                expected = {'opening_cash': opening, 'gross_debt_open': gross, 'ebitda': e, 'cfads': cfads, 'interest': interest,
                            'principal_due': due, 'closing_cash': closing, 'net_leverage': lev, 'interest_cover': cover,
                            'dscr': cfads / (interest + due) if interest + due else None,
                            'external_cash_needed': max(D(limits['minimum_cash']) - closing, D(0))}
                for field, value in expected.items():
                    close(actual.get(field), value, f'{k}, year {t}, {field}')
                for field, value in [('covenants_pass', cov_pass), ('liquidity_pass', liquid), ('all_pass', cov_pass and liquid)]:
                    if actual.get(field) is not value:
                        errors.append(f'{k}, year {t}, {field}: status mismatch')
                if not cov_pass or not liquid:
                    first_failure = first_failure or t
                all_years = all_years and cov_pass and liquid
                minimum_cash = min(minimum_cash, closing)
                max_leverage = max(max_leverage, lev)
                if cover is not None:
                    covers.append(cover)
                gaps.append(expected['external_cash_needed'])
                opening = closing
                checked += 1
            close(row['minimum_cash'], minimum_cash, str(k) + ' minimum_cash')
            close(row['maximum_net_leverage'], max_leverage, str(k) + ' maximum_net_leverage')
            close(row['minimum_interest_cover'], min(covers) if covers else None, str(k) + ' minimum_interest_cover')
            close(row['peak_unfunded_cash_gap'], max(gaps), str(k) + ' peak_cash_gap')
            if row['funding_pass'] != funding_pass or row['all_pass'] != (funding_pass and all_years) or row['first_failure_year'] != first_failure:
                errors.append(str(k) + ': aggregate decision mismatch')
    expected_plans = set(itertools.product(p['candidate_amounts'], p['candidate_tenors']))
    actual_plans = {(d['amount'], d['tenor']) for d in result['decisions']}
    if expected_plans != actual_plans or len(actual_plans) != len(result['decisions']):
        errors.append('Missing, duplicate or unexpected candidate plan')
    for decision in result['decisions']:
        rows = [r for r in result['scenario_runs'] if r['amount'] == decision['amount'] and r['tenor'] == decision['tenor'] and r['required']]
        passes = bool(rows) and all(r['all_pass'] for r in rows)
        if decision['passes_required_assumption_grid'] != passes:
            errors.append('Candidate required-stress summary mismatch')
        if not passes and decision['status'] != 'fails_required_stress':
            errors.append('Failed candidate was represented as feasible')
        comparison = next(c for c in result['peer_comparisons'] if c['tenor'] == decision['tenor'])
        if passes and comparison['range'] is None and decision['status'] != 'pricing_evidence_pending':
            errors.append('Missing pricing evidence was represented as a supported recommendation')
    return {'all_pass': not errors, 'scenario_count': len(saved), 'annual_rows_independently_checked': checked,
            'errors': errors[:100], 'error_count': len(errors),
            'method': 'Independent Decimal cash-flow ledger and cross-multiplied inequalities. Artifact/script hashes verify local integrity only.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True)
    args = parser.parse_args()
    result = audit(args.run)
    (Path(args.run) / 'verification.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
    if not result['all_pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
