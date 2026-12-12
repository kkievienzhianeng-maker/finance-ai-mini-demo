"""Retrieve official disclosure evidence and build an auditable SQLite peer store.

PDF extraction creates candidates only. It never confirms a financial definition.
The calculation and database commands use the Python standard library only.
"""
import argparse
from contextlib import closing
import hashlib
import json
import re
import sqlite3
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {'www.hkexnews.hk', 'www1.hkexnews.hk', 'www.hkex.com.hk',
         'www.sec.gov', 'sec.gov', 'data.sec.gov'}


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=True, allow_nan=False), encoding='utf-8')


def approved_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != 'https' or p.hostname not in HOSTS or p.username or p.password or p.port not in (None, 443):
        raise ValueError('Only SEC and HKEX official HTTPS sources are supported')
    return url


class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        approved_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    approved_url(url)
    opener = urllib.request.build_opener(OfficialRedirect())
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (academic bond research; public disclosures)'})
    with opener.open(request, timeout=40) as response:
        approved_url(response.url)
        data = response.read(25 * 1024 * 1024 + 1)
        if len(data) > 25 * 1024 * 1024:
            raise ValueError('Source exceeds the 25 MiB download limit')
        return data, response.url


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.current = [dict(attrs).get('href', ''), '']

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == 'a' and self.current:
            self.links.append(self.current)
            self.current = None


def discover(index_url, query):
    raw, final = fetch(index_url)
    parser = Links()
    parser.feed(raw.decode('utf-8', errors='replace'))
    found = {}
    for href, label in parser.links:
        url = urllib.parse.urljoin(final, href)
        try:
            approved_url(url)
        except ValueError:
            continue
        if query.lower() in (label + ' ' + urllib.parse.unquote(url)).lower():
            found[url] = {'url': url, 'label': ' '.join(label.split()), 'status': 'unreviewed_candidate'}
    return list(found.values())


def extract_candidates(pdf):
    if Path(pdf).suffix == '.json':
        data = read_json(pdf)
        candidates = []
        for tag in ('OperatingIncomeLoss', 'InterestExpense', 'CashAndCashEquivalentsAtCarryingValue', 'LongTermDebtCurrent', 'LongTermDebtNoncurrent'):
            fact = data.get('facts', {}).get('us-gaap', {}).get(tag)
            if fact:
                candidates.append({'xbrl_tag': tag, 'definition': fact.get('description'),
                                   'recent_observations': fact.get('units', {}).get('USD', [])[-6:],
                                   'review_status': 'unconfirmed; check period, entity, unit and filed date'})
        return candidates
    try:
        import pymupdf
    except ImportError as exc:
        raise RuntimeError('Optional PDF extraction needs PyMuPDF; core analysis does not. See requirements-extraction.txt.') from exc
    candidates = []
    with pymupdf.open(pdf) as doc:
        for page_number, page in enumerate(doc, 1):
            text = '\n'.join(line for line in page.get_text().splitlines()
                             if not any(0x3400 <= ord(c) <= 0x9fff for c in line))
            # Keep evidence windows small instead of sending entire PDFs to a model.
            for match in re.finditer(r'EBITDA[F]?|interest cover(?:age)?|credit rating|maturity date|issue price|rate\(s\) of interest|put/call options', text, re.I):
                snippet = ' '.join(text[max(0, match.start() - 80):match.end() + 400].split())
                candidates.append({'pdf_page': page_number, 'matched_label': match.group(),
                                   'text': snippet, 'review_status': 'unconfirmed'})
    return candidates


def collect(catalog, output, extract=False, selected=None):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for source in catalog['sources']:
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', source['id']):
            raise ValueError('Source ID must be a short safe filename component')
        if selected and source['id'] not in selected:
            continue
        row = {'source_id': source['id'], 'url': source['url']}
        try:
            data, final = fetch(source['url'])
            extension = '.pdf' if data.startswith(b'%PDF') else '.json'
            if extension == '.json':
                json.loads(data)
            digest = hashlib.sha256(data).hexdigest()
            target = output / (source['id'] + '-' + digest[:12] + extension)
            if not target.exists():
                target.write_bytes(data)
            row.update(final_url=final, sha256=digest, local_file=target.name,
                       matches_reviewed_snapshot=digest == source['sha256'], downloaded=True)
            if extract:
                write_json(output / (source['id'] + '-candidates.json'), extract_candidates(target))
        except Exception as exc:
            row.update(error_type=type(exc).__name__, error='Retrieval or extraction failed; inspect the source and local dependencies.', downloaded=False)
        records.append(row)
    result = {'retrieved_at_utc': datetime.now(timezone.utc).isoformat(), 'sources': records,
              'notice': 'Changed hashes require re-review. Extraction candidates are not approved data.'}
    write_json(output / 'retrieval-manifest.json', result)
    return result


def validate_catalog(catalog):
    source_ids = {s['id'] for s in catalog['sources']}
    if len(source_ids) != len(catalog['sources']):
        raise ValueError('Duplicate source ID')
    for source in catalog['sources']:
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', source['id']):
            raise ValueError('Invalid source ID')
        approved_url(source['url'])
        if not re.fullmatch('[a-f0-9]{64}', source['sha256']):
            raise ValueError('A reviewed source needs its actual SHA-256')
    issuer_ids = {x['id'] for x in catalog['issuers']}
    if len(issuer_ids) != len(catalog['issuers']):
        raise ValueError('Duplicate issuer ID')
    for table in ('issuers', 'bonds'):
        rows = catalog[table]
        if len({r['id'] for r in rows}) != len(rows):
            raise ValueError('Duplicate record ID')
        for row in rows:
            refs = row.get('evidence', [])
            if not refs or any(e['source_id'] not in source_ids or
                               (not e.get('pdf_pages') and not e.get('locator')) or
                               any(not isinstance(p, int) or p < 1 for p in e.get('pdf_pages', [])) for e in refs):
                raise ValueError('Each record needs a valid source and PDF page or structured-data locator')
            if table == 'bonds' and row['issuer_id'] not in issuer_ids:
                raise ValueError('Unknown issuer')
            if row.get('data_type') != 'public_disclosure':
                raise ValueError('Public catalog must not contain synthetic market observations')


def build_database(catalog, path):
    validate_catalog(catalog)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise ValueError('Database exists; choose a new output path')
    with closing(sqlite3.connect(path)) as conn:
        for table in ('sources', 'issuers', 'bonds'):
            conn.execute(f'CREATE TABLE {table} (id TEXT PRIMARY KEY, record_json TEXT NOT NULL)')
            conn.executemany(f'INSERT INTO {table} VALUES (?, ?)',
                             [(row['id'], json.dumps(row, ensure_ascii=True)) for row in catalog[table]])
        conn.execute('CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
        conn.execute('INSERT INTO metadata VALUES (?, ?)', ('schema_version', str(catalog['schema_version'])))
        conn.commit()
    return {'database': str(path), 'issuers': len(catalog['issuers']), 'bonds': len(catalog['bonds'])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    discover_p = sub.add_parser('discover', help='Search links on one approved official index page')
    discover_p.add_argument('--url', required=True)
    discover_p.add_argument('--query', required=True)
    discover_p.add_argument('--output', required=True)
    single_p = sub.add_parser('retrieve', help='Download a newly discovered source for review, without approving its facts')
    single_p.add_argument('--url', required=True)
    single_p.add_argument('--source-id', required=True)
    single_p.add_argument('--output', required=True)
    single_p.add_argument('--extract', action='store_true')
    retrieve_p = sub.add_parser('collect')
    retrieve_p.add_argument('--catalog', default=str(ROOT / 'data' / 'public_peers.json'))
    retrieve_p.add_argument('--output', required=True)
    retrieve_p.add_argument('--extract', action='store_true')
    retrieve_p.add_argument('--source-id', action='append')
    database_p = sub.add_parser('database')
    database_p.add_argument('--catalog', default=str(ROOT / 'data' / 'public_peers.json'))
    database_p.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.command == 'discover':
        result = discover(args.url, args.query)
        write_json(args.output, result)
    elif args.command == 'retrieve':
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', args.source_id):
            raise ValueError('Invalid source ID')
        output = Path(args.output)
        output.mkdir(parents=True, exist_ok=True)
        data, final_url = fetch(args.url)
        extension = '.pdf' if data.startswith(b'%PDF') else '.json'
        if extension == '.json':
            json.loads(data)
        digest = hashlib.sha256(data).hexdigest()
        target = output / (args.source_id + '-' + digest[:12] + extension)
        target.write_bytes(data)
        if args.extract:
            write_json(output / (args.source_id + '-candidates.json'), extract_candidates(target))
        write_json(output / (args.source_id + '-manifest.json'),
                   {'source_id': args.source_id, 'url': args.url, 'final_url': final_url,
                    'sha256': digest, 'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
                    'local_file': target.name, 'review_status': 'unreviewed_new_source'})
        print('Downloaded a new unreviewed source: ' + target.name)
    elif args.command == 'collect':
        result = collect(read_json(args.catalog), args.output, args.extract, args.source_id)
        print(json.dumps(result, indent=2))
        if any(not s.get('downloaded') for s in result['sources']):
            raise SystemExit(2)
        if any(not s.get('matches_reviewed_snapshot') for s in result['sources']):
            raise SystemExit(3)
    else:
        result = build_database(read_json(args.catalog), args.output)
        print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
