"""Independently audit saved annual cash flows using Decimal arithmetic."""
import argparse
import hashlib
import itertools
import json
from decimal import Decimal, localcontext
from pathlib import Path


def D(x):
    return Decimal(str(x))


def _ledger(company, retained, limits, amount, tenor, rate, stress):
    """Compute the new issue separately from all borrower-supplied facilities."""
    shock = D(stress['rate_shock_bps']) / 10000
    ebitda = D(company['ebitda']) * (1 - D(stress['ebitda_decline']))
    cfads = D(company['cfads']) * (1 - D(stress['cfads_decline']))
    opening = D(company['cash'])
    horizon = max([tenor] + [debt['maturity_year'] for debt in retained])
    for t in range(1, horizon + 1):
        gross = D(amount) if t <= tenor else D(0)
        due = D(amount) if t == tenor else D(0)
        interest = gross * (D(rate) + shock)
        for debt in retained:
            if debt['maturity_year'] < t:
                continue
            principal = D(debt['principal'])
            gross += principal
            coupon = D(debt['coupon'])
            if debt['rate_type'] == 'floating':
                coupon += shock
            interest += principal * coupon
            if debt['maturity_year'] == t:
                due += principal
        closing = opening + cfads - interest - due
        net = max(gross - max(opening, D(0)), D(0))
        # Cross-multiplication avoids relying on rounded ratios.
        cov_pass = (net <= ebitda * (D(limits['max_net_leverage']) + D('1e-9'))
                    and ebitda >= interest * (D(limits['min_interest_cover']) - D('1e-9')))
        liquid = min(opening, closing) + D('1e-9') >= D(limits['minimum_cash'])
        yield {'year': t, 'opening_cash': opening, 'gross_debt_open': gross,
               'ebitda': ebitda, 'cfads': cfads, 'interest': interest, 'principal_due': due,
               'closing_cash': closing, 'net_leverage': net / ebitda,
               'interest_cover': ebitda / interest if interest else None,
               'dscr': cfads / (interest + due) if interest + due else None,
               'external_cash_needed': max(D(limits['minimum_cash']) - closing, D(0)),
               'covenants_pass': cov_pass, 'liquidity_pass': liquid, 'all_pass': cov_pass and liquid}
        opening = closing


def audit(run):
    with localcontext() as ctx:
        ctx.prec = 40
        return _audit(run)


def _audit(run):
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
        elif type(actual) not in (int, float) or not D(actual).is_finite() or abs(D(actual) - expected) > D('1e-8') * max(D(1), abs(expected)):
            errors.append(label + ': Decimal mismatch')

    retained = [d for d in c['existing_debt'] if d['id'] not in p['refinance_ids']]
    retired = sum((D(d['principal']) for d in c['existing_debt'] if d['id'] in p['refinance_ids']), D(0))
    required = [s for s in scenarios.values() if s['required']]
    expected_plans = set(itertools.product(p['candidate_amounts'], p['candidate_tenors']))
    plan_checks = {plan: [] for plan in expected_plans}

    def funding(amount):
        return D(amount) * (1 - D(p['fee_fraction'])) - retired

    for k in expected_keys & set(saved):
        amount, tenor, rate, scenario_id = k
        row, stress = saved[k], scenarios[scenario_id]
        if row['required'] is not stress['required']:
            errors.append(str(k) + ': required-scenario policy mismatch')
        new_money = funding(amount)
        close(row['net_new_money'], new_money, str(k) + ' funding')
        funding_pass = new_money + D('1e-9') >= D(p['funding_need'])
        ledger = list(_ledger(c, retained, limits, amount, tenor, rate, stress))
        if len(row['annual_rows']) != len(ledger):
            errors.append(str(k) + ': annual horizon mismatch')
        for actual, expected in zip(row['annual_rows'], ledger):
            for field, value in expected.items():
                label = f"{k}, year {expected['year']}, {field}"
                if isinstance(value, bool):
                    if actual.get(field) is not value:
                        errors.append(label + ': status mismatch')
                else:
                    close(actual.get(field), value, label)
            checked += 1
        minimum_cash = min([D(c['cash'])] + [r['closing_cash'] for r in ledger])
        peak_gap = max(D(limits['minimum_cash']) - minimum_cash, D(0))
        covers = [r['interest_cover'] for r in ledger if r['interest_cover'] is not None]
        first_failure = next((r['year'] for r in ledger if not r['all_pass']), None)
        passed = funding_pass and first_failure is None
        close(row['minimum_cash'], minimum_cash, str(k) + ' minimum_cash')
        close(row['maximum_net_leverage'], max(r['net_leverage'] for r in ledger), str(k) + ' maximum_net_leverage')
        close(row['minimum_interest_cover'], min(covers, default=None), str(k) + ' minimum_interest_cover')
        close(row['peak_unfunded_cash_gap'], peak_gap, str(k) + ' peak_cash_gap')
        if row['funding_pass'] is not funding_pass or row['all_pass'] is not passed or row['first_failure_year'] != first_failure:
            errors.append(str(k) + ': aggregate decision mismatch')
        plan_checks[amount, tenor].append((stress['required'], passed, peak_gap))

    actual_plans = {(d['amount'], d['tenor']) for d in result['decisions']}
    if expected_plans != actual_plans or len(actual_plans) != len(result['decisions']):
        errors.append('Missing, duplicate or unexpected candidate plan')
    comparisons = {item['tenor']: item for item in result['peer_comparisons']}
    eligible = []
    for decision in result['decisions']:
        plan = (decision['amount'], decision['tenor'])
        amount, tenor = plan
        if plan not in plan_checks or tenor not in comparisons:
            errors.append(f'{plan}: unexpected plan or missing peer comparison')
            continue
        checks = plan_checks[plan]
        required_checks = [item for item in checks if item[0]]
        passes = bool(required_checks) and all(passed for _, passed, _ in required_checks)
        if decision['passes_required_assumption_grid'] is not passes:
            errors.append(f'{plan}: candidate required-stress summary mismatch')
        for field, rows in [('worst_required_cash_gap', required_checks), ('worst_cash_gap', checks)]:
            close(decision[field], max((gap for _, _, gap in rows), default=None), f'{plan} {field}')
        reference = comparisons[tenor]['range']
        reference_pass = None
        if reference and required:
            # Re-evaluate the saved high end even when it is outside the planning grid.
            reference_pass = funding(amount) + D('1e-9') >= D(p['funding_need']) and all(
                r['all_pass'] for stress in required
                for r in _ledger(c, retained, limits, amount, tenor, reference[1], stress))
        if decision['passes_reference_high_end'] is not reference_pass or decision['historical_yield_reference'] != reference:
            errors.append(f'{plan}: reference test mismatch')
        if not passes:
            status = 'fails_required_stress'
        elif reference_pass is False:
            status = 'fails_reference_high_end'
        elif reference_pass is True:
            status = 'conditional_candidate'
        else:
            status = 'pricing_evidence_pending'
        if decision['status'] != status:
            errors.append(f'{plan}: expected status {status}')
        fee = D(amount) * D(p['fee_fraction'])
        lifetime_coupon = D(amount) * max(map(D, p['rate_assumptions'])) * tenor
        close(decision['issue_fee'], fee, f'{plan} fee')
        close(decision['estimated_lifetime_coupon_at_grid_max'], lifetime_coupon, f'{plan} coupon')
        if passes and reference_pass is not False:
            eligible.append(((reference_pass is None, D(amount), lifetime_coupon + fee, tenor), decision))
        elif decision.get('screening_rank') is not None:
            errors.append(f'{plan}: failed plan must not be ranked')
    eligible.sort(key=lambda item: item[0])
    for rank, (_, decision) in enumerate(eligible, 1):
        if decision.get('screening_rank') != rank:
            errors.append(f'Incorrect screening rank for {decision["amount"]} / {decision["tenor"]}')
    if result['preferred_screening_candidate'] != (eligible[0][1] if eligible else None):
        errors.append('Preferred candidate is inconsistent with the independent ranking')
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
