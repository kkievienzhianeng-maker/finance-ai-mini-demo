"""Compare disclosed financing terms and stress a proposed fixed-rate bullet issue.

All amounts use one explicitly confirmed currency and million-unit convention.
Annual buckets are planning approximations, not legal covenant measurement dates.
"""
import argparse
import csv
import hashlib
import html
import itertools
import json
import math
from calendar import monthrange
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from disclosures import ROOT, approved_url, read_json, write_json, validate_catalog

TOL = 1e-9


def number(value, name, minimum=0, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{name}: expected finite numeric value')
    if value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f'{name}: outside supported range')
    return float(value)


def year(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 30:
        raise ValueError(f'{name}: integer in 1..30 required')
    return value


def validate(config):
    for key in ('case_id', 'currency', 'sector', 'country', 'data_type'):
        if not isinstance(config.get(key), str) or not config[key].strip():
            raise ValueError(f'{key}: required nonempty string')
    date.fromisoformat(config['as_of'])
    if config.get('unit') != 'million':
        raise ValueError('Use one currency in million units; convert and document inputs first')
    for key in ('definitions_confirmed', 'cashflows_confirmed', 'single_currency_confirmed', 'all_net_new_money_spent'):
        if config.get('confirmations', {}).get(key) is not True:
            raise ValueError(f'{key}: human confirmation required')
    company, plan, limits = config['company'], config['plan'], config['limits']
    if not isinstance(company.get('name'), str) or not company['name'].strip():
        raise ValueError('A borrower name is required')
    for key in ('ebitda', 'cfads'):
        number(company[key], key, 1e-12)
    number(company['cash'], 'cash')
    rating = company.get('rating')
    if rating is not None:
        for key in ('agency', 'grade', 'scale', 'source_url', 'as_of'):
            if not isinstance(rating.get(key), str) or not rating[key].strip():
                raise ValueError(f'Borrower rating {key}: nonempty text required')
        date.fromisoformat(rating['as_of'])
        if rating['scale'] not in ('global', 'national') or urlsplit(rating['source_url']).scheme != 'https':
            raise ValueError('Borrower rating needs an explicit scale and HTTPS evidence source')
        approved_url(rating['source_url'])
    number(limits['minimum_cash'], 'minimum_cash')
    number(limits['max_net_leverage'], 'max_net_leverage', 1e-12)
    number(limits['min_interest_cover'], 'min_interest_cover', 1e-12)
    number(plan['funding_need'], 'funding_need', 1e-12)
    number(plan['fee_fraction'], 'fee_fraction', 0, 0.10)
    debts = company['existing_debt']
    if not isinstance(debts, list) or len({d['id'] for d in debts}) != len(debts):
        raise ValueError('Existing debt IDs must be unique')
    for d in debts:
        if not isinstance(d['id'], str) or not d['id'].strip():
            raise ValueError('Each facility needs a nonempty text ID')
        number(d['principal'], 'principal', 1e-12)
        number(d['coupon'], 'coupon', 0, 1)
        year(d['maturity_year'], 'maturity_year')
        if d['rate_type'] not in ('fixed', 'floating'):
            raise ValueError('Existing rate_type must be fixed or floating')
    if len(set(plan['refinance_ids'])) != len(plan['refinance_ids']) or not set(plan['refinance_ids']) <= {d['id'] for d in debts}:
        raise ValueError('Refinance IDs must name unique whole existing facilities')
    if plan['structure'] != 'senior_unsecured_fixed_bullet' or plan['guarantee'] not in ('none', 'parent'):
        raise ValueError('Only explicitly classified senior unsecured fixed-rate bullet issues are supported')
    for key in ('candidate_amounts', 'candidate_tenors', 'rate_assumptions'):
        if not isinstance(plan[key], list) or not plan[key]:
            raise ValueError(f'{key}: nonempty list required')
        if len(set(plan[key])) != len(plan[key]):
            raise ValueError(f'{key}: duplicate values')
    for b in plan['candidate_amounts']:
        number(b, 'candidate_amount', 1e-12)
    for t in plan['candidate_tenors']:
        year(t, 'tenor')
    for r in plan['rate_assumptions']:
        number(r, 'rate_assumption', 0, 1)
    number(plan['requested_amount'], 'requested_amount', 1e-12)
    year(plan['requested_tenor'], 'requested_tenor')
    if plan['requested_amount'] not in plan['candidate_amounts'] or plan['requested_tenor'] not in plan['candidate_tenors']:
        raise ValueError('Requested plan must be present in the candidate grid')
    scenarios = config['stress_scenarios']
    if not scenarios or len({s['id'] for s in scenarios}) != len(scenarios):
        raise ValueError('Stress scenarios must have unique IDs')
    if not any(s['ebitda_decline'] == 0 and s['cfads_decline'] == 0 and s['rate_shock_bps'] == 0 for s in scenarios):
        raise ValueError('Include an explicit unshocked baseline scenario')
    for s in scenarios:
        if not isinstance(s['id'], str) or not s['id'].strip():
            raise ValueError('Each scenario needs a nonempty text ID')
        number(s['ebitda_decline'], 'ebitda_decline', 0, 0.999999)
        number(s['cfads_decline'], 'cfads_decline', 0, 1)
        number(s['rate_shock_bps'], 'rate_shock_bps', 0, 10000)
        if not isinstance(s['required'], bool):
            raise ValueError('Scenario required flag must be boolean')
    if not any(s['required'] for s in scenarios):
        raise ValueError('At least one scenario must be required for the financing screen')
    p = config['peer_policy']
    for key in ('max_observation_age_days', 'max_rating_age_days', 'min_independent_groups'):
        if isinstance(p[key], bool) or not isinstance(p[key], int) or p[key] < 1:
            raise ValueError(f'{key}: positive integer required')
    number(p['tenor_tolerance_years'], 'tenor_tolerance_years', 0, 10)
    if math.prod([len(plan[k]) for k in ('candidate_amounts', 'candidate_tenors', 'rate_assumptions')]) * len(scenarios) > 20000:
        raise ValueError('Scenario grid too large')


def remaining_debt(config):
    retired = set(config['plan']['refinance_ids'])
    return [dict(d) for d in config['company']['existing_debt'] if d['id'] not in retired]


def simulate(config, amount, tenor, rate, stress):
    company, plan, limits = config['company'], config['plan'], config['limits']
    retired = sum(d['principal'] for d in company['existing_debt'] if d['id'] in plan['refinance_ids'])
    new_money = amount * (1 - plan['fee_fraction']) - retired
    funding_pass = new_money + TOL >= plan['funding_need']
    debts = remaining_debt(config)
    # A rate shock is a PRE-ISSUANCE pricing shock; it also reprices floating debt.
    # Set the new coupon here. A borrower's facility ID never determines its rate.
    shock = stress['rate_shock_bps'] / 10000
    debts.append({'principal': amount, 'coupon': rate + shock,
                  'maturity_year': tenor, 'rate_type': 'fixed'})
    cash = company['cash']
    ebitda = company['ebitda'] * (1 - stress['ebitda_decline'])
    cfads = company['cfads'] * (1 - stress['cfads_decline'])
    rows = []
    horizon = max(d['maturity_year'] for d in debts)
    for t in range(1, horizon + 1):
        outstanding = [d for d in debts if d['maturity_year'] >= t]
        gross = sum(d['principal'] for d in outstanding)
        interest = sum(d['principal'] * (d['coupon'] + (shock if d['rate_type'] == 'floating' else 0)) for d in outstanding)
        principal = sum(d['principal'] for d in outstanding if d['maturity_year'] == t)
        leverage = max(gross - max(cash, 0), 0) / ebitda
        cover = ebitda / interest if interest else None
        opening_cash = cash
        cash += cfads - interest - principal
        cov_pass = leverage <= limits['max_net_leverage'] + TOL and (cover is None or cover >= limits['min_interest_cover'] - TOL)
        liquidity_pass = min(opening_cash, cash) + TOL >= limits['minimum_cash']
        rows.append({'year': t, 'opening_cash': opening_cash, 'gross_debt_open': gross,
                     'ebitda': ebitda, 'cfads': cfads, 'interest': interest, 'principal_due': principal,
                     'closing_cash': cash, 'net_leverage': leverage, 'interest_cover': cover,
                     'dscr': cfads / (interest + principal) if interest + principal else None,
                     'covenants_pass': cov_pass, 'liquidity_pass': liquidity_pass,
                     'external_cash_needed': max(limits['minimum_cash'] - cash, 0),
                     'all_pass': cov_pass and liquidity_pass})
    valid_covers = [r['interest_cover'] for r in rows if r['interest_cover'] is not None]
    return {'amount': amount, 'tenor': tenor, 'coupon_assumption': rate,
            'effective_coupon_under_stress': rate + shock, 'scenario': stress['id'],
            'required': stress['required'], 'net_new_money': new_money, 'funding_pass': funding_pass,
            'all_pass': funding_pass and all(r['all_pass'] for r in rows),
            'minimum_cash': min([company['cash']] + [r['closing_cash'] for r in rows]),
            'maximum_net_leverage': max(r['net_leverage'] for r in rows),
            'minimum_interest_cover': min(valid_covers) if valid_covers else None,
            'first_failure_year': next((r['year'] for r in rows if not r['all_pass']), None),
            'peak_unfunded_cash_gap': max(limits['minimum_cash'] - company['cash'],
                                          max(r['external_cash_needed'] for r in rows)),
            'annual_rows': rows}


def company_rating(config):
    """Only a sourced, dated, explicitly confirmed issuer rating can qualify pricing."""
    rating = config['company'].get('rating')
    if not rating or rating.get('confirmed') is not True or not rating.get('source_url'):
        return None
    age = (date.fromisoformat(config['as_of']) - date.fromisoformat(rating['as_of'])).days
    if age < 0 or age > config['peer_policy']['max_rating_age_days']:
        return None
    return rating


def exact_date(value):
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def peer_profiles_as_of(catalog, as_of):
    """Use the original SEC filing date and the publication date of static disclosures."""
    sources = {source['id']: source for source in catalog['sources']}
    profiles = []
    for issuer in catalog['issuers']:
        profile = dict(issuer)
        for field in ('financial_observations', 'ratings'):
            profile[field] = []
            for row in issuer.get(field, []):
                source = sources[row['evidence']['source_id']]
                publication = exact_date(source.get('published_on'))
                filed = exact_date(row.get('filed'))
                if source.get('source_type') == 'sec_companyfacts_json':
                    available = filed
                else:
                    available = max(publication, filed or publication) if publication else None
                if available is None or available > as_of:
                    continue
                if field == 'ratings':
                    effective = exact_date(row.get('as_of'))
                    if effective is None and row.get('date_precision') == 'month':
                        month = exact_date(row['as_of'] + '-01')
                        if month:
                            effective = month.replace(day=monthrange(month.year, month.month)[1])
                    if effective is None or effective > as_of:
                        continue
                    available = max(available, effective)
                profile[field].append(dict(row, available_on=available.isoformat()))
        profiles.append(profile)
    return profiles


def compare_peers(config, catalog, tenor):
    """Keep exclusions explicit; never substitute coupons for market yields."""
    as_of = date.fromisoformat(config['as_of'])
    target_rating = company_rating(config)
    target = config['plan']
    issuer_map = {i['id']: i for i in catalog['issuers']}
    source_map = {s['id']: s for s in catalog['sources']}
    tenor_tolerance = config['peer_policy']['tenor_tolerance_years']
    eligible, audit, context = [], [], []
    for bond in catalog['bonds']:
        issuer = issuer_map[bond['issuer_id']]
        reasons = []
        if issuer['sector'] != config['sector'] or issuer['country'] != config['country']:
            reasons.append('sector_or_country_mismatch')
        if bond['currency'] != config['currency']:
            reasons.append('currency_mismatch')
        if bond['structure'] != target['structure'] or bond['guarantee'] != target['guarantee']:
            reasons.append('structure_or_guarantee_mismatch')
        if bond.get('ordinary_call') is not False:
            reasons.append('ordinary_call_or_unconfirmed_option')
        if bond.get('coupon_step_up') is not False:
            reasons.append('step_up_or_unconfirmed_coupon')
        disclosure_available = all(
            date.fromisoformat(source_map[ref['source_id']]['published_on']) <= as_of
            for ref in bond['evidence'])
        if not disclosure_available:
            reasons.append('disclosure_not_available_as_of_date')
        maturity = exact_date(bond.get('maturity'))
        assessment_years = (maturity - as_of).days / 365.25 if maturity else None
        observation_years = None
        if maturity and maturity <= as_of:
            reasons.append('bond_matured_by_assessment_date')
        if target_rating is None:
            reasons.append('borrower_rating_missing_unconfirmed_or_stale')
        observed = bond.get('market_observation')
        if observed is None:
            reasons.append('no_yield_or_indicative_coupon_observation')
        else:
            observation_date = date.fromisoformat(observed['as_of'])
            age = (as_of - observation_date).days
            if age < 0 or age > config['peer_policy']['max_observation_age_days']:
                reasons.append('future_or_stale_market_observation')
            if observed['kind'] not in ('issue_yield', 'secondary_ytm', 'indicative_new_issue_coupon'):
                reasons.append('coupon_is_not_a_market_yield')
            if observed['kind'] != config['peer_policy'].get('market_observation_kind', 'secondary_ytm'):
                reasons.append('different_observation_kind_do_not_pool')
            if maturity is None:
                reasons.append('exact_maturity_required_for_tenor_screen')
            else:
                observation_years = (maturity - observation_date).days / 365.25
                if maturity <= observation_date:
                    reasons.append('observation_on_or_after_maturity')
                if abs(assessment_years - tenor) > tenor_tolerance:
                    reasons.append('tenor_mismatch_or_unknown')
                try:
                    reported_tenor = number(observed.get('tenor_years'), 'tenor_years', 0)
                    if abs(reported_tenor - observation_years) > tenor_tolerance:
                        reasons.append('reported_tenor_conflicts_with_observation_date')
                except ValueError:
                    reasons.append('reported_tenor_missing_or_invalid')
            if observed.get('reviewed') is not True or not observed.get('source_url'):
                reasons.append('market_observation_unreviewed')
            source = source_map.get(observed.get('source_id'))
            if not source or source['url'] != observed.get('source_url') or not observed.get('reviewer') or not observed.get('locator'):
                reasons.append('market_source_or_review_locator_missing')
            elif date.fromisoformat(source['published_on']) > as_of or date.fromisoformat(source['published_on']) < date.fromisoformat(observed['as_of']):
                reasons.append('market_source_publication_date_inconsistent')
            try:
                number(observed['rate'], 'market_rate', 0, 1)
            except (ValueError, KeyError):
                reasons.append('invalid_market_rate')
            rating = observed.get('rating_at_observation')
            if not rating or target_rating is None or any(rating.get(k) != target_rating.get(k) for k in ('agency', 'grade', 'scale')):
                reasons.append('rating_quality_mismatch_or_unconfirmed')
        tenors = {'remaining_tenor_years_at_observation': observation_years,
                  'remaining_tenor_years_at_assessment': assessment_years}
        audit.append({'bond_id': bond['id'], 'issuer': issuer['name'], 'group_id': issuer['group_id'],
                      'eligible': not reasons, 'reasons': sorted(set(reasons)),
                      'observation_date': observed['as_of'] if observed else None,
                      'assessment_date': config['as_of'], **tenors, 'evidence': bond['evidence']})
        if disclosure_available:
            context.append({'bond_id': bond['id'], 'issuer': issuer['name'], 'currency': bond['currency'],
                            'amount_million': bond['amount_million'], 'coupon': bond.get('coupon'),
                            'maturity': bond.get('maturity'), 'historical_only': True,
                            'evidence': bond['evidence']})
        if not reasons:
            eligible.append({'bond_id': bond['id'], 'group_id': issuer['group_id'],
                             'rate': observed['rate'], 'kind': observed['kind'], 'as_of': observed['as_of'],
                             'source_url': observed['source_url'], **tenors})
    # One group may have many bonds; it must not dominate the sample count.
    groups = {}
    for row in eligible:
        groups.setdefault(row['group_id'], []).append(row['rate'])
    group_rates = [sum(rates) / len(rates) for rates in groups.values()]
    usable = len(groups) >= config['peer_policy']['min_independent_groups']
    return {'tenor': tenor, 'eligible': eligible, 'independent_groups': len(groups),
            'status': 'indicative_reference_only' if usable else 'insufficient_evidence',
            'range': [min(group_rates), max(group_rates)] if usable else None,
            'basis': 'Equal group-weighted means; min/max across groups, not a confidence interval or executable quote.',
            'audit': audit, 'historical_terms_context': context}


def run_analysis(config, catalog):
    validate(config)
    comparisons = [compare_peers(config, catalog, t) for t in sorted(config['plan']['candidate_tenors'])]
    runs = [simulate(config, b, t, r, s) for b, t, r, s in itertools.product(
        config['plan']['candidate_amounts'], config['plan']['candidate_tenors'],
        config['plan']['rate_assumptions'], config['stress_scenarios'])]
    decisions = []
    for b, t in itertools.product(config['plan']['candidate_amounts'], config['plan']['candidate_tenors']):
        subset = [x for x in runs if x['amount'] == b and x['tenor'] == t]
        required = [x for x in subset if x['required']]
        tested_pass = bool(required) and all(x['all_pass'] for x in required)
        comp = next(c for c in comparisons if c['tenor'] == t)
        reference_tests = []
        if comp['range']:
            reference_tests = [simulate(config, b, t, comp['range'][1], s) for s in config['stress_scenarios'] if s['required']]
        ref_pass = bool(reference_tests) and all(x['all_pass'] for x in reference_tests)
        if not tested_pass:
            status = 'fails_required_stress'
        elif not reference_tests:
            status = 'pricing_evidence_pending'
        else:
            status = 'conditional_candidate' if ref_pass else 'fails_reference_high_end'
        decisions.append({'amount': b, 'tenor': t, 'status': status,
                          'passes_required_assumption_grid': tested_pass,
                          'passes_reference_high_end': ref_pass if reference_tests else None,
                          'requested': b == config['plan']['requested_amount'] and t == config['plan']['requested_tenor'],
                          'worst_required_cash_gap': max((x['peak_unfunded_cash_gap'] for x in required), default=None),
                          'worst_cash_gap': max(x['peak_unfunded_cash_gap'] for x in subset),
                          'historical_yield_reference': comp['range'],
                          'estimated_lifetime_coupon_at_grid_max': b * max(config['plan']['rate_assumptions']) * t,
                          'issue_fee': b * config['plan']['fee_fraction']})
    passing = [d for d in decisions if d['passes_required_assumption_grid'] and d['passes_reference_high_end'] is not False]
    # Rank explicit feasible candidates only. No unconstrained zero-issuance optimum.
    passing.sort(key=lambda d: (d['status'] != 'conditional_candidate', d['amount'],
                               d['estimated_lifetime_coupon_at_grid_max'] + d['issue_fee'], d['tenor']))
    for rank, d in enumerate(passing, 1):
        d['screening_rank'] = rank
    return {'case_id': config['case_id'], 'as_of': config['as_of'], 'currency': config['currency'],
            'unit': config['unit'], 'borrower_data_type': config['data_type'],
            'pricing_status': 'indicative_reference_only' if any(c['range'] for c in comparisons) else 'insufficient_evidence',
            'peer_comparisons': comparisons, 'peer_profiles': peer_profiles_as_of(catalog, date.fromisoformat(config['as_of'])),
            'scenario_runs': runs, 'decisions': decisions,
            'preferred_screening_candidate': passing[0] if passing else None,
            'ranking_rule': 'Meet funding need and required stresses at all planning rates and the reference high end when available. Prefer supported candidates, then smaller issues and lower undiscounted lifetime coupon plus fee. This is a screening rule.',
            'scope': 'Issuer decision support. No automatic credit rating, underwriting commitment, live quote, default probability, or legal covenant opinion. Annual timing only; no automatic refinancing or intrayear liquidity claim.'}


def csv_file(path, rows):
    if not rows:
        return
    with Path(path).open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


def pct(value):
    return 'not available' if value is None else f'{100 * value:.2f}%'


def make_report(config, result, catalog):
    requested = [x for x in result['decisions'] if x['requested']][0]
    preferred = result['preferred_screening_candidate']
    platforms = {s['id']: s.get('source_platform', 'unlabelled') for s in catalog['sources']}
    lines = ['# Bond issuance decision-support report', '',
             f"Case: {result['case_id']} | As of: {result['as_of']} | Amounts: {result['currency']} million", '',
             f"Borrower inputs: **{result['borrower_data_type']}**. External peer records: reviewed public disclosures.", '',
             '## Decision', '',
             f"Requested issue: {requested['amount']:g} for {requested['tenor']} years. Status: **{requested['status']}**.",
             f"Pricing evidence status: **{result['pricing_status']}**.",
             f"Preferred conditional screening candidate: {preferred['amount']:g} for {preferred['tenor']} years; {preferred['status']}." if preferred else 'No tested candidate meets all applicable funding, stress and reference-rate checks.',
             'A screening candidate is conditional on the stated financial inputs and scenarios, not a recommendation to execute an issue.', '',
             'Required stresses determine the screen. Optional severe stresses are still reported and can show substantial cash shortfalls even for a conditionally passing plan.', '',
             'Plan gaps include opening cash and all annual closing balances. An available reference rate adds a separate upper-bound test. A failed reference test excludes the plan from ranking even if it passes the planning grid.', '',
             '## Financial assumptions and use of proceeds', '',
             f"Minimum net new funding: {config['plan']['funding_need']:g}; fee: {pct(config['plan']['fee_fraction'])}; full facilities retired: {', '.join(config['plan']['refinance_ids']) or 'none'}.",
             'All net proceeds after fees and specified refinancing are spent immediately. Initial unrestricted cash is unchanged. Existing principal is removed only when its facility is explicitly refinanced.',
             'CFADS means cash available after operating costs, taxes, maintenance capex and working-capital changes, before interest and principal. It is supplied separately from EBITDA.', '',
             '## Peer evidence and financing cost', '',
             '| Tenor | Eligible independent groups | Reference rate range | Status |',
             '|---|---:|---|---|']
    for c in result['peer_comparisons']:
        band = 'not available' if not c['range'] else ' to '.join(pct(x) for x in c['range'])
        lines.append(f"| {c['tenor']} | {c['independent_groups']} | {band} | {c['status']} |")
    lines += ['', 'The reference range is min/max of group mean observed yields or indicative coupons. It is not a statistical confidence interval. At-par coupon approximation is used for cash planning; issue discount, hedging, underwriting and tax effects require separate modelling.',
              'Yield eligibility requires an exact maturity after the assessment date. The tenor match uses remaining years at assessment. The bond audit shows the observation-date and assessment-date tenors separately, using calendar days divided by 365.25.',
              'Historical coupons and issue spreads are retained as context only. They are never relabelled as current yields. See peer_audit.json for every inclusion/exclusion.', '',
              '## Peer financial definitions and ratings', '',
              '| Entity | Platform | Reported metric or rating | Value and currency | Period / definition | Available on |',
              '|---|---|---|---|---|---|']
    for peer in result['peer_profiles']:
        for obs in peer['financial_observations']:
            platform = platforms.get(obs['evidence']['source_id'], 'unlabelled')
            lines.append(f"| {peer['name']} | {platform} | {obs['metric']} | {obs['value']} {obs.get('currency', '')} {obs['unit']} | {obs['period']}; {obs['entity']}; {obs['definition']} | {obs['available_on']} |")
        for rating in peer['ratings']:
            platform = platforms.get(rating['evidence']['source_id'], 'unlabelled')
            lines.append(f"| {peer['name']} | {platform} | {rating['agency']} issuer/guarantor rating | {rating['grade']} ({rating['scale']}) | {rating['as_of']}; historical issuer report, not a current rating feed | {rating['available_on']} |")
    lines += ['', 'Missing covenant EBITDA or like-for-like interest coverage remains unknown. No cross-entity leverage or coverage ranking is computed from incompatible metrics.', '',
              '## Candidate plans', '', '| Amount | Years | Funding/stress screen | Required-stress cash gap | All-scenario cash gap | Status |', '|---:|---:|---|---:|---:|---|']
    for d in result['decisions']:
        required_gap = 'not available' if d['worst_required_cash_gap'] is None else f"{d['worst_required_cash_gap']:.3f}"
        lines.append(f"| {d['amount']:g} | {d['tenor']} | {d['passes_required_assumption_grid']} | {required_gap} | {d['worst_cash_gap']:.3f} | {d['status']} |")
    lines += ['', '## Credit interpretation', '',
              'Leverage and interest cover are financial indicators, not a credit rating model. The program does not infer a formal rating or promise that an existing rating will be maintained.',
              'Issuer, guarantor, group and bond ratings are separate fields. FFO interest cover, EBIT interest cover and EBITDA/cash-interest cover are not interchangeable. Half-year figures are not automatically annualised.', '',
              '## Next actions before a financing decision', '',
              '1. Confirm the actual borrower rating or obtain a credit assessment; do not substitute a benchmark rating for the borrower.',
              '2. Obtain dated same-currency, similar-tenor and comparable-structure dealer or market indications from independent groups.',
              '3. Review peer_audit.json, reconcile financial definitions, and rerun with the reviewed inputs.',
              '4. Check the debt maturity calendar, year-by-year cash floor and the largest funding gap. No future refinancing is assumed.',
              '5. Have treasury, legal and the arranging bank review terms, intrayear liquidity, covenants, fees, tax and execution.', '',
              '## Source catalog provenance', '',
              'The full catalog below is retained for audit. The financial and rating table above includes only evidence available on the assessment date.', '']
    for s in catalog['sources']:
        date_label = 'snapshot captured' if s.get('source_type') == 'sec_companyfacts_json' else 'published'
        lines.append(f"- {s['id']}: [{s['title']}]({s['url']}); {date_label} {s['published_on']}; SHA-256 {s['sha256']}.")
    lines += ['', '## Model boundary', '', result['scope'], '',
              'Required scenarios are management-selected stresses, not probabilities. Negative model cash represents an unfunded gap; carrying the deficit forward is diagnostic and does not create a financing facility.',
              'Opening gross debt and cash determine the conservative annual leverage checkpoint; annual debt service is paid at year-end. Maturity-year interest is a full year. The horizon extends through every remaining maturity.', '']
    return '\n'.join(lines)


def svg_curve(series, label, cash_floor):
    values = [v for _, ys in series for v in ys]
    lo, hi = min(values + [0]), max(values + [1, cash_floor])
    span = max(hi - lo, 1)
    colors = ['#007f87', '#2762a3', '#e08c36', '#9a4662']
    pieces = [f'<svg viewBox="0 0 620 245" role="img" aria-label="{html.escape(label)}"><rect width="620" height="245" fill="#f5f8fb"/>']
    floor_y = 185 - (cash_floor-lo)*145/span
    pieces.append(f'<line x1="45" x2="575" y1="{floor_y:.2f}" y2="{floor_y:.2f}" stroke="#b94545" stroke-dasharray="5 4"/><text x="450" y="{floor_y-5:.2f}" fill="#9d3333" font-size="9">Cash floor {cash_floor:g}</text>')
    for index, (name, ys) in enumerate(series):
        points = ' '.join(f'{45 + i * 530 / max(len(ys)-1,1):.2f},{185 - (v-lo)*145/span:.2f}' for i, v in enumerate(ys))
        pieces.append(f'<polyline fill="none" stroke="{colors[index % 4]}" stroke-width="2.5" points="{points}"/>')
        pieces.append(f'<text x="{65+index*150}" y="225" font-size="10" fill="{colors[index % 4]}">{html.escape(name)}</text>')
    horizon = max(len(ys) for _, ys in series)
    for t in range(horizon):
        pieces.append(f'<text x="{45+t*530/max(horizon-1,1):.2f}" y="202" text-anchor="middle" font-size="9">{t}</text>')
    pieces += [f'<text x="8" y="30" font-size="11">{hi:.1f}</text><text x="8" y="185" font-size="11">{lo:.1f}</text>',
               '<text x="45" y="20" font-size="10">Cash balance (million)</text><text x="480" y="240" font-size="9">Year-end checkpoints</text></svg>']
    return ''.join(pieces)


def dashboard(config, result):
    selected = [x for x in result['scenario_runs'] if x['amount'] == config['plan']['requested_amount'] and x['tenor'] == config['plan']['requested_tenor'] and x['coupon_assumption'] == max(config['plan']['rate_assumptions'])][:4]
    curves = svg_curve([(r['scenario'], [config['company']['cash']] + [a['closing_cash'] for a in r['annual_rows']]) for r in selected], 'Requested issue cash balance under stress', config['limits']['minimum_cash'])
    rows = ''.join(f"<tr><td>{d['amount']:g}</td><td>{d['tenor']}</td><td>{html.escape(d['status'])}</td><td>{'n/a' if d['worst_required_cash_gap'] is None else format(d['worst_required_cash_gap'], '.2f')}</td><td>{d['worst_cash_gap']:.2f}</td></tr>" for d in result['decisions'])
    terms = result['peer_comparisons'][0]['historical_terms_context']
    peer_rows = ''.join(f"<tr><td>{html.escape(b['issuer'])}</td><td>{html.escape(b['currency'])}</td><td>{b['amount_million']:g}</td><td>{'n/a' if b['coupon'] is None else format(100*b['coupon'], '.3f')+'%'}</td><td>{html.escape(str(b['maturity']))}</td></tr>" for b in terms)
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bond issuance research</title>
<style>body{{font:16px/1.6 system-ui,sans-serif;color:#153345;background:#f1f5f8;margin:0}}main{{max-width:1080px;margin:auto;padding:32px}}section{{background:white;border-radius:12px;padding:24px;margin:22px 0}}h1{{font-size:32px}}h2{{color:#007f87}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{padding:10px;text-align:left;border-bottom:1px solid #dbe4ea}}.status{{background:#fff0ce;padding:18px;border-left:5px solid #be8700}}svg{{width:100%;max-height:360px}}a{{color:#006b83}}</style>
<main><h1>Corporate bond issuance research</h1><p>{html.escape(result['case_id'])} | {result['as_of']} | {html.escape(result['currency'])} million</p>
<p class="status">Pricing status: <strong>{result['pricing_status']}</strong>. Borrower inputs: {html.escape(result['borrower_data_type'])}. Public peer terms are historical evidence, not executable quotes.</p>
<section><h2>Cash and maturity pressure</h2><p>Requested issue at the highest planning coupon. Year 0 shows opening cash. Plan gaps include this balance and every year-end. The chart shows up to four stresses. The ledger covers every scenario.</p>{curves}</section>
<section><h2>Candidate issue plans</h2><p>Required stresses determine the screen. The all-scenario gap also includes optional severe stresses.</p><table><tr><th>Amount</th><th>Years</th><th>Decision status</th><th>Required-stress gap</th><th>All-scenario gap</th></tr>{rows}</table></section>
<section><h2>Disclosed peer terms</h2><p>Coupon context only. Structure, dates, rating and currency exclusions appear in peer_audit.json.</p><table><tr><th>Issuer</th><th>Currency</th><th>Amount</th><th>Coupon</th><th>Maturity</th></tr>{peer_rows}</table></section>
<section><h2>Evidence and assumptions</h2><p><a href="decision_report.md">Full decision report</a> | <a href="peer_audit.json">Peer selection audit</a> | <a href="annual_cashflows.csv">Annual cash flows</a> | <a href="sensitivity.csv">Sensitivity grid</a> | <a href="results.json">Full results</a></p><p>{html.escape(result['scope'])}</p></section></main></html>'''


def execute(input_path, catalog_path, output):
    config, catalog = read_json(input_path), read_json(catalog_path)
    validate_catalog(catalog)
    result = run_analysis(config, catalog)
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError('Choose a new or empty output directory')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'input.json').write_bytes(Path(input_path).read_bytes())
    (output / 'peer_snapshot.json').write_bytes(Path(catalog_path).read_bytes())
    write_json(output / 'results.json', result)
    write_json(output / 'peer_audit.json', result['peer_comparisons'])
    write_json(output / 'peer_profiles.json', result['peer_profiles'])
    csv_file(output / 'sensitivity.csv', [{k: v for k, v in row.items() if k != 'annual_rows'} for row in result['scenario_runs']])
    annual = []
    for run in result['scenario_runs']:
        for row in run['annual_rows']:
            annual.append({'amount': run['amount'], 'tenor': run['tenor'], 'coupon': run['coupon_assumption'], 'scenario': run['scenario'], **row})
    csv_file(output / 'annual_cashflows.csv', annual)
    csv_file(output / 'candidate_plans.csv', result['decisions'])
    (output / 'decision_report.md').write_text(make_report(config, result, catalog), encoding='utf-8')
    (output / 'dashboard.html').write_text(dashboard(config, result), encoding='utf-8')
    build_database_path = output / 'peers.sqlite'
    from disclosures import build_database
    build_database(catalog, build_database_path)
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in output.iterdir() if p.is_file()}
    scripts = {name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest() for name in ('issuance_research.py', 'disclosures.py', 'verify_extension.py')}
    write_json(output / 'manifest.json', {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'files': files, 'scripts': scripts,
                                        'execution': 'Local Python execution; not claimed as a WorkSwarm session.'})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--peers', default=str(ROOT / 'data' / 'public_peers.json'))
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = execute(args.input, args.peers, args.output)
    print(json.dumps({'case_id': result['case_id'], 'pricing_status': result['pricing_status'],
                      'preferred_screening_candidate': result['preferred_screening_candidate'], 'output': args.output}, indent=2))


if __name__ == '__main__':
    main()
