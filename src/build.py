"""Builds guides.10boot.com into ../site from the Markdown files in ../guides.
    python3 src/build.py            the public site
    python3 src/build.py --drafts   also builds guides marked "draft: true", for a preview
A guide marked "placeholder: true" is on the site, but search engines are asked to skip it.
Needs: pip install -r requirements.txt
Every guide is checked first. If one breaks the format, the build stops and says what to fix."""
import datetime, glob, hashlib, json, os, re, shutil, struct, sys
from html import escape as h
import markdown, yaml
import construction, counter, diagram, switcher
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SITE, OUT = 'https://guides.10boot.com', '../site'
MAIN, CLAN = 'https://10boot.com/', 'https://bootcamp.10boot.com/'
DISCORD, YT = 'https://discord.com/invite/3hx3jBcs7Z', 'https://www.youtube.com/@10boot'
TWITCH = 'https://www.twitch.tv/10boottv'
# shown on raids, on guides with "group: true", and on group bosses in the boss finder
GROUP = f'If you\'re struggling to find a group to do this content with, get involved in our <a href="{DISCORD}">community Discord server</a>.'
NAME = '10Boot Guides'
LOGO = f'<img class="me" src="/assets/avatar.webp" width="40" height="40" alt=""><b class="rs">{NAME}</b>'
FINDER = '/boss-finder/'
# bosses that slide through the home page's Boss Finder panel. The timing in guides.css is for 8
PARADE = ['Brutus', 'Scurrius', 'RoyalTitans', 'MoonsOfPerilBloodMoon', 'TzTokJad', 'Zulrah', 'Vorkath', 'TzKalZuk']
# the home page's right-click menu, in the game's own words and colours: n is an NPC (yellow), s is scenery (cyan), i is an item (orange)
OPTIONS = [('Attack', 'Brutus', '/brutus/', 'n'), ('Attack', 'Scurrius', '/scurrius/', 'n'), ('Join', 'Bootcamp Discord', DISCORD, 'n')]
# address: (menu name, page heading, description, sections every guide must have, in this order)
CATEGORIES = {
    'bosses': ('Bosses', 'OSRS boss guides', 'Simple Old School RuneScape boss guides for beginner and mid-level players: gear, prayers, phases and loot.',
               ['Before you go', 'Gear', 'Getting there', 'The fight', 'Loot', 'Common questions']),
    'raids': ('Raids', 'OSRS raid guides', 'Old School RuneScape raid guides for learners: what to bring, each room in order, and the mistakes to avoid.',
              ['Before you go', 'Gear', 'Getting there', 'Room by room', 'Loot', 'Common questions']),
    'gear': ('Gear', 'OSRS gear guides', 'What to upgrade next in Old School RuneScape, in an order that makes sense on a normal budget.', ['Common questions']),
    'basics': ('Basics', 'Learn OSRS PvM', 'The basics of Old School RuneScape PvM, explained simply: prayers, movement, switching and more.', ['Common questions']),
}
SLOTS = ['head', 'cape', 'neck', 'ammo', 'weapon', 'body', 'shield', 'legs', 'hands', 'feet', 'ring']
WORN = {'Weapon': ['weapon', 'ammo', 'shield'], 'Armour': ['head', 'body', 'legs', 'hands', 'feet'], 'Extras': ['cape', 'neck', 'ring']}    # rows under the equipment
BAG = ['Melee switch', 'Ranged switch', 'Magic switch', 'Special weapons', 'Tools', 'Potions', 'Food', 'Runes and teleports']        # rows under the inventory, and the order of the slots
MAX_WORDS, RAID_WORDS = 1500, 2000   # past this a guide is an information dump. Split it in two.
SEARCH_FROM = 6    # the home page shows a search box once there are this many guides
day = lambda d: f'{d.day} {d:%B %Y}'

def png(name, scale=2, alt=''):
    with open(f'icons/{name}.png', 'rb') as f: w, t = struct.unpack('>II', f.read(24)[16:])
    return f'<img class="ic" src="/icons/{name}.png" width="{w * scale}" height="{t * scale}" alt="{h(alt)}">'

def read(path):
    """One guide as a dict, or a list of what is wrong with it."""
    slug, text, bad = os.path.basename(path)[:-3], open(path, encoding='utf-8').read(), []
    parts = text.split('---\n', 2)
    if len(parts) < 3 or parts[0]: return None, ['the settings between the two --- lines are missing']
    g, body = yaml.safe_load(parts[1]), parts[2]
    missing = [k for k in ('title', 'seo_title', 'description', 'category', 'updated', 'icon', 'intro', 'glance', 'short', 'sources') if not g.get(k) and not (k == 'sources' and g.get('placeholder'))]
    if missing: return None, ['missing settings: ' + ', '.join(missing)]
    if not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', slug) or slug in CATEGORIES or slug == FINDER.strip('/'): bad.append('the file name must be lowercase words joined by dashes, and not a category name or boss-finder')
    if g['category'] == 'bosses' and type(g.get('group')) is not bool and not g.get('placeholder'): bad.append('group must be true (fought in a group) or false')
    if g['category'] not in CATEGORIES: return None, bad + ['category must be one of: ' + ', '.join(CATEGORIES)]
    if len(g['seo_title']) > 60: bad.append(f"seo_title is {len(g['seo_title'])} characters, the limit is 60")
    if not 70 <= len(g['description']) <= 170: bad.append(f"description is {len(g['description'])} characters, aim for 70 to 170")
    if type(g['updated']) is not datetime.date: bad.append('updated must be a date like 2026-12-26')
    if not 4 <= len(g['glance']) <= 9: bad.append('glance needs 4 to 9 facts')
    if not 3 <= len(g['short']) <= 5: bad.append('short needs 3 to 5 points')
    if g.get('video') and not all(g['video'].get(k) for k in ('id', 'title', 'date')): bad.append('video needs an id, title and date')
    heads, want = re.findall(r'^## (.+?)\s*$', body, re.M), CATEGORIES[g['category']][3]
    if [x for x in heads if x in want] != want: bad.append('it needs these ## sections, in this order: ' + ', '.join(want))
    if len(heads) > 9: bad.append(f'{len(heads)} sections is too many to scan, the limit is 9')
    if re.search(r'^# ', body, re.M): bad.append('use ## and ### for headings, the title already is the main heading')
    diagrams = []
    def draw(m):
        d, wrong = diagram.parse(m[1])
        bad.extend(wrong)
        if wrong: return ''
        diagrams.append(d)
        return diagram.html(d, f"/diagrams/{slug}-{d['name']}")
    body = re.sub(r'^```mechanic\n(.*?)^```$', draw, body, flags=re.M | re.S)
    def pack(m):
        """An ```inventory block: 28 slots, one line per kind of item: [icon, name, how many]"""
        items = yaml.safe_load(m[1])
        if sum(n for _, _, n in items) != 28: bad.append(f'an inventory has {sum(n for _, _, n in items)} items, it needs 28')
        gone = [i for i, _, _ in items if not os.path.exists(f'icons/{i}.png')]
        if gone: bad.append('no icon called ' + ', '.join(gone)); return ''
        slots = ''.join(f'<span title="{h(name)}">{png(i, 1)}</span>' * n for i, name, n in items)
        return f'<figure class="inv"><div role="img" aria-label="Example inventory">{slots}</div><figcaption>' + ', '.join(f'{n} {h(name)}' if n > 1 else h(name) for _, name, n in items) + '</figcaption></figure>'
    def loadout(m):
        """A ```loadout block: what you wear and what's in your bag, in the same format in every guide. See CLAUDE.md."""
        d = yaml.safe_load(m[1]); on, bag = d.get('wearing', {}), {k: [(i[0], i[1], i[2] if len(i) > 2 else 1) for i in v] for k, v in d.get('inventory', {}).items()}
        wrong = [f'a loadout slot must be one of: {", ".join(SLOTS)}'] if set(on) - set(SLOTS) else []
        if set(bag) - set(BAG): wrong.append(f'a loadout inventory row must be one of: {", ".join(BAG)}')
        items = [i for k in BAG for i in bag.get(k, [])]; total = sum(n for _, _, n in items)
        if total > 28: wrong.append(f'a loadout has {total} items in the inventory, it holds 28')
        gone = [i for i in [v[0] for v in on.values()] + [i[0] for i in items] if not os.path.exists(f'icons/{i}.png')]
        if gone: wrong.append('no icon called ' + ', '.join(gone))
        if wrong: bad.extend(wrong); return ''
        slots = ''.join(f'<span class="{s}" title="{h(on[s][1])}">{png("emptySlot", 2)}{png(on[s][0], 2)}</span>' if s in on else f'<span class="{s}" title="Empty">{png(s + "Slot", 2)}</span>' for s in SLOTS)
        cells = ''.join(f'<span title="{h(name)}">{png(i, 2)}</span>' * n for i, name, n in items) + '<span></span>' * (28 - total)
        cap = lambda s: s[:1].upper() + s[1:]
        key = lambda rows: '<table>' + ''.join(f'<tr><th scope="row">{k}</th><td>{h(cap(", ".join(v)))}</td></tr>' for k, v in rows if v) + '</table>'
        wearing = [(k, [on[s][1] for s in ss if s in on]) for k, ss in WORN.items()]
        carried = [(k, [f'{n} {name}' if n > 1 else name for _, name, n in bag.get(k, [])]) for k in BAG]
        card = lambda name, cls, art, rows: f'<div class="panel"><p class="title rs">{name}</p><div class="{cls}" role="img" aria-label="{name}">{art}</div>{key(rows)}</div>'
        return f'<figure class="loadout">{card("Equipment", "worn", slots, wearing)}{card("Inventory", "bag", cells, carried)}</figure>'
    body = re.sub(r'^```loadout\n(.*?)^```$', loadout, body, flags=re.M | re.S)
    limit = RAID_WORDS if g['category'] == 'raids' else MAX_WORDS
    words = len(re.sub(r'<figure.*?</figure>|[|#*\-]+|\{icon:\w+\}', ' ', body).split())
    if words > limit: bad.append(f'{words} words, the limit is {limit}. Cut it down or split it')
    for i in set(re.findall(r'\{icon:(\w+)\}', body) + [g['icon']]):
        if not os.path.exists(f'icons/{i}.png'): bad.append(f'no icon called {i}. Run: python3 src/add_icon.py {i}')
    if re.search(r'up to \d', str(g['glance'].get('Max hit', '')) + ''.join(re.findall(r'^\|.*\| *(up to \d+) *\|', body, re.M | re.I)), re.I): bad.append('a max hit is just the number, without "up to"')
    if bad: return None, bad
    md = markdown.Markdown(extensions=['tables', 'toc', 'sane_lists'], extension_configs={'toc': {'toc_depth': '2-3'}})
    html = md.convert(re.sub(r'\{icon:(\w+)\}', lambda m: png(m[1], 1), body))
    html = html.replace('<table>', '<div class="tbl"><table>').replace('</table>', '</table></div>').replace('<th>', '<th scope="col">')
    return dict(g, slug=slug, url=f'/{slug}/', html=html, toc=md.toc_tokens, body=body, diagrams=diagrams), []

inline = lambda s: re.sub(r'^<p>|</p>$', '', markdown.markdown(s))
btn = lambda text, url, cls='': f'<a class="btn rs {cls}" href="{url}">{text}</a>'

guides, errors = [], []
for path in sorted(glob.glob('../guides/*.md')):
    if os.path.basename(path).startswith('_'): continue
    g, bad = read(path)
    errors += [f'{os.path.basename(path)}: {b}' for b in bad]
    if g and (not g.get('draft') or '--drafts' in sys.argv): guides.append(g)
slugs = {g['slug'] for g in guides}
for g in guides:  # links between guides are written [Scurrius](/scurrius/)
    for link in re.findall(r'\]\(/([^)#]*?)/?(?:#[^)]*)?\)', g['body']):
        if link not in slugs | set(CATEGORIES) | {FINDER.strip('/')}: errors.append(f"{g['slug']}.md: links to /{link}/, which isn't published")
if errors: sys.exit('Not built. Please fix:\n- ' + '\n- '.join(errors))
guides.sort(key=lambda g: (g['updated'], g['slug']), reverse=True)
groups = {c: [g for g in guides if g['category'] == c] for c in CATEGORIES}
groups = {c: gs for c, gs in groups.items() if gs}
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('assets', OUT + '/assets'); shutil.copytree('icons', OUT + '/icons'); os.makedirs(OUT + '/diagrams')
with open(OUT + '/assets/guides.css', 'a', encoding='utf-8') as f: f.write(switcher.CSS + construction.CSS)
with open(OUT + '/assets/guides.js', 'a', encoding='utf-8') as f: f.write(switcher.JS)
for g in guides:
    for d in g['diagrams']: diagram.render(d, f"{OUT}/diagrams/{g['slug']}-{d['name']}")
urls = []

def write(path, title, desc, body, index=True, data=None, updated=None, kind='website', here=None, head=''):
    nav = ''.join(f'<li><a class="rs" href="/{c}/"{" aria-current=page" if c == here else ""}>{CATEGORIES[c][0]}</a></li>' for c in groups)
    nav += f'<li><a class="rs" href="{FINDER}"{" aria-current=page" if path == FINDER else ""}>Boss Finder</a></li>'
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{h(title)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{h(desc)}">
<link rel="icon" href="/assets/favicon.png" type="image/png"><meta name="theme-color" content="#3a3329">
{f'<link rel="canonical" href="{SITE}{path}">' if index else '<meta name="robots" content="noindex">'}
<meta property="og:type" content="{kind}"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/social.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/bold12.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/guides.css"><script src="/assets/guides.js" defer></script>{head}
{''.join('<script type="application/ld+json">' + json.dumps(d).replace('</', '<\\/') + '</script>' for d in data or [])}
{counter.HTML}</head><body>
<a class="skip" href="#main">Skip to content</a>
{construction.HTML}<header class="bar"><div class="in">{switcher.html("Guides", LOGO)}<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i></button><nav id="nav" aria-label="Main"><ul>{nav}</ul></nav><div class="watch"><a href="{TWITCH}" aria-label="10Boot on Twitch" title="Twitch"><svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M11.571 4.714h1.715v5.143H11.57zm4.715 0H18v5.143h-1.714zM6 0L1.714 4.286v15.428h5.143V24l4.286-4.286h3.428L22.286 12V0zm14.571 11.143l-3.428 3.428h-3.429l-3 3v-3H6.857V1.714h13.714Z"/></svg></a><a href="{YT}" aria-label="10Boot on YouTube" title="YouTube"><svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg></a></div></div></header>
<main id="main">{body}</main>
<footer><div class="in"><p><a href="{MAIN}">10boot.com</a> &nbsp; <a href="{CLAN}">Bootcamp clan</a> &nbsp; <a href="{YT}">YouTube</a> &nbsp; <a href="{DISCORD}">Discord</a></p>
<p>This is a fan-made site. Old School RuneScape and its item icons belong to Jagex, which does not run or endorse this site. Icons come from the OSRS Wiki through <a href="https://github.com/Dava96/osrs-icons">osrs-icons</a> (CC BY-NC-SA 3.0). Fonts are built from <a href="https://github.com/RuneStar/fonts">RuneStar fonts</a> (CC0).</p>{counter.FOOTER}</div></footer></body></html>'''
    f = OUT + (path + 'index.html' if path.endswith('/') else path)
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(html)
    if index: urls.append((path, updated))

ready = lambda g: not g.get('draft') and not g.get('placeholder')
def card(g):
    return f'<li><a class="cell" href="{g["url"]}">{png(g["icon"])}<span><b class="rs">{h(g["title"])}</b><span>{h(g["description"])}</span></span></a></li>'
def crumbs(*trail):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + u} for i, (n, u) in enumerate(trail, 1)]}
PERSON = {'@type': 'Person', 'name': '10Boot', 'url': MAIN, 'sameAs': [YT]}

for g in guides:
    cat, v = CATEGORIES[g['category']][0], g.get('video')
    glance = ''.join(f'<div><dt>{h(str(k))}</dt><dd>{inline(str(x))}</dd></div>' for k, x in g['glance'].items())
    toc = ''.join(f'<li><a href="#{t["id"]}">{t["name"]}</a>' + ('<ul>' + ''.join(f'<li><a href="#{c["id"]}">{c["name"]}</a></li>' for c in t['children']) + '</ul>' if t['children'] and t['name'] != 'Common questions' else '') + '</li>' for t in g['toc'])
    if v: toc += '<li><a href="#video">Watch the video</a></li>'
    video = f'''<h2 id="video">Watch the video</h2><a class="video" href="https://www.youtube.com/watch?v={v['id']}" data-embed="https://www.youtube-nocookie.com/embed/{v['id']}?autoplay=1" data-title="{h(v['title'])}" aria-label="Play {h(v['title'])}"><img src="https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg" alt="" loading="lazy"><span class="play rs">Play</span></a><p class="small">{h(v['title'])}</p>''' if v else ''
    more = [x for x in groups[g['category']] if x is not g][:4]
    article = {'@context': 'https://schema.org', '@type': 'Article', 'headline': g['seo_title'], 'description': g['description'], 'dateModified': str(g['updated']), 'image': SITE + '/assets/social.png', 'author': PERSON, 'publisher': PERSON, 'mainEntityOfPage': SITE + g['url']}
    data = [article, crumbs(('Guides', '/'), (cat, f"/{g['category']}/"), (g['title'], g['url']))]
    if v: data.append({'@context': 'https://schema.org', '@type': 'VideoObject', 'name': v['title'], 'description': g['description'], 'thumbnailUrl': f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", 'uploadDate': str(v['date']), 'embedUrl': f"https://www.youtube.com/embed/{v['id']}"})
    write(g['url'], g['seo_title'], g['description'], f'''<div class="in guide">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Guides</a> / <a href="/{g['category']}/">{cat}</a> / <span aria-current="page">{h(g['title'])}</span></nav>
<details class="panel toc" open><summary class="rs">Contents</summary><ul>{toc}</ul></details><script>if(innerWidth<1000)document.querySelector('.toc').open=false</script>
<article class="scroll-panel"><h1>{h(g['title'])}</h1>
<aside class="panel glance" aria-label="At a glance"><div class="pic">{png(g['icon'], 3)}</div><dl>{glance}</dl></aside>
<p class="lede">{inline(g['intro'])}</p>
<section class="short"><h2>The short version</h2><ul>{''.join(f'<li>{inline(s)}</li>' for s in g['short'])}</ul></section>{f'<p class="group">{GROUP}</p>' if g.get('group') or g['category'] == 'raids' else ''}
{g['html']}{video}
<p class="small src">Updated <time datetime="{g['updated']}">{day(g['updated'])}</time>.</p></article>
<div class="after"><section class="panel stuck"><div><h2>Still stuck?</h2><p>Open a Get Help ticket in our Discord and someone will teach you 1-on-1, for free.</p></div>{btn('Join our Discord', DISCORD)}</section>
{f'<section class="panel"><h2 class="title">Try This Next</h2><ul class="cards">{"".join(map(card, more))}</ul></section>' if more else ''}</div></div>''',
          index=ready(g), data=data if ready(g) else None, updated=g['updated'], kind='article', here=g['category'])

for c, gs in groups.items():
    name, head, desc, _ = CATEGORIES[c]
    write(f'/{c}/', f'{head} - {NAME}', desc, f'<div class="in"><h1 class="big">{head}</h1><section class="panel"><ul class="cards">{"".join(map(card, gs))}</ul></section></div>',
          index=len([g for g in gs if ready(g)]) > 2, data=[crumbs(('Guides', '/'), (name, f'/{c}/'))], updated=gs[0]['updated'], here=c)  # pages with one or two links aren't worth showing Google yet

# the boss finder: its files are in src/finder, and it links to a boss's guide as soon as that guide is on the site
part = lambda name: open(f'finder/{name}', encoding='utf-8').read()
FINDER_TEXT = 'Enter your username to see your PvM skills and the bosses to try next.'
write(FINDER, f'OSRS Boss Finder - {NAME}', FINDER_TEXT, part('page.html'), data=[crumbs(('Guides', '/'), ('Boss Finder', FINDER))],
      head=f'<link rel="stylesheet" href="{FINDER}finder.css"><script type="module" src="{FINDER}finder.js"></script>')
shutil.copytree('finder/sprites', OUT + FINDER + 'sprites'); shutil.copy('finder/finder.css', OUT + FINDER)
open(OUT + FINDER + 'finder.js', 'w', encoding='utf-8').write('const PUBLISHED = ' + json.dumps([g['slug'] for g in guides if ready(g)]) + f';\nconst GROUP = {json.dumps(GROUP)};\n' + part('bosses.js') + part('pick.js') + part('app.js'))

search = '<label class="search"><span class="rs">Search guides</span><input type="search" id="q" autocomplete="off"></label><p id="none" hidden>No guide matches that yet.</p>' if len(guides) >= SEARCH_FROM else ''
write('/', 'OSRS Guides - 10Boot', 'OSRS guides by 10Boot. Just the basics to get you bossing. No extra sweatiness.', f'''<div class="hero"><div class="in"><div class="pitch"><h1 class="big">OSRS Guides.</h1><p>Just the basics to get you bossing. No extra sweatiness.</p>
<nav class="menu" aria-label="Quick links"><h2>Choose Option</h2>{''.join(f'<a class="rs" href="{u}">{verb} <span class="{c}">{t}</span></a>' for verb, t, u, c in OPTIONS)}</nav></div>
<section class="panel tool" aria-labelledby="tool"><h2 class="title" id="tool">Boss Finder</h2><div class="body"><p class="rs ask">Don’t know what to fight first?</p><div class="parade" aria-hidden="true">{''.join(f'<span style="--i:{i}"><img src="{FINDER}sprites/{s}.png" width="150" height="150" alt=""></span>' for i, s in enumerate(PARADE))}</div><p class="rs">My tool can help you find out.</p>{btn('Find a boss', FINDER)}</div></section></div></div>
<div class="in">{search}{''.join(f'<section class="panel"><h2 class="title">{CATEGORIES[c][0]}</h2><ul class="cards">{"".join(map(card, gs))}</ul></section>' for c, gs in groups.items())}</div>''',
      data=[{'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': SITE + '/', 'publisher': PERSON}], updated=guides[0]['updated'] if guides else None)
write('/404.html', f'Page not found - {NAME}', 'That page does not exist.', f'<div class="in"><h1 class="big">Nothing interesting happens.</h1><p class="lede">That guide isn’t here.</p>{btn("See all guides", "/")}</div>', index=False)
open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nDisallow:\nSitemap: {SITE}/sitemap.xml\n')
open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc>{f"<lastmod>{d}</lastmod>" if d else ""}</url>' for u, d in urls) + '</urlset>\n')

# Browsers keep files for 10 minutes, so a new page could be shown with an old style file.
# Each address carries a fingerprint of the file, so a changed file is always fetched again.
def stamp(path, pattern):
    def one(m):
        f = os.path.join(OUT, m[2].lstrip('/')) if m[2].startswith('/') else os.path.join(os.path.dirname(path), m[2])
        return f'{m[1]}{m[2]}?v={hashlib.md5(open(f, "rb").read()).hexdigest()[:8]}{m[3]}'
    text = open(path, encoding='utf-8').read()
    open(path, 'w', encoding='utf-8').write(re.sub(pattern, one, text))
for f in glob.glob(OUT + '/**/*.css', recursive=True): stamp(f, r'(url\()([^)?:]+\.png)(\))')
for f in glob.glob(OUT + '/**/*.html', recursive=True): stamp(f, r'((?:href|src|data-gif)=")(/[^"?/][^"?]*\.(?:css|js|gif))(")')
print(f'Built {len(guides)} guide(s):', ', '.join(SITE + g['url'] for g in guides))
