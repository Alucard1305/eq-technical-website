"""wilo-raw.json (scraped) -> wilo.json (catalogue entries) + public/a/cat/wl-*.webp.
One Wilo series page = one entry; text and data as Wilo publishes them. Wilo's datasheet is generated on demand on its page,
so entries link the product page only (the PDFs on the page are installation manuals, not datasheets).
Run: python -I raw/catalogue/wilo/make_wilo.py   (from the repo root)"""
import json, os, re
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SUB = {'Glandless pump circulator': 'Circulators', 'In-line pump': 'In-line pumps', 'Monobloc pump': 'Centrifugal pumps',
       'Norm pump': 'Norm pumps', 'Axially split pump': 'Split-case pumps', 'HVAC system': 'Pump systems',
       'Multistage in-line pump': 'Multistage pumps', 'Multistage monobloc pump': 'Multistage pumps', 'Ring section pump': 'Multistage pumps'}
# Wilo's own labels, longest first; spelling variants of one label map to one key
KEYS = [('Nominal connection diameters on the discharge side', 'Discharge connection'), ('Nominal connection diameters on discharge side', 'Discharge connection'),
        ('Nominal connection diameter, on the discharge side', 'Discharge connection'), ('Nominal connection diameter for end discharge side', 'Discharge connection'),
        ('Nominal connection diameters on the intake side', 'Inlet connection'), ('Nominal connection diameter on the intake side', 'Inlet connection'),
        ('Nominal connection diameters on inlet side', 'Inlet connection'), ('Nominal connection diameter, on the inlet side', 'Inlet connection'),
        ('Nominal connection diameter inlet side', 'Inlet connection'), ('Volume flow', 'Volume flow'),
        ('Max. permissible operating pressure', 'Max. operating pressure'), ('Operating pressure', 'Max. operating pressure'),
        ('Max. fluid temperature', 'Fluid temperature'), ('Fluid temperature range', 'Fluid temperature'),
        ('Max. permissible inlet pressure', 'Max. inlet pressure'), ('Max. inlet pressure', 'Max. inlet pressure'), ('Inlet pressure', 'Max. inlet pressure'),
        ('Nominal diameters of pipe connections', 'Nominal diameter'), ('Mains connections', 'Mains connection'),
        ('Permitted temperature range of the fluid', 'Permissible temperature range'), ('Permissible temperature range of the fluid', 'Permissible temperature range'),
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
        pairs = re.findall(r'(\S[^:]*?\)):\s*([\d.]+)', l)
        if len(pairs) > 1:  # HiMulti 5: 'P2(W): 750 H max.(m): 50 Q max.(ℓ/min): 120 Pipe(mm): 32' on one line
            specs.update({k.strip(): v for k, v in pairs}); continue
        l = re.sub(r'm\s*3\s*/h', 'm³/h', l.translate(str.maketrans({'：': ': ', '，': ', ', '、': ', '}))).strip().rstrip('.,; ')
        hit = next(((k, c) for k, c in KEYS if re.match(re.escape(k) + r'(?![A-Za-z])', l, re.I)), None)
        if not hit and re.match(r'[A-Z][^:]{2,60}:\s*\S', l) and not l.startswith(('Up to', 'Heating water', 'Water-glycol', 'Drinking water')):
            hit = (l.split(':', 1)[0], l.split(':', 1)[0].strip())  # any other 'Label: value' line keeps Wilo's label
        if hit:
            v = re.sub(r'^\s*\(.*?\)\s*\[.*?\]\s*:', '', l[len(hit[0]):]).strip(' :,')
            v = re.sub(r'^(range|of [a-z ]{3,30}:|of)\s*:?\s*', '', v).strip(' :,')  # SCP: 'Fluid temperature (mechanical seal) [°C]: ...'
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
for o in [x for f in ('wilo-raw.json', 'wilo-b-raw.json') for x in json.load(open(os.path.join(D, f), encoding='utf-8'))]:
    specs = specs_of(o['tech'])
    for m in o['materials']:
        k, _, v = m.partition(':')
        if v.strip(): specs[k.strip()] = v.strip()
    if 'Volume flow' in specs and 'Max. head' in specs and 'Max. flow' not in specs:
        line = '%s · head up to %s' % (specs['Volume flow'].split(';')[0], specs['Max. head'])
    elif 'Max. flow' in specs and 'Max. head' in specs:
        line = 'up to %s · head up to %s' % (specs['Max. flow'], specs['Max. head'])
    else:
        short = [specs[k].split(';')[0].strip() for k in ('Nominal diameter', 'Connection', 'Max. operating pressure', 'Fluid temperature', 'Permissible temperature range') if k in specs]
        short = ['max. ' + v if '°C' in v.replace(' ', '') and not re.search(r'\bto\b|max|~|\.\.\.|from|between', v) else v for v in short]  # lone value = Wilo's 'Max. fluid temperature'
        line = ' · '.join([v for v in short if len(v) <= 70][:2]) or o['design'].split('.')[0][:90]
    if 'Q max.(ℓ/min)' in specs:  # HiMulti 5 gives flow and head only in its one-line table
        line = 'up to %s l/min · head up to %s m' % (specs['Q max.(ℓ/min)'], specs['H max.(m)'])
    summary = o['design'].rstrip('.') + '.' + (' Application: ' + o['application'].rstrip('.') + '.' if o['application'] else '')
    slug = 'wl-' + o['slug']
    src = os.path.join(D, 'img', o['slug'] + os.path.splitext(o['image'])[1])
    im = Image.open(src).convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    bg.thumbnail((1200, 1200)); bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    t = o['type']
    if t == 'System':  # Wilo's own wording from the design text; 'System' alone says nothing on a card
        fire = 'firefighting' in o['design'].lower()
        t, sub = ('Fire-fighting pressure boosting system', 'Fire-fighting sets') if fire else ('Pressure boosting system', 'Booster sets')
    else:
        sub = SUB[t]
    out.append(dict(slug=slug, name=o['name'] + ' ' + (t if t[1:2].isupper() else t[0].lower() + t[1:]), model='Wilo-' + o['name'], cat='Pumps', sub=sub, line=line,
                    summary=summary, specs=specs, page_url=o['url'], datasheet_url=''))
assert len(out) == 99 and len({o['slug'] for o in out}) == 99 and len({o['name'] for o in out}) == 99, len(out)
json.dump(out, open(os.path.join(D, 'wilo.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'Wilo entries')
