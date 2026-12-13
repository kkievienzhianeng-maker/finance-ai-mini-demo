"""Regression checks for cash timing, debt identity and candidate eligibility."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from cfo_summary import generate, project, verify
from disclosures import read_json, write_json
from issuance_research import execute, run_analysis, validate
from test_issuance import fixture_catalog, rated_config
from verify_extension import audit


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.config = read_json(ROOT / 'examples/harbour_utilities.json')
        self.catalog = ROOT / 'data/public_peers.json'

    def execute_checked(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        source = Path(folder.name) / 'case.json'
        output = Path(folder.name) / 'analysis'
        write_json(source, self.config)
        result = execute(source, self.catalog, output)
        receipt = audit(output)
        self.assertTrue(receipt['all_pass'], receipt['errors'])
        write_json(output / 'verification.json', receipt)
        return output, result

    def test_fixed_loan_name_cannot_change_cash_flows(self):
        baseline = run_analysis(self.config, read_json(self.catalog))
        loan = next(d for d in self.config['company']['existing_debt'] if d['id'] == 'loan_2030')
        loan['id'] = 'proposed_bond'
        _, result = self.execute_checked()
        stress = next(r for r in result['scenario_runs']
                      if (r['amount'], r['tenor'], r['scenario'], r['coupon_assumption'])
                      == (180, 4, 'moderate', 0.065))
        self.assertAlmostEqual(stress['annual_rows'][3]['interest'], 23)
        self.assertAlmostEqual(stress['peak_unfunded_cash_gap'], 53)
        self.assertEqual(result['scenario_runs'], baseline['scenario_runs'])

    def test_opening_cash_shortfall_is_separate_from_year_end_gaps(self):
        self.config['company']['cash'] = 1
        self.config['plan'].update(requested_amount=160, requested_tenor=7)
        output, result = self.execute_checked()
        required = [r for r in result['scenario_runs']
                    if r['required'] and (r['amount'], r['tenor']) == (160, 7)]
        self.assertTrue(required)
        for run in required:
            self.assertFalse(run['all_pass'])
            self.assertAlmostEqual(run['peak_unfunded_cash_gap'], 4)
            for row in run['annual_rows']:
                self.assertGreaterEqual(row['closing_cash'], 5)
                self.assertAlmostEqual(row['external_cash_needed'], 0)
        summary = generate(output)
        worst = summary['worst_required_cash_checkpoint']
        self.assertEqual((worst['year'], worst['cash_gap']), (0, 4))
        self.assertEqual(summary['requested_plan']['worst_required_cash_gap'], 4)
        self.assertIn('Opening cash', (output / 'cfo_summary.md').read_text(encoding='utf-8'))
        receipt = verify(output)
        self.assertTrue(receipt['all_pass'], receipt['errors'])

    def test_failed_reference_high_end_excludes_grid_passing_candidate(self):
        catalog = fixture_catalog()
        catalog['bonds'][1]['market_observation']['rate'] = 0.12
        result = run_analysis(rated_config(), catalog)
        plans = {(d['amount'], d['tenor']): d for d in result['decisions']}
        rejected = plans[160, 5]
        self.assertTrue(rejected['passes_required_assumption_grid'])
        self.assertEqual(rejected['historical_yield_reference'], [0.04, 0.12])
        self.assertIs(rejected['passes_reference_high_end'], False)
        self.assertEqual(rejected['status'], 'fails_reference_high_end')
        self.assertIsNone(rejected.get('screening_rank'))
        alternative = plans[160, 7]
        self.assertIsNone(alternative['historical_yield_reference'])
        self.assertEqual(alternative['status'], 'pricing_evidence_pending')
        self.assertEqual(result['preferred_screening_candidate'], alternative)
        annual = [dict(r, amount=s['amount'], tenor=s['tenor'], scenario=s['scenario'],
                       coupon=s['coupon_assumption'])
                  for s in result['scenario_runs'] for r in s['annual_rows']]
        summary = project(rated_config(), result['decisions'], annual)
        self.assertEqual(summary['preferred_plan']['tenor'], 7)
        self.assertIn('fails_reference_high_end', {p['status'] for p in summary['tested_passing_plans']})

    def test_numeric_scenario_names_round_trip_as_text(self):
        self.config['stress_scenarios'][1]['id'] = '001'
        output, _ = self.execute_checked()
        summary = generate(output)
        self.assertEqual(summary['worst_required_cash_checkpoint']['scenario'], '001')
        self.assertTrue(verify(output)['all_pass'])

    def test_incorrect_rank_and_gap_fail_independent_audit(self):
        output, result = self.execute_checked()
        preferred = result['preferred_screening_candidate']
        preferred['screening_rank'] = 4
        preferred['worst_required_cash_gap'] = 91
        write_json(output / 'results.json', result)
        receipt = audit(output)
        self.assertFalse(receipt['all_pass'])
        self.assertTrue(any('screening rank' in msg for msg in receipt['errors']))
        self.assertTrue(any('worst_required_cash_gap' in msg for msg in receipt['errors']))

    def test_optional_only_stresses_are_rejected(self):
        for scenario in self.config['stress_scenarios']:
            scenario['required'] = False
        with self.assertRaises(ValueError):
            validate(self.config)

    def test_higher_funding_need_changes_preferred_plan(self):
        catalog = read_json(self.catalog)
        original = run_analysis(self.config, catalog)['preferred_screening_candidate']
        self.assertEqual((original['amount'], original['tenor']), (160, 5))
        self.config['plan']['funding_need'] = 80
        result = run_analysis(self.config, catalog)
        smaller = [r for r in result['scenario_runs'] if r['amount'] == 160]
        self.assertTrue(smaller)
        for run in smaller:
            self.assertAlmostEqual(run['net_new_money'], 78.4)
            self.assertFalse(run['funding_pass'])
        preferred = result['preferred_screening_candidate']
        self.assertEqual((preferred['amount'], preferred['tenor']), (180, 5))


if __name__ == '__main__':
    unittest.main()
