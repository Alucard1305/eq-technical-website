"""Wieland Onda heat exchangers (Dad #121): onda-raw.json (scrape_onda.py) -> onda.json + public/a/cat/on-*.webp.

One entry per Onda family page. Left out: US-market duplicates (B USA, LVC US, plate & frame US, M-SM US is only
used for its text), the Ohio stock page, 'how it works' pages, insulation kit, oil separators and liquid receivers
(not heat exchangers) and the Water Tank page (no text). The air-cooler pages carry only placeholder text on
onda-it.com, so their summaries name the type and point to the maker's datasheet; no figures are invented.
"""
import json, os
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
raw = {r['url'].rstrip('/').split('/')[-1]: r for r in json.load(open(os.path.join(H, 'onda-raw.json'), encoding='utf-8'))}

ST, BP, GP, AIR, SP = 'Shell and tube', 'Brazed plate heat exchangers', 'Gasketed plate heat exchangers', 'Air coolers and condensers', 'Special heat exchangers'
AIRNOTE = 'Models, capacities and dimensions are in the Wieland Onda datasheet.'
# key: page slug -> (model, name, sub, line, summary, specs)
E = {
 'dry-expansion-evaporators-fse': ('FSE', 'FSE dry-expansion shell and tube evaporator', ST, 'Air conditioning, data centre and process cooling',
   'Dry-expansion evaporator for air conditioning, data centre and process cooling. Its refrigerant distribution is designed for R290, R600a and the usual low-pressure HFC and HFO refrigerants, and the water side was optimised with CFD for lower pressure drop.',
   {'Type': 'Dry-expansion evaporator', 'Refrigerants': 'R290, R600a, low-pressure HFC / HFO'}),
 'dry-expansion-evaporators-lse': ('LSE', 'LSE dry-expansion shell and tube evaporator', ST, '160 – 1600 kW · up to 4 circuits',
   'Compact shell and tube evaporator for water chilling in air conditioning plants, brine cooling in refrigeration and water heating in heat pumps.',
   {'Type': 'Dry-expansion evaporator', 'Cooling capacity': '160 – 1600 kW (standard conditions)', 'Refrigerant circuits': 'up to 4'}),
 'dry-expansion-evaporators-sse': ('SSE', 'SSE dry-expansion shell and tube evaporator', ST, 'up to 2200 kW · up to 4 circuits',
   'Compact dry-expansion evaporator optimised for R134a and R1234ze, also usable with the most common refrigerants.',
   {'Type': 'Dry-expansion evaporator', 'Cooling capacity': 'up to 2200 kW', 'Refrigerant circuits': 'up to 4', 'Refrigerants': 'R134a, R1234ze and others'}),
 'dry-expansions-evaporators-lpe': ('LPE', 'LPE dry-expansion shell and tube evaporator (R134a)', ST, 'up to about 1150 kW · 1 to 4 circuits',
   'Compact evaporator for water chilling in air conditioning packages, liquid and brine cooling in refrigeration and heat pump applications. The LPE series is built for R134a.',
   {'Type': 'Dry-expansion evaporator', 'Cooling capacity': 'up to about 1150 kW', 'Refrigerant circuits': '1 to 4', 'Refrigerant': 'R134a'}),
 'dry-expansions-evaporators-mpe': ('MPE', 'MPE dry-expansion shell and tube evaporator', ST, 'about 15 – 1400 kW · 1 to 4 circuits',
   'Compact dry-expansion exchanger for water, liquid and brine cooling in refrigeration plants and hot water production in heat pumps.',
   {'Type': 'Dry-expansion evaporator', 'Cooling capacity': 'about 15 – 1400 kW', 'Refrigerant circuits': '1 to 4'}),
 'dry-expansions-evaporators-hpe': ('HPE', 'HPE dry-expansion shell and tube evaporator', ST, 'about 40 – 750 kW · 1 to 2 circuits',
   'Dry-expansion exchanger for water, liquid and brine cooling in refrigeration and hot water production in heat pumps, for HCFC, HFC and other compatible refrigerants.',
   {'Type': 'Dry-expansion evaporator', 'Cooling capacity': 'about 40 – 750 kW', 'Refrigerant circuits': '1 to 2'}),
 'flooded-evaporators-fls-flt': ('FLS / FLT', 'FLS and FLT flooded evaporators', ST, 'High-efficiency water chillers',
   'Flooded evaporators where a pool of refrigerant covers the tubes. Designed for high-efficiency water chillers with oil-free compressors, and also suited to screw compressors: low energy use, minimal refrigerant charge and close temperature approach.',
   {'Type': 'Flooded evaporator'}),
 'hybrid-film-evaporator': ('Hybrid Film', 'Hybrid Film evaporator', ST, 'Low refrigerant charge, patent pending',
   'Evaporator that combines pool-boiling reliability with the low refrigerant charge of a falling-film design. Developed and tested by Onda with oil-free turbo and screw compressors.',
   {'Type': 'Hybrid falling-film / flooded evaporator'}),
 'shell-and-tube-evaporator-hde': ('HDE', 'HDE hairpin-tube evaporator for high-pressure refrigerants', ST, 'R32, R454B, R410A · 49 barg',
   'Dry-expansion evaporator with hairpin tubes (BEU) for high-pressure refrigerants. Works as an evaporator in cooling-only units, or as evaporator and condenser in heat pumps and multi-purpose units. Replaces the HPE and HBE families.',
   {'Type': 'Dry-expansion evaporator, hairpin tubes (BEU)', 'Refrigerants': 'R32, R454B, R410A', 'Design (condenser mode)': '49 barg / 150 °C', 'Refrigerant circuits': 'up to 4 (shell up to 508 mm)'}),
 'shell-and-tube-condenser-c': ('C', 'C series shell and tube condensers', ST, '10 kW – 2 MW',
   'Water-cooled condensers for refrigerant gas in air conditioning and refrigeration plants, and for heat recovery.',
   {'Type': 'Water-cooled condenser', 'Heat capacity': '10 kW – 2 MW (standard conditions)'}),
 'shell-ant-tube-condenser-l': ('L', 'L series high-performance shell and tube condensers', ST, 'Low approach',
   'Water-cooled condensers for air conditioning, refrigeration and heat recovery, recommended where high performance and a low approach are needed. All compatible refrigerants.',
   {'Type': 'Water-cooled condenser'}),
 'shell-and-tube-condenser-crw': ('CRW', 'CRW compact shell and tube condensers', ST, '5 – 350 kW',
   'Compact water-cooled condenser for air conditioning and process cooling with HFC and HFO refrigerants. Its high-performance tube cuts the refrigerant charge by about 28% compared with finned-tube condensers.',
   {'Type': 'Water-cooled condenser', 'Heat capacity': '5 – 350 kW (European standard conditions)', 'Refrigerants': 'HFC, HFO'}),
 'condenser-b-europe-market': ('B', 'B series shell and tube condensers', ST, '50 – 1500 kW · 30 or 45 barg',
   'Water or glycol cooled condenser for air conditioning and process cooling with HFC and HFO refrigerants, with about 35% less refrigerant charge than traditional condensers.',
   {'Type': 'Water-cooled condenser', 'Capacity': '50 – 1500 kW', 'Shell side': '30 or 45 barg', 'Tube side': '10 barg', 'Standard layout': '2 passes, tube length 1850 mm'}),
 'marine-condenser-m-sm': ('M / SM', 'M and SM marine condensers (sea water)', ST, '35 – 750 kW · CuNi 90/10 tubes',
   'Shell and tube condensers for air conditioning and refrigeration using sea water as the cooling medium. Coated carbon-steel headers and tubesheets with CuNi 90/10 tubes.',
   {'Type': 'Sea-water cooled condenser', 'Heat rejection': '35 – 750 kW (Eurovent conditions)', 'Tubes': 'CuNi 90/10', 'Headers / tubesheets': 'Carbon steel, sea-water resistant coating'}),
 'oil-coolers-oil': ('OIL', 'OIL shell and tube oil coolers', ST, 'Oil side 30 bar · water side 10 bar',
   'Water-cooled shell and tube oil coolers.',
   {'Design temperature': '-10 to +120 °C', 'Design pressure, oil side': '30 bar', 'Design pressure, water side': '10 bar'}),
 'evaporators-with-water-storage-p-peg': ('P / PEG', 'P and PEG evaporators with water storage', ST, '4 – 35 kW',
   'Compact vertical hermetic evaporators for air conditioning, heat pumps and heat recovery at low capacities.',
   {'Type': 'Vertical hermetic evaporator', 'Capacity': '4 – 35 kW (standard conditions)'}),
 'hermetic-condensers-ceo-cev-hc': ('CEO / CEV / HC', 'CEO, CEV and HC hermetic condensers', ST, '2.6 – 50 kW',
   'Hermetic water-cooled condensers for refrigerant gas in air conditioning and refrigeration plants.',
   {'Type': 'Hermetic condenser', 'Heat rejection': '2.6 – 50 kW (standard conditions)'}),
 'brazed-plates-heat-exchangers': ('BPHE', 'Brazed plate heat exchangers', BP, 'AISI 316L plates · copper brazed',
   'Brazed plate heat exchangers for evaporation and condensation in air conditioning and refrigeration, hot water production in heat pumps and heat recovery. Mounting supports and insulation on request.',
   {'Plates': 'Stainless steel AISI 316L', 'Connections': 'Stainless steel AISI 304L', 'Brazing': 'Copper 99.99%'}),
 'new-brazed-plate-evaporator-s727': ('S727', 'S727 dual-circuit brazed plate evaporator', BP, 'up to 700 kW',
   'The largest plate in the Onda range, for air conditioning and process cooling with low-pressure refrigerants. Patented distribution system for stable performance with large plate packs.',
   {'Cooling capacity': 'up to 700 kW', 'Refrigerants': 'R1234ze, R515B, R513A, R134a', 'Circuits': '2'}),
 'bphe-with-flanges-connections': ('S182 / S82 / S16', 'OIL brazed plate heat exchangers with SAE flanges', BP, 'For high-viscosity fluids',
   'Brazed plate series for oil and other high-viscosity fluids, with a corrugation designed for low pressure drop.',
   {'Connections': 'SAE flanges', 'Models': 'S182, S82, S16'}),
 'plate-and-frame-standard': ('GG', 'Gasketed plate and frame heat exchangers, standard line', GP, 'HVAC, industry, district heating',
   'Gasketed plate heat exchangers in many sizes for HVAC and industry: power, marine, chemical, cogeneration, district heating and cooling. Insulation on request.',
   {'Frame': 'Carbon steel, painted', 'Plates': 'AISI 316L / titanium / AISI 304L', 'Gaskets': 'NBR (110 °C max) / EPDM (140 °C max)', 'Tightening bolts': 'Galvanised steel', 'Connections': 'AISI 304 / AISI 316 / PVC / POM-C'}),
 'plate-and-frame-inox-line': ('Inox line', 'Gasketed plate and frame heat exchangers, full stainless (Inox line)', GP, 'AISI 304 frame',
   'Gasketed plate heat exchangers with frame, stud bolts, feet and tie rods all in AISI 304 stainless steel. Insulation on request.',
   {'Frame, bolts, feet, tie rods': 'AISI 304', 'Plates': 'AISI 316L / titanium / AISI 304L', 'Gaskets': 'NBR (110 °C max) / EPDM (140 °C max)', 'Connections': 'AISI 316 / PVC / POM-C'}),
 'special-heat-exchangers-1': ('Special', 'Special plate and frame heat exchangers', GP, 'Custom design · up to 20 bar',
   'Plate and frame heat exchangers designed to the customer\'s requirements by the Onda technical department. Third-party certification and testing on request.',
   {'Materials': 'Titanium, AISI 304, AISI 316', 'Pressure': 'up to 20 bar', 'Temperature': '-20 to 150 °C'}),
 'e-eg-ed': ('E / EG / ED', 'E, EG and ED unit coolers', AIR, 'Refrigeration unit coolers', 'Air unit coolers for cold rooms and refrigeration. ' + AIRNOTE, {'Type': 'Unit cooler'}),
 'eka-ekd-ekc': ('EKA / EKD / EKC', 'EKA, EKD and EKC commercial unit coolers', AIR, 'Commercial refrigeration', 'Commercial unit coolers for cold rooms. ' + AIRNOTE, {'Type': 'Commercial unit cooler'}),
 'a-ad': ('A / AD', 'A and AD brine coolers', AIR, 'Brine coolers', 'Air coolers working with brine or glycol. ' + AIRNOTE, {'Type': 'Brine cooler'}),
 'er-ar': ('ER / AR', 'ER and AR radial unit coolers and brine coolers', AIR, 'High available static pressure',
   'Radial-fan unit coolers for commercial and industrial refrigeration where high available static pressure is needed. ' + AIRNOTE, {'Type': 'Radial unit cooler / brine cooler'}),
 'flv-pflv': ('FLV / PFLV', 'FLV and PFLV liquid coolers (dry coolers)', AIR, 'Dry coolers', 'V-design liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'glv-pglv': ('GLV / PGLV', 'GLV and PGLV liquid coolers (dry coolers)', AIR, 'Dry coolers', 'V-design liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'fvn-pfvn': ('FVN / PFVN', 'FVN and PFVN liquid coolers (dry coolers)', AIR, 'Dry coolers', 'Liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'mvl-pmvl': ('MVL / PMVL', 'MVL and PMVL liquid coolers (dry coolers)', AIR, 'Dry coolers', 'Liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'fn-pfn': ('FN / PFN', 'FN and PFN liquid coolers (dry coolers)', AIR, 'Dry coolers', 'Flat liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'fnd-pfnd': ('FND / PFND', 'FND and PFND liquid coolers (dry coolers)', AIR, 'Dry coolers', 'Flat liquid coolers (dry coolers) for water and glycol. ' + AIRNOTE, {'Type': 'Liquid cooler / dry cooler'}),
 'clv': ('CLV', 'CLV remote air-cooled condensers', AIR, 'Air-cooled condensers', 'V-design remote air-cooled condensers for refrigeration and air conditioning. ' + AIRNOTE, {'Type': 'Remote air-cooled condenser'}),
 'cvn': ('CVN', 'CVN remote air-cooled condensers', AIR, 'Air-cooled condensers', 'Remote air-cooled condensers for refrigeration and air conditioning. ' + AIRNOTE, {'Type': 'Remote air-cooled condenser'}),
 'hvl': ('HVL', 'HVL remote air-cooled condensers', AIR, 'Air-cooled condensers', 'Remote air-cooled condensers for refrigeration and air conditioning. ' + AIRNOTE, {'Type': 'Remote air-cooled condenser'}),
 'cn': ('CN', 'CN remote air-cooled condensers', AIR, 'Air-cooled condensers', 'Flat remote air-cooled condensers for refrigeration and air conditioning. ' + AIRNOTE, {'Type': 'Remote air-cooled condenser'}),
 'cnd': ('CND', 'CND remote air-cooled condensers', AIR, 'Air-cooled condensers', 'Flat remote air-cooled condensers for refrigeration and air conditioning. ' + AIRNOTE, {'Type': 'Remote air-cooled condenser'}),
 'special-heat-exchangers': ('Special', 'Special shell and tube heat exchangers', SP, 'Custom design · up to 100 bar',
   'Heat exchangers designed with the customer by the Onda technical department, with finned tubes made in house. Third-party certification and testing on request.',
   {'Materials': 'Titanium, cupronickel, superduplex, copper, stainless steel, carbon steel', 'Pressure': 'up to 100 bar', 'Temperature': '-57 to 250 °C',
    'Size': 'diameter up to 2000 mm, length up to 10000 mm', 'Weight': 'up to 20 000 kg'}),
 'assembled-shell-and-tube-heat-exchangers': ('Modules', 'Assembled evaporator and condenser modules', SP, 'Built to the customer\'s layout',
   'Modules with evaporator and condensers assembled together, with feet and supports for compressors, electric panel and filters laid out with the customer. Lifting by forklift rollover supports or crane lugs on request.', {}),
 'marine-bronze-condensers': ('Marine bronze', 'Marine condensers with bronze headers', SP, 'Bronze and brass alloy headers',
   'Special condensers for marine use with headers in bronze and brass alloys, designed to the customer\'s specification with FEM analysis where needed and all required certifications.', {}),
}

out = []
for k, (model, name, sub, line, summary, specs) in E.items():
    r = raw[k]
    slug = 'on-' + k.replace('dry-expansions-', 'dx-').replace('dry-expansion-', 'dx-').replace('shell-and-tube-', 'st-').replace('shell-ant-tube-', 'st-')[:40]
    im = Image.open(os.path.join(H, 'img', r['img']))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg
    im = im.convert('RGB'); im.thumbnail((1200, 1200))
    im.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=88)
    pdf = r['pdfs'][0] if r['pdfs'] else ''
    out.append(dict(slug=slug, name=name, model=model, cat='Heat exchangers', sub=sub, line=line, summary=summary, specs=specs,
                    page_url=r['url'], datasheet_url=pdf))
json.dump(out, open(os.path.join(H, 'onda.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'Onda entries')
