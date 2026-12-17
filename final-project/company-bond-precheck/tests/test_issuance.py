"""Financial known answers, data failure handling and peer-selection regression tests."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from disclosures import approved_url, build_database, read_json, validate_catalog
from issuance_research import ROOT, compare_peers, execute, make_report, run_analysis, simulate, validate
from verify_extension import audit


def config():
    return read_json(ROOT / 'examples' / 'utility_main.json')


def fixture_catalog():
    """Deliberately synthetic test fixture; never used as public market evidence."""
    source = {'id': 'fixture', 'published_on': '2026-12-01', 'url': 'https://www.hkexnews.hk/fixture', 'sha256': '0'*64}
    issuers, bonds = [], []
    for i, rate in enumerate([0.04, 0.06]):
        issuers.append({'id': str(i), 'name': 'Synthetic test peer ' + str(i), 'sector': 'utilities', 'country': 'HK', 'group_id': str(i),
                        'data_type': 'synthetic_test_fixture', 'evidence': [{'source_id': 'fixture', 'pdf_pages': [1]}]})
        bonds.append({'id': str(i), 'issuer_id': str(i), 'currency': 'HKD', 'amount_million': 100, 'coupon': 0.02, 'maturity': '2031-12-01',
                      'structure': 'senior_unsecured_fixed_bullet', 'guarantee': 'none', 'ordinary_call': False, 'coupon_step_up': False,
                      'data_type': 'synthetic_test_fixture', 'evidence': [{'source_id': 'fixture', 'pdf_pages': [1]}],
                      'market_observation': {'as_of': '2026-12-01', 'kind': 'secondary_ytm', 'rate': rate, 'tenor_years': 5,
                                             'reviewed': True, 'source_url': source['url'], 'source_id': 'fixture', 'reviewer': 'test fixture', 'locator': 'page 1',
                                             'rating_at_observation': {'agency': 'S&P', 'grade': 'A-', 'scale': 'global'}}})
    return {'schema_version': 1, 'sources': [source], 'issuers': issuers, 'bonds': bonds}


def rated_config():
    c = config()
    c['company']['rating'] = {'agency': 'S&P', 'grade': 'A-', 'scale': 'global', 'as_of': '2026-12-01',
                               'confirmed': True, 'source_url': 'https://www.hkexnews.hk/fixture'}
    return c


class FinanceTests(unittest.TestCase):
    def test_one_year_hand_answer(self):
        c = config()
        c['company'].update(cash=10, ebitda=50, cfads=100, existing_debt=[])
        c['plan']['refinance_ids'] = []
        row = simulate(c, 50, 1, 0.06, c['stress_scenarios'][0])['annual_rows'][0]
        self.assertAlmostEqual(row['interest'], 3)
        self.assertAlmostEqual(row['closing_cash'], 57)
        self.assertAlmostEqual(row['net_leverage'], 0.8)
        self.assertAlmostEqual(row['interest_cover'], 50/3)
        self.assertAlmostEqual(row['dscr'], 100/53)

    def test_refinancing_retires_old_principal_and_interest(self):
        c = config()
        c['company']['existing_debt'] = [{'id': 'old', 'principal': 40, 'coupon': .10, 'maturity_year': 1, 'rate_type': 'fixed'}]
        c['plan']['refinance_ids'] = ['old']
        r = simulate(c, 60, 3, .05, c['stress_scenarios'][0])
        self.assertAlmostEqual(r['annual_rows'][0]['gross_debt_open'], 60)
        self.assertAlmostEqual(r['annual_rows'][0]['interest'], 3)
        self.assertAlmostEqual(r['annual_rows'][0]['principal_due'], 0)
        self.assertAlmostEqual(r['net_new_money'], 60*.99-40)

    def test_interest_pass_can_hide_maturity_failure(self):
        c = config()
        c['company'].update(cash=5, ebitda=100, cfads=10, existing_debt=[])
        c['plan'].update(refinance_ids=[], funding_need=20)
        r = simulate(c, 50, 1, .02, c['stress_scenarios'][0])
        self.assertGreater(r['minimum_interest_cover'], 3)
        self.assertFalse(r['all_pass'])
        self.assertAlmostEqual(r['peak_unfunded_cash_gap'], 41)

    def test_later_existing_maturity_is_not_truncated(self):
        c = config()
        c['plan']['refinance_ids'] = []
        c['company']['existing_debt'][0]['maturity_year'] = 9
        self.assertEqual(simulate(c, 50, 3, .05, c['stress_scenarios'][0])['annual_rows'][-1]['year'], 9)

    def test_rate_shock_preserves_fixed_existing_coupon(self):
        c = config()
        c['plan']['refinance_ids'] = []
        c['company']['existing_debt'] = [{'id': 'f', 'principal': 100, 'coupon': .04, 'maturity_year': 5, 'rate_type': 'fixed'}]
        stress = {'id': 'shock', 'ebitda_decline': 0, 'cfads_decline': 0, 'rate_shock_bps': 100, 'required': True}
        self.assertAlmostEqual(simulate(c, 50, 5, .05, stress)['annual_rows'][0]['interest'], 4 + 3)
        c['company']['existing_debt'][0]['rate_type'] = 'floating'
        self.assertAlmostEqual(simulate(c, 50, 5, .05, stress)['annual_rows'][0]['interest'], 5 + 3)

    def test_higher_preissue_rate_never_improves_cash(self):
        c = config()
        low = simulate(c, 160, 5, .035, c['stress_scenarios'][0])
        high = simulate(c, 160, 5, .065, c['stress_scenarios'][0])
        self.assertLessEqual(high['minimum_cash'], low['minimum_cash'])

    def test_inclusive_cash_boundary(self):
        c = config()
        c['company'].update(cash=10, cfads=48, ebitda=100, existing_debt=[])
        c['plan'].update(refinance_ids=[], funding_need=20)
        r = simulate(c, 50, 1, .06, c['stress_scenarios'][0])
        self.assertEqual(r['minimum_cash'], 5)
        self.assertTrue(r['all_pass'])

    def test_invalid_inputs_are_rejected(self):
        mutations = [lambda c: c['company'].update(ebitda=0), lambda c: c['company'].update(cfads=float('nan')),
                     lambda c: c.update(unit='billion'), lambda c: c['confirmations'].update(cashflows_confirmed=False),
                     lambda c: c['plan'].update(refinance_ids=['missing']), lambda c: c['plan'].update(candidate_tenors=[3.5]),
                     lambda c: c['plan'].update(rate_assumptions=[True]), lambda c: c['plan'].update(candidate_amounts=[160,160]),
                     lambda c: c['plan'].update(fee_fraction=1), lambda c: c['company']['existing_debt'][0].update(principal=-1)]
        for mutate in mutations:
            c = config()
            mutate(c)
            with self.subTest(config=c), self.assertRaises(ValueError):
                validate(c)

    def test_missing_funding_need_does_not_optimize_to_zero(self):
        c = config()
        r = simulate(c, 1, 3, .04, c['stress_scenarios'][0])
        self.assertFalse(r['funding_pass'])


class PeerTests(unittest.TestCase):
    def test_historical_report_uses_publication_and_original_filing_dates(self):
        c = config()
        c['as_of'] = '2026-01-01'
        catalog = read_json(ROOT/'data/public_peers.json')
        result = run_analysis(c, catalog)
        profiles = {peer['id']: peer for peer in result['peer_profiles']}
        self.assertTrue(any(peer['ratings'] for peer in profiles.values()))
        self.assertTrue(any(peer['financial_observations'] for peer in profiles.values()))
        self.assertTrue(all(row['available_on'] <= c['as_of'] for peer in profiles.values()
                            for key in ('ratings', 'financial_observations') for row in peer[key]))
        duke = next(peer for peer in profiles.values() if peer['name'] == 'Duke Energy Corporation')
        self.assertFalse(duke['financial_observations'])
        report = make_report(c, result, catalog)
        peer_table = report.split('## Peer financial definitions and ratings')[1].split('## Candidate plans')[0]
        self.assertNotIn('Duke Energy', peer_table)
        self.assertNotIn('2026-06-30', peer_table)
        self.assertNotIn('2026-05', peer_table)
        c['as_of'] = '2026-02-26'
        result = run_analysis(c, catalog)
        duke = next(peer for peer in result['peer_profiles'] if peer['name'] == 'Duke Energy Corporation')
        self.assertEqual({row['available_on'] for row in duke['financial_observations']}, {'2026-02-26'})

    def test_recent_yield_cannot_keep_a_matured_bond_eligible(self):
        c = rated_config()
        catalog = fixture_catalog()
        for maturity in ('2026-12-10', c['as_of']):
            with self.subTest(maturity=maturity):
                catalog['bonds'][0]['maturity'] = maturity
                result = compare_peers(c, catalog, 5)
                row = result['audit'][0]
                self.assertIn('bond_matured_by_assessment_date', row['reasons'])
                self.assertGreater(row['remaining_tenor_years_at_observation'], 0)
                self.assertLessEqual(row['remaining_tenor_years_at_assessment'], 0)
                self.assertIsNone(result['range'])

    def test_tenor_screen_matches_assessment_date_not_observation_date(self):
        c = rated_config()
        c['peer_policy']['tenor_tolerance_years'] = .02
        catalog = fixture_catalog()
        result = compare_peers(c, catalog, 5)
        row = result['audit'][0]
        self.assertAlmostEqual(row['remaining_tenor_years_at_observation'], 5, places=2)
        self.assertLess(row['remaining_tenor_years_at_assessment'], 4.98)
        self.assertIn('tenor_mismatch_or_unknown', row['reasons'])
        c['as_of'] = '2026-12-01'
        self.assertEqual(compare_peers(c, catalog, 5)['range'], [.04, .06])

    def test_year_only_maturity_is_kept_as_context_without_yield_eligibility(self):
        catalog = fixture_catalog()
        catalog['bonds'][0]['maturity'] = '2031'
        result = compare_peers(rated_config(), catalog, 5)
        self.assertIn('exact_maturity_required_for_tenor_screen', result['audit'][0]['reasons'])
        self.assertEqual(result['historical_terms_context'][0]['maturity'], '2031')

    def test_real_catalog_has_no_fabricated_live_yields(self):
        c = config()
        catalog = read_json(ROOT/'data/public_peers.json')
        validate_catalog(catalog)
        r = compare_peers(c, catalog, 5)
        self.assertEqual(r['status'], 'insufficient_evidence')
        self.assertIsNone(r['range'])
        self.assertTrue(all(b['market_observation'] is None for b in catalog['bonds']))

    def test_yield_range_uses_yield_not_coupon(self):
        r = compare_peers(rated_config(), fixture_catalog(), 5)
        self.assertEqual(r['range'], [.04, .06])

    def test_duplicate_group_is_not_independent_evidence(self):
        cat = fixture_catalog()
        cat['issuers'][1]['group_id'] = '0'
        self.assertIsNone(compare_peers(rated_config(), cat, 5)['range'])

    def test_stale_future_currency_callable_and_stepup_rejected(self):
        edits = [lambda b: b['market_observation'].update(as_of='2025-01-01'),
                 lambda b: b['market_observation'].update(as_of='2027-01-01'),
                 lambda b: b.update(currency='USD'), lambda b: b.update(ordinary_call=True),
                 lambda b: b.update(coupon_step_up=True), lambda b: b['market_observation'].update(kind='coupon'),
                 lambda b: b['market_observation'].update(tenor_years=15),
                 lambda b: b['market_observation'].update(reviewed=False)]
        for edit in edits:
            cat = fixture_catalog()
            for b in cat['bonds']:
                edit(b)
            self.assertIsNone(compare_peers(rated_config(), cat, 5)['range'])

    def test_missing_and_stale_rating_stop_pricing(self):
        self.assertIsNone(compare_peers(config(), fixture_catalog(), 5)['range'])
        c = rated_config()
        c['company']['rating']['as_of'] = '2020-01-01'
        self.assertIsNone(compare_peers(c, fixture_catalog(), 5)['range'])

    def test_global_and_national_rating_scales_not_mixed(self):
        cat = fixture_catalog()
        for b in cat['bonds']:
            b['market_observation']['rating_at_observation']['scale'] = 'national'
        self.assertIsNone(compare_peers(rated_config(), cat, 5)['range'])

    def test_reference_evidence_reaches_conditional_decision(self):
        c = rated_config()
        c['company'].update(ebitda=500, cfads=500)
        result = run_analysis(c, fixture_catalog())
        five_year = [d for d in result['decisions'] if d['tenor'] == 5]
        self.assertTrue(all(d['status'] == 'conditional_candidate' for d in five_year))
        self.assertEqual(result['preferred_screening_candidate']['tenor'], 5)

    def test_unavailable_disclosures_are_not_used(self):
        cat = fixture_catalog()
        cat['sources'][0]['published_on'] = '2027-01-01'
        self.assertIsNone(compare_peers(rated_config(), cat, 5)['range'])

    def test_synthetic_records_cannot_enter_public_database(self):
        with self.assertRaises(ValueError):
            validate_catalog(fixture_catalog())

    def test_nonofficial_or_local_urls_are_rejected(self):
        for url in ['http://www.hkexnews.hk/a', 'https://localhost/a', 'https://www.hkexnews.hk.evil.test/a', 'file:///tmp/a',
                    'https://www.clpgroup.com/a.pdf', 'https://www.hkelectric.com/a.pdf', 'https://www.sfc.hk/a.pdf']:
            with self.assertRaises(ValueError):
                approved_url(url)

    def test_sec_and_hkex_only_catalog(self):
        from urllib.parse import urlsplit
        catalog = read_json(ROOT/'data/public_peers.json')
        hosts = {urlsplit(s['url']).hostname for s in catalog['sources']}
        self.assertIn('data.sec.gov', hosts)
        self.assertTrue(any('hkexnews.hk' in h for h in hosts))
        for s in catalog['sources']:
            approved_url(s['url'])

    def test_sec_json_candidates_preserve_filing_fields(self):
        from disclosures import extract_candidates
        with tempfile.TemporaryDirectory(dir=ROOT/'tests') as temp:
            p = Path(temp)/'facts.json'
            p.write_text(json.dumps({'facts':{'us-gaap':{'InterestExpense':{'description':'Reported interest expense',
                'units':{'USD':[{'start':'2025-01-01','end':'2025-12-31','val':3634000000,'filed':'2026-02-26','accn':'test'}]}}}}}),encoding='utf-8')
            rows=extract_candidates(p)
            self.assertEqual(rows[0]['recent_observations'][0]['filed'],'2026-02-26')


class OutputTests(unittest.TestCase):
    def test_full_run_independent_decimal_audit_and_tamper_detection(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'tests') as temp:
            target = Path(temp)/'run'
            execute(ROOT/'examples/utility_main.json', ROOT/'data/public_peers.json', target)
            good = audit(target)
            self.assertTrue(good['all_pass'], good['errors'])
            result = read_json(target/'results.json')
            result['scenario_runs'][0]['annual_rows'][0]['closing_cash'] += 1
            (target/'results.json').write_text(json.dumps(result), encoding='utf-8')
            bad = audit(target)
            self.assertFalse(bad['all_pass'])
            self.assertTrue(any('Decimal mismatch' in e for e in bad['errors']))

    def test_nonempty_output_is_preserved(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'tests') as temp:
            target = Path(temp)/'run'
            target.mkdir()
            (target/'keep.txt').write_text('original', encoding='utf-8')
            with self.assertRaises(ValueError):
                execute(ROOT/'examples/utility_main.json', ROOT/'data/public_peers.json', target)
            self.assertEqual((target/'keep.txt').read_text(), 'original')


if __name__ == '__main__':
    unittest.main()
