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
sheets = {}
dj = os.path.join(R, 'raw/catalogue/datasheets.json')
if os.path.exists(dj): sheets = json.load(open(dj, encoding='utf-8'))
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
                    model=ov.get('model', o.get('model', '')), summary=ov.get('summary', o.get('summary', '')), specs=specs, img=img,
                    sub=ov.get('sub', ''), op=ov.get('op', ''), nox=ov.get('nox', ''),
                    page=ov.get('page', o.get('page_url', '') if str(o.get('page_url', '')).startswith('http') else ''),
                    pdf=ov.get('pdf', sheets.get(s, ''))))

# Riello range (raw/catalogue/riello/riello.json), one product per Riello product page
FUEL_SUB = {'Gas': 'Gas burners', 'Light oil': 'Light oil burners', 'Heavy oil': 'Heavy oil burners', 'Dual fuel': 'Dual fuel burners'}
rj = os.path.join(R, 'raw/catalogue/riello/riello.json')
if os.path.exists(rj):
    for o in json.load(open(rj, encoding='utf-8')):
        s = o['slug']; ov = over.get(s, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        process = 'Process' in (o.get('specs') or {}).get('Riello category', '') or (o.get('specs') or {}).get('Riello group') == 'Ovens'
        specs = {k: v for k, v in (o.get('specs') or {}).items() if v and k not in ov.get('drop', []) + ['Riello category', 'Riello group']}
        if o.get('low_nox'): specs['Emissions'] = o['low_nox']
        if process: specs['Application'] = 'Process heat (ovens, dryers)'
        specs.update(ov.get('specs', {}))
        line = ov.get('line') or ' · '.join(x for x in [o.get('firing_kw', '').replace(' kW', '') + ' kW' if o.get('firing_kw') else '', o.get('operation', '')] if x)
        out.append(dict(slug=s, cat='Burners', name=ov.get('name') or o['name'], line=line, maker='Riello',
                        model=ov.get('model') or o.get('series', ''), summary=ov.get('summary') or o.get('summary', ''), specs=specs, img=img,
                        sub=ov.get('sub') or ('Process burners' if process else FUEL_SUB.get(o.get('fuel', ''), 'Other burners')), op=ov.get('op') or o.get('operation', ''),
                        nox=ov.get('nox') or o.get('low_nox', '') or 'Standard', page=o.get('page_url', ''), pdf=ov.get('pdf') or o.get('datasheet_url', '')))
# PHE Thermal plate heat exchangers (raw/catalogue/phe/phe.json)
PHE_SUB = {'Gasketed plate heat exchanger': 'Gasketed plate heat exchangers', 'Brazed plate heat exchanger': 'Brazed plate heat exchangers'}
PHE_NAME = {'phe-heater-cbm': 'Flanged brazed heat exchanger Heater CBM', 'phe-thermal-insulation': 'Insulation jacket for plate heat exchangers',
            'phe-support-feet': 'Support feet for plate heat exchangers', 'phe-spare-parts': 'Plates, gaskets and spare parts', 'phe-mod-36': 'Replacement plates Mod. 36'}
pj = os.path.join(R, 'raw/catalogue/phe/phe.json')
if os.path.exists(pj):
    for o in json.load(open(pj, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        sp = o.get('specs') or {}
        typ = o.get('type', '')
        name = ov.get('name') or PHE_NAME.get(s_) or (('Gasketed plate heat exchanger ' if 'Gasketed' in typ else 'Brazed plate heat exchanger ') + o['name'])
        line = ov.get('line') or ' · '.join(x for x in [sp.get('Connection size', '').split(' (')[0], ('up to %s plates' % sp['Max number of plates']) if sp.get('Max number of plates') else '', sp.get('Max working pressure', '')] if x)
        out.append(dict(slug=s_, cat='Heat exchangers', name=name, line=line, maker='PHE Thermal', model=o['name'] if o['name'].startswith('Mod') else '',
                        summary=ov.get('summary') or o.get('summary', ''), specs={k: v for k, v in sp.items() if v}, img=img,
                        sub=ov.get('sub') or PHE_SUB.get(typ, 'Accessories and spare parts'), op='', nox='', page='', pdf=o.get('datasheet_url', '')))


# ICI Caldaie, Coterm and KLINGER Schöneberg ranges (raw/catalogue/{ici,coterm,klinger}/*.json, gathered from the makers' sites)
def gallery(slug):
    g = sorted(f for f in os.listdir(os.path.join(R, 'public/a/cat/g')) if re.fullmatch(re.escape(slug) + r'-[23]\.webp', f))
    return ['a/cat/g/' + f for f in g]
ICI_SKIP = {'ici-evosteam', 'ici-greenox-bt-cond', 'ici-tnx', 'ici-bax'}  # already in the catalogue as b-3pass, b-condensing, b-water, x-whr
ICI_CAT = {'Industrial Steam Boilers': ('Boilers', 'Steam boilers', 'Steam boiler'), 'Industrial Hot Water Boilers': ('Boilers', 'Hot water boilers', 'Hot water boiler'),
           'Superheated Water Boilers': ('Boilers', 'Superheated water boilers', 'Superheated water boiler'),
           'Waste Heat Recovery Boilers': ('Boilers', 'Waste heat recovery boilers', 'Waste heat recovery boiler'),
           'Thermal Oil Boilers': ('Boilers', 'Thermal oil heaters', 'Thermal oil heater'), 'Condensing Boilers': ('Boilers', 'Condensing boilers', 'Condensing boiler'),
           'Non-Condensing Boilers': ('Boilers', 'Hot water boilers', 'Hot water boiler'), 'Modulating Burners': ('Burners', 'Gas burners', 'Modulating gas burner')}
ICI_ANC = {'ici-evx': ('Boilers', 'Steam boilers', 'Indirect steam generator'), 'ici-ecxv': ('Boiler room equipment', 'Economisers', 'Vertical economiser'),
           'ici-eco-g': ('Boiler room equipment', 'Economisers', 'Economiser for steam boilers'), 'ici-cov': ('Boiler room equipment', 'Distribution headers', 'Distribution header'),
           'ici-veo': ('Boiler room equipment', 'Expansion and storage vessels', 'Thermal oil expansion vessel'), 'ici-vea': ('Boiler room equipment', 'Expansion and storage vessels', 'Superheated water expansion vessel'),
           'ici-vex': ('Boiler room equipment', 'Expansion and storage vessels', 'Steam accumulator'), 'ici-storage-tank': ('Boiler room equipment', 'Expansion and storage vessels', 'Thermal oil storage tank'),
           'ici-bdv': ('Boiler room equipment', 'Blowdown and condensate', 'Blowdown vessel'), 'ici-vrc': ('Boiler room equipment', 'Blowdown and condensate', 'Condensate collection tank'),
           'ici-deg': ('Boiler room equipment', 'Deaerators and water treatment', 'Atmospheric deaerator'), 'ici-deg-p': ('Boiler room equipment', 'Deaerators and water treatment', 'Pressurised deaerator'),
           'ici-add': ('Boiler room equipment', 'Deaerators and water treatment', 'Feed water treatment unit')}
COT_CAT = {'Industrial Gas Fired Water Heaters': ('Water heaters', 'Gas water heaters', 'Gas water heater'), 'Industrial Electric Water Heaters': ('Water heaters', 'Electric water heaters', 'Electric water heater'),
           'Residential Electric Water Heaters': ('Water heaters', 'Electric water heaters', 'Electric water heater'),
           'Residential Wood Fired / Wood Fired Electric Water Heaters': ('Water heaters', 'Wood-fired water heaters', 'Wood-fired water heater'),
           'Industrial Water Heaters – Modular Premixed Condensation': ('Water heaters', 'Condensing water heaters', ''),
           'Domestic Storage Hot Water Boilers': ('Water heaters', 'Indirect cylinders', 'Hot water cylinder'), 'Industrial Storage Hot Water Boilers': ('Storage tanks', 'Storage tanks', 'Storage tank'),
           'Chilled Storage Water Boilers': ('Storage tanks', 'Chilled water tanks', 'Chilled water tank')}
COT_SUB = {'coterm-bslo': ('Water heaters', 'Solar cylinders', 'Solar cylinder'), 'coterm-bslc': ('Water heaters', 'Solar cylinders', 'Solar cylinder')}
KLS_CAT = {'Ball Valves': ('Valves', 'Ball valves', 'Ball valve'), 'Innovation': ('Valves', 'Ball valves', ''), 'Ball Valves Accessories': ('Valves', 'Valve accessories', ''),
           'Automation solutions': ('Valves', 'Actuated valves', ''), 'Special Applications': ('Valves', 'Special valves', ''), 'AB-Cocks': ('Valves', 'Gauge cocks', ''),
           'Measuring Instruments / Gauge Glasses': ('Gauge glass', 'Level gauges', '')}  # own category since Dad #224
def ext_line(sp, keys):
    return ' · '.join(sp[k].replace(' ÷ ', '–').replace('÷', '–') for k in keys if sp.get(k))[:90]
for mk, maker in (('ici', 'ICI Caldaie'), ('coterm', 'Coterm'), ('klinger', 'KLINGER Schöneberg')):
    jp = os.path.join(R, 'raw/catalogue/%s/%s.json' % (mk, mk))
    if not os.path.exists(jp): continue
    for o in json.load(open(jp, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip') or s_ in ICI_SKIP: continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        sp = {k: v for k, v in (o.get('specs') or {}).items() if v and k not in ('Additional brochure',) + tuple(ov.get('drop', []))}
        nm = o['name'].replace('KLINGER ', '').strip()
        if mk == 'ici':
            cat, sub, noun = ICI_ANC.get(s_) or ICI_CAT[o['category']]
            line = ext_line(sp, ['Steam production', 'Nominal power', 'Design pressure'])
        elif mk == 'coterm':
            cat, sub, noun = COT_SUB.get(s_) or COT_CAT[o['category']]
            line = ext_line(sp, ['Capacity', 'Fuel', 'Voltage'])
        else:
            cat, sub, noun = KLS_CAT.get(o['category']) or ('Valves', 'Piston valves', 'Piston valve')
            if 'needle' in s_: sub, noun = 'Needle valves', ''
            if o['category'] == 'Ball Valves' and ('ball' in nm.lower()): noun = ''
            line = ext_line(sp, ['Nominal size', 'Nominal size (ANSI)'])
        name = ov.get('name') or (noun + ' ' + nm if noun and noun.lower() not in nm.lower() else nm)
        p = dict(slug=s_, cat=cat, name=name, line=ov.get('line') or line, maker=maker, model=o.get('model', '') if o.get('model', '') != nm else '',
                 summary=ov.get('summary') or o.get('summary', ''), specs=sp, img=img, sub=ov.get('sub') or sub, op='', nox='',
                 page=o.get('page_url', ''), pdf=ov.get('pdf') or o.get('datasheet_url', ''))
        if s_ == 'ici-neox': p.update(op='Modulating', nox='Low NOx (class 3)', line='Modulating · Low NOx class 3')
        if gallery(s_): p['imgs'] = gallery(s_)
        out.append(p)


# Ecoflam burners and Jeremias chimney systems (raw/catalogue/{ecoflam,jeremias}/*.json); galleries from public/a/cat/g/<slug>-N.webp
JER_SUB = {'Single wall exhaust system': ('Single-wall flue systems', 'Single-wall flue system'), 'Concentric exhaust system': ('Concentric flue systems', 'Concentric flue system'),
           'Double wall exhaust system': ('Double-wall chimney systems', 'Double-wall chimney system'), 'Lightweight chimney and wall duct': ('Lightweight chimney shafts', 'Lightweight chimney shaft'),
           'Industrial steel chimney': ('Industrial chimneys', 'Industrial steel chimney'), 'Industrial flue gas systems': ('Industrial flue gas systems', '')}
def gal_all(slug):
    d = os.path.join(R, 'public/a/cat/g')
    g = sorted((f for f in os.listdir(d) if re.fullmatch(re.escape(slug) + r'-\d\.webp', f)), key=lambda f: int(f[len(slug) + 1:-5]))
    return ['a/cat/g/' + f for f in g]
for mk, maker in (('ecoflam', 'Ecoflam'), ('jeremias', 'Jeremias')):
    jp = os.path.join(R, 'raw/catalogue/%s/%s.json' % (mk, mk))
    if not os.path.exists(jp): continue
    for o in json.load(open(jp, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        sp = {k: v for k, v in (o.get('specs') or {}).items() if v}
        if mk == 'ecoflam':
            outs = [(k[7:], v) for k, v in sp.items() if k.startswith('Output ')]
            sp = {k: v for k, v in sp.items() if not k.startswith('Output ') and k != 'Ecoflam range'}
            if 'Models' in sp: sp['Models in range'] = sp.pop('Models')
            nm = o['name'].replace('TS ', 'TS duoblock ')
            fuel = o.get('fuel', '')
            name = ov.get('name') or '%s burner %s' % ({'Gas': 'Gas', 'Light oil': 'Light oil', 'Heavy oil': 'Heavy oil', 'Dual fuel': 'Dual fuel'}.get(fuel, ''), nm)
            for a, b in (('TS duoblock gas / light oil', 'TS duoblock (gas / light oil)'), ('TS duoblock gas / heavy oil', 'TS duoblock (gas / heavy oil)'), ('TS duoblock light oil', 'TS duoblock'), ('TS duoblock heavy oil', 'TS duoblock'), ('TS duoblock gas', 'TS duoblock')):
                if a in name: name = name.replace(a, b); break
            line = ' · '.join(x for x in [o.get('firing_kw', ''), o.get('operation', '').split(' / ')[-1] if o.get('operation') else ''] if x)
            op = 'Progressive / modulating' if ('Progressive' in o.get('operation', '') or 'Modulating' in o.get('operation', '')) else ('Two-stage' if 'Two' in o.get('operation', '') else o.get('operation', ''))
            p = dict(slug=s_, cat='Burners', name=name, line=ov.get('line') or line, maker=maker, model='', summary=ov.get('summary') or o.get('summary', ''), specs=sp, img=img,
                     sub=ov.get('sub') or FUEL_SUB.get(fuel, 'Other burners'), op=op, nox=o.get('low_nox', '').split(' / ')[0] or 'Standard',
                     page=o.get('page_url', ''), pdf=o.get('datasheet_url', ''))
        else:
            sub, noun = JER_SUB.get(o.get('category', ''), ('Chimney systems', ''))
            nm = o['name']
            name = ov.get('name') or (noun + ' ' + nm if noun else nm)
            line = sp.get('Inner diameter', '').split(' · ')[0].replace('and1', 'and 1')
            if line: line = 'Ø ' + line
            p = dict(slug=s_, cat='Chimneys', name=name, line=ov.get('line') or line, maker=maker, model='', summary=ov.get('summary') or o.get('summary', ''), specs=sp, img=img,
                     sub=ov.get('sub') or sub, op='', nox='', page=o.get('page_url', ''), pdf=o.get('datasheet_url', ''))
        if gal_all(s_): p['imgs'] = gal_all(s_)
        out.append(p)

# DUNGS gas-train and burner controls (raw/catalogue/dungs/dungs.json, built by make_dungs.py from dungs.com); one entry per product family
dj_ = os.path.join(R, 'raw/catalogue/dungs/dungs.json')
if os.path.exists(dj_):
    for o in json.load(open(dj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Dungs', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# GESTRA steam-system families (raw/catalogue/gestra/gestra.json, built by make_gestra.py from the GESTRA A-B Product Overview PDF)
gj_ = os.path.join(R, 'raw/catalogue/gestra/gestra.json')
if os.path.exists(gj_):
    for o in json.load(open(gj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Gestra', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Caleffi safety relief valves (raw/catalogue/caleffi/caleffi.json, built by make_caleffi.py from caleffi.com en-int)
cj_ = os.path.join(R, 'raw/catalogue/caleffi/caleffi.json')
if os.path.exists(cj_):
    for o in json.load(open(cj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Caleffi', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Pedrollo pumps, booster sets and pump controls (raw/catalogue/pedrollo/pedrollo.json, built by make_pedrollo.py from pedrollo.com/en)
pj_ = os.path.join(R, 'raw/catalogue/pedrollo/pedrollo.json')
if os.path.exists(pj_):
    for o in json.load(open(pj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Pedrollo', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Wilo pumps, batches A (heating and cooling) and B (water supply, boosting, fire sets) (raw/catalogue/wilo/wilo.json, built by make_wilo.py from wilo.com/ae/en, 50 Hz)
wj_ = os.path.join(R, 'raw/catalogue/wilo/wilo.json')
if os.path.exists(wj_):
    for o in json.load(open(wj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Wilo', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Wieland Onda heat exchangers (raw/catalogue/onda/onda.json, built by make_onda.py from onda-it.com/eng, Dad #121)
oj_ = os.path.join(R, 'raw/catalogue/onda/onda.json')
if os.path.exists(oj_):
    for o in json.load(open(oj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Wieland Onda', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Spirax Sarco range pages (raw/catalogue/spirax/spirax.json, built by make_spirax.py from spiraxsarco.com/global/en-GB, Dad #117)
xj_ = os.path.join(R, 'raw/catalogue/spirax/spirax.json')
if os.path.exists(xj_):
    for o in json.load(open(xj_, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        out.append(dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker='Spirax Sarco', model=o['model'],
                        summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                        page=o['page_url'], pdf=o['datasheet_url']))

# Batch of Dad #214 #219 #222 (2026-12-08): ICI accessories, Haier water heaters and solar, Unical industrial and professional, KLINGER level gauges; WIKA measurement (#251 #253 #255).
# Each JSON is built by the make_*.py next to it and already carries cat, sub, name, line and summary.
for rel, maker in (('ici/accessories.json', 'ICI Caldaie'), ('haier/haier.json', 'Haier'), ('unical/unical.json', 'Unical'), ('klinger/gauges.json', 'KLINGER Schöneberg'), ('wika/wika.json', 'WIKA')):
    jp = os.path.join(R, 'raw/catalogue', rel)
    if not os.path.exists(jp): continue
    for o in json.load(open(jp, encoding='utf-8')):
        s_ = o['slug']; ov = over.get(s_, {})
        if ov.get('skip'): continue
        img = ov.get('img') or ('a/cat/%s.webp' % s_)
        if not os.path.exists(os.path.join(R, 'public', img)): continue
        p = dict(slug=s_, cat=o['cat'], name=ov.get('name') or o['name'], line=ov.get('line') or o['line'], maker=maker, model=o['model'],
                 summary=ov.get('summary') or o['summary'], specs=o['specs'], img=img, sub=ov.get('sub') or o['sub'], op='', nox='',
                 page=o['page_url'], pdf=o['datasheet_url'])
        if gallery(s_): p['imgs'] = gallery(s_)
        out.append(p)

# numeric firing range for the Output filter (burners only)
import re
def kwr(p):
    for t in [p['specs'].get('Firing range', ''), p['line']] + list(p['specs'].values()):
        m = re.search(r'([\d.,]+)\s*[–-]\s*([\d.,]+)\s*kW', t or '')
        if m:
            f = lambda x: float(x.replace(',', ''))
            return [f(m.group(1)), f(m.group(2))]
    return None
for p in out:
    if p['cat'] == 'Burners': p['kw'] = kwr(p)
    if p.get('model') and p['model'].lower() == p['name'].lower(): p['model'] = ''
    if p.get('op') in ('Two-stage progressive/modulating', 'Two-stage progressive'): p['op'] = 'Progressive / modulating'; p['line'] = p['line'].replace('Two-stage progressive/modulating', 'Progressive / modulating')
for p in out:
    ov = over.get(p['slug'], {})
    if ov.get('imgs'): p['imgs'] = ov['imgs']
# Country of origin for brands (shown as "Italian product" etc.; non-European brands get none)
ORIGIN = {'Riello': 'Italian', 'ICI Caldaie': 'Italian', 'Coterm': 'Italian', 'PHE Thermal': 'Italian', 'Unical': 'Italian', 'Cordivari': 'Italian',
          'Wieland Onda': 'Italian', 'Caleffi': 'Italian', 'Pedrollo': 'Italian', 'Ariston': 'Italian', 'Ecoflam': 'Italian',
          'KLINGER Schöneberg': 'German', 'Siemens': 'German', 'Dungs': 'German', 'Jeremias': 'Spanish', 'Gestra': 'German', 'WIKA': 'German', 'Wilo': 'German',
          'Klinger': 'Austrian', 'Danfoss': 'Danish', 'Alfa Laval': 'Swedish', 'Spirax Sarco': 'British'}
for p in out:
    if ORIGIN.get(p['maker']): p['origin'] = ORIGIN[p['maker']] + ' product'
    if p['maker'] in ('KLINGER Schöneberg', 'Klinger'): p['maker'] = 'Klinger'  # one brand on the site (Dad #87); origin set above stays per product
out.sort(key=lambda p: p['maker'] != 'Coterm')  # Coterm first in the default order (Dad #89)
json.dump(out, open(os.path.join(R, 'public/catalogue.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), 'products')
