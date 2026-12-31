"""Check generated pages, local links, shared registry, redirects, and source art."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,sys,html
ROOT=Path(__file__).resolve().parents[1];ERRORS=[]
class Document(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[];self.h1=0;self.images=[];self.canonicals=[];self.stack=[];self.nesting=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append(tag)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='img':self.images.append(a)
        if tag=='link' and a.get('rel')=='canonical':self.canonicals.append(a['href'])
        for key in ['href','src']:
            if a.get(key):self.links.append(a[key])
    def handle_endtag(self,tag):
        if tag in self.stack:
            if self.stack[-1]!=tag:self.nesting.append((tag,self.stack[-1]))
            self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
        else:self.nesting.append(('unexpected',tag))
docs={}
for path in ROOT.rglob('*.html'):
    if any(x.startswith('.') for x in path.relative_to(ROOT).parts):continue
    doc=Document();raw=path.read_text(encoding='utf-8');doc.feed(raw);docs[path]=doc
    if doc.h1!=1:ERRORS.append(f'{path}: expected one H1')
    if len(doc.ids)!=len(set(doc.ids)):ERRORS.append(f'{path}: duplicate IDs')
    if len(doc.canonicals)!=1:ERRORS.append(f'{path}: canonical')
    if doc.nesting or doc.stack:ERRORS.append(f'{path}: HTML nesting {doc.nesting} {doc.stack}')
    if 'window.SEER_SERIES' in raw or 'data-series-grid' in raw or 'Standalone Novels' in raw:ERRORS.append(f'{path}: stale catalog')
    for image in doc.images:
        if not all(image.get(k) for k in ['src','alt','width','height']):ERRORS.append(f'{path}: image metadata')
refs=0
for path,doc in docs.items():
    for link in doc.links:
        u=urlsplit(link)
        if u.scheme or u.netloc:continue
        target=ROOT/unquote(u.path.lstrip('/')) if u.path.startswith('/') else path.parent/unquote(u.path)
        if not u.path:target=path
        if target.is_dir():target=target/'index.html'
        refs+=1
        if not target.exists():ERRORS.append(f'{path}: missing {link}')
        if u.fragment and target in docs and unquote(u.fragment) not in docs[target].ids:ERRORS.append(f'{path}: fragment {link}')
for asset in json.loads((ROOT/'docs/artwork-sources.json').read_text()):
    if hashlib.sha256((ROOT/asset['asset']).read_bytes()).hexdigest()!=asset['sha256']:ERRORS.append('Art mismatch: '+asset['series'])
    if hashlib.sha256(Path(asset['source']).read_bytes()).hexdigest()!=asset['source_sha256']:ERRORS.append('Source artwork changed: '+asset['series'])
series=json.loads((ROOT/'data/series.json').read_text(encoding='utf-8'))
assert series and len(series)==len({s['website'] for s in series})==len({s['slug'] for s in series})
home=(ROOT/'index.html').read_text(encoding='utf-8')
assert home.count('class="shelf-book"') == len(series)
assert all(s['website']=='https://'+s['host']+'/' for s in series)
assert 'id="publisher-title"' in home and 'Find the story' in home
assert 'Featured book' not in home and 'feature-books' not in home
assert 'data-collection-browser' in home and 'id="home-collections"' in home
for label in ['All collections','Middle grade','Teen & YA','Adult']:
    assert 'data-group="'+html.escape(label,quote=True)+'"' in home
assert [m for m in re.findall(r'<article class="shelf-item" id="([^"]+)"',home)] == [s['slug'] for s in series]
for s in series:
    assert s['cover'] in home
    assert home.count('class="shelf-book" href="'+s['website']+'"') == 1
    item = re.search(r'<article class="shelf-item" id="'+re.escape(s['slug'])+r'"[^>]*>(.*?)</article>',home,re.S)[1]
    assert '<h3>'+html.escape(s['name'],quote=True)+'</h3>' in item
    assert 'class="shelf-series"' not in item
    assert 'data-readers="'+html.escape('|'.join(s['reader_groups']),quote=True)+'"' in home
    assert html.escape(s['tagline'],quote=True) in item
    assert ('Complete series' in item) == bool(s.get('series_complete'))
    assert s['website'].rstrip('/')+s['book_path'] not in item
for route, required in [('index.html','cover'),('series/index.html','preview'),('press/index.html','image')]:
    raw=(ROOT/route).read_text(encoding='utf-8')
    assert all(s['website'] in raw and s[required] in raw for s in series)
    assert '/standalone/' not in raw and '/series/seer-fairies/' not in raw
for s in series:
    press = docs[ROOT/'press/index.html']
    assert all(any(urlsplit(ref).path == s[key] for ref in press.links) for key in ('cover','image'))
    assert s['reader_groups'] and s['slug'] in docs[ROOT/'series/index.html'].ids
for policy in json.loads((ROOT/'data/legal-pages.json').read_text(encoding='utf-8')):
    assert policy['body'] in (ROOT/policy['slug']/'index.html').read_text(encoding='utf-8')
css=(ROOT/'style.css').read_text(encoding='utf-8')
for url in re.findall(r"url\(['\"]?([^)'\"]+)",css):
    assert (ROOT/url.lstrip('/')).exists(),url
assert len(docs)==14
if ERRORS:print('\n'.join(ERRORS));sys.exit(1)
print(f'PASS: {len(docs)} pages/redirects, {refs} local links and assets, {len(series)} series, {len(series)*3} current artwork exports, unique IDs, valid nesting, metadata and CSS assets.')

# The shared image exports grow automatically with the publisher registry.
collage=json.loads((ROOT/'docs/collection-collage.json').read_text(encoding='utf-8'))
assert collage['collections']==len(series)
for asset in collage['assets']:
    assert hashlib.sha256((ROOT/asset['asset']).read_bytes()).hexdigest()==asset['sha256']
    assert [item['slug'] for item in asset['covers']]==[item['slug'] for item in series]
print('PASS: shared cover collages match the complete publisher registry.')
