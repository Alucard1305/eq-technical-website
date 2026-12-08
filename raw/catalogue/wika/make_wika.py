"""WIKA pressure, level and flow measurement (Dad #251 #253 #255): wika-raw.json (scrape_wika.mjs + teasers.mjs) -> wika.json
+ public/a/cat/wk-*.webp (+ g/wk-*-2/-3.webp). One entry per product-line page of wika.com/en-ae, in a new category
'Measuring instruments'. Summaries are written here from WIKA's own line text; ranges are only those WIKA states on the page.
'Example models' lists the model cards WIKA shows on the line page (its list stops at 10 per page, so it is a selection).
Main photo: the line's product shot from WIKA's menu (white background, used uncut); gallery: the first model photos."""
import json, os
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
raw = {r['key']: r for r in json.load(open(os.path.join(H, 'wika-raw.json'), encoding='utf-8'))}
CAT = 'Measuring instruments'
P, L, F = 'Pressure measurement', 'Level measurement', 'Flow measurement'
# key -> (slug, sub, name, line, summary, gallery photos to skip)
E = {
 'pressure_gauges': ('wk-pressure-gauges', P, 'Pressure gauges', 'Bourdon tube, diaphragm and capsule · 0 … 0.5 mbar to 0 … 6,000 bar',
   'Mechanical pressure gauges for gauge, absolute and differential pressure, with Bourdon tube, diaphragm or capsule measuring systems. Scale ranges from 0 … 0.5 mbar to 0 … 6,000 bar and indication accuracy up to 0.1 %, in copper alloy, stainless steel or special materials.'),
 'digital_pressure_gauges': ('wk-digital-pressure-gauges', P, 'Digital pressure gauges', 'Fixed or portable · data logger versions',
   'Digital pressure gauges that measure and show the pressure on an integrated display, for fixed or mobile use. High accuracy makes them common in calibration work; versions with a data logger record up to 50 readings per second.'),
 'pressure_sensors': ('wk-pressure-sensors', P, 'Pressure sensors', 'Gauge, absolute and differential · standard output signals',
   'Pressure sensors and transmitters that convert pressure into an electrical signal, with standardised pressure connections, output signals and electrical connections. For gauge, absolute and differential pressure.'),
 'pressure_transmitters': ('wk-process-transmitters', P, 'Process transmitters', 'Adjustable range (turndown) · rotating display head',
   'Process transmitters with adjustable measuring range, zero point and other parameters (turndown). Digital display, case rotatable through 330°, in plastic, aluminium or stainless steel.'),
 'pressure_gauges_with_output_signal': ('wk-intelligauge', P, 'Pressure gauges with output signal', 'intelliGAUGE · analogue dial + electrical signal',
   'intelliGAUGE hybrid instruments: the analogue reading of a mechanical pressure gauge, which needs no power, combined with the electrical output signal of a pressure sensor. Available with all common output signals, including differential pressure versions (DELTA-trans).'),
 'pressure_switches': ('wk-pressure-switches', P, 'Pressure switches', 'Mechanical and electronic',
   'Mechanical and electronic pressure switches that open or close a contact at a set pressure, to keep pumps, valves and boosters within a set span. Mechanical versions need no supply voltage.'),
 'contact_pressure_gauges': ('wk-contact-pressure-gauges', P, 'Contact pressure gauges', 'Local reading + switch (alarm) contacts',
   'Pressure gauges with switch contacts (alarm contacts) that make or break a circuit at the pointer position, for local indication plus alarms or starting and stopping processes.'),
 'diaphragm_seals': ('wk-diaphragm-seals', P, 'Diaphragm seals', '-90 to +400 °C · aggressive and viscous media',
   'Diaphragm seals (chemical or remote seals) that separate pressure gauges, transmitters or switches from the medium and transfer the pressure to them. They allow use from -90 to +400 °C and with aggressive, corrosive, abrasive, highly viscous or toxic media, and come off easily for cleaning and calibration.'),
 'diaphragm_seal_systems': ('wk-diaphragm-seal-systems', P, 'Diaphragm seal systems', 'Ready-made seal + instrument assemblies',
   'Common combinations of diaphragm seals with pressure gauges, transmitters and switches, supplied as one assembly with fast availability.'),
 'valves_and_protective_devices': ('wk-instrument-valves', P, 'Instrument valves and protective devices', 'Isolation valves · syphons · snubbers · overload protection',
   'Instrumentation valves to isolate pressure gauges, switches and transmitters safely for commissioning, maintenance or calibration, plus protective devices (syphons, overload protectors, snubbers, cooling elements and in-line filters) that extend instrument life.'),
 'mounting_accessories': ('wk-mounting-accessories', P, 'Mounting accessories', 'Adapters, brackets and sealings for pressure instruments',
   'Mounting accessories for WIKA pressure instruments: adapters, mounting brackets, sealings and similar parts.'),
 'electrical_accessories': ('wk-electrical-accessories', P, 'Electrical accessories', 'NETRIS radio units · digital indicators · signal converters',
   'Electrical accessories for WIKA instruments: NETRIS wireless radio units, digital indicators and signal converters.'),
 'level_indicators': ('wk-bypass-level-indicators', L, 'Bypass level indicators', 'Magnetic bypass, models BNA and UTN',
   'Bypass level indicators mounted on the side of a vessel, showing the liquid level locally with a magnetic float, models BNA and UTN.'),
 'glass_level_gauges': ('wk-glass-level-gauges', L, 'Glass level gauges', 'Direct reading, no supply voltage · model LGG',
   'Glass level gauges for continuous, direct level reading with no supply voltage. A gauge body with a machined liquid channel, valve heads, process connections, glasses and optional mica shields for high temperatures.'),
 'submersible_pressure_sensors': ('wk-submersible-level-sensors', L, 'Submersible level sensors', 'Hydrostatic level in tanks, wells and shafts',
   'Submersible pressure sensors (level probes) lowered into the liquid to measure the hydrostatic pressure and from it the level, in tanks, wells, shafts and storage systems.'),
 'continuous_measurement_with_float': ('wk-level-transmitters', L, 'Level transmitters with float', 'Continuous level · 4 … 20 mA / HART',
   'Float level transmitters for continuous level measurement, unaffected by foaming, conductivity, pressure, temperature or vapour. Output 4 … 20 mA / HART, with interface and total level measured in parallel.'),
 'radar_sensors': ('wk-radar-level-sensors', L, 'Radar level sensors', 'Liquids and solids · models ILT-C01, ILT-C05',
   'Compact radar level sensors for liquids and solids that keep measuring through dust, foaming and vibration.'),
 'float_switches': ('wk-float-switches', L, 'Float switches', 'Point level detection · no auxiliary power',
   'Float switches for point level detection at one or several levels in almost any liquid. Contact-free, wear-free switching with no auxiliary power, often used with pumps.'),
 'optoelectronic_switches': ('wk-optoelectronic-level-switches', L, 'Optoelectronic level switches', 'No moving parts · glass measuring tip',
   'Compact optoelectronic switches for limit level detection in liquids, with no moving parts, a borosilicate or quartz glass tip and stainless steel case. Largely independent of density, conductivity and colour of the liquid.'),
 'vibrating_level_switches': ('wk-vibrating-level-switches', L, 'Vibrating level switches', 'Tuning fork · liquids and solids',
   'Tuning-fork level switches for limit level detection of liquids and solids, unaffected by mounting position, pressure, temperature, foaming or viscosity.'),
 'external_chambers': ('wk-external-chambers', L, 'External chambers', 'Side-mounted chamber for level instruments · model BZG',
   'External chambers mounted on the side of a vessel, so that the level in the chamber follows the level in the vessel, for fitting level instruments. Corrosion-resistant materials.'),
 'accessories_level': ('wk-level-accessories', L, 'Level measurement accessories', 'Floats, magnetic gauges, reed sensors, switches',
   'Accessories for WIKA level instruments: floats (cylindrical, ball, plastic and foam), magnetic level gauges with rollers or flaps, reed and magnetostrictive sensors, magnetic switches and illumination units.'),
 'primary_flow_elements': ('wk-primary-flow-elements', F, 'Primary flow elements', 'Orifice plates, meter runs, nozzles, Venturi and pitot tubes',
   'Differential-pressure flow elements for liquids and gases: orifice plates, meter runs, flow nozzles, Venturi tubes and pitot tubes.'),
 'flow_switches': ('wk-flow-switches', F, 'Flow switches', 'Liquids and gases · PNP, NPN or 4 … 20 mA',
   'Flow switches for display and monitoring of liquid and gas flow, with adjustable switch point and low hysteresis. Electronic versions show the flow locally and output PNP, NPN or 4 … 20 mA.'),
 'air_flow_sensors': ('wk-air-flow-sensors', F, 'Air flow sensors', 'Ventilation and air conditioning · 0 … 10 V / 4 … 20 mA',
   'Air flow sensors and meters for ventilation and air-conditioning, measuring total and static pressure and average air velocity. The A2G-25 calculates volume flow from the fan constant (K factor) with 0 … 10 V or 4 … 20 mA output.'),
 'ultrasonic_flow_meters': ('wk-ultrasonic-flow-meters', F, 'Ultrasonic gas flow meters', 'In-line · ATEX/IECEx · custody transfer approved',
   'In-line ultrasonic flow meters for accurate gas flow measurement, intrinsically safe (ATEX/IECEx) and approved for custody transfer (MID 2014/32/EU, OIML R137).'),
}
NO_GALLERY = {'accessories_level'}  # its first model photos are the NETRIS units already shown under Electrical accessories
def white(path):
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); return bg.convert('RGB')
def trim(im):  # crop the wide white canvas to the product, 6% margin
    box = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).point(lambda v: 255 if v > 12 else 0).getbbox()
    w, h = box[2] - box[0], box[3] - box[1]; m = int(max(w, h) * 0.06)
    return im.crop((max(0, box[0] - m), max(0, box[1] - m), min(im.width, box[2] + m), min(im.height, box[3] + m)))
def same(a, b):  # WIKA often reuses the line photo as its first model photo
    f = lambda im: list(im.convert("L").resize((32, 32)).get_flattened_data())
    return sum(abs(x - y) for x, y in zip(f(a), f(b))) / 1024 < 17
out = []
for k, (slug, sub, name, line, summary) in E.items():
    r = raw[k]
    main = trim(white(os.path.join(H, 'img', r['teaser_file']))); main.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    for n in (2, 3):
        g = os.path.join(R, 'public/a/cat/g', f'{slug}-{n}.webp')
        if os.path.exists(g): os.remove(g)
    gal = [] if k in NO_GALLERY else [im for im in (trim(white(os.path.join(H, 'img', i['file']))) for i in r['imgs']) if not same(im, main)]
    for n, im in enumerate(gal[:2], start=2):
        im.save(os.path.join(R, 'public/a/cat/g', f'{slug}-{n}.webp'), quality=90)
    models = [m['model'].replace('Models ', '').replace('Model ', '') for m in r['models']]
    specs = {'Example models': ', '.join(models)} if models else {}
    out.append(dict(slug=slug, name=name, model='', cat=CAT, sub=sub, line=line, summary=summary, specs=specs,
                    page_url=r['url'], datasheet_url=''))
json.dump(out, open(os.path.join(H, 'wika.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'WIKA entries')
