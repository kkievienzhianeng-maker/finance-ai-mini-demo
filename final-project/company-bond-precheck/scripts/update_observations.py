"""Import explicitly reviewed yield observations without overwriting the source catalog."""
import argparse
import copy
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from disclosures import read_json, validate_catalog, write_json
from issuance_research import number


def update(catalog, observations):
    updated = copy.deepcopy(catalog)
    bonds = {b['id']: b for b in updated['bonds']}
    sources = {s['id']: s for s in updated['sources']}
    seen = set()
    for row in observations:
        bond_id = row['bond_id']
        if bond_id not in bonds or bond_id in seen:
            raise ValueError('Each observation must identify one unique existing bond')
        seen.add(bond_id)
        obs = row['observation']
        if obs['kind'] not in ('issue_yield', 'secondary_ytm', 'indicative_new_issue_coupon'):
            raise ValueError('Coupon observations cannot be imported as market yield evidence')
        number(obs['rate'], 'rate', 0, 1)
        number(obs['tenor_years'], 'tenor_years', 1e-12, 50)
        date.fromisoformat(obs['as_of'])
        if obs.get('reviewed') is not True or not obs.get('reviewer') or not obs.get('locator'):
            raise ValueError('Reviewer and precise source locator are required')
        if obs['source_id'] not in sources or obs['source_url'] != sources[obs['source_id']]['url']:
            raise ValueError('Market source must be in the source register with its reviewed snapshot hash')
        if date.fromisoformat(sources[obs['source_id']]['published_on']) < date.fromisoformat(obs['as_of']):
            raise ValueError('Source publication predates the claimed observation')
        rating = obs.get('rating_at_observation', {})
        if not all(rating.get(k) for k in ('agency', 'grade', 'scale')):
            raise ValueError('Rating agency, grade and scale at observation are required')
        bonds[bond_id]['market_observation'] = obs
    validate_catalog(updated)
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', required=True)
    parser.add_argument('--observations', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists():
        raise ValueError('Choose a new output catalog; preserve the reviewed original')
    result = update(read_json(args.catalog), read_json(args.observations)['observations'])
    write_json(output, result)
    print('Reviewed observations imported into a new catalog: ' + str(output))


if __name__ == '__main__':
    main()
