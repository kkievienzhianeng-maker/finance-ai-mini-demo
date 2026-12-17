"""Run a saved or confirmed company case using the SEC/HKEX-only engine."""
import argparse
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timezone
from uuid import uuid4

from disclosures import ROOT, read_json, validate_catalog
from issuance_research import validate

PROFILES = {'harbour': 'harbour_utilities.json', 'main': 'utility_main.json',
            'fresh': 'utility_fresh.json'}


def prepare(config, amount=None, tenor=None, funding_need=None, as_of=None):
    config = copy.deepcopy(config)
    for key, value in [('requested_amount', amount), ('requested_tenor', tenor),
                       ('funding_need', funding_need)]:
        if value is not None:
            config['plan'][key] = value
    for requested, candidates in [('requested_amount', 'candidate_amounts'),
                                  ('requested_tenor', 'candidate_tenors')]:
        value = config['plan'][requested]
        if value not in config['plan'][candidates]:
            config['plan'][candidates].append(value)
    if as_of is not None:
        config['as_of'] = as_of
    validate(config)
    return config


def run(config, workspace, peers, offline=False, source_ids=None, *, workswarm_version=None):
    catalog = read_json(peers)
    validate_catalog(catalog)
    selected = source_ids or ['hke_2026', 'duke_sec_facts']
    if not offline and not set(selected) <= {s['id'] for s in catalog['sources']}:
        raise ValueError('Requested retrieval source IDs must exist in the chosen catalog')
    slug = re.sub(r'[^A-Za-z0-9_-]+', '-', config['case_id'])[:65] or 'company'
    case = Path(workspace).resolve() / 'bond-precheck-cases' / (slug + '-' + uuid4().hex[:12])
    case.mkdir(parents=True, exist_ok=False)
    input_path = case / 'input.json'
    input_path.write_text(json.dumps(config, indent=2, ensure_ascii=True, allow_nan=False), encoding='utf-8')
    evidence = {'skill_version': '2.1.2', 'created_at_utc': datetime.now(timezone.utc).isoformat(),
                'case_directory': str(case), 'input': str(input_path),
                'evidence_mode': 'reviewed_snapshot_only' if offline else 'official_retrieval',
                'commands': [], 'status': 'running'}
    if workswarm_version:
        evidence['workswarm_version'] = workswarm_version

    def save():
        (case / 'execution.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')

    def command(stage, arguments):
        log = case / (stage + '.log')
        with log.open('w', encoding='utf-8') as stream:
            completed = subprocess.run([sys.executable, *map(str, arguments)], cwd=ROOT,
                                       stdout=stream, stderr=subprocess.STDOUT, check=False,
                                       env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        evidence['commands'].append({'stage': stage, 'argv': [sys.executable, *map(str, arguments)],
                                     'exit_code': completed.returncode, 'log': str(log)})
        save()
        if completed.returncode:
            evidence['status'] = stage + '_failed'
            save()
            print(json.dumps({'case_directory': str(case), 'status': evidence['status'],
                              'exit_code': completed.returncode, 'log': str(log)}, indent=2))
            return completed.returncode
        return 0

    save()
    if not offline:
        arguments = [ROOT / 'scripts/disclosures.py', 'collect', '--catalog', peers,
                     '--output', case / 'sources']
        for source in selected:
            arguments += ['--source-id', source]
        code = command('retrieval', arguments)
        if code:
            return code, case
    analysis = case / 'analysis'
    for stage, arguments in [
        ('analysis', [ROOT / 'scripts/issuance_research.py', '--input', input_path,
                      '--peers', peers, '--output', analysis]),
        ('verification', [ROOT / 'scripts/verify_extension.py', '--run', analysis]),
        ('summary', [ROOT / 'scripts/cfo_summary.py', 'generate', '--run', analysis]),
        ('summary_verification', [ROOT / 'scripts/cfo_summary.py', 'verify', '--run', analysis])]:
        code = command(stage, arguments)
        if code:
            return code, case
    result = read_json(analysis / 'results.json')
    verified = read_json(analysis / 'verification.json')
    summary_verified = read_json(analysis / 'summary_verification.json')
    evidence['status'] = 'verified' if verified.get('all_pass') is True and summary_verified.get('all_pass') is True else 'verification_failed'
    save()
    print(json.dumps({'case_directory': str(case), 'status': evidence['status'],
                      'pricing_status': result['pricing_status'],
                      'preferred_screening_candidate': result['preferred_screening_candidate'],
                      'verification': verified, 'summary_verification': summary_verified,
                      'cfo_summary': str(analysis / 'cfo_summary.md'),
                      'dashboard': str(analysis / 'dashboard.html')}, indent=2))
    return (0 if evidence['status'] == 'verified' else 1), case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--profile', choices=PROFILES)
    source.add_argument('--input', type=Path)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--amount', type=float)
    parser.add_argument('--tenor', type=int)
    parser.add_argument('--funding-need', type=float)
    parser.add_argument('--as-of')
    parser.add_argument('--peers', type=Path, default=ROOT / 'data/public_peers.json')
    parser.add_argument('--source-id', action='append')
    parser.add_argument('--workswarm-version', help='WorkSwarm application version observed when running in WorkSwarm')
    parser.add_argument('--offline', action='store_true', help='Explicitly accepted reviewed-snapshot mode; no live retrieval')
    args = parser.parse_args()
    config = read_json(ROOT / 'examples' / PROFILES[args.profile] if args.profile else args.input)
    config = prepare(config, args.amount, args.tenor, args.funding_need, args.as_of)
    code, _ = run(config, args.workspace, args.peers.resolve(), args.offline, args.source_id,
                  workswarm_version=args.workswarm_version)
    raise SystemExit(code)


if __name__ == '__main__':
    main()
