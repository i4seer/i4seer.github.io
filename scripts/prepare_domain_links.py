"""Prepare the seven local i4Seer websites for their shared domain family.

Edits local website/configuration files and rebuilds generated navigation only.
Does not deploy, commit, push, contact GitHub, change DNS, or run validation.
"""
from pathlib import Path
from datetime import date
import json
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    'publisher': ('SEERWEB', 'i4seer.com'),
    'seer-worlds': ('SEERWORLDS_WEB', 'worlds.i4seer.com'),
    'journey': ('SEERJOURNEYS_WEB', 'journey.i4seer.com'),
    'seer-frights': ('SEERFRIGHTS_WEB', 'frights.i4seer.com'),
    'seer-warns': ('SEERWARNS_WEB', 'warns.i4seer.com'),
    'seer-fairies': ('SEERFAIRIES_WEB', 'fairies.i4seer.com'),
    'seer-stories': ('SEERTheSeries_WEB', 'stories.i4seer.com'),
}
MAPPING = {
    'seerworlds.com': 'worlds.i4seer.com',
    'seerfrights.com': 'frights.i4seer.com',
    'seerwarns.com': 'warns.i4seer.com',
}
OLD_HOST = re.compile(r'(?<![\w@.-])(?:www\.)?(seerworlds\.com|seerfrights\.com|seerwarns\.com)(?![\w.-])', re.I)
WWW_HOME = re.compile(r'(?<![\w@.-])www\.i4seer\.com(?![\w.-])', re.I)
TEXT_SUFFIXES = {'.html', '.css', '.js', '.json', '.py', '.xml', '.webmanifest', '.svg', '.yml', '.yaml'}


def replace_hosts(text, legacy_journey=False):
    text = OLD_HOST.sub(lambda match: MAPPING[match[1].lower()], text)
    text = WWW_HOME.sub('i4seer.com', text)
    if legacy_journey:
        text = text.replace('https://seerjourneys.com', 'https://journey.i4seer.com')
    text = re.sub(r'http://(?=(?:(?:worlds|journey|frights|warns|fairies|stories)\.)?i4seer\.com(?:[/\s\"\'?#]|$))', 'https://', text)
    return text


def prepare():
    counts = {}
    for slug, (folder, domain) in PROJECTS.items():
        site = ROOT.parent / folder
        changed = 0
        for directory, folders, names in os.walk(site):
            folders[:] = [name for name in folders if not name.startswith('.') and name not in {'__pycache__', 'node_modules'}]
            for name in names:
                path = Path(directory) / name
                relative = path.relative_to(site)
                # Keep dated evidence and original artwork prompts as history.
                if relative.parts[0] == 'docs':
                    continue
                selected = path.suffix.lower() in TEXT_SUFFIXES or name in {'CNAME', 'README.md', 'robots.txt'}
                selected = selected or relative.as_posix() == 'press/seer-press-background.txt'
                if not selected or path.resolve() == Path(__file__).resolve() or path.name == 'family_navigation.py':
                    continue
                try:
                    original = path.read_text(encoding='utf-8')
                except (UnicodeError, OSError):
                    continue
                updated = replace_hosts(original, legacy_journey=path.name not in {'collection_feature.py', 'update_collections.py'})
                if updated != original:
                    path.write_text(updated, encoding='utf-8', newline='\n')
                    changed += 1
        cname = site / 'CNAME'
        if cname.read_text(encoding='utf-8').strip() != domain:
            cname.write_text(domain + '\n', encoding='utf-8')
            changed += 1
        note = f'\n## Domain links prepared October 31, 2026\n\nThis local project targets `https://{domain}/`. Website links, metadata and page generators use the i4seer.com collection subdomains. The publisher bar links to i4Seer Home and all six collections, with a compact Collections menu on smaller screens. Family links open in the same tab; Amazon links remain unchanged. Local CNAME files are prepared for the target addresses. Deployment, GitHub Pages settings, DNS, redirects and validation are handled by the site owner. No deployment or validation is performed by this update. Historical verification records in docs retain their original addresses and dates.\n'
        readme = site / 'README.md'
        original = readme.read_text(encoding='utf-8') if readme.exists() else ''
        if '## Domain links prepared October 31, 2026' not in original:
            readme.write_text(original + note, encoding='utf-8', newline='\n')
        counts[folder] = changed
    # Registry values are the source used by every collection's shared feature.
    path = ROOT / 'data/series.json'
    registry = json.loads(path.read_text(encoding='utf-8'))
    for item in registry:
        domain = PROJECTS[item['slug']][1]
        item.update(host=domain, website=f'https://{domain}/')
    path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Internal family cards use normal navigation; purchasing links are separate.
    for template in (ROOT / 'scripts/collection_feature.py', ROOT / 'scripts/build_site.py'):
        original = template.read_text(encoding='utf-8')
        original = original.replace('target="_blank" rel="noopener"', '').replace('↗', '→')
        template.write_text(original, encoding='utf-8', newline='\n')
    subprocess.run([sys.executable, str(ROOT / 'scripts/build_site.py')], check=True)
    subprocess.run([sys.executable, str(ROOT / 'scripts/sync_collection_sites.py')], check=True)
    report = {
        'prepared_on': date(2026, 10, 31).isoformat(),
        'status': 'local files prepared; owner handles deployment, hosting configuration and validation',
        'publisher': 'https://i4seer.com/',
        'collections': {slug: f'https://{domain}/' for slug, (_, domain) in PROJECTS.items() if slug != 'publisher'},
        'legacy_domains': MAPPING,
        'changed_existing_files': counts,
        'navigation': 'i4Seer Home and six collection links, same-tab navigation, mobile Collections menu',
        'not_performed': ['deployment', 'GitHub changes', 'DNS changes', 'redirect configuration', 'validation'],
    }
    (ROOT / 'docs/domain-migration.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print('Prepared local domain links and publisher navigation for all seven websites.')


if __name__ == '__main__':
    prepare()
