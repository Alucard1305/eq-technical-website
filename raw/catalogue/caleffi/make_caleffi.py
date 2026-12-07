"""caleffi-raw.json (scraped) -> caleffi.json (catalogue entries) + public/a/cat/cf-*.webp.
Codes that differ only in pressure setting are merged into one entry per series and certification; text and data are as Caleffi publishes them.
Sizes are not on Caleffi's pages (only in the brochure), so none are given here.
Run: python -I raw/catalogue/caleffi/make_caleffi.py   (from the repo root)"""
import json, os
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
CERT = {'standard-safety-relief-valves': '', 'tuv-certified-safety-relief-valves': 'TÜV certified', 'nf-certified-safety-relief-valves': 'NF certified',
        'accessories-safety-relief-valves': ''}
TUNDISH = 'Tundish that takes the discharge of a safety relief valve to the drain, so the outflow stays visible and is led away safely.'

raw = json.load(open(os.path.join(D, 'caleffi-raw.json'), encoding='utf-8'))
groups = {}
for o in raw:  # one entry per series + certification; tundishes stay one per code
    key = o['code'] if o['sub'].startswith('accessories') else (o['series'], o['sub'])
    groups.setdefault(key, []).append(o)

out = []
for items in groups.values():
    o = items[0]; codes = [i['code'] for i in items]; acc = o['sub'].startswith('accessories')
    cert = CERT[o['sub']]
    slug = 'cf-' + (o['code'].lower() if acc else o['series'].lower().replace(' ', '') + ('-nf' if cert == 'NF certified' else ''))
    extra = [x.rstrip('.').lower() for x in o['desc'] if x.startswith('With ')]  # 'With pressure gauge' belongs in the name
    title = o['title'].rstrip('.').replace('. ', ', ').lower().replace('male - female', 'male-female')
    if not acc:  # series in the name, so 5320/5327/530 are told apart
        title = title.replace('safety relief valve', 'safety relief valve ' + o['series'].replace(' EST', ''), 1)
    parts = [title] + [e for e in extra if e not in title] + (['special settings'] if any(x.startswith('Special settings') for x in o['desc']) else []) + ([cert] if cert else [])
    name = ', '.join(parts); name = name[0].upper() + name[1:]
    notes = [x.rstrip('.').rstrip('.') for i in items for x in i['desc'] if not x.startswith(('Note', 'Settings', 'Special settings', 'With '))]
    settings = [x.split(':', 1)[1].strip().rstrip('.') for i in items for x in i['desc'] if x.startswith('Settings')]
    summary = TUNDISH if acc else 'Caleffi safety relief valve for central heating systems. ' + '. '.join(dict.fromkeys(notes)) + '.'  # lead from Caleffi's own category
    specs = {}
    for i in items:
        for k, v in i['tech'].items(): specs.setdefault(k, v)
    if settings: specs['Settings'] = '; '.join(dict.fromkeys(settings))
    line = ' · '.join(x for x in (specs.get('Nominal pressure', ''), ('up to ' + specs['Maximum discharge rating']) if 'Maximum discharge rating' in specs else '',
                                  specs.get('Medium temperature range', '')) if x) or 'Safety valve accessory'
    src = os.path.join(D, 'img', o['code'] + os.path.splitext(o['image'])[1])
    im = Image.open(src).convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    bg.thumbnail((1200, 1200))
    bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    out.append(dict(slug=slug, name=name, model='Series ' + o['series'] + ' · ' + ', '.join(codes), cat='Boiler spare parts', sub='Safety valves',
                    line=line, summary=summary, specs=specs, page_url=o['url'], datasheet_url=o['brochure']))
assert len(out) == 18, len(out)

# Boiler-room batch (boiler-raw.json): one entry per series + product title. Spares for other Caleffi items, INAIL-only parts
# and domestic/solar items are left out (agreed with the owner 2026-12-07).
import re
DROP = {('622', 'Pocket'), ('623', 'Pocket'), ('622', 'Stainless steel pocket for domestic application'), ('626', 'Set of blades'),
        ('559', 'Pair of plugs with gaskets for unused outlets'), ('559', 'Pocket with magnetic insert'), ('694', 'INAIL test pocket'),
        ('690', 'Three way tap for INAIL master pressure gauge'), ('625', 'Pressure switch for boosting sets and domestic water applications'),
        ('5580', 'Ball shut-off valve for expansion vessels, with drain cock')}
GAUGES = {'557', '5560', '688', '687', '503', '692', '693', '689', '691'}
BR, PA, BSP, VA = 'Boiler room equipment', 'Piping accessories', 'Boiler spare parts', 'Valves'


def place(fam, series):
    if fam.startswith('hydraulic-separators'): return BR, 'Hydraulic separators'
    if fam == 'filling-units': return BR, 'Filling units'
    if fam == 'instrument-holders': return BR, 'Instrument holders'
    if fam == 'strainers': return PA, 'Strainers'
    if fam == 'check-valves': return VA, 'Check valves'
    if fam == 'differential-pressure-control-devices': return VA, 'By-pass valves'
    if fam == 'accessories-expansion-vessels': return PA, 'Expansion vessels'
    if series in GAUGES: return PA, 'Gauges'
    if series == '547': return BR, 'Air separators'
    if series == '538': return PA, 'Valves'
    return BSP, 'Sensors and switches'


def body(o):  # the page splits a sentence over several lines; rejoin, and stop at the download links
    L = [o['title']] + o['desc']
    L = L[:L.index('Download')] if 'Download' in L else L
    t = re.sub(r'\s+([,.;:])', r'\1', ' '.join(L)).replace('..', '.')
    t = re.sub(r':\s*-\s*', ': ', t); t = re.sub(r';\s*-\s*', '; ', t)
    m = re.match(r'(.+?\.)(\s|$)', t)
    return (m.group(1) if m else t).rstrip('.'), t[m.end():].strip() if m else ''


def batch(rawname, skip, norm, place):  # one entry per series + product title; photo from the first code
    groups = {}
    for o in json.load(open(os.path.join(D, rawname), encoding='utf-8')):
        title, rest = body(o)
        title = title.replace('deareator', 'deaerator')
        if skip(o['series'], title): continue
        groups.setdefault((o['series'], norm(o['series'], title)), []).append((o, title, rest))
    names = [v[0][1] for v in groups.values()]
    for (series, _), items in groups.items():
        o, title, rest = items[0]
        cat, sub = place(o['sub'], series, title)
        name = title if names.count(title) == 1 else title + ', series ' + series
        slug = 'cf-' + series.lower(); n = 2
        while any(x['slug'] == slug for x in out): slug = 'cf-%s-%d' % (series.lower(), n); n += 1
        specs = {}
        for i, *_ in items:
            for k, v in i['tech'].items(): specs.setdefault(k, v)
        src = os.path.join(D, 'img', o['code'] + os.path.splitext(o['image'])[1])
        im = Image.open(src).convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
        bg.thumbnail((1200, 1200)); bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
        out.append(dict(slug=slug, name=name, model='Series ' + series + ' · ' + ', '.join(i['code'] for i, *_ in items), cat=cat, sub=sub,
                        line=' · '.join(list(dict.fromkeys(v for k, v in specs.items() if re.search(r'pressure|temperature|scale|setting|discharge|rating', k, re.I)))[:2]),
                        summary=title + '.' + (' ' + rest if rest else ''), specs=specs, page_url=o['url'], datasheet_url=o['brochure']))


batch('boiler-raw.json', lambda se, t: (se, t) in DROP, lambda se, t: t.replace('cooling systems', 'cooling'), lambda f, se, t: place(f, se))
assert len(out) == 18 + 46, len(out)

# Air vents, air/dirt separators, balancing and mixing (vents-raw.json). Insulation shells, radiator parts, spares and the
# 161 system extras are left out (agreed with the owner 2026-12-07).
SKIP3 = ('Insulation', 'cap', 'radiators', 'Flushing', 'Protection pack', 'Union with gasket', 'Optional drain cock', 'Manual actuator',
         'Pressure gauge for high-efficiency', 'Outside temperature probe', 'Remote regulator', 'Pressure safety switch', 'Dew point detector')


def place3(fam, series, title):
    if fam == 'automatic-air-vents': return PA, 'Air vents'
    if fam.startswith(('deaerators', 'dirt-separators')): return BR, 'Air and dirt separators'
    if 'actuator' in title.lower(): return VA, 'Valve accessories'
    if fam in ('static-balancing-devices', 'dynamic-balancing-and-control-devices'): return VA, 'Balancing valves'
    if 'mixing valve' in title: return VA, 'Mixing valves'
    return 'Control panels', 'Temperature controllers'


batch('vents-raw.json', lambda se, t: any(w.lower() in t.lower() for w in SKIP3),
      lambda se, t: 'sector' if se == '612' else t.lower().replace('high performance', 'high-performance'), place3)
json.dump(out, open(os.path.join(D, 'caleffi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
assert len(out) == len({o['slug'] for o in out}), 'duplicate slug'
print(len(out), 'Caleffi entries')
