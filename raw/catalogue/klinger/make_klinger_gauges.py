"""KLINGER level gauges, gauge glasses and level gauge accessories (Dad #222 #224) -> gauges.json + public/a/cat/klg-*.webp (+ g/ gallery).
Text and figures: KLINGER Schöneberg 'Liquid Level Gauges' product info and 'Borosilicate gauge glasses' catalogue (pdf/, from
klinger-schoeneberg.de). Photos: KLINGER Group instrumentation page (klinger-international.com, gauges-img/, on white, used whole);
the two glass photos are the KLINGER Schöneberg site photos already used as gallery images of kls-gauge-glasses.
Left out: guided-wave radar gauges MW-T / MW-R and mica shields as separate items (no product photo); both are named in the specs."""
import json, os, shutil
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
CAT = 'Gauge glass'
LG, GG, AC = 'Level gauges', 'Gauge glasses', 'Accessories and valves'
P = 'https://www.klinger-schoeneberg.de/en/products/measuring-instruments-gauge-glasses/'
PDF_LG = 'https://www.klinger-schoeneberg.de/files/KLINGER/downloads/KS%20datenblaetter/Anzeiger-Schauglas/Productinfo%20Liquid%20Level%20Gauges-eng.pdf'
PDF_GG = 'https://www.klinger-schoeneberg.de/files/KLINGER/downloads/KS%20datenblaetter/Anzeiger-Schauglas/Product%20catalog%20KLINGER%20Borosilicate%20gauge%20glasses-eng.pdf'
I = lambda n: os.path.join(H, 'gauges-img', n + '.webp')
G = lambda n: os.path.join(R, 'public/a/cat/g', n + '.webp')
E = [
 ('klg-reflex-level-gauges', LG, 'Reflex level gauges', 'R 25 – R 250 · K · up to 400 bar process, 32 bar steam',
  'Level gauges with a reflex glass: the liquid appears dark and the gas or steam space bright, giving the clearest reading for clean liquids. For process media up to 400 bar and saturated steam up to 32 bar. Body in carbon steel, carbon steel with stainless wetted parts, or stainless steel.',
  {'Models (process)': 'R 25, R 50, R 100, R 160, R 250 (PN 25 – PN 250 / ANSI 150 – 1500, up to 400 °C); A400 (400 bar, 120 °C)',
   'Models (steam)': 'K (32 bar, 239 °C); R 25, R 50 (20 bar); R 100 (22 bar); R 160 (32 bar)',
   'Other designs': 'UOR large chamber (PN 63); weld-pad UWR and USR (PN 100)', 'Shut-off valves': 'DG, D, RAV, DVK2.IT',
   'Media': 'Water, clean and coloured liquids', 'Materials': 'FS/H carbon steel (A105N), M/H stainless wetted parts, M stainless steel (316L)',
   'Glass': '"Extra-hard" borosilicate to DIN 7081', 'Gasket': 'KLINGERgraphit laminate PSM / PDM'},
  ['reflex-level-gauge-2', 'reflex-level-gauge-1', 'reflex-level-gauge-3']),
 ('klg-transparent-level-gauges', LG, 'Transparent level gauges', 'T 50 – T 250 · TA 120 · up to 120 bar steam',
  'Level gauges with two flat glasses, for viscous, dirty or aggressive media, interface reading and steam. Mica shields protect the glass in steam above 35 bar, and an illuminator can be fitted at the back. Process media up to 250 bar, saturated steam up to 120 bar.',
  {'Models (process)': 'T 50, T 100, T 160, T 160-XS, T 250 (PN 50 – PN 250 / ANSI 300 – 1500, up to 400 °C); R-D glass tube (16 bar)',
   'Models (steam)': 'T 50 (15 bar), T 100 (30 bar), T 160 / T 160-XS (40 – 60 bar), T 85 (85 bar), TA 120 (120 bar, 323 °C)',
   'Other designs': 'UOR large chamber (PN 63); weld-pad UWT and UST (PN 100); MW-T with guided-wave radar 4-20 mA output',
   'Shut-off valves': 'DG, D, DA, DVK2, RAV', 'Materials': 'FS/H carbon steel (A105N), M/H stainless wetted parts, M stainless steel (316L)',
   'Glass': '"Extra-hard" borosilicate to DIN 7081, mica shield above 35 bar steam'},
  ['transparent-level-gauge-4', 'transparent-level-gauge', 'transparent-level-gauge-iilluminator']),
 ('klg-bicolor-level-gauges', LG, 'Bi-color level gauges', 'KT 25 – KTA 225 · steam up to 225 bar',
  'Level gauges for high-pressure boiler steam. Two flat glasses set at an angle and a red and green illuminator show water green and steam red. Developed only for steam service.',
  {'Models': 'KT 25 (25 bar, 225 °C), KT 75 (75 bar, 291 °C), KTA 180 (180 bar, 356 °C), KTA 225 (225 bar, 360 °C)',
   'Shut-off valves': 'D, DA, DVK2', 'Standard material': 'A105', 'Indication': 'Water green, steam red, back illuminated'},
  ['bi-colour-level-gauges', 'accessories_bicolor-illuminator']),
 ('klg-long-gauge-glasses', GG, 'Reflex and transparent gauge glasses (long)', 'Types A, B, H, TA 28 · sizes 0 – X (95 – 370 mm)',
  'Long gauge glasses made by KLINGER from thermally toughened "extra-hard" borosilicate glass, for liquid level gauges of almost any make. Reflex glasses up to 35 bar saturated steam; transparent glasses with a mica shield above 35 bar. Each glass is boxed with its sealing and cushion gasket, ready to fit.',
  {'Reflex glasses': 'Type A (30 x 17 mm), B (34 x 17 mm), H (34 x 22 mm)', 'Transparent glasses': 'Type A, B, H and TA 28 (27.6 x 16.8 mm, with mica shield only)',
   'Lengths': 'Size 0 95 mm, I 115, II 140, III 165, IV 190, V 220, VI 250, VII 280, VIII 320, IX 340, X 370 mm (not all sizes in every type)',
   'Steam limit, unprotected': '35 bar / 243 °C (reflex A and B)', 'Steam limit, transparent with mica': 'up to 85 bar (B, H); TA 28 up to 180 bar',
   'Standards': 'DIN 7081, OeNORM M 7354, JIS B 8211, BS 3463, MIL-G-16356 D',
   'Spares': 'Sealing and cushion gaskets, mica shields (A and B micas stained first quality, TA 28 micas stained A quality), KEL-F shields'},
  ['kls-gauge-glasses-2']),
 ('klg-circular-sight-glasses', GG, 'Circular sight glasses', 'Ø 31.75 – 200 mm · up to 175 bar',
  'Round sight glasses in thermally toughened "extra-hard" borosilicate glass for vessels, tanks, ovens, filters and flow lines. Boxed with sealing and cushion gasket; other diameters made to order.',
  {'Diameters': '31.75, 40, 45, 50, 60, 63, 70, 80, 90, 100, 110, 120, 125, 150, 170, 175, 200 mm',
   'Thickness': '10 – 30 mm', 'Working pressure': 'up to 175 bar (31.75 x 12.7 mm), e.g. 100 x 20 mm 25 bar, 150 x 30 mm 25 bar',
   'Temperature': '-273 to +300 °C (31.75/12.7 up to 356 °C)', 'Standards': 'DIN 7080, OeNORM M 7353, BS 3463, JIS 8211'},
  ['kls-gauge-glasses-3']),
 ('klg-level-gauge-accessories', AC, 'Level gauge illuminators and accessories', 'LED illuminators · bi-color illuminators · anti-frost blocks',
  'Accessories that fit KLINGER level gauges: LED illuminators for transparent gauges, red and green illuminators for bi-color gauges, anti-frost blocks, mica protective shields, body heating systems and graduated scales.',
  {'Range': 'LED illuminators, bi-color illuminators, anti-frost blocks, mica protective shields, level gauge body heating, graduated scales'},
  ['accessories_led-illuminator', 'accessories_bicolor-illuminator', 'accessories_anti-frost-block']),
 ('klg-gauge-valves', AC, 'Level gauge shut-off valves DVK2 and RAV', 'Gauge valves with integral safety ball',
  'Metal-seated shut-off valves that connect a level gauge to the boiler or vessel, with an integral safety ball and a rotatable union to the gauge. Approved for high-pressure steam.',
  {'Models': 'DVK2, RAV (also D, DA, DG valves for KLINGER level gauges)', 'Seat': 'Metal seated', 'Safety': 'Integral safety ball'},
  ['gauge-valve-dvk2', 'gauge-valve-rav']),
]
out = []
for slug, sub, name, line, summary, specs, photos in E:
    for k, ph in enumerate(photos[:3]):
        src = G(ph) if ph.startswith('kls-') else I(ph)
        dst = os.path.join(R, 'public/a/cat', slug + '.webp') if k == 0 else G('%s-%d' % (slug, k + 1))
        if ph.startswith('kls-'): shutil.copyfile(src, dst); continue
        im = Image.open(src).convert('RGB'); im.thumbnail((1200, 1200)); im.save(dst, quality=90)
    out.append(dict(slug=slug, name=name, model='', cat=CAT, sub=sub, line=line, summary=summary, specs=specs,
                    page_url=P + ('klinger-gauge-glasses' if sub == GG else 'klinger-liquid-level-gauges'), datasheet_url=PDF_GG if sub == GG else PDF_LG))
json.dump(out, open(os.path.join(H, 'gauges.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'KLINGER gauge entries')
