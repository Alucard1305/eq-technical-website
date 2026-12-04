"""Builds public/catalogue.json from raw/catalogue/LIST.md, raw/catalogue/products.json and public/a/cat/*.webp."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT_NAMES = {'Steam & water boilers':'Boilers','Electric steam':'Electric steam','Heat exchangers':'Heat exchangers','Heat pumps':'Heat pumps',
 'Water heaters':'Water heaters','Solar':'Solar','Storage tanks':'Storage tanks','Controls':'Control panels','Burners':'Burners','Chimneys':'Chimneys',
 'Burner spares':'Burner spare parts','Fuel line':'Fuel line parts','Boiler spares':'Boiler spare parts','Piping':'Piping accessories'}
rows = []
for line in open(os.path.join(R, 'raw/catalogue/LIST.md'), encoding='utf-8'):
    if '|' not in line or line.startswith('Format'): continue
    p = [x.strip() for x in line.split('|')]
    rows.append(dict(slug=p[0], title=p[1], cat=CAT_NAMES.get(p[2], p[2])))
info = {}
pj = os.path.join(R, 'raw/catalogue/products.json')
if os.path.exists(pj):
    d = json.load(open(pj, encoding='utf-8'))
    for o in (d if isinstance(d, list) else d.values()): info[o['slug']] = o
over = {}
oj = os.path.join(R, 'raw/catalogue/overrides.json')
if os.path.exists(oj): over = json.load(open(oj, encoding='utf-8'))
MAKERS = {'Unical AG': 'Unical', 'KLINGER': 'Klinger', 'GESTRA': 'Gestra'}
out = []
for r in rows:
    s = r['slug']; o = info.get(s, {}); ov = over.get(s, {})
    if ov.get('skip'): continue
    img = ov.get('img') or ('a/cat/%s.webp' % s)
    if not os.path.exists(os.path.join(R, 'public', img)): continue
    t = r['title']; m = re.search(r'\s([\d.,]+\s?[–-]\s?[\d.,]+\s?(?:kW|KW|kg/h|KG/HR|kg/hr|LT|L|lt)\b.*)$', t)
    name = ov.get('name') or t.split(',')[0].strip()
    specs = {k: v for k, v in (o.get('specs') or {}).items() if k not in ov.get('drop', [])}
    specs.update(ov.get('specs', {}))
    specs = {(k[0].upper() + k[1:]).replace('_', ' '): v for k, v in specs.items() if v}
    out.append(dict(slug=s, cat=r['cat'], name=name, line=ov.get('line', ''), maker=MAKERS.get(ov.get('maker', o.get('maker', '')), ov.get('maker', o.get('maker', ''))),
                    model=ov.get('model', o.get('model', '')), summary=ov.get('summary', o.get('summary', '')), specs=specs, img=img))
json.dump(out, open(os.path.join(R, 'public/catalogue.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'products')
