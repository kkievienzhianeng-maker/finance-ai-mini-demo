"""Check the conversational launcher's preservation and failure boundaries."""
import copy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from disclosures import read_json
from run_precheck import prepare, run


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.config = read_json(ROOT / 'examples/harbour_utilities.json')

    def test_overrides_preserve_original_and_include_requested_grid(self):
        original = copy.deepcopy(self.config)
        updated = prepare(self.config, amount=175, tenor=6)
        self.assertEqual(self.config, original)
        self.assertIn(175, updated['plan']['candidate_amounts'])
        self.assertIn(6, updated['plan']['candidate_tenors'])
        self.assertEqual(updated['company'], original['company'])

    def test_unconfirmed_real_company_is_not_runnable(self):
        with self.assertRaises(ValueError):
            prepare(read_json(ROOT / 'examples/company_intake_template.json'))

    def test_invalid_override_is_rejected_before_writes(self):
        with self.assertRaises(ValueError):
            prepare(self.config, amount=-1)

    def test_changed_or_failed_retrieval_stops_before_analysis(self):
        for code in (2, 3):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as folder:
                with patch('run_precheck.subprocess.run', return_value=subprocess.CompletedProcess([], code)) as process:
                    result, case = run(self.config, folder, ROOT / 'data/public_peers.json')
                self.assertEqual(result, code)
                self.assertEqual(process.call_count, 1)
                self.assertFalse((case / 'analysis').exists())
                self.assertEqual(read_json(case / 'execution.json')['status'], 'retrieval_failed')

    def test_offline_execution_verifies_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder:
            first_code, first = run(self.config, folder, ROOT / 'data/public_peers.json', offline=True)
            first_input = (first / 'input.json').read_bytes()
            second_code, second = run(prepare(self.config, amount=180, tenor=5), folder,
                                      ROOT / 'data/public_peers.json', offline=True)
            self.assertEqual((first_code, second_code), (0, 0))
            self.assertNotEqual(first, second)
            self.assertEqual((first / 'input.json').read_bytes(), first_input)
            self.assertTrue(read_json(first / 'analysis/verification.json')['all_pass'])
            commands = read_json(first / 'execution.json')['commands']
            self.assertEqual([c['stage'] for c in commands],
                             ['analysis', 'verification', 'summary', 'summary_verification'])
            self.assertTrue(read_json(first / 'analysis/summary_verification.json')['all_pass'])


if __name__ == '__main__':
    unittest.main()
