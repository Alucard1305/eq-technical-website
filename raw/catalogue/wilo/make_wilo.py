"""wilo-raw.json (scraped) -> wilo.json (catalogue entries) + public/a/cat/wl-*.webp.
One Wilo series page = one entry; text and data as Wilo publishes them. Wilo's datasheet is generated on demand on its page,
so entries link the product page only (the PDFs on the page are installation manuals, not datasheets).
Run: python -I raw/catalogue/wilo/make_wilo.py   (from the repo root)"""
import json, os, re
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SUB = {'Glandless pump circulator': 'Circulators', 'In-line pump': 'In-line pumps', 'Monobloc pump': 'Centrifugal pumps',
       'Norm pump': 'Norm pumps', 'Axially split pump': 'Split-case pumps', 'HVAC system': 'Pump systems'}
# Wilo's own labels, longest first; spelling variants of one label map to one key
KEYS = [('Permitted temperature range of the fluid', 'Permissible temperature range'), ('Permissible temperature range of the fluid', 'Permissible temperature range'),
        ('Permissible temperature range of', 'Permissible temperature range'), ('Permitted temperature range', 'Permissible temperature range'),
        ('Permissible temperature range', 'Permissible temperature range'), ('Fluid temperature', 'Fluid temperature'),
        ('Max. operating pressure of standard version', 'Max. operating pressure'), ('Max. operating pressure, standard version', 'Max. operating pressure'),
        ('Standard version for operating pressure', 'Max. operating pressure'), ('Max. operating pressure', 'Max. operating pressure'),
        ('Mains connection', 'Mains connection'), ('IP rating', 'IP rating'), ('Flange nominal diameter', 'Nominal diameter'),
        ('Nominal diameter', 'Nominal diameter'), ('Flange connection', 'Connection'), ('Screwed connection or flange connection (depending on type)', 'Connection'),
        ('Screwed connection', 'Connection'), ('Threaded connection', 'Connection'), ('Victaulic connection', 'Connection'),
        ('Max. volume flow Q', 'Max. flow'), ('Max. volume flow', 'Max. flow'), ('Max. delivery head H', 'Max. head'), ('Max. delivery head', 'Max. head'),
        ('Max. ambient temperature', 'Ambient temperature'), ('Perm. ambient temperature', 'Ambient temperature'), ('Perm. fluid temperature', 'Fluid temperature'), ('Ambient temperature', 'Ambient temperature'), ('Insulation class', 'Insulation class')]


def specs_of(lines):
    specs, notes, last, open_key = {}, [], None, None
    for l in lines:
        l = re.sub(r'm\s*3\s*/h', 'm³/h', l.translate(str.maketrans({'：': ': ', '，': ', ', '、': ', '}))).strip().rstrip('.,; ')
        hit = next(((k, c) for k, c in KEYS if re.match(re.escape(k) + r'(?![A-Za-z])', l, re.I)), None)
        if not hit and re.match(r'[A-Z][^:]{2,60}:\s*\S', l) and not l.startswith(('Up to', 'Heating water', 'Water-glycol', 'Drinking water')):
            hit = (l.split(':', 1)[0], l.split(':', 1)[0].strip())  # any other 'Label: value' line keeps Wilo's label
        if hit:
            v = re.sub(r'^\s*\(.*?\)\s*\[.*?\]\s*:', '', l[len(hit[0]):]).strip(' :,')  # SCP: 'Fluid temperature (mechanical seal) [°C]: ...'
            open_key = hit[1] if not v else None  # 'Mains connection:' followed by its values on the next lines
            if v: specs[hit[1]] = specs[hit[1]] + '; ' + v if hit[1] in specs else v
            last = hit[1]
        elif open_key or (last and re.match(r'[\d≤≥<>~+-]|from |on the |up to |[13]~|Heating water|Water-glycol|Drinking water|Cooling water', l)):  # a bare value continues the label above
            k = open_key or last
            specs[k] = specs[k] + '; ' + l if k in specs else l
        elif l.startswith('IP') and 'rating' in l: specs['IP rating'] = l.replace('rating', '').strip()
        else: notes.append(l)
    if notes: specs['Notes'] = '; '.join(notes)
    return specs


out = []
for o in json.load(open(os.path.join(D, 'wilo-raw.json'), encoding='utf-8')):
    specs = specs_of(o['tech'])
    for m in o['materials']:
        k, _, v = m.partition(':')
        if v.strip(): specs[k.strip()] = v.strip()
    if 'Max. flow' in specs and 'Max. head' in specs:
        line = 'up to %s · head up to %s' % (specs['Max. flow'], specs['Max. head'])
    else:
        line = ' · '.join([specs[k] for k in ('Nominal diameter', 'Connection', 'Max. operating pressure', 'Fluid temperature') if k in specs][:2]) or o['design'].rstrip('.')
    summary = o['design'].rstrip('.') + '.' + (' Application: ' + o['application'].rstrip('.') + '.' if o['application'] else '')
    slug = 'wl-' + o['slug']
    src = os.path.join(D, 'img', o['slug'] + os.path.splitext(o['image'])[1])
    im = Image.open(src).convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    bg.thumbnail((1200, 1200)); bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    t = o['type']
    out.append(dict(slug=slug, name=o['name'] + ' ' + (t if t[1:2].isupper() else t[0].lower() + t[1:]), model='Wilo-' + o['name'], cat='Pumps', sub=SUB[t], line=line,
                    summary=summary, specs=specs, page_url=o['url'], datasheet_url=''))
assert len(out) == 54 and len({o['slug'] for o in out}) == 54 and len({o['name'] for o in out}) == 54, len(out)
json.dump(out, open(os.path.join(D, 'wilo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'Wilo entries')
