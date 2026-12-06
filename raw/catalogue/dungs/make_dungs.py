"""dungs-raw.json (scraped) -> dungs.json (catalogue entries) + public/a/cat/<slug>.webp.
Names, categories and summaries are written here from the DUNGS page text; specs are the page's key facts as published.
Run: python -I raw/catalogue/dungs/make_dungs.py   (from the repo root)"""
import json, os
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
FL, BS = 'Fuel line parts', 'Burner spare parts'

# scraped key prefix: (slug, category, subcategory, name, summary)
MAP = [
 # GasMultiBloc
 ('mb-d-le-403', 'dg-mb-dle', FL, 'Gas multiblocs', 'GasMultiBloc MB-D(LE), one-stage', 'Filter, pressure regulator, two safety shut-off valves and pressure switches in one compact fitting, for one-stage burners. The B07 version adds an integrated bypass valve.'),
 ('mb-zrd-le', 'dg-mb-zrdle', FL, 'Gas multiblocs', 'GasMultiBloc MB-ZRD(LE), two-stage', 'Filter, pressure regulator, valves and pressure switches in one compact fitting, for two-stage burners. The B07 version adds an integrated bypass valve.'),
 ('mb-vef', 'dg-mb-vef', FL, 'Gas multiblocs', 'GasMultiBloc MB-VEF, gas-air ratio control', 'Filter, gas-air ratio control, valves and pressure switches in one compact fitting, for modulating burners.'),
 ('mbc-65-120', 'dg-mbc-65', FL, 'Gas multiblocs', 'GasMultiBloc MBC-65/120, one-stage', 'Filter, valves, regulator and pressure switch in one compact unit.'),
 ('mbc-300-700-1200-vef', 'dg-mbc-vef', FL, 'Gas multiblocs', 'GasMultiBloc MBC-300/700/1200-VEF', 'Filter, valves and servo pressure regulator in one compact unit, with infinitely variable air/gas ratio control.'),
 ('mbc-300-700-1200-se', 'dg-mbc-se', FL, 'Gas multiblocs', 'GasMultiBloc MBC-300/700/1200-SE/N', 'Filter, safety shut-off valves and servo pressure regulator in one compact unit.'),
 ('mbe-gasmultibloc', 'dg-mbe', FL, 'Gas multiblocs', 'GasMultiBloc MBE', 'Multifunctional control with two safety shut-off valves (ValveBody) and two electronic drives (ValveDrive); the drives can also control the outlet pressure.'),
 ('mbc-wnd', 'dg-mbc-wnd', FL, 'Gas multiblocs', 'WhirlWind System MBC-WND', 'Integrated gas-air system with high power density, built on the DUNGS MBC zero-pressure multiple actuator (EN 161), for modulating or multi-stage operation.'),
 # Double solenoid valves
 ('dmv-d-le-12', 'dg-dmv-12', FL, 'Double solenoid valves', 'Double solenoid valve DMV-D(LE)/12', 'Two solenoid valves integrated in one compact fitting.'),
 ('dmv-d-le-11-eco', 'dg-dmv-11-eco', FL, 'Double solenoid valves', 'Double solenoid valve DMV-D(LE)/11 eco', 'Two solenoid valves integrated in one compact fitting.'),
 ('dmv-d-le-11-double', 'dg-dmv-11', FL, 'Double solenoid valves', 'Double solenoid valve DMV-D(LE)/11', 'Two solenoid valves integrated in one compact fitting.'),
 ('dmv-50050', 'dg-dmv-50050', FL, 'Double solenoid valves', 'Double solenoid valve DMV 50050', 'Two solenoid valves integrated in one compact fitting.'),
 # Single valves
 ('zrdle', 'dg-zrdle', FL, 'Safety shut-off valves', 'Two-stage safety solenoid valve ZRDLE', 'Two-stage automatic shut-off valve for gas burners and gas appliances.'),
 ('mvd-mvdle', 'dg-mvd', FL, 'Safety shut-off valves', 'Safety shut-off valve MVD / MVDLE', 'Single-stage automatic shut-off valve for gas burners and gas appliances.'),
 ('mv-502', 'dg-mv-502', FL, 'Safety shut-off valves', 'Ignition gas valve MV 502', 'Single-stage automatic shut-off valve for the ignition gas line of burners and gas appliances.'),
 ('mv-1000', 'dg-mv-1000', FL, 'Safety shut-off valves', 'Safety solenoid valve MV 1000', 'Single-stage automatic shut-off valve for gas burners and gas appliances.'),
 ('mbe-s-safety', 'dg-mbe-s', FL, 'Safety shut-off valves', 'Safety shut-off valve MBE-S', 'One safety shut-off valve (ValveBody-S) with electronic drive (ValveDrive), which can also control the outlet pressure.'),
 ('lgv-vent', 'dg-lgv', FL, 'Safety shut-off valves', 'Vent gas solenoid valve LGV', 'Normally open automatic relief (vent) valve for gas burners and gas appliances.'),
 ('lv-d', 'dg-lv-d', FL, 'Safety shut-off valves', 'Air solenoid valve LV-D', 'Single-stage automatic shut-off valve for cold air in industrial burners.'),
 ('epv-electro', 'dg-epv', FL, 'Safety shut-off valves', 'Electro-pneumatic valve EPV', 'Coaxial valve operated by an electro-pneumatic 5/2-way pilot valve.'),
 # Regulators
 ('frs-gas', 'dg-frs', FL, 'Gas pressure regulators', 'Gas pressure regulator FRS', 'Spring-loaded regulator with adjustable setpoint spring for a constant outlet pressure from 0.25 to 20 kPa.'),
 ('frng', 'dg-frng', FL, 'Gas pressure regulators', 'Zero / proportional pressure regulator FRNG', 'Spring-loaded regulator for proportional pressure control (offset 0.25 to 20 kPa, ratio up to 15 kPa), also for zero-pressure regulation from -0.3 to 0.5 kPa.'),
 ('frn-oh', 'dg-frn-oh', FL, 'Gas pressure regulators', 'Zero pressure regulator FRN OH', 'Spring-loaded zero-pressure regulator for a pressure ratio of -0.2 to 0.3 kPa.'),
 ('fru-circulation', 'dg-fru', FL, 'Gas pressure regulators', 'Circulation regulator FRU', 'Spring-loaded regulator for circulating-pressure monitoring and limiting the inlet pressure, range 0.5 to 15 kPa.'),
 ('fri-pressure', 'dg-fri', FL, 'Gas pressure regulators', 'Pressure regulator FRI for DMV', 'Spring-loaded regulator with built-in filter for a constant outlet pressure from 0.25 to 20 kPa. Mounts with flanges or directly on DUNGS DMV double solenoid valves.'),
 ('frm-noc', 'dg-frm-noc', FL, 'Gas pressure regulators', 'Medium pressure regulator FRM-NOC', 'Fast-reacting spring-loaded regulator for a constant outlet pressure from 2 to 400 kPa, optionally with built-in slam shut valve.'),
 ('frm-medium-pressure-regulator-dn-25', 'dg-frm-25', FL, 'Gas pressure regulators', 'Medium pressure regulator FRM, DN 25–50', 'Spring-loaded regulator with inlet pressure compensation for a constant outlet pressure from 3 to 400 kPa, optionally with built-in slam shut valve.'),
 ('frm-medium-pressure-regulator-dn-65', 'dg-frm-65', FL, 'Gas pressure regulators', 'Medium pressure regulator FRM, DN 65–80', 'Spring-loaded regulator with inlet pressure compensation for a constant outlet pressure from 9 to 400 kPa, optionally with built-in slam shut valve.'),
 # Slam shut and relief
 ('sav-slam-shut-valves-dn-25', 'dg-sav-25', FL, 'Slam shut and relief valves', 'Slam shut valve SAV, DN 25–50', 'Spring-loaded slam shut valve that protects downstream components against over- and under-pressure.'),
 ('sav-slam-shut-valves-dn-65', 'dg-sav-65', FL, 'Slam shut and relief valves', 'Slam shut valve SAV, DN 65–80', 'Spring-loaded slam shut valve that protects downstream components against over- and under-pressure.'),
 ('frsbv-safety-pressure-relief-valves-up-to-1', 'dg-frsbv-1', FL, 'Slam shut and relief valves', 'Safety relief valve FRSBV, up to 1 bar', 'Spring-loaded safety pressure relief valve, relief settings from 7 to 83 kPa.'),
 ('frsbv-safety-pressure-relief-valves-up-to-5', 'dg-frsbv-5', FL, 'Slam shut and relief valves', 'Safety relief valve FRSBV, up to 5 bar', 'Spring-loaded high-pressure safety relief valve, relief settings from 4.5 to 200 kPa.'),
 # Filters, manual valves, hoses
 ('gf-gas', 'dg-gf', FL, 'Gas filters', 'Gas and air filter GF', 'Threaded or flanged filter for gas and air lines that protects the fittings downstream.'),
 ('pre-mount-filter', 'dg-premount-filter', FL, 'Gas filters', 'Pre-mount filter for GasMultiBloc / DMV', 'Micro-filter with high dust retention, mounted directly on DUNGS multiple actuators.'),
 ('kh-ball', 'dg-kh', FL, 'Ball valves, hoses and compensators', 'Gas ball valve KH', 'Ball valve for manual shut-off and release of gas.'),
 ('fh-flexible', 'dg-fh', FL, 'Ball valves, hoses and compensators', 'Flexible hose FH', 'Stainless steel flexible hose, threaded or flanged, that takes up movement, vibration, thermal expansion and installation misalignment in gas and air pipes.'),
 ('aco-compensators', 'dg-aco', FL, 'Ball valves, hoses and compensators', 'Axial compensator ACO', 'Stainless steel axial compensator, threaded or flanged, that stops vibration travelling along gas and air pipes and takes up axial movement.'),
 # Valve proving, meters
 ('vps-50x', 'dg-vps', FL, 'Valve proving systems', 'Valve proving system VPS 50x', 'Compact valve proving system that mounts directly on DUNGS multifunctional controls (with adapter) or on single-valve combinations.'),
 ('vpm-vc', 'dg-vpm-vc', FL, 'Valve proving systems', 'Valve proving module VPM-VC', 'Checks the tightness of gas shut-off valves, working with one or two gas pressure switches.'),
 ('mqm-quantometer', 'dg-mqm', FL, 'Gas meters', 'Gas meter MQM, mechanical counter', 'Turbine-wheel gas meter that records the operating volume on an 8-digit mechanical counter.'),
 ('mqme-quantometer', 'dg-mqme', FL, 'Gas meters', 'Gas meter MQMe, electronic counter', 'Turbine-wheel gas meter that records the operating volume on a 9-digit electronic counter.'),
 # Pressure switches
 ('lgw-a4', 'dg-lgw-a4', BS, 'Pressure switches', 'Pressure switch LGW...A4', 'Adjustable switch for over-, under- or differential pressure of air, flue and exhaust gases. As an overpressure or differential monitor it also takes gas families 1, 2 and 3, gas-air mixtures or hydrogen.'),
 ('lgw-a2', 'dg-lgw-a2', BS, 'Pressure switches', 'Pressure switch LGW...A2', 'Adjustable switch for over-, under- or differential pressure of air, flue and exhaust gases in burners, ventilation and air conditioning.'),
 ('lgw-a1', 'dg-lgw-a1', BS, 'Pressure switches', 'Air pressure switch LGW...A1, factory set', 'Factory-adjusted switch for over-, under- or differential pressure of air and non-aggressive gases.'),
 ('ks-a2', 'dg-ks-a2', BS, 'Pressure switches', 'Air pressure switch KS...A2', 'Adjustable switch for over-, under- or differential pressure of air and non-aggressive gases, including Climate-Set.'),
 ('gw-a6', 'dg-gw-a6', BS, 'Pressure switches', 'Compact pressure switch GW...A6', 'Adjustable switch for pressure deviations of air, flue and exhaust gases, hydrogen and gas families 1, 2 and 3.'),
 ('gw-a5', 'dg-gw-a5', BS, 'Pressure switches', 'Compact pressure switch GW...A5', 'Adjustable switch for pressure deviations, made to mount directly on DUNGS multiblocs, double solenoid valves, safety valves and regulators.'),
 ('gw-a4-hp', 'dg-gw-a4-hp', BS, 'Pressure switches', 'High-pressure switch GW...A4 HP', 'Adjustable switch for pressure deviations at high pressure, for air, flue and exhaust gases, hydrogen and gas families 1, 2 and 3.'),
 ('gw-500-a4', 'dg-gw-500', BS, 'Pressure switches', 'Pressure switch GW 500 A4', 'Adjustable switch for pressure deviations of air, flue and exhaust gases, hydrogen and gas families 1, 2 and 3.'),
 ('ggw-a4', 'dg-ggw-a4', BS, 'Pressure switches', 'Pressure switch GGW...A4', 'Adjustable switch for over-, under- or differential pressure of air, flue and exhaust gases, hydrogen and gas families 1, 2 and 3.'),
 ('Ub-nb-a4', 'dg-ub-nb-a4', BS, 'Pressure switches', 'Pressure limiter ÜB / NB...A4', 'Adjustable overpressure limiter with manual reset, for air, flue and exhaust gases, hydrogen and gas families 1, 2 and 3.'),
 ('Ub-nb-a2', 'dg-ub-nb-a2', BS, 'Pressure switches', 'Pressure limiter ÜB / NB...A2', 'Adjustable overpressure limiter with manual reset, made to mount directly on DUNGS multiblocs, double solenoid valves, safety valves and regulators.'),
 # Controls, actuators, flow
 ('mpa-41xx', 'dg-mpa-41xx', BS, 'Burner controls', 'Automatic burner control MPA 41xx V2.0', 'Burner control for forced-draught and industrial single- and multi-burner applications, low or high temperature.'),
 ('fcd-actuators', 'dg-fcd', BS, 'Actuators and switches', 'Actuator FCD', 'Programmable electronic actuator with 3-point step and analogue control.'),
 ('k01-1', 'dg-k01', BS, 'Actuators and switches', 'Closed position indicator switch K01/1', 'Microswitch that signals the valve plate position in DUNGS solenoid valves, double solenoid valves and multiblocs.'),
 ('sav-reed', 'dg-sav-reed', BS, 'Actuators and switches', 'Reed contact for SAV', 'Magnetic switch that signals the open or closed position of SAV slam shut valves. For FRM DN 25–50, FRM-NOC, SAV DN 25–50 and Rp 1–2.'),
 ('sav-limit', 'dg-sav-limit', BS, 'Actuators and switches', 'Limit switch for SAV', 'Mechanical microswitch that signals the open or closed position of SAV slam shut valves. For FRM and SAV DN 65–80.'),
 ('fcv-g', 'dg-fcv-g', BS, 'Flow control valves', 'Gas flow control valve FCV-G', 'Regulates the gas supply to gas burners and gas equipment.'),
 ('fcvl-g', 'dg-fcvl-g', BS, 'Flow control valves', 'Linear gas flow control valve FCVL-G', 'Regulates the gas supply to gas burners and gas equipment, with linear characteristic.'),
 ('fcv-a', 'dg-fcv-a', BS, 'Flow control valves', 'Air flow control valve FCV-A', 'Regulates the air supply to air-consuming equipment.'),
 ('fav-flow', 'dg-fav', BS, 'Flow control valves', 'Flow adjusting valve FAV', 'Threaded valve for setting the flow in gas and air pipes.'),
 ('vsa-venturi', 'dg-vsa', BS, 'Flow control valves', 'Venturi signal amplifier VSA', 'Mounts on the suction side of a pre-mix blower; the blower vacuum drives the air and gas flow through the signal amplifier.'),
 ('pb-2', 'dg-pb-2', BS, 'Ignition and flame', 'Test burner PB 2', 'DUNGS PB 2 test burner. See the datasheet for details.'),
 ('pressure-gauges', 'dg-gauges', FL, 'Ball valves, hoses and compensators', 'Pressure gauges, DKH push-button cocks, MAV shut-off valves', 'Pressure gauges with capsule (KP) or spiral (RF) element in a steel housing, with push-button cocks and gauge shut-off valves.'),
]
SKIP = ('flw-', 'valves-and-pressure-switches')  # FLW: DUNGS shows only a logo placeholder; the other two are portfolio overviews

raw = json.load(open(os.path.join(D, 'dungs-raw.json'), encoding='utf-8'))
out, used = [], set()
for o in raw:
    if o['key'].startswith(SKIP): continue
    m = [x for x in MAP if o['key'].startswith(x[0])]
    assert len(m) == 1, (o['key'], [x[0] for x in m])
    _, slug, cat, sub, name, summary = m[0]
    used.add(slug)
    f = {k.replace('Max. ', 'Max '): v for k, v in o['facts'].items()}
    line = ' · '.join(x for x in [f.get('Nominal diameter', '').replace(' - ', '–'), f.get('Max operating pressure', '')] if x)
    out.append(dict(slug=slug, name=name, model=o['name'], cat=cat, sub=sub, line=line, summary=summary, specs=f,
                    page_url=o['page_url'], datasheet_url=o['datasheet_url']))
    # Transparent cutout flattened onto white, like the other catalogue photos.
    im = Image.open(os.path.join(D, 'img', o['img_file'])).convert('RGBA')
    bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.getchannel('A'))
    bg.save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=88)
assert used == {x[1] for x in MAP}, {x[1] for x in MAP} - used
json.dump(out, open(os.path.join(D, 'dungs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'DUNGS products')
