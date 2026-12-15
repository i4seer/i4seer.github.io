"""Install the shared publisher-collage promotion on the eight local series sites.

Run for initial setup or shared-template changes. Adding a series to the
publisher collage does not require running this or rebuilding sibling sites.
No Git, hosting, DNS or deployment operations.
"""
from pathlib import Path
import argparse
import importlib.util
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {'seer-worlds': 'SEERWORLDS_WEB', 'journey': 'SEERJOURNEYS_WEB',
            'seer-frights': 'SEERFRIGHTS_WEB', 'seer-warns': 'SEERWARNS_WEB',
            'seer-fairies': 'SEERFAIRIES_WEB', 'seer-stories': 'SEERTheSeries_WEB',
            'let-it-in': 'SEERLETITIN_WEB', 'seer-after-dark': 'SEERAFTERDARK_WEB'}


def main(selected=None):
    registry = {item['slug']: item for item in json.loads((ROOT / 'data/series.json').read_text(encoding='utf-8'))}
    for slug, folder in PROJECTS.items():
        if selected and slug not in selected:
            continue
        root = ROOT.parent / folder
        if not root.is_dir():
            raise FileNotFoundError(root)
        (root / 'scripts').mkdir(parents=True, exist_ok=True)
        (root / 'data').mkdir(parents=True, exist_ok=True)
        (root / 'assets/seer-collections').mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / 'scripts/collection_feature.py', root / 'scripts/update_collections.py')
        shutil.copy2(ROOT / 'assets/collection-feature.css', root / 'assets/seer-collections/collections.css')
        config = {'current': slug, 'name': registry[slug]['name'],
                  'placement': 'all' if slug == 'seer-after-dark' else 'home-and-books',
                  'directory': 'https://i4seer.com/series/',
                  'image_source': 'Publisher-hosted stable image URLs; do not copy collage images into this site.'}
        (root / 'data/seer-discovery.json').write_text(json.dumps(config, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        spec = importlib.util.spec_from_file_location('_shared_discovery', root / 'scripts/update_collections.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.update(root)
    print('Shared publisher collage installed. No sibling collection lists or images were copied.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', action='append', choices=PROJECTS, help='Limit initial setup to a series; repeat to select more than one.')
    options = parser.parse_args()
    main(set(options.site) if options.site else None)
