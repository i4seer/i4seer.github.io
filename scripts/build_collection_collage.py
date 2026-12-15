"""Generate stable, centrally hosted cover collages from data/series.json.

Default builds use local publisher assets only. --refresh-covers optionally
updates the hub's cover thumbnails from their recorded local source websites.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
from PIL import Image, ImageDraw, ImageFont


def refresh_covers(root):
    registry_path = root / 'data/series.json'
    registry = json.loads(registry_path.read_text(encoding='utf-8'))
    manifest_path = root / 'docs/artwork-sources.json'
    records = json.loads(manifest_path.read_text(encoding='utf-8'))
    for entry in registry:
        record = next(item for item in records if item['series'] == entry['slug'] and item['kind'] == 'cover')
        source = Path(record['source'])
        target = root / entry['cover'].lstrip('/')
        with Image.open(source) as original:
            image = original.convert('RGB')
            image.thumbnail((400, 640), Image.Resampling.LANCZOS)
            image.save(target, 'WEBP', quality=88, method=6)
            dimensions = list(image.size)
        entry['cover_width'], entry['cover_height'] = dimensions
        record.update(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      sha256=hashlib.sha256(target.read_bytes()).hexdigest(), size=dimensions)
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    manifest_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def _lines(draw, value, font, width):
    lines = ['']
    for word in value.split():
        proposed = (lines[-1] + ' ' + word).strip()
        if lines[-1] and draw.textlength(proposed, font=font) > width:
            lines.append(word)
        else:
            lines[-1] = proposed
    return lines


def build_collages(root=None):
    root = Path(root) if root else Path(__file__).resolve().parents[1]
    registry = json.loads((root / 'data/series.json').read_text(encoding='utf-8'))
    if not registry:
        raise ValueError('The publisher registry must contain at least one collection.')
    font_path = root / 'assets/fonts/EBGaramond-SemiBold.ttf'
    records = []
    for width, filename, font_size in [(1600, 'collections-collage.webp', 44), (800, 'collections-collage-mobile.webp', 36)]:
        columns = 4
        padding = 56 if width == 1600 else 24
        gap = 36 if width == 1600 else 18
        cell = (width - padding * 2 - gap * (columns - 1)) // columns
        cover_height = round(cell * 1.6)
        font = ImageFont.truetype(str(font_path), font_size)
        canvas = Image.new('RGB', (width, 20), '#0b1821')
        draw = ImageDraw.Draw(canvas)
        labels = [_lines(draw, entry['name'], font, cell) for entry in registry]
        line_height = round(font_size * 1.2)
        label_height = max(len(lines) for lines in labels) * line_height
        row_height = cover_height + 20 + label_height
        rows = math.ceil(len(registry) / columns)
        height = padding * 2 + rows * row_height + (rows - 1) * gap
        canvas = Image.new('RGB', (width, height), '#0b1821')
        draw = ImageDraw.Draw(canvas)
        sources = []
        for index, entry in enumerate(registry):
            row, column = divmod(index, columns)
            in_row = min(columns, len(registry) - row * columns)
            row_width = in_row * cell + (in_row - 1) * gap
            x = (width - row_width) // 2 + column * (cell + gap)
            y = padding + row * (row_height + gap)
            source = root / entry['cover'].lstrip('/')
            with Image.open(source) as original:
                image = original.convert('RGB')
                image.thumbnail((cell, cover_height), Image.Resampling.LANCZOS)
                image_x = x + (cell - image.width) // 2
                image_y = y + cover_height - image.height
                draw.rectangle((image_x + 5, image_y + 7, image_x + image.width + 5, image_y + image.height + 7), fill='#050e14')
                canvas.paste(image, (image_x, image_y))
                draw.rectangle((image_x, image_y, image_x + image.width - 1, image_y + image.height - 1), outline='#5b5549')
            label_y = y + cover_height + 18
            for line in labels[index]:
                draw.text((x + cell / 2, label_y), line, font=font, fill='#f0dfbf', anchor='mt')
                label_y += line_height
            sources.append({'slug': entry['slug'], 'cover': entry['cover'], 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()})
        target = root / 'images/series' / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(target, 'WEBP', quality=91, method=6)
        records.append({'asset': target.relative_to(root).as_posix(), 'width': width, 'height': height,
                        'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'covers': sources})
    (root / 'docs/collection-collage.json').write_text(json.dumps({'source': 'data/series.json', 'collections': len(registry), 'assets': records}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Generated two shared collages from {len(registry)} collection covers.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh-covers', action='store_true', help='Refresh hub cover thumbnails from their recorded local website sources first.')
    options = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if options.refresh_covers:
        refresh_covers(root)
    build_collages(root)
