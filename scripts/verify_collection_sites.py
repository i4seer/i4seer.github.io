"""Verify central collage links, redirects, footer links and portable site builds."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET
from sync_collection_sites import PROJECTS

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = 'https://i4seer.com/series/'
IMAGE = 'https://i4seer.com/images/series/collections-collage.webp'
PHONE = 'https://i4seer.com/images/series/collections-collage-mobile.webp'


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs)
        if tag == 'img':
            self.images.append(attrs)


def verify():
    total = previews = footers = 0
    for slug, folder in PROJECTS.items():
        root = ROOT.parent / folder
        config = json.loads((root / 'data/seer-discovery.json').read_text(encoding='utf-8'))
        assert config['current'] == slug
        suffix = '?v=' + config['collage_revision'] if config.get('collage_revision') else ''
        assert not suffix or re.fullmatch(r'[0-9a-f]{12}', config['collage_revision'])
        expected_image, expected_phone = IMAGE + suffix, PHONE + suffix
        assert (root / 'assets/seer-collections/collections.css').read_bytes() == (ROOT / 'assets/collection-feature.css').read_bytes()
        new_tab_pages = set()
        if slug == 'seer-after-dark':
            books = json.loads((root / 'data/books.json').read_text(encoding='utf-8'))
            new_tab_pages = {f'books/{book["slug"]}/index.html' for book in books if book.get('external_links_new_tab')}
        count = 0
        for directory, folders, names in os.walk(root):
            folders[:] = [name for name in folders if not name.startswith('.') and name not in {'__pycache__', 'node_modules'}]
            for name in names:
                if not name.endswith('.html'):
                    continue
                path = Path(directory) / name
                raw = path.read_text(encoding='utf-8')
                total += 1
                parsed = Document()
                parsed.feed(raw)
                assert len(parsed.ids) == len(set(parsed.ids)), path
                relative = path.relative_to(root).as_posix()
                if relative == 'other-series/index.html':
                    assert 'http-equiv="refresh"' in raw and DIRECTORY in raw and 'noindex,follow' in raw, path
                    assert 'sc-card' not in raw, path
                    continue
                if not re.search(r'<header\b[^>]*class=["\'][^"\']*(?:site-header|masthead)', raw):
                    continue
                is_book = relative.startswith('books/') and relative.count('/') >= 2 and relative.endswith('/index.html')
                expected = relative == 'index.html' or is_book or config.get('placement') == 'all'
                if expected:
                    assert raw.count('class="seer-discovery sc-collage') == 1, path
                assert raw.count('class="seer-discovery sc-collage') <= 1, path
                if 'class="seer-discovery sc-collage' in raw:
                    section = re.search(r'<section\b[^>]*class="seer-discovery sc-collage[^"]*"[^>]*>.*?</section>', raw, re.S)[0]
                    parsed_section = Document()
                    parsed_section.feed(section)
                    assert len(parsed_section.images) == 1 and parsed_section.images[0]['src'] == expected_image, path
                    assert expected_phone in section and all(item['href'] == DIRECTORY for item in parsed_section.links), path
                    if relative in new_tab_pages:
                        assert all(item.get('target') == '_blank' and 'noopener' in item.get('rel', '') for item in parsed_section.links), path
                    else:
                        assert all('target' not in item for item in parsed_section.links), path
                    assert 'sc-card' not in section and 'collections. Many' not in section, path
                    assert expected_image in section and expected_phone in section, path
                    count += 1
                footer = re.search(r'<footer\b.*?</footer>', raw, re.S)
                if footer:
                    assert DIRECTORY in footer[0], path
                    targets = re.findall(r'href=["\']([^"\']+)', footer[0])
                    assert not [url for url in targets if re.match(r'https://[^/]+\.i4seer\.com/', url)], (path, 'Copied sibling footer list')
                    footers += 1
                assert 'sc-preview' not in raw and 'sc-directory' not in raw, path
        sitemap = root / 'sitemap.xml'
        if sitemap.exists():
            tree = ET.fromstring(sitemap.read_text(encoding='utf-8'))
            assert not [node.text for node in tree.iter() if node.tag.endswith('loc') and urlsplit(node.text or '').path.rstrip('/') == '/other-series'], root
        previews += count
        print(f'{folder}: PASS; {count} shared collages, central footer links and directory redirect.')
    collage = json.loads((ROOT / 'docs/collection-collage.json').read_text(encoding='utf-8'))
    series = json.loads((ROOT / 'data/series.json').read_text(encoding='utf-8'))
    assert collage['collections'] == len(series)
    for asset in collage['assets']:
        assert hashlib.sha256((ROOT / asset['asset']).read_bytes()).hexdigest() == asset['sha256']
        assert [record['slug'] for record in asset['covers']] == [item['slug'] for item in series]
    print(f'PASS: {total} series HTML pages, {previews} shared collages, {footers} footer links, {len(PROJECTS)} directory redirects and two publisher-hosted image exports.')


if __name__ == '__main__':
    verify()
