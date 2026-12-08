"""ICI Caldaie boiler accessories (Dad #219): acc-raw.json (scrape_ici_acc.py) -> accessories.json + public/a/cat/ici-*.webp.
Summaries are ICI's own page text, shortened; ICI gives no sizes or ratings on these pages, so none are listed."""
import json, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, '../../..'))
raw = {r['slug']: r for r in json.load(open(os.path.join(H, 'acc-raw.json'), encoding='utf-8'))}
BRE, BSP, CP = 'Boiler room equipment', 'Boiler spare parts', 'Control panels'
# slug -> (cat, sub, name, line, summary)
E = {
 'ici-condensate-separator': (BRE, 'Steam separators', 'Condensate separator for steam boilers', 'PED 2014/68/EU · with steam trap',
   'Separates and removes entrained water droplets from the boiler steam outlet, so the plant receives dry saturated steam. Built to the PED directive 2014/68/EU, with a steam trap that discharges the condensate.'),
 'ici-sample-cooler': (BRE, 'Deaerators and water treatment', 'Boiler water sample cooler', 'Cools samples to 25 °C',
   'Cools boiler water samples so that any steam condenses before the take-off point, for safe and accurate conductivity checks. Brings the sample down to 25 °C, ready for immediate analysis.'),
 'ici-backup-supply-pump': (BRE, 'Deaerators and water treatment', 'Backup boiler feed pump', 'Installed in parallel to the service pump',
   'Standby feed pump that keeps the boiler running if the main pump fails. Installed in parallel to the service pump and controlled the same way; each pump has its own non-return and shut-off valve.'),
 'ici-salinity-control-unit': (BSP, 'Blowdown', 'TDS (salinity) control unit', 'Continuous conductivity measurement',
   'Keeps the salts and minerals dissolved in the boiler water within the maker\'s limit, avoiding carry-over and reducing blowdown volume and cost. Measures conductivity continuously just below the evaporation surface.'),
 'ici-automatic-purging-system': (BSP, 'Blowdown', 'Automatic bottom blowdown system', 'Timed bottom blowdown',
   'Removes the sludge that collects at the bottom of the boiler by opening the blowdown valve automatically at set intervals, avoiding the missed or repeated blowdowns of a manual system. Interval and duration are set from the boiler water analysis.'),
 'ici-modulating-feed-water-system': (BSP, 'Level control', 'Modulating feed water system', 'PID level control · inverter pumps',
   'Keeps the boiler water level constant with a PID regulator that varies the speed of the inverter-driven feed pump, so the feed flow follows the steam demand instead of the on/off cycles of a level switch.'),
 'ici-self-monitoring-high-level-alarm-kit': (BSP, 'Level control', 'Self-monitoring high water level alarm kit', 'EN 12953-9 · fail-safe probe',
   'Stops the boiler water level from exceeding its limit. A fail-safe probe with a self-diagnosing level relay signals high water, probe insulation loss, internal faults and a broken probe connection, as required by EN 12953-9 point 5.4.8.'),
 'ici-eterm-easy-manager-panel': (CP, 'Boiler house monitoring', 'Eterm Easy Manager boiler room panel', '15" touch screen · bus to Eterm panels',
   'Control panel with a 15" touch screen showing the boiler room as a synoptic diagram. Connected by bus to the boilers\' Eterm panels and Nereix metering devices: shows temperatures, status, modulation and alarms, sends start, stop and setpoint commands, and exports graphs and log data to Excel.'),
 'ici-return-water-temperature-control-system': (BRE, 'Hydraulic separators', 'Return water temperature control system', 'For ASX, ASGX, TNX and TNOX boilers',
   'Recirculation set between the boiler flow and return that raises the return temperature and keeps the flow/return temperature difference within limits. Supplied mounted and wired on top of the boiler, with pipework and supports. For ICI ASX, ASGX EN, TNX and TNOX boilers.'),
}
out = []
for s, (cat, sub, name, line, summary) in E.items():
    r = raw[s]
    im = Image.open(os.path.join(H, 'acc-img', r['img'])).convert('RGB')  # maker photos are on plain white: used whole
    im.thumbnail((1200, 1200)); im.save(os.path.join(R, 'public/a/cat', s + '.webp'), quality=88)
    out.append(dict(slug=s, name=name, model='', cat=cat, sub=sub, line=line, summary=summary, specs={}, page_url=r['url'], datasheet_url=''))
json.dump(out, open(os.path.join(H, 'accessories.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'ICI accessories')
