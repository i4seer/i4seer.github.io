"""Build the i4Seer publisher hub and its stable collection collages."""
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from build_collection_collage import build_collages
from family_navigation import update_family_navigation

ROOT = Path(__file__).resolve().parents[1]
SERIES = json.loads((ROOT/'data/series.json').read_text(encoding='utf-8'))
BASE = 'https://i4seer.com'
ROUTES = []
SERIES_NAMES = ', '.join(s['name'] for s in SERIES[:-1]) + ', and ' + SERIES[-1]['name']
GROUPS = ('Middle grade', 'Teen & YA', 'Adult')


def e(value):
    return html.escape(str(value),quote=True)


def save(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding='utf-8',newline='\n')


def version(path):
    file = ROOT/path.lstrip('/')
    raw = file.read_bytes()
    if file.suffix in {'.js','.css','.svg'}:
        raw = raw.replace(b'\r\n',b'\n')
    return path + '?v=' + hashlib.sha256(raw).hexdigest()[:12]


def brand():
    return f'<a class="brand" href="/" aria-label="Seer Press home"><img src="{version("/images/seer-press-lockup.png")}" width="500" height="103" alt="Seer Press"></a>'


def header(active):
    links = []
    for link,label in [('/','Home'),('/series/','Collections'),('/the-seer/','The Seer'),('/about/','About'),('/press/','Press room')]:
        current = ' aria-current="page"' if active==link else ''
        links.append(f'<a href="{link}"{current}>{label}</a>')
    return f'''<header class="site-header"><div class="shell header-inner">{brand()}
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="main-nav">Menu</button><nav class="main-nav" id="main-nav" aria-label="Main navigation">{"".join(links)}</nav></div></header>'''


def footer():
    collections = ''.join(f'<a href="{s["website"]}">{e(s["name"])}</a>' for s in SERIES)
    policies = ''.join(f'<a href="/{url}/">{label}</a>' for url,label in [('privacy','Privacy'),('terms','Terms'),('cookie-policy','Cookies'),('affiliate-disclosure','Affiliate disclosure'),('do-not-sell','Do not sell or share')])
    return f'''<footer class="footer"><div class="shell footer-grid"><div>{brand()}<p>An independent fiction imprint of<br>Institute for Seer LLC.</p></div><div><h2>Our collections</h2><div class="footer-series">{collections}</div></div><div><h2>Seer Press</h2><a href="/about/#author">B. Carter</a><a href="/the-seer/">The Seer</a><a href="/press/">Press room</a><a href="/press/#review-copies">Review copies &amp; rights</a><a href="mailto:seer@i4seer.com">seer@i4seer.com</a></div></div><div class="shell footer-meta"><span>© 2026 Institute for Seer LLC</span><nav aria-label="Policies">{policies}</nav></div></footer>'''


def page(route,title,description,content,active='',extra_class='',noindex=False):
    canonical = BASE+route
    social = BASE+version('/images/heroes/seer-press-world.webp' if route=='/the-seer/' else '/images/series/collections-collage.webp')
    schema = {'@context':'https://schema.org','@type':'Organization','name':'Seer Press','legalName':'Institute for Seer LLC',
              'url':BASE+'/','logo':BASE+version('/images/seer-press-lockup.png'),'email':'seer@i4seer.com'}
    structured = '<script type="application/ld+json">'+json.dumps(schema)+'</script>' if route=='/' else ''
    document = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} – i4Seer · Seer Press</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#15211f"><meta name="robots" content="{'noindex,follow' if noindex else 'index,follow'}"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Seer Press"><meta property="og:title" content="{e(title)} – Seer Press"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{e(social)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{version('/favicon-32x32.png')}" type="image/png" sizes="32x32"><link rel="alternate icon" href="{version('/favicon.ico')}"><link rel="stylesheet" href="{version('/style.css')}">{structured}
<script defer data-domain="i4seer.com" src="https://plausible.io/js/script.js"></script><script defer src="{version('/site.js')}"></script></head><body><a class="skip" href="#main">Skip to content</a>{header(active)}<main id="main" class="{extra_class}">{content}</main>{footer()}</body></html>\n'''
    save(ROOT/'404.html' if route=='/404.html' else ROOT/route.strip('/')/'index.html',document)
    if not noindex:
        ROUTES.append(route)


def book_link(s):
    return s['website'].rstrip('/') + s['book_path']


def cover(s):
    return f'<img src="{version(s["cover"])}" width="{s["cover_width"]}" height="{s["cover_height"]}" alt="{e(s["cover_title"])} cover" loading="lazy" decoding="async">'


def art(s, large=False):
    key,prefix = ('image','') if large else ('preview','preview_')
    responsive = ''
    if large:
        responsive = f' srcset="{version(s["preview"])} {s["preview_width"]}w, {version(s["image"])} {s["width"]}w" sizes="100vw"'
    priority = 'fetchpriority="high"' if large else 'loading="lazy"'
    return f'<img src="{version(s[key])}"{responsive} alt="{e(s["alt"])}" width="{s[prefix+"width"]}" height="{s[prefix+"height"]}" {priority} decoding="async">'





def publisher_hero():
    image = version('/images/heroes/seer-press-world.webp')
    small = version('/images/heroes/seer-press-world-small.webp')
    return f'''<section class="publisher-hero" aria-labelledby="press-hero-title"><picture class="publisher-hero-picture"><img src="{image}" srcset="{small} 1024w, {image} 1774w" sizes="100vw" width="1774" height="887" alt="A winding road connects a twilight river town, swamp cabin, black horse, orchard bridge and misty school. A glossy black Dot floats beside a blue-leaved tree." loading="eager" fetchpriority="high" decoding="async"></picture><div class="shell publisher-hero-copy"><p class="kicker">Welcome to Seer Press</p><h1 id="press-hero-title">Many worlds.<br><em>One storyteller.</em></h1><a class="btn" href="#publisher-introduction">Find your story <span aria-hidden="true">↓</span></a></div></section>'''


def publisher_intro():
    selected = [SERIES[index] for index in (0, 1, 4, 7)]
    scenes = ''.join('<div class="press-world">' + art(s).replace('alt="' + e(s['alt']) + '"', 'alt="Artwork from ' + e(s['name']) + '"') + '</div>' for s in selected)
    return f'''<section class="publisher-intro" id="publisher-introduction" aria-labelledby="publisher-title"><div class="shell publisher-layout"><div class="publisher-copy"><p class="kicker">Seer Press · Fiction by B. Carter</p><h2 id="publisher-title">Find the story<br><em>that draws you in.</em></h2><p class="publisher-lede">Fantasy, adventure, folklore, mystery, suspense and horror. Eight collections for readers from middle grade to adult, each with a world of its own.</p><div class="button-row"><a class="btn btn-navy" href="#series">Explore the collections <span aria-hidden="true">↓</span></a><a class="text-link" href="/about/">About Seer Press <span aria-hidden="true">→</span></a></div></div><figure class="press-worlds" aria-label="Artwork from the Seer Press collections"><div class="press-world-grid">{scenes}</div><figcaption>Many worlds. Many ways in.</figcaption></figure></div></section>'''


def audience_choices(grid_id):
    buttons = ''.join(f'<button type="button" data-group="{e(group)}" aria-pressed="{str(index == 0).lower()}" aria-controls="{grid_id}">{e(group)}</button>' for index, group in enumerate(('All collections', *GROUPS)))
    return f'<div class="filter-bar" hidden><div role="group" aria-label="Choose a reading audience">{buttons}</div><span role="status" aria-live="polite" data-results>{len(SERIES)} collections</span></div>'


def shelf_items(id_prefix=''):
    items=[]
    for s in SERIES:
        completion = '<span class="shelf-status">Complete series</span>' if s.get('series_complete') else ''
        groups = '|'.join(s['reader_groups'])
        audience = ' · '.join(s['reader_groups'])
        items.append(f'''<article class="shelf-item" id="{id_prefix}{s['slug']}" data-readers="{e(groups)}"><a class="shelf-book" href="{s['website']}" aria-label="Explore {e(s['name'])}"><div class="collection-cover">{cover(s)}</div><div class="collection-copy"><p class="shelf-audience">{e(audience)}</p><h3>{e(s['name'])}</h3><p class="shelf-hook">{e(s['tagline'])}</p>{completion}<span class="shelf-explore">Explore the series <span aria-hidden="true">↗</span></span></div></a></article>''')
    return ''.join(items)


def shelf():
    return f'''<section class="section shelf-section" id="series" data-collection-browser><div class="shell"><div class="section-heading"><div><p class="kicker">The Seer Press collections</p><h2>Find your next series.</h2></div><p>Start with a cover that catches your eye, or choose a reading audience.</p></div>{audience_choices('home-collections')}<div class="shelf-grid" id="home-collections">{shelf_items()}</div></div></section>'''


def card(s, mode):
    title = e(s['name'])
    meta = f'<p class="kicker">{e(s["category"])}' + (' · Complete series' if s.get('series_complete') else '') + '</p>'
    if mode=='press':
        return f'''<article class="press-entry" id="{s["slug"]}"><div class="press-thumb">{art(s)}</div><div>{meta}<h3>{title}</h3><p>{e(s["cover_title"])}</p><div class="dl-links"><a href="{version(s["image"])}" download="{s["slug"]}-art.webp" aria-label="Download {title} artwork">Artwork ↓</a><a href="{version(s["cover"])}" download="{s["slug"]}-cover.webp" aria-label="Download the cover of {e(s["cover_title"])}">Cover ↓</a><a href="{s["website"]}">Series site ↗</a></div></div></article>'''
    status = s.get('development_note','')
    if s.get('status')=='unannounced':
        status = 'Publication details to be announced. '+status
    status_line = f'<p class="status-note">{e(status)}</p>' if status else ''
    groups = '|'.join(s['reader_groups'])
    return f'''<article class="directory-entry" id="{s["slug"]}" data-readers="{e(groups)}"><a class="scene-link" href="{s["website"]}" aria-label="Explore {title}">{art(s)}</a>
<div class="entry-copy">{meta}<h2><a href="{s["website"]}">{title}</a></h2><p>{e(s["description"])}</p><p class="readers">{e(s["audience"])} · {e(s["highlights"][0])}</p>{status_line}
<div class="entry-links"><a class="text-link" href="{s["website"]}">Explore {title} ↗</a><a href="{book_link(s)}">{e(s["cover_title"])} ↗</a></div></div></article>'''


def grid(mode):
    grid_id = ' id="collection-directory"' if mode == 'directory' else ''
    return '<div class="'+('press-grid' if mode=='press' else 'directory-grid')+'"'+grid_id+'>'+''.join(card(s,mode) for s in SERIES)+'</div>'


def hero(eyebrow,title,description):
    return f'<section class="subhero"><div class="shell"><p class="kicker">{e(eyebrow)}</p><h1>{title}</h1><p class="lede">{e(description)}</p></div></section>'


AUTHOR='''<article class="author-note"><p class="eyebrow">In the author’s words</p><h2 id="about-author-title">B. Carter</h2><p class="author-lede">I write the kind of books I enjoy — full of wonder, big questions, and just enough answers to keep the pages turning.</p><p>When I’m not writing, I’m usually reading, walking, or staring at the sky, letting a new idea take shape.</p><p>I live with too many books, not enough shelves, and a strong policy of leaving the hall light on.</p><p>Thanks for joining the journey. There’s always more to see.</p><p class="signature">B. Carter</p></article>'''
BOILERPLATE=f'Seer Press is the independent publishing imprint of Institute for Seer LLC. Its original fiction spans fantasy, adventure, dark folklore, supernatural and psychological horror, science fiction horror, mystery, and suspense. Written by B. Carter, its collections include {SERIES_NAMES}. Each has a dedicated website with current books, publication news, and available editions.'
BOILERPLATE += ''.join(' ' + s['completion_summary'] for s in SERIES if s.get('completion_summary'))
BIO='\n\n'.join(html.unescape(p) for p in re.findall(r'<p(?: class="author-lede")?>(.*?)</p>',AUTHOR,re.S))
BIO_HTML=''.join('<p>'+e(p)+'</p>' for p in BIO.split('\n\n'))


def home_page():
    photo = version('/images/author/the-scarecrows-know-your-name.webp')
    small = version('/images/author/the-scarecrows-know-your-name-small.webp')
    author_image = (f'<img src="{photo}" srcset="{small} 640w, {photo} 1600w" '
                    'sizes="(max-width: 760px) 100vw, 50vw" width="1600" height="1178" '
                    'alt="A smiling scarecrow stands in a moonlit cornfield beside a farmhouse with lit windows." '
                    'loading="lazy" decoding="async">')
    note = f'''<section class="author-band"><div class="author-art">{author_image}</div><div class="author-excerpt"><p class="kicker">An independent press · One curious storyteller</p><p class="publisher-note">Seer Press is the fiction imprint of Institute for Seer LLC. Its collections are written by B. Carter, with stories that range from first adventures to the darker questions of adult life.</p><blockquote>“I live with too many books, not enough shelves, and a strong policy of leaving the hall light on.”</blockquote><a class="text-link" href="/about/#author">Meet the author →</a></div></section>'''
    page('/','Stories & collections',f'Find your next story with Seer Press. Explore fantasy, adventure, folklore, mystery, suspense and horror by B. Carter: {SERIES_NAMES}.',publisher_hero()+publisher_intro()+shelf()+note,'/')


def directory_page():
    intro = hero('Seer Press','The collections','Eight ways into the fiction of B. Carter, from a child’s first encounter with the uncanny to the quieter horrors of adult life.')
    contents = '<section class="directory section" data-collection-browser><div class="shell">' + audience_choices('collection-directory') + grid('directory') + '</div></section>'
    page('/series/','Collections',f'Explore {len(SERIES)} Seer Press collections by reading audience and find a first book in each.',intro+contents,'/series/')


def about_page():
    scenes = []
    scene_details = [
        ('seer-worlds', 'Wonder.', 'A blue-leaved tree and the floating Dot on a cliff above a misty valley.'),
        ('seer-stories', 'Mystery.', 'A figure beside a lamplit boathouse watches a dark river.'),
        ('seer-after-dark', 'Dread.', 'A beam of light cuts through a dark orchard above a wooden footbridge.'),
    ]
    for slug, label, alt in scene_details:
        s = next(item for item in SERIES if item['slug'] == slug)
        image = f'<img src="{version(s["preview"])}" width="{s["preview_width"]}" height="{s["preview_height"]}" alt="{e(alt)}" loading="eager" decoding="async">'
        scenes.append(f'<div class="about-scene about-scene-{slug}">{image}<span>{label}</span></div>')
    intro = f'''<section class="about-opening" aria-labelledby="about-title"><div class="shell about-opening-layout"><div class="about-opening-copy"><p class="kicker">About Seer Press</p><h1 id="about-title">For readers who<br>always wonder<br><em>what happens next.</em></h1><p class="about-opening-lede">Impossible worlds. Strange roads. Forgotten folklore. Ordinary lives with something unexpected just beneath the surface.</p><p class="about-identity">Seer Press is the independent fiction imprint of Institute for Seer LLC, home to {len(SERIES)} collections by B. Carter.</p><div class="button-row"><a class="btn" href="#about-collections">Choose your story <span aria-hidden="true">↓</span></a><a class="text-link" href="#author">Meet B. Carter <span aria-hidden="true">→</span></a></div></div><figure class="about-montage"><div class="about-scene-grid">{''.join(scenes)}</div><figcaption>One storyteller. Many ways in.</figcaption></figure></div></section>'''
    completed = ''.join(f'<a href="{s["website"]}">{e(s["name"])} · {s["series_total"]} books <span aria-hidden="true">↗</span></a>' for s in SERIES if s.get('series_complete'))
    reasons = f'''<section class="section about-reasons" aria-labelledby="about-reasons-title"><div class="shell"><div class="section-heading"><div><p class="kicker">What you’ll find here</p><h2 id="about-reasons-title">Follow your curiosity.</h2></div><p>A first adventure, a complete mystery, or a world worth staying in a little longer.</p></div><div class="about-reason-grid"><article><span class="about-number" aria-hidden="true">01</span><h3>Room to grow.</h3><p>Start with wonder and adventure for younger readers. Follow the collections into folklore, mystery, suspense, and horror for teens and adults.</p></article><article><span class="about-number" aria-hidden="true">02</span><h3>Your way to read.</h3><p>Choose a standalone novel for a complete story in one book, or follow a connected series and watch the larger picture emerge.</p></article><article><span class="about-number" aria-hidden="true">03</span><h3>A journey you can finish.</h3><p>Journey and Let It In are complete, with every novel published. Begin at book one and read through to the ending.</p><div class="about-complete-links">{completed}</div></article></div></div></section>'''
    collections = f'''<section class="section about-collections" id="about-collections" aria-labelledby="about-collections-title"><div class="shell"><div class="section-heading"><div><p class="kicker">Find your kind of story</p><h2 id="about-collections-title">Which door will you open?</h2></div><p>From younger readers to adults, each collection has a voice and a world of its own. Start wherever your curiosity leads.</p></div><div class="shelf-grid">{shelf_items('about-')}</div><div class="about-directory-link"><a class="text-link" href="/series/">Browse by reading audience <span aria-hidden="true">→</span></a></div></div></section>'''
    author_image = f'<img src="{version("/images/author/the-scarecrows-know-your-name.webp")}" srcset="{version("/images/author/the-scarecrows-know-your-name-small.webp")} 640w, {version("/images/author/the-scarecrows-know-your-name.webp")} 1600w" sizes="(max-width:760px) 100vw, 50vw" width="1600" height="1178" alt="A smiling scarecrow stands in a moonlit cornfield beside a farmhouse with lit windows." loading="lazy" decoding="async">'
    author = f'''<section class="section about-author" id="author" aria-labelledby="about-author-title"><div class="shell about-author-layout"><figure class="about-author-art">{author_image}<figcaption>A little wonder. A little unease. Artwork from Seer Frights.</figcaption></figure>{AUTHOR}</div></section>'''
    invitation = '''<section class="about-invitation" aria-labelledby="about-invitation-title"><div class="shell"><p class="kicker">Wonder, mystery, or something darker?</p><h2 id="about-invitation-title">Your next story is waiting.</h2><p>Find a collection that draws you in, then step into its world.</p><a class="btn" href="/series/">Explore the collections <span aria-hidden="true">→</span></a></div></section>'''
    contact = '''<section class="section about-correspondence" aria-labelledby="correspondence-title"><div class="shell about-contact-layout"><div><p class="kicker">Get in touch</p><h2 id="correspondence-title">Correspondence</h2></div><div><p>Readers can write to Seer at <a href="mailto:seer@i4seer.com">seer@i4seer.com</a>.</p><p>For review copies, interviews, or rights, contact <a href="mailto:seer@i4seer.com">seer@i4seer.com</a>.</p><a class="text-link" href="/press/">Press room <span aria-hidden="true">→</span></a></div></div></section>'''
    page('/about/','About Seer Press & B. Carter','Meet Seer Press and B. Carter. Find fantasy, adventure, folklore, mystery, suspense and horror across eight collections for younger readers through adults.',intro+reasons+collections+author+invitation+contact,'/about/','about-page')


def the_seer_page():
    roles = {
        'seer-worlds': ('Question the ordinary.', 'The Dot arrives in worlds shaped by a rule everyone else has learned to accept. Its patient, literal questions make those assumptions visible—and open the way to a larger mystery.'),
        'journey': ('See beyond the map.', 'Sam Calder follows roads beyond the known map. Discovery becomes responsibility as he learns to understand, maintain, and share the connections between people and places.'),
        'seer-frights': ('Notice the first wrong thing.', 'An ordinary place has a dangerous rule. A child notices what adults have overlooked, and a familiar object, a shortcut, or a friendly invitation becomes something to question.'),
        'seer-fairies': ('Remember the old agreement.', 'The compact-keeper follows bargains that still bind a world which has forgotten their rules. Recognizing what lives beside us is the beginning of understanding what it asks.'),
        'seer-stories': ('Read the detail that matters.', 'A letter, a record, a practiced skill: small details reveal what appearances conceal. Looking closely can uncover a truth, and carrying that truth brings responsibilities of its own.'),
        'seer-warns': ('Hear the shape of what is coming.', 'A stranger names the shape of a coming loss. The warning makes the choice legible. Acting on it remains the responsibility of the person who heard it.'),
        'seer-after-dark': ('Listen to the witness.', 'Accounts of strange encounters are kept rather than explained away. Each witness preserves the detail that changed a familiar place, while the histories behind the legends offer another way to look.'),
        'let-it-in': ('Look beyond reassurance.', 'Help brings practical benefits and unfamiliar intentions. Ordinary families have to see who is shaping their choices—and what their trust has made possible.'),
    }
    cards = []
    for s in SERIES:
        heading, copy = roles.get(s['slug'], ('A different way of seeing.', s['readerHook']))
        picture = art(s).replace('alt="' + e(s['alt']) + '"', 'alt="Artwork from ' + e(s['name']) + '"')
        audience = ' · '.join(s['reader_groups'])
        cards.append(f'''<article class="seer-collection" id="{s['slug']}"><a class="seer-collection-art" href="{s['website']}" aria-label="Explore {e(s['name'])}">{picture}</a><p class="kicker">{e(audience)}</p><h3>{e(s['name'])}</h3><p class="seer-role">{e(heading)}</p><p>{e(copy)}</p><a class="text-link" href="{s['website']}">Explore the collection <span aria-hidden="true">↗</span></a></article>''')
    landscape = version('/images/heroes/seer-press-world.webp')
    small = version('/images/heroes/seer-press-world-small.webp')
    opening = f'''<section class="seer-opening" aria-labelledby="seer-title"><div class="shell seer-opening-layout"><div><p class="kicker">The thread across Seer Press</p><h1 id="seer-title">The Seer.</h1><p class="seer-lede">Look closer. A world, a rule, a warning—everything changes when someone begins to see.</p><a class="btn" href="#seer-collections">Across the collections <span aria-hidden="true">↓</span></a></div><figure class="seer-opening-art"><img src="{landscape}" srcset="{small} 1024w, {landscape} 1774w" sizes="(max-width:760px) 100vw, 55vw" width="1774" height="887" alt="A winding road connects a twilight river town, swamp cabin, black horse, orchard bridge and misty school. A glossy black Dot floats beside a blue-leaved tree." fetchpriority="high" decoding="async"><figcaption>Different places. Different lives. A reason to look again.</figcaption></figure></div></section>'''
    jumps = '<nav class="page-jump shell" aria-label="Explore The Seer"><a href="#the-idea">The idea</a><a href="#seeing-and-choosing">Seeing &amp; choosing</a><a href="#seer-collections">Across the collections</a></nav>'
    idea = '''<section class="section" id="the-idea" aria-labelledby="seer-idea-title"><div class="shell split-copy"><div><p class="kicker">The question beneath the stories</p><h2 id="seer-idea-title">Seeing is where<br>the story begins.</h2></div><div class="prose"><p>Across Seer Press, the Seer gives a name to a shared impulse: notice what others pass by, question what has become ordinary, and face what that knowledge asks of you.</p><p>That impulse takes different forms: a traveler asking simple questions, a keeper remembering old bargains, a calm stranger with an unwelcome warning. It also lives in careful work, witness, and the moment a familiar explanation stops being enough.</p><p>Each collection has its own characters and rules. What connects them here is the act of seeing—and the choices it makes possible.</p></div></div></section>'''
    principles = '''<section class="section paper" id="seeing-and-choosing" aria-labelledby="seer-choice-title"><div class="shell"><div class="section-heading"><div><p class="kicker">From attention to action</p><h2 id="seer-choice-title">What follows the seeing?</h2></div><p>Knowing changes the choice. It does not make the choice for you.</p></div><div class="seer-principles"><article><span aria-hidden="true">01</span><h3>Notice.</h3><p>A strange detail. An accepted rule. A familiar face that no longer feels familiar. The first movement is attention.</p></article><article><span aria-hidden="true">02</span><h3>Understand.</h3><p>An encounter gives a name to something a character has not yet understood—or has been trying to put aside.</p></article><article><span aria-hidden="true">03</span><h3>Choose.</h3><p>The person who can see must still decide what to ask, whom to believe, and what to do. The story lives in that response.</p></article></div></div></section>'''
    collections = f'''<section class="section" id="seer-collections" aria-labelledby="seer-collections-title"><div class="shell"><div class="section-heading"><div><p class="kicker">Different ways of seeing</p><h2 id="seer-collections-title">One question.<br>Many kinds of story.</h2></div><p>Explore the collections from younger readers through adults, each with its own way of making the familiar new.</p></div><div class="seer-collection-grid">{''.join(cards)}</div></div></section>'''
    closing = '''<section class="about-invitation" aria-labelledby="seer-begin-title"><div class="shell"><p class="kicker">Follow your curiosity</p><h2 id="seer-begin-title">What will you notice first?</h2><p>Choose a world, a road, a mystery, or something darker. Every collection offers a place to begin.</p><a class="btn" href="/series/">Find your next collection <span aria-hidden="true">→</span></a></div></section>'''
    page('/the-seer/','The Seer','Explore the idea of the Seer across all eight Seer Press collections: curiosity, forgotten rules, warnings, witnesses, and the choices that follow seeing clearly.',opening+jumps+idea+principles+collections+closing,'/the-seer/','seer-page')


build_collages(ROOT)
home_page()
directory_page()
the_seer_page()
about_page()

press = hero('For reviewers & booksellers','The press room','Series artwork, book covers, publisher background, and contacts for review copies, interviews, and rights.')
press += '''<nav class="page-jump shell" aria-label="Press resources"><a href="#series-artwork">Art &amp; covers</a><a href="#publisher">Publisher</a><a href="#author-bio">Author</a><a href="#review-copies">Contact</a></nav>'''
press += '<section class="section" id="series-artwork"><div class="shell"><div class="section-heading"><div><p class="kicker">Press downloads</p><h2>Artwork &amp; jackets</h2></div><p>WebP files. Please credit series artwork to Seer Press.</p></div>'+grid('press')+'</div></section>'
press += '''<section class="section paper" id="publisher"><div class="shell split-copy"><div><p class="kicker">Publisher background</p><h2>Seer Press</h2></div><div class="prose"><p>'''+e(BOILERPLATE)+'''</p><a class="text-link" href="/press/seer-press-background.txt" download>Download publisher &amp; author background ↓</a></div></div></section>
<section class="section" id="author-bio"><div class="shell split-copy"><div><p class="kicker">Author background</p><h2>B. Carter</h2></div><div class="prose">'''+BIO_HTML+'''<a class="text-link" href="/about/#author">Read the author’s note →</a></div></div></section>
<section class="section paper"><div class="shell split-copy"><h2>Names &amp; credits</h2><div class="prose"><p><strong>Seer Press</strong> is the imprint. <strong>Institute for Seer LLC</strong> is the legal entity. <strong>i4Seer</strong> uses a lowercase i, numeral 4, and capitalized Seer.</p><p>The collections are '''+e(SERIES_NAMES)+'''. Please credit series artwork to Seer Press.</p></div></div></section>
<section class="ink-band" id="review-copies"><div class="shell"><div><p class="kicker">Review copies, interviews &amp; rights</p><h2>Contact the press</h2><p>Include the title or series, your outlet, and any deadline.</p></div><a class="btn" href="mailto:seer@i4seer.com">seer@i4seer.com ↗</a></div></section>'''
page('/press/','Press room','Download book covers and series artwork and contact Seer Press for review copies or rights.',press,'/press/')

save(ROOT/'press/seer-press-background.txt','SEER PRESS\n\n'+BOILERPLATE+'\n\nB. CARTER\n\n'+BIO+'\n\nPRESS CONTACT\nseer@i4seer.com\nhttps://i4seer.com/press/\n\nCOLLECTION WEBSITES\n'+''.join(s['name']+': '+s['website']+'\n' for s in SERIES))
for legal in json.loads((ROOT/'data/legal-pages.json').read_text(encoding='utf-8')):
    page('/'+legal['slug']+'/',html.unescape(legal['title']).rstrip('.'),html.unescape(legal['description']),legal['body'],extra_class='legal-content')
page('/404.html','Page not found','Return to the Seer Press collections.',hero('404','Page not found','We couldn’t find that page. The collection directory is a good place to start.')+'<section class="section"><div class="shell button-row"><a class="btn btn-navy" href="/series/">Explore the collections →</a><a class="text-link" href="/">Back home</a></div></section>',noindex=True)
redirects=[('/standalone/','https://stories.i4seer.com/','Seer Stories'),('/series/seer-fairies/','https://fairies.i4seer.com/','Seer Fairies'),('/books/','/series/','the collections')]
for route,target,name in redirects:
    canonical=BASE+target if target.startswith('/') else target
    save(ROOT/route.strip('/')/'index.html',f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Continue to {e(name)} — Seer Press</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="{canonical}"><meta http-equiv="refresh" content="0; url={target}"></head><body><main><h1>{e(name)} has a new home.</h1><p><a href="{target}">Continue to {e(name)} →</a></p></main></body></html>\n')
cfg=json.loads((ROOT/'staticwebapp.config.json').read_text(encoding='utf-8'))
old_routes={v for p,_,_ in redirects for v in [p,p.rstrip('/')]}
cfg['routes']=[{'route':v,'redirect':target,'statusCode':301} for p,target,_ in redirects for v in [p.rstrip('/'),p]]+[r for r in cfg['routes'] if r['route'] not in old_routes]
save(ROOT/'staticwebapp.config.json',json.dumps(cfg,indent=2)+'\n')
xml=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for route in ROUTES:ET.SubElement(ET.SubElement(xml,'url'),'loc').text=BASE+route
save(ROOT/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(xml,encoding='unicode')+'\n')
save(ROOT/'robots.txt','User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
print(f'Built {len(ROUTES)+1} pages and three legacy redirects; {len(SERIES)} independent collection websites.')
update_family_navigation(ROOT)
