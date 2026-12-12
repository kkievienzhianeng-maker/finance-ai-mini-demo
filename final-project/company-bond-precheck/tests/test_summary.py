"""Regression tests for mixed scenario claims and overstated CFO conclusions."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from disclosures import read_json, write_json
from issuance_research import execute
from verify_extension import audit
from cfo_summary import generate, render, verify


class SummaryTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.run = Path(self.folder.name) / 'analysis'
        execute(ROOT / 'examples/harbour_utilities.json', ROOT / 'data/public_peers.json', self.run)
        write_json(self.run / 'verification.json', audit(self.run))

    def test_coupon_context_and_gap_stay_on_the_same_row(self):
        summary = generate(self.run)
        self.assertTrue(verify(self.run)['all_pass'])
        worst = summary['worst_required_cash_checkpoint']
        self.assertEqual((worst['scenario'], worst['assumed_coupon'], worst['year']), ('moderate', 0.065, 4))
        self.assertAlmostEqual(worst['effective_coupon'], 0.075)
        self.assertEqual((worst['closing_cash'], worst['cash_floor'], worst['cash_gap']), (-48, 5, 53))
        low = next(r for r in summary['requested_cash_checkpoints']
                   if r['scenario'] == 'moderate' and r['assumed_coupon'] == 0.035)
        self.assertAlmostEqual(low['closing_cash'], -26.4)
        self.assertAlmostEqual(low['cash_gap'], 31.4)

    def test_comparisons_keep_required_and_all_stresses_separate(self):
        summary = generate(self.run)
        original, preferred = summary['requested_plan'], summary['preferred_plan']
        self.assertEqual((original['worst_required_cash_gap'], preferred['worst_required_cash_gap']), (53, 0))
        self.assertAlmostEqual(original['worst_cash_gap'], 111.2)
        self.assertAlmostEqual(preferred['worst_cash_gap'], 43)
        self.assertIn((180, 5), {(r['amount'], r['tenor']) for r in summary['tested_passing_plans']})
        self.assertIn('not the only feasible plan', render(summary))

    def test_public_peer_and_synthetic_borrower_provenance_are_distinct(self):
        summary = generate(self.run)
        self.assertEqual(summary['borrower_data_type'], 'synthetic_teaching_borrower')
        self.assertEqual(summary['peer_data_type'], 'reviewed_historical_public_disclosure')
        self.assertIn('real historical SEC/HKEX public disclosures', render(summary))

    def test_mixed_cash_and_gap_is_detected_even_if_prose_is_regenerated(self):
        summary = generate(self.run)
        summary['worst_required_cash_checkpoint']['closing_cash'] = -26.4
        write_json(self.run / 'cfo_summary.json', summary)
        (self.run / 'cfo_summary.md').write_text(render(summary), encoding='utf-8')
        self.assertFalse(verify(self.run)['all_pass'])

    def test_prose_only_change_is_detected(self):
        generate(self.run)
        path = self.run / 'cfo_summary.md'
        text = path.read_text(encoding='utf-8')
        self.assertIn('Closing cash -48.00', text)
        path.write_text(text.replace('Closing cash -48.00', 'Closing cash -26.40'), encoding='utf-8')
        self.assertFalse(verify(self.run)['all_pass'])

    def test_hiding_passing_same_amount_alternative_is_detected(self):
        summary = generate(self.run)
        summary['tested_passing_plans'] = [summary['preferred_plan']]
        write_json(self.run / 'cfo_summary.json', summary)
        (self.run / 'cfo_summary.md').write_text(render(summary), encoding='utf-8')
        self.assertFalse(verify(self.run)['all_pass'])

    def test_false_verification_counts_are_detected(self):
        receipt = read_json(self.run / 'verification.json')
        receipt['annual_rows_independently_checked'] = 999
        write_json(self.run / 'verification.json', receipt)
        generate(self.run)
        self.assertFalse(verify(self.run)['all_pass'])

    def test_failed_calculation_check_blocks_summary_generation(self):
        write_json(self.run / 'verification.json', {'all_pass': False})
        with self.assertRaises(ValueError):
            generate(self.run)
        self.assertFalse((self.run / 'cfo_summary.md').exists())

    def test_source_or_csv_changes_invalidate_the_summary(self):
        generate(self.run)
        path = self.run / 'annual_cashflows.csv'
        path.write_bytes(path.read_bytes() + b'\n')
        self.assertFalse(verify(self.run)['all_pass'])

    def test_no_overwrite_and_missing_artifacts_fail_closed(self):
        self.assertFalse(verify(self.run)['all_pass'])
        generate(self.run)
        before = (self.run / 'cfo_summary.md').read_bytes()
        with self.assertRaises(ValueError):
            generate(self.run)
        self.assertEqual((self.run / 'cfo_summary.md').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
