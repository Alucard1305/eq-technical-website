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
json.dump(out, open(os.path.join(D, 'caleffi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
assert len(out) == len({o['slug'] for o in out}) == 18, len(out)
print(len(out), 'Caleffi entries')
