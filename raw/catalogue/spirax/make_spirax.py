"""Spirax Sarco range pages (Dad #117): spirax-raw.json (scrape_spirax.py) -> spirax.json + public/a/cat/sx-*.webp.

One entry per Spirax range page in the boiler-room categories. Summary = Spirax's own overview sentences (photo
captions and footer text dropped); for the five pages without an overview, SUM gives a line built only from the
page's document titles. 'Models' lists the model codes named in the page's TI documents. The link goes to the
range page, where every TI datasheet sits; the PDF link is set only for a brochure (SB) on the whole range. Left out: clean steam / Food+ items, the SPC3x page (empty), STS17 (same as Swivel connectors) and two
marketing pages. Photos are Spirax studio shots on a light grey background, used uncut (max 1200 px).
"""
import json, os, re
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
DROP = {'sts17', 'bt6-b', 'spc3x', 'vlm30', 'simpler-way-to-save-energy', 'evc'}

PA, VA, BR, BS = 'Piping accessories', 'Valves', 'Boiler room equipment', 'Boiler spare parts'
TRAPS = (PA, 'Steam traps and sight glasses')
CAT = {
 'balanced-pressure-steam-traps': TRAPS, 'ball-float-steam-traps': TRAPS, 'bimetallic-steam-traps': TRAPS,
 'fixed-temperature-discharge-steam-traps': TRAPS, 'inverted-bucket-steam-traps': TRAPS, 'manifolds-and-insulation-jackets': TRAPS,
 'sealed-steam-traps': TRAPS, 'swivel-connectors-and-traps': TRAPS, 'thermodynamic-steam-traps': TRAPS, 'sight-glasses': TRAPS,
 'blowdown-vessels': (BR, 'Blowdown and condensate'), 'heat-recovery-systems': (BR, 'Blowdown and condensate'), 'vent-heads': (BR, 'Blowdown and condensate'),
 'boiler-house-energy-monitor': ('Control panels', 'Boiler house monitoring'),
 'bottom-blowdown-systems': (BS, 'Blowdown'), 'tds-blowdown-controls': (BS, 'Blowdown'),
 'conductivity-meters': (BS, 'Sensors and switches'), 'level-controls': (BS, 'Level control'),
 'feedtanks': (BR, 'Deaerators and water treatment'), 'sample-coolers': (BR, 'Deaerators and water treatment'), 'steam-injectors': (BR, 'Deaerators and water treatment'),
 'electrical-pumps': ('Pumps', 'Condensate pumps'), 'mechanical-pumps': ('Pumps', 'Condensate pumps'),
 'sp7': (VA, 'Valve accessories'), 'positioners-controllers-and-sensors': (VA, 'Valve accessories'),
 'control-valves': (VA, 'Control valves'), 'self-acting-controls': (VA, 'Control valves'),
 'electric-actuators': (VA, 'Actuators'), 'pneumatic-actuators': (VA, 'Actuators'),
 'pressure-reducing-and-surplussing-valves': (VA, 'Pressure reducing valves'), 'safety-valves': (BS, 'Safety valves'),
 'desuperheaters': (BR, 'Desuperheaters and thermocompressors'), 'thermocompressors': (BR, 'Desuperheaters and thermocompressors'),
 'air-vents-and-air-eliminators': (PA, 'Air vents'), 'vacuum-breakers': (PA, 'Air vents'),
 'check-valves': (VA, 'Check valves'), 'depressurisation-valves': (VA, 'Special valves'),
 'diffusers': (PA, 'Diffusers'), 'hosedown-stations': (PA, 'Hosedown stations'), 'insulation-jackets': (PA, 'Insulation jackets'),
 'pressure-and-temperature-gauges': (PA, 'Gauges'), 'separators': (BR, 'Steam separators'), 'strainers-and-filters': (PA, 'Strainers'),
 'ball-valves': (VA, 'Ball valves'), 'bellows-sealed-stop-valves': (VA, 'Stop valves'), 'hv3-stop-valves': (VA, 'Stop valves'), 'piston-valves': (VA, 'Piston valves'),
 'electromagnetic-flowmeters': (PA, 'Flowmeters'), 'flowmetering-computers': (PA, 'Flowmeters'), 'gilflo-flowmeters': (PA, 'Flowmeters'),
 'ilva': (PA, 'Flowmeters'), 'orifice-plate-flowmeters': (PA, 'Flowmeters'), 'target-flowmeters': (PA, 'Flowmeters'),
 'heat-exchangers': ('Heat exchangers', 'Steam heat exchanger units'),
}
SUM = {  # pages without an overview: built from their document titles only
 'fixed-temperature-discharge-steam-traps': 'Liquid expansion steam traps that discharge condensate at a fixed temperature, including the No.8 trap and the Bydrain frost protection trap.',
 'manifolds-and-insulation-jackets': 'MSC manifolds for steam distribution and condensate collection (ASTM and DIN versions, MSC-210 long pitch), with matching IJ-MSC insulation jackets.',
 'swivel-connectors-and-traps': 'Pipeline connectors with swivel steam traps: PC3000 / PC4000 and IPC20 / IPC21 connectors, the STS17.2 quick-fit trapping solution and the UFT14HC universal float trap, with insulation jackets.',
 'sp7': 'SP7 smart positioners for pneumatic control valves, in the SP7-10/11/12 and SP7-20/21/22 versions.',
 'ilva': 'ILVA in-line variable area flowmeter.',
}
STOP = ('Explore products', 'Explore Products', 'Contact us', 'UK links', 'Download')
BAD = {'DN', 'PN', 'EN', 'ASTM', 'ASME', 'DIN', 'ANSI', 'BSP', 'NPT', 'SG', 'IJ', 'UK', 'ATEX', 'IP', 'CE', 'HC', 'SB', 'TI', 'IM', 'PED'}


def nice(t):
    w = t.split(' ')
    return ' '.join([w[0]] + [x if (re.search(r'\d', x) or (x.isupper() and len(x) > 1)) else x.lower() for x in w[1:]])


def summary(r):
    keep = []
    for l in r['overview']:
        if l.startswith(STOP): break
        if l.endswith(('.', '!')) and l.strip('. '): keep.append(l.lstrip('- ').strip())
    s = ' '.join(keep).replace('. .', '.')
    if len(s) > 520:  # keep whole sentences
        s = s[:520].rsplit('. ', 1)[0] + '.'
    return s[:1].upper() + s[1:]


def models(r):
    seen = []
    lines = [d['name'] for d in r['docs'] if d['ref'].startswith('TI')]
    if 'Explore products in this category' in ' '.join(r['overview']) or 'Explore Products in this category' in ' '.join(r['overview']):
        i = [l.lower() for l in r['overview']].index('explore products in this category') + 1
        lines += [l for l in r['overview'][i:] if not l.startswith(STOP)][:12]
    for n in lines:
        for m in re.findall(r'\b([A-Z]{1,6}\d{1,4}[A-Z]{0,4}(?:\.\d)?)\b', n):
            if re.match(r'^(DN|PN|EN|TI|SB|IM)\d', m) or m in BAD: continue
            if m not in seen: seen.append(m)
    return seen


out = []
for r in json.load(open(os.path.join(H, 'spirax-raw.json'), encoding='utf-8')):
    k = r['url'].rstrip('/').split('/')[-1]
    if k in DROP or len(r['docs']) > 500: continue
    cat, sub = CAT[k]
    s = SUM.get(k) or summary(r)
    ms = models(r)
    specs = {}
    if ms: specs['Models'] = ', '.join(ms[:30])
    # only a brochure about the whole range (its title starts like the range name); otherwise the range page link is enough
    key = ' '.join(r['title'].lower().split()[:2])
    sb = [d for d in r['docs'] if d['ref'].startswith('SB') and key in d['name'].lower()]
    pdf = sb[0]['url'] if sb else ''
    slug = 'sx-' + k[:40]
    if r.get('img'):
        im = Image.open(os.path.join(H, 'img', r['img'])).convert('RGB'); im.thumbnail((1200, 1200))
        im.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=88)
    line = ('Models ' + ', '.join(ms[:4]) + (' …' if len(ms) > 4 else '')) if ms else 'Spirax Sarco range'
    out.append(dict(slug=slug, name=nice(r['title']), model='', cat=cat, sub=sub, line=line, summary=s, specs=specs,
                    page_url=r['url'], datasheet_url=pdf, has_img=bool(r.get('img'))))
json.dump(out, open(os.path.join(H, 'spirax.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'Spirax entries,', sum(o['has_img'] for o in out), 'with photo')
for o in out:
    if not o['summary'] or not o['has_img']: print('  check:', o['slug'], 'summary' if not o['summary'] else '', 'photo' if not o['has_img'] else '')
