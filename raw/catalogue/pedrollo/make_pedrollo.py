"""pedrollo-raw.json (scraped) -> pedrollo.json (catalogue entries) + public/a/cat/pd-*.webp.
One Pedrollo page = one entry; text and data as Pedrollo publishes them. AL-RED is sold as 60 Hz only, so it is left out (Qatar is 50 Hz).
Run: python -I raw/catalogue/pedrollo/make_pedrollo.py   (from the repo root)"""
import json, os, re
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SKIP = {'al-red'}
CROP = {'dg-blu': (0, 0, 2000, 1590)}  # drop the app-store QR strip under the product
KEY = {'Head up': 'Head', 'head up': 'Head', 'Liquid Temperature': 'Liquid temperature'}
PLACE = [('surface/circulation-pumps', 'Pumps', 'Circulators'), ('surface/multistage-centrifugal', 'Pumps', 'Multistage pumps'),
         ('surface/single-and-double-impeller-centrifugal', 'Pumps', 'Centrifugal pumps'), ('surface/standardized-centrifugal', 'Pumps', 'EN 733 pumps'),
         ('surface/automatic-pressure-increasing-systems', 'Pumps', 'Pressure boosting units'), ('pressure-groups', 'Pumps', 'Booster sets'),
         ('panels-and-control-devices/control-systems', 'Control panels', 'Pump controllers'), ('panels-and-control-devices', 'Control panels', 'Pump panels'),
         ('accessories/expansion-tanks', 'Piping accessories', 'Expansion vessels')]


def m3h(v):  # 'up to 5750 l/min (345 m³/h)' -> 'up to 345 m³/h'
    m = re.search(r'([\d.,]+)\s*m\s*(?:³|3)\s*/h', v)
    return 'up to %s m³/h' % m.group(1) if m else v


out = []
for o in json.load(open(os.path.join(D, 'pedrollo-raw.json'), encoding='utf-8')):
    if o['slug'] in SKIP: continue
    cat, sub = next((c, s) for p, c, s in PLACE if o['path'].startswith(p))
    specs = {KEY.get(k, k): v.replace('fino a ', 'up to ') for k, v in o['tech'].items()}  # one page has Italian 'fino a' on the EN site
    specs.update(o['materials'])
    if 'Flow rate' in specs and 'Head' in specs:
        line = '%s · head %s' % (m3h(specs['Flow rate']), specs['Head'])
    else:
        line = ' · '.join(list(dict.fromkeys(specs.values()))[:2])
    desc = o['desc'].replace('.; ', '. ').rstrip().rstrip('.')
    if o['apps']:
        desc = desc.rstrip(':') + (': ' if desc.endswith(':') else '. Applications: ') + '; '.join(a.rstrip('.') for a in o['apps']) + '.'
    slug = 'pd-' + o['slug']
    src = os.path.join(D, 'img', o['slug'] + os.path.splitext(o['image'])[1])
    im = Image.open(src).convert('RGBA')
    if o['slug'] in CROP: im = im.crop(CROP[o['slug']])
    bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    bg.thumbnail((1200, 1200)); bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    name = o['type'].replace('close-couple ', 'close-coupled ')  # family goes first below: cards show only the name
    out.append(dict(slug=slug, name=o['name'] + ' ' + (name if name[1:2].isupper() else name[0].lower() + name[1:]), model=o['name'], cat=cat, sub=sub, line=line,
                    summary=desc, specs=specs, page_url=o['url'], datasheet_url=o['datasheet']))
assert len({o['name'] for o in out}) == 52 and len(out) == 52 and len(out) == len({o['slug'] for o in out}), len(out)
assert all(o['datasheet_url'] for o in out), 'missing 50 Hz datasheet'
json.dump(out, open(os.path.join(D, 'pedrollo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'Pedrollo entries')
