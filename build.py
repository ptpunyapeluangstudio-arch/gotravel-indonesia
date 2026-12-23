#!/usr/bin/env python3
"""Builds the static site in docs/ from the content in src/.

Usage: python3 build.py   (standard library only)

src/layout.html   header, footer and <head> shared by every page
src/pages/*.html  one file per page: "key: value" lines, a blank line, then HTML
src/tours/*.md    one file per tour, see the README for the format
src/shared/*.html blocks used on more than one page
src/site.json     name, domain and contact details
src/fleet.json    rental cars and motorbikes
src/photos.json   caption, alt text and size of every photo
"""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).parent
SRC, OUT = ROOT / 'src', ROOT / 'docs'
INFO = json.loads((SRC / 'site.json').read_text())
SITE = INFO['domain']
BASE = urlsplit(SITE).path  # '/gotravel-indonesia' on GitHub Pages, empty on an own domain
WHATSAPP = f"https://wa.me/{INFO['whatsapp']}"
VERSION = '7'  # raise after every change to the CSS, JS or icons

REGIONS = {
    'java': 'Java',
    'bali': 'Bali',
    'lombok-komodo': 'Lombok & Komodo',
    'raja-ampat': 'Raja Ampat',
    'combination': 'Island combinations',
}
MEALS = {'B': 'Breakfast', 'L': 'Lunch', 'D': 'Dinner'}
FLEET = json.loads((SRC / 'fleet.json').read_text())
PHOTOS = json.loads((SRC / 'photos.json').read_text())
# Placeholder drawings stay hidden until a real photo replaces them
HIDDEN = {name for name, p in PHOTOS.items() if p['alt'].startswith('Illustration:')}


# ---------- Content ----------

def read_fields(text):
    """Splits a file into its "key: value" lines and the body below them."""
    head, _, body = text.partition('\n\n')
    fields = dict(line.split(': ', 1) for line in head.strip().split('\n') if ': ' in line)
    return fields, body.strip()


def read_tour(path):
    head, *days = re.split(r'^## ', path.read_text(), flags=re.M)
    tour, _ = read_fields(head)
    tour['slug'] = path.stem
    tour['url'] = f'/tours/{path.stem}/'
    for key, separator in (('highlights', '; '), ('route', ', '), ('photos', ', '), ('islands', ', ')):
        tour[key] = tour[key].split(separator) if key in tour else []
    tour['itinerary'] = []
    for day in days:
        first, text = day.strip().split('\n', 1)
        number, title, meals, stay = (part.strip() for part in first.split('|'))
        tour['itinerary'].append({'day': number, 'title': title, 'meals': meals, 'stay': stay, 'text': text.strip()})
    return tour


TOURS = sorted((read_tour(p) for p in (SRC / 'tours').glob('*.md')), key=lambda t: (int(t['days']), t['title']))
TOUR = {tour['slug']: tour for tour in TOURS}


# ---------- Components (used in pages as {{name argument}}) ----------

def icon(name):
    brand = ' icon-brand' if name.startswith('b-') else ''
    return f'<svg class="icon{brand}" aria-hidden="true"><use href="/assets/icons.svg?v={VERSION}#{name}"/></svg>'


def photo(name, sizes='(min-width: 900px) 560px, 92vw', css='', eager=False):
    if name in HIDDEN:
        return ''
    p = PHOTOS[name]
    base = f'/assets/img/photos/{name}'
    srcset = ', '.join(f'{base}-{w}.webp {w}w' for w in p['widths'])
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    css = f' class="{css}"' if css else ''
    return (f'<img{css} src="{base}-{p["widths"][-1]}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{p["w"]}" height="{p["h"]}" alt="{escape(p["alt"])}" {loading}>')


def figures(names):
    sizes = '(min-width: 900px) 280px, (min-width: 640px) 30vw, 45vw'
    return ''.join(f'<li><figure>{photo(n, sizes)}<figcaption>{escape(PHOTOS[n]["caption"])}</figcaption></figure></li>\n'
                   for n in names.split() if n not in HIDDEN)


def tour_card(tour):
    label = ' + '.join(tour['islands']) or REGIONS[tour['region']]
    return f'''<li class="card">
  {photo(tour['photo'], '(min-width: 1000px) 380px, (min-width: 640px) 46vw, 92vw')}
  <div class="card-body">
    <p class="card-label">{escape(label)} <span>{tour['days']} days</span></p>
    <h3><a href="{tour['url']}">{escape(tour['title'])}</a></h3>
    <p>{escape(tour['summary'])}</p>
  </div>
</li>
'''


def region_tours(region):
    return ''.join(tour_card(t) for t in TOURS if t['region'] == region)


def picked_tours(slugs):
    return ''.join(tour_card(TOUR[s]) for s in slugs.split())


def tour_list(region):
    return ''.join(f'<li><a href="{t["url"]}"><span>{escape(t["title"])}</span> <span class="days">{t["days"]} days</span></a></li>\n'
                   for t in TOURS if t['region'] == region)


def rupiah(amount):
    return f'Rp&nbsp;{amount:,}'


def rates(vehicle):
    """(label, price per day) for every way to rent this vehicle."""
    if 'price' not in vehicle:
        return []
    label = 'Self-drive' if vehicle['type'] == 'car' else 'Per day'
    found = [(label, vehicle['price'])]
    if 'price_with_driver' in vehicle:
        found.append(('With driver', vehicle['price_with_driver']))
    return found


def fleet(names):
    """Vehicles by id, or every vehicle of one type."""
    names = names.split()
    cards = ''
    for v in FLEET:
        if v['id'] in names or v['type'] in names:
            ask = f'{WHATSAPP}?text=' + quote(f"Hello, I would like to rent a {v['name']}.")
            prices = ''.join(f'<div><dt>{label}</dt><dd>{rupiah(price)}{" / day" if v["type"] == "car" else ""}</dd></div>'
                             for label, price in rates(v))
            prices = f'<dl class="rates">{prices}</dl>' if prices else '<p class="rates">Price on request</p>'
            cards += f'''<li class="card">
  <img src="/assets/img/fleet/{v['id']}.webp" width="480" height="300" alt="{escape(v['name'])}" loading="lazy" decoding="async">
  <div class="card-body">
    <h3><a class="notranslate" href="{escape(ask)}">{escape(v['name'])}</a></h3>
    <p>{escape(v['text'])}</p>
    {prices}
    <p class="card-ask">{icon('b-whatsapp')} Book on WhatsApp</p>
  </div>
</li>
'''
    return cards


def rental_options(_):
    """Choices in the price calculator: every vehicle with a price."""
    html = ''
    for v in FLEET:
        for label, price in rates(v):
            name = v['name'] + (f', {label.lower()}' if v['type'] == 'car' else '')
            html += f'<option data-price="{price}">{escape(name)}</option>\n'
    return html


def article_card(url, name, title, text):
    return f'''<li class="card">
  {photo(name, '(min-width: 1000px) 380px, (min-width: 640px) 46vw, 92vw')}
  <div class="card-body">
    <h3><a href="{url}">{escape(title)}</a></h3>
    <p>{escape(text)}</p>
  </div>
</li>
'''


def shared(name):
    """A block of HTML used on more than one page."""
    return lambda _: expand((SRC / 'shared' / f'{name}.html').read_text())


COMPONENTS = {
    'article': lambda arg: article_card(*arg.split('|')),
    'reasons': shared('reasons'),
    'steps': shared('steps'),
    'articles': shared('articles'),
    'partners': shared('partners'),
    'site': lambda key: escape(INFO[key]),
    'icon': icon,
    'photo': lambda arg: photo(*arg.split('|')),
    'figures': figures,
    'fleet': fleet,
    'rental_options': rental_options,
    'region_tours': region_tours,
    'picked_tours': picked_tours,
    'tour_list': tour_list,
    'tour_count': lambda _: str(len(TOURS)),
    'whatsapp': lambda text: WHATSAPP + (f'?text={quote(text)}' if text else ''),
}


def expand(html):
    return re.sub(r'\{\{(\w+)(?: ([^}]*))?\}\}', lambda m: COMPONENTS[m[1]](m[2] or ''), html)


# ---------- Page parts ----------

def breadcrumbs(trail):
    links = ''.join(f'<li><a href="{url}">{escape(name)}</a></li>' for name, url in trail[:-1])
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{links}<li aria-current="page">{escape(trail[-1][0])}</li></ol></nav>'


def banner(page, trail):
    return f'''<section class="banner">
  <div class="container banner-grid">
    <div>
      {breadcrumbs(trail)}
      <p class="eyebrow">{escape(page['eyebrow'])}</p>
      <h1>{escape(page.get('heading', page['title']))}</h1>
      <p class="lead">{escape(page['lead'])}</p>
    </div>
    {photo(page['photo'], '(min-width: 900px) 560px, 92vw', 'brush-photo', eager=True)}
  </div>
</section>
'''


def breadcrumb_data(trail):
    return {
        '@type': 'BreadcrumbList',
        'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': name, 'item': SITE + url}
                            for i, (name, url) in enumerate(trail, 1)],
    }


def day_item(day):
    meals = ', '.join(MEALS[m] for m in day['meals'])
    facts = (f'<li>{icon("i-utensils")} {meals}</li>' if meals else '') + \
            (f'<li>{icon("i-bed")} {escape(day["stay"])}</li>' if day['stay'] else '')
    label = 'Days' if '-' in day['day'] else 'Day'
    return f'''<li>
  <p class="day-number">{label} {day['day'].replace('-', '&ndash;')}</p>
  <h3>{escape(day['title'])}</h3>
  <p>{escape(day['text'], quote=False)}</p>
  {f'<ul class="day-facts">{facts}</ul>' if facts else ''}
</li>
'''


def related(tour):
    """Three other tours: the same region first, then the closest in length."""
    others = [t for t in TOURS if t is not tour]
    others.sort(key=lambda t: (t['region'] != tour['region'], abs(int(t['days']) - int(tour['days']))))
    return others[:3]


def region_photos(tour):
    """The photo strip of a tour page, left out when only the banner photo is available."""
    names = [n for n in tour['photos'] if n not in HIDDEN]
    if not names or names == [tour['photo']]:
        return ''
    return f'''<section class="section section-white no-print">
  <div class="container">
    <h2 class="center">Pictures from the region</h2>
    <ul class="photo-grid photo-grid-3 photo-grid-center">
{figures(' '.join(names))}    </ul>
  </div>
</section>
'''


def tour_page(tour):
    region = tour['region']
    region_url = '/island-combinations/' if region == 'combination' else f'/destinations/{region}/'
    trail = [('Home', '/'), (REGIONS[region], region_url), (tour['title'], tour['url'])]
    length = f"{tour['days']} days, {tour['nights']} nights"
    ask = f'{WHATSAPP}?text=' + quote(f"Hello, I am interested in the {tour['title']} tour ({tour['days']} days).")
    where = ', '.join(tour['islands']) or f'{REGIONS[region]}, Indonesia'
    note = f'<p class="note">{icon("i-info")} <span>{escape(tour["note"])}</span></p>' if 'note' in tour else ''
    body = banner({**tour, 'eyebrow': length, 'lead': tour['summary']}, trail) + f'''
<div class="container tour">
  <div class="tour-main">
    <section>
      <h2>About this tour</h2>
      <p>{escape(tour['intro'])}</p>
      <h3>Highlights</h3>
      <ul class="checks">{''.join(f'<li>{icon("i-check")} {escape(h)}</li>' for h in tour['highlights'])}</ul>
      {note}
    </section>
    <section>
      <h2>Day-by-day itinerary</h2>
      <ol class="itinerary">
{''.join(day_item(d) for d in tour['itinerary'])}      </ol>
      <p class="small">Hotels are examples and depend on availability. If one is full, we book a similar place.</p>
    </section>
  </div>
  <aside class="tour-side" aria-label="Tour facts">
    <dl>
      <div><dt>{icon("i-clock")} Length</dt><dd>{length}</dd></div>
      <div><dt>{icon("i-pin")} Where</dt><dd>{escape(where)}</dd></div>
      <div><dt>{icon("i-route")} Route</dt><dd>{escape(' – '.join(tour['route']))}</dd></div>
      <div><dt>{icon("i-users")} Travel style</dt><dd>Tailor-made</dd></div>
    </dl>
    <p data-contact="{escape(', '.join((INFO["name"], INFO["phone"], INFO["email"])))}">We send you a price for your dates and group size.</p>
    <a class="btn" href="{ask}">Ask about this tour {icon("i-arrow-right")}</a>
    <button class="text-button" type="button" data-print>{icon("i-download")} Print or save as PDF</button>
  </aside>
</div>
{region_photos(tour)}<section class="section no-print">
  <div class="container">
    <h2 class="center">You may also like</h2>
    <ul class="cards">
{''.join(tour_card(t) for t in related(tour))}    </ul>
  </div>
</section>
'''
    data = [breadcrumb_data(trail), {
        '@type': 'TouristTrip',
        'name': f"{tour['title']}, {tour['days']} days",
        'description': tour['summary'],
        'url': SITE + tour['url'],
        'image': f"{SITE}/assets/img/photos/{tour['photo']}-{PHOTOS[tour['photo']]['widths'][-1]}.webp",
        'provider': {'@id': f'{SITE}/#organization'},
        'itinerary': {'@type': 'ItemList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': f"Day {d['day']}: {d['title']}"}
            for i, d in enumerate(tour['itinerary'], 1)]},
    }]
    name = tour['title'] if 'Tour' in tour['title'] else f"{tour['title']} Tour"
    if len(name) > 50:
        name = name.removesuffix(' Tour')
    write(tour['url'], f"{name}, {tour['days']} Days",
          f"{tour['summary']} See the {tour['days']}-day itinerary.", body, data)


# ---------- Output ----------

def add_base(html):
    """Puts BASE in front of every address on this site that starts with a slash."""
    html = re.sub(r'(\b(?:href|src|action)=")/(?!/)', rf'\g<1>{BASE}/', html)
    return re.sub(r'srcset="[^"]*"', lambda m: re.sub(r'(?<=[" ])/', f'{BASE}/', m[0]), html)


LAYOUT = (SRC / 'layout.html').read_text()
WRITTEN = []


def write(url, title, description, body, data=(), filename='index.html'):
    if INFO['name'] not in title and len(title) < 45:
        title += f" | {INFO['name']}"
    graph = json.dumps({'@context': 'https://schema.org', '@graph': list(data)}, ensure_ascii=False, indent=1) if data else ''
    values = {
        'title': escape(title), 'description': escape(description), 'canonical': SITE + url, 'body': body,
        'version': VERSION, 'robots': '<meta name="robots" content="noindex">' if INFO['preview'] else '',
        'data': f'<script type="application/ld+json">\n{graph}\n</script>' if graph else '',
    }
    html = re.sub(r'\[\[(\w+)\]\]', lambda m: values[m[1]], LAYOUT)
    section = '/' + url.strip('/').split('/')[0] + '/'
    current = 'page' if section == url else 'true'
    html = html.replace(f'<li><a href="{section}" data-nav>', f'<li><a href="{section}" aria-current="{current}">').replace(' data-nav>', '>')
    target = OUT / filename if filename != 'index.html' else OUT / url.strip('/') / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = (line.rstrip() for line in add_base(expand(html)).split('\n'))
    target.write_text('\n'.join(lines))
    if filename == 'index.html':
        WRITTEN.append(url)


def content_page(path):
    page, body = read_fields(path.read_text())
    url = page['url']
    data = json.loads(expand((SRC / 'organization.json').read_text())) if url == '/' else []
    if 'eyebrow' in page:
        trail = [('Home', '/')]
        if 'parent' in page:
            trail.append(tuple(page['parent'].rsplit(' ', 1)))
        trail.append((page.get('crumb', page['title']), url))
        body = banner(page, trail) + body
        data.append(breadcrumb_data(trail))
    questions = re.findall(r'<summary>(.*?)</summary>\s*<p>(.*?)</p>', body, re.S)
    if questions:
        data.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}}
            for q, a in questions]})
    if 'published' in page:
        data.append({'@type': 'Article', 'headline': page['title'], 'datePublished': page['published'],
                     'url': SITE + url, 'author': {'@id': f'{SITE}/#organization'}, 'publisher': {'@id': f'{SITE}/#organization'}})
    write(url, page.get('seo_title', page['title']), page['description'], body, data,
          page.get('filename', 'index.html'))


def main():
    for path in sorted((SRC / 'pages').glob('*.html')):
        content_page(path)
    for tour in TOURS:
        tour_page(tour)

    urls = ''.join(f'  <url><loc>{SITE}{url}</loc></url>\n' for url in sorted(WRITTEN))
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    (OUT / '_redirects').write_text((SRC / 'redirects.txt').read_text())
    print(f'{len(WRITTEN)} pages written to {OUT.relative_to(ROOT)}/')


if __name__ == '__main__':
    main()
