"""Haier water heaters and solar (Dad #214): haier-raw.json (scrape_haier.py) -> haier.json + public/a/cat/hr-*.webp.
One entry per series page of haier.com/ae. Names, categories and summaries are written here from Haier's own feature list and specs;
specs are Haier's 'Specifications' list as published. Haier's photos are small products on a wide white 1200x628 canvas, so the
extra white is trimmed (6% margin kept)."""
import json, os
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
raw = {r['key']: r for r in json.load(open(os.path.join(H, 'haier-raw.json'), encoding='utf-8'))}
SOL, WH, HP = ('Solar', 'Solar systems'), ('Water heaters', 'Heat pump water heaters'), ('Water heaters', 'Electric water heaters')
# key -> (slug, (cat, sub), name, line, summary)
E = {
 'vacuumtubetyperembseries': ('hr-solar-remb', SOL, 'Vacuum tube solar water heater REMB', '100 – 300 L · 10 – 30 tubes · 1.5 kW backup',
   'Direct thermosyphon solar water heater with Ø58 x 1800 mm vacuum tubes on a galvanised steel frame and a stainless steel tank insulated with PU foam. 1.5 kW electric backup.'),
 'flatplatetypeflatroof': ('hr-solar-flat-roof', SOL, 'Flat plate solar water heater, flat roof', '200 / 300 L · 1 or 2 collectors',
   'Thermosyphon solar water heater with flat plate collectors on a frame for flat roofs, direct or indirect system. Absorber performance 95% ±2%.'),
 'flatplatetypesloperoof': ('hr-solar-slope-roof', SOL, 'Flat plate solar water heater, sloped roof', '200 / 300 L · 1 or 2 collectors',
   'Thermosyphon solar water heater with flat plate collectors laid on a sloped roof, direct or indirect system. Absorber performance 95% ±2%.'),
 'splittypes1series': ('hr-hp-s1', WH, 'Split heat pump water heater S1', '195 / 293 L · R134a · 2.15 kW backup',
   'Heat pump water heater with an outdoor unit and an indoor storage tank, R134a refrigerant, magnesium anode protection and 2150 W electric backup.'),
 'floorstandingtypem1series': ('hr-hp-m1', WH, 'All-in-one heat pump water heater M1', 'R290 · COP 4.5 · 195 / 246 L',
   'Floor-standing heat pump water heater with the heat pump on top of the tank. R290 refrigerant, COP 4.5, magnesium anode and 1500 W electric backup.'),
 'floorstandingtypem3series': ('hr-hp-m3', WH, 'All-in-one heat pump water heater M3', '195 / 240 / 246 L · R134a',
   'Floor-standing heat pump water heater with integrated heat pump, R134a refrigerant, magnesium anode and 1500 W electric backup.'),
 'floorstandingtypem7bseries': ('hr-hp-m7b', WH, 'All-in-one heat pump water heater M7B', 'R290 · Modbus BMS connection',
   'Floor-standing heat pump water heater with R290 refrigerant, magnesium and electronic anodes, 1500 W electric backup and Modbus connection to the building management system.'),
 'wallhangingtypem8bseries': ('hr-hp-m8b', WH, 'Wall-hung heat pump water heater M8B', 'R290 · Modbus BMS connection',
   'Wall-hung heat pump water heater with R290 refrigerant, magnesium and electronic anodes, 1200 W electric backup and Modbus connection to the building management system.'),
 'atwtypelinkwarmseries': ('hr-atw-linkwarm', ('Heat pumps', 'Residential'), 'Air to water heat pump Linkwarm', '6 – 16 kW · R290 · 3 / 6 kW backup',
   'Air to water heat pump with R290 refrigerant and micro-channel condenser, for heating and hot water. Rated heating output 6 to 16 kW, 8 L tank and 3 or 6 kW electric backup.'),
 'minitypesqm1series': ('hr-ewh-sqm1', HP, 'Compact electric water heater SQM1', '15 / 20 / 30 L · 1.5 kW',
   'Small wall-hung electric water heater with titanium-coated tank, reinforced magnesium anode and up or down water outlets. IPX4, ESMA 5 stars.'),
 'verticaltypea3series': ('hr-ewh-a3', HP, 'Vertical electric water heater A3', '30 – 100 L · 1.5 kW · 75 °C',
   'Vertical wall-hung electric water heater with triple-layer enamel tank, 1.5 kW heating element and mechanical control. IPX4, ESMA 5 stars.'),
 'horizontaltypeck1series': ('hr-ewh-ck1', HP, 'Horizontal electric water heater CK1', '50 / 80 / 100 L · 1.2 kW',
   'Horizontal electric water heater with triple-layer enamel tank, 20 mm PU foam insulation, reinforced magnesium anode and rotary temperature knob. IPX4.'),
 'horizontaltypehybridseries': ('hr-ewh-hybrid-pv', HP, 'Hybrid photovoltaic electric water heater', '60 / 80 L · AC 2.4 kW + DC 12 – 50 V',
   'Horizontal electric water heater that runs on mains power or directly from solar PV panels (DC 12 to 50 V), with enamel tank. AC rated power 2400 W.'),
 'freestandingtypejtldseries': ('hr-ewh-jtld', HP, 'Floor-standing electric water heater JTLD', '150 / 200 L · 2.15 / 2.7 kW',
   'Large floor-standing electric water heater with triple-layer enamel tank, reinforced magnesium anode and five safety protections. IPX4.'),
}
def trim(im):
    im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('RGB')
    box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).point(lambda v: 255 if v > 12 else 0).getbbox()
    w, h = box[2] - box[0], box[3] - box[1]; m = int(max(w, h) * 0.06)
    return im.crop((max(0, box[0] - m), max(0, box[1] - m), min(im.width, box[2] + m), min(im.height, box[3] + m)))
out = []
for k, (slug, (cat, sub), name, line, summary) in E.items():
    r = raw[k]
    trim(Image.open(os.path.join(H, 'img', r['img']))).save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    specs = {kk: v for kk, v in r['specs'].items() if kk != 'Type' and v}
    out.append(dict(slug=slug, name=name, model=r['name'].split()[-2] if r['name'].lower().endswith('series') else '', cat=cat, sub=sub, line=line,
                    summary=summary, specs=specs, page_url=r['url'], datasheet_url=r['pdf']))
json.dump(out, open(os.path.join(H, 'haier.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'Haier entries')
