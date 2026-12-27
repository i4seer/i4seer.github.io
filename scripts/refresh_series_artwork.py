"""Sync the hub's featured jacket and landscape from each collection website."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITES = {
    'seer-worlds': ('SEERWORLDS_WEB', 'assets/scenes/distance.webp', 'assets/covers/distance.webp'),
    'journey': ('SEERJOURNEYS_WEB', 'assets/hero-road.webp', 'assets/covers/book01.webp'),
    'seer-frights': ('SEERFRIGHTS_WEB', 'images/art-dont-go-into-the-swamp.webp', 'images/cover-dont-go-into-the-swamp-front-web.webp'),
    'seer-fairies': ('SEERFAIRIES_WEB', 'assets/scenes/the-puca.webp', 'assets/covers/the-puca.webp'),
    'seer-stories': ('SEERTheSeries_WEB', 'assets/hero-river.webp', 'assets/covers/the-river-run.webp'),
    'seer-warns': ('SEERWARNS_WEB', 'images/web/scene-the-good-father.webp', 'images/web/cover-the-good-father-front.webp'),
    'seer-after-dark': ('SEERAFTERDARK_WEB', 'assets/scenes/the-dogman.webp', 'assets/covers/the-dogman.webp'),
    'let-it-in': ('SEERLETITIN_WEB', 'assets/scenes/what-we-asked-for.webp', 'assets/covers/what-we-asked-for.webp'),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def refresh(selected=None, sites=Path('C:/SeerPress_Web'), *, root=ROOT, covers_only=False):
    registry = root / 'data/series.json'
    source_log = root / 'docs/artwork-sources.json'
    series = json.loads(registry.read_text(encoding='utf-8'))
    records = json.loads(source_log.read_text(encoding='utf-8'))
    result = []
    for entry in series:
        slug = entry['slug']
        if selected and slug not in selected:
            result.extend(record for record in records if record['series'] == slug)
            continue
        folder, scene, jacket = SITES[slug]
        site = sites / folder
        if (site / 'CNAME').read_text().strip() != entry['host']:
            raise ValueError(f'Unexpected collection domain for {site}')
        if not (site / entry['book_path'].strip('/') / 'index.html').is_file():
            raise ValueError(f'Missing featured book page for {slug}')
        exports = [
            ('art', scene, f'images/series/art/{slug}.webp', (1920, 1500), 89),
            ('preview', scene, f'images/series/previews/{slug}.webp', (800, 640), 84),
            ('cover', jacket, f'images/series/covers/{slug}.webp', (560, 900), 90),
        ]
        for kind, original, destination, size, quality in exports:
            if covers_only and kind != 'cover':
                result.extend(record for record in records if record['series'] == slug and record['kind'] == kind)
                continue
            source = site / original
            target = root / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(source) as im:
                if kind == 'art' and im.width <= size[0] and im.height <= size[1]:
                    target.write_bytes(source.read_bytes())
                    dimensions = im.size
                else:
                    image = im.convert('RGB')
                    image.thumbnail(size, Image.Resampling.LANCZOS)
                    image.save(target, 'WEBP', quality=quality, method=6)
                    dimensions = image.size
            key, prefix = ('image', '') if kind == 'art' else (kind, kind + '_')
            entry[key] = '/' + destination
            entry[prefix + 'width'], entry[prefix + 'height'] = dimensions
            result.append({'series':slug, 'kind':kind, 'source':str(source), 'asset':destination,
                           'source_sha256':digest(source), 'sha256':digest(target), 'size':list(dimensions)})
    for file, value in [(registry, series),(source_log, result)]:
        file.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--series', action='append', choices=SITES)
    parser.add_argument('--sites', type=Path, default=Path('C:/SeerPress_Web'))
    args = parser.parse_args()
    refresh(set(args.series or ()), args.sites)
