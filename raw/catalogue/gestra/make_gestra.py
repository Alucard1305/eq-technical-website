"""GESTRA product families from the maker's "A-B Product Overview" (PRO_810815, sent by the owner) -> gestra.json + public/a/cat/gs-*.webp.
Photos are rendered from the PDF page areas below (flattened on white, 2x the embedded resolution); the VHE photo is the GESTRA
brochure cover in img/vhe-brochure.jpg. Text is summarised from the PDF; page/datasheet links are gestra.com (Americas site).
Run: python -I raw/catalogue/gestra/make_gestra.py   (from the repo root)"""
import io, json, os
import pymupdf
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(os.path.dirname(D)))
PDF = os.path.join(D, 'PRO_810815_A-B-Product-Overview_en.pdf')
W = 'https://www.gestra.com/global/en-US/products/'
DB = 'https://content.gestra.com/-/media/gestra/international/documents/en/dbl/'
PA, VA, BS, HX = 'Piping accessories', 'Valves', 'Boiler spare parts', 'Heat exchangers'
ST, CK, CV = 'Steam traps and sight glasses', 'Check valves', 'Control valves'

# slug, cat, sub, name, model, line, summary, specs, page url, datasheet, (pdf page, bbox in points)
MAP = [
 ('gs-bk', PA, ST, 'BK thermostatic steam traps, bimetallic', 'BK 45', 'Up to PN 630 / Class 2500',
  'Steam traps with a bimetallic regulator for the toughest operating conditions. The bimetallic regulator makes them particularly resistant to waterhammer and frost. BK 45 serves applications up to PN 40 / Class 300 and also for air-venting.',
  {'Pressure rating': 'Up to PN 630 / Class 2500', 'Regulator': 'Bimetallic'}, W + 'steam-traps/bk-thermostatic-steam-traps-bimetallic',
  DB + 'dbl_810436_bk45-bk45u-bk45lt-bk46_en.ashx?rev=38aa046ea2e7471691c5507e5da9e9cc', (2, (190, 236, 283, 322))),
 ('gs-mk', PA, ST, 'MK thermostatic steam traps, membrane', 'MK 45-2', 'Up to PN 40 / Class 300',
  'Steam traps with a membrane regulator: the GESTRA thermostatic capsule discharges condensate with very high control precision, for small and large condensate flowrates. MK 45-2 handles large flowrates up to 32 bar and also air-venting.',
  {'Pressure rating': 'Up to PN 40 / Class 300', 'Regulator': 'Membrane capsule'}, W + 'steam-traps/mk-thermostatic-steam-traps-membrane',
  DB + 'dbl_810317_mk45-1-mk45-2-mk45a-1-mk45a-2_en.ashx?rev=678fa124c45e47ea81fc0881e81e4cfc', (2, (182, 351, 284, 437))),
 ('gs-una', PA, ST, 'UNA ball float steam traps', 'UNA 1, UNA 4', 'Up to PN 160 / Class 900',
  'Steam traps with ball float for condensate discharge without banking-up, for extreme and sudden changes in pressure and condensate flowrate. UNA 1 and UNA 4 can be installed horizontally or vertically.',
  {'Pressure rating': 'Up to PN 160 / Class 900', 'Regulator': 'Ball float'}, W + 'steam-traps/una-ball-float-steam-trap', '', (2, (186, 446, 281, 575))),
 ('gs-una25pk', PA, ST, 'UNA 25 PK/PS pump steam trap', 'UNA 25 PK', 'PN 40 · motive steam up to 6 or 13 bar',
  'Pump steam trap and condensate lifter: pumping is driven by motive steam up to 6 or 13 bar, so condensate leaves without banking-up in all operating conditions, including low pressure and vacuum. Motive steam is switched on automatically.',
  {'Pressure rating': 'PN 40', 'Motive steam': 'Up to 6 or 13 bar'}, W + 'steam-traps/una-25pk-ps-ball-float-steam-traps-with-pump-function', '', (2, (196, 578, 288, 672))),
 ('gs-vk', PA, ST, 'Vaposcope VK sight glass for trap monitoring', 'Type VK', 'Horizontal or vertical pipework',
  'Sight glass that shows the flow in pipelines and monitors the discharge downstream of steam traps. Fits horizontal or vertical pipework without modification.',
  {}, W + 'steam-traps/vk-steam-trap-monitoring', '', (2, (190, 680, 296, 753))),
 ('gs-vkp', PA, ST, 'VKP 41plus steam trap testing equipment', 'VKP 41plus (Ex)', 'Leak detection, steam loss and CO₂',
  'Diagnostic tool for testing, analysing and evaluating steam trap operation. Detects leaks in steam systems and calculates steam loss and CO₂ emissions. Ex version available.',
  {}, W + 'steam-traps/vkp-steam-trap-testing-equipment', '', (4, (403, 472, 563, 597))),
 ('gs-sbo', VA, CK, 'SBO gravity circulation check', 'SBO 21', 'DN ¾"–1¼"',
  'Prevents gravity circulation in heating and hot-water installations. Fitted by union nut to the circulation pump or with a threaded connection at the pump outlet, depending on type.',
  {'Sizes': 'DN ¾" to 1¼"'}, W + 'check-valves/gravity-circulation-check-valves', '', (3, (78, 227, 141, 317))),
 ('gs-rk41', VA, CK, 'RK 41 non-return valve', 'RK 41', 'DN 15–200 · PN 6–16',
  'Non-return valve in special brass (DN 15-100) or grey cast iron (DN 125-200) with metal-to-metal seating, for liquids, gases and vapours and for heating installations. Soft seats available. Short overall length to DIN EN 558-1, series 49.',
  {'Sizes': 'DN 15-200', 'Pressure rating': 'PN 6-16', 'Body': 'Special brass (DN 15-100), grey cast iron (DN 125-200)'}, W + 'check-valves/non-return-valves', '', (3, (61, 359, 158, 426))),
 ('gs-rk86', VA, CK, 'RK 86 non-return valve', 'RK 86', 'DN 15–200 · PN 40 / Class 300',
  'Non-return valve for standard piping applications and for corrosive media and low temperatures. Soft seats available. Short overall length to DIN EN 558-1, series 49.',
  {'Sizes': 'DN 15-200', 'Pressure rating': 'PN 40 / Class 300'}, W + 'check-valves/non-return-valves', '', (3, (68, 465, 151, 552))),
 ('gs-cb26', VA, CK, 'CB 26 swing check valve', 'CB 26', 'DN 50–300 · PN 40',
  'Cost-efficient swing check valve for liquids, gases and vapours, available in extremely short overall lengths.',
  {'Sizes': 'DN 50-300', 'Pressure rating': 'PN 40'}, W + 'check-valves/swing-plate-check-valves', '', (3, (69, 571, 146, 675))),
 ('gs-bb', VA, CK, 'BB dual-plate check valve', 'Type BB', 'DN 50–1000',
  'Dual-plate check valve with low pressure losses and high reliability, also for gaseous media. Short overall length to DIN EN 558-1, series 16. Special versions with plate dampers and various linings.',
  {'Sizes': 'DN 50-1000'}, W + 'check-valves/dual-plate-check-valves', DB + 'dbl_819635_bb3_en.ashx?rev=7bfc68dd88784556b63f6501bc4c8282', (3, (68, 687, 151, 786))),
 ('gs-mpa', BS, 'Blowdown', 'MPA intermittent blowdown valve', 'MPA 46', 'DN 20–50 · PN 40–250',
  'Automatic, program-controlled intermittent blowdown of steam boilers and waste-heat boilers. Especially suited to boilers operating without constant supervision (TRD 604).',
  {'Sizes': 'DN 20-50', 'Pressure rating': 'PN 40-250'}, W + 'boiler-room/bottom-blowdown-valves', '', (3, (464, 215, 560, 357))),
 ('gs-bae', BS, 'Blowdown', 'BAE continuous blowdown valve', 'BAE 46', 'DN 15–40 · PN 40–320',
  'Continuous blowdown valve with adjustable stage nozzle, sampling valve and electric actuator for automatically controlled continuous blowdown. Especially suited to boilers operating without continuous supervision (TRD 604).',
  {'Sizes': 'DN 15-40', 'Pressure rating': 'PN 40-320', 'Actuator': 'Electric'}, W + 'boiler-room/continuous-blowdown-valves',
  DB + 'dbl_818614_ba46-ba47-bae46-bae47_en.ashx?rev=9f7e301fdbf24c56980db4f56729ad2c', (3, (403, 330, 482, 489))),
 ('gs-cw', VA, CV, 'CW cooling water control valves', 'CW 41, CW 44', 'DN 25–100 · PN 16',
  'Proportional controllers that work without auxiliary energy, regulating the cooling-water flow of each user or plant component as a function of the cooling-water return temperature.',
  {'Sizes': 'DN 25-100', 'Pressure rating': 'PN 16', 'Auxiliary energy': 'None'}, W + 'control-valves/cooling-water-control-valves',
  DB + 'dbl_810293_cw41-cw41-4_en.ashx?rev=b06190288d044434bee8657545ee8fdc', (3, (401, 540, 573, 666))),
 ('gs-bw', VA, CV, 'BW return-temperature control valves', 'BW 31, BW 31A', 'DN 15/20/25/40 · PN 40/25',
  'Proportional return-temperature controllers that work without auxiliary energy. BW 31 for hot water, BW 31A for hot oil. External setting device available as an option.',
  {'Sizes': 'DN 15, 20, 25, 40', 'Pressure rating': 'PN 40/25', 'Media': 'Hot water (BW 31), hot oil (BW 31A)'}, W + 'control-valves/return-temperature-control-valves',
  DB + 'dbl_810292_bw31-bw31a_en.ashx?rev=c548db2384884e41bab6f85b323268c2', (3, (451, 689, 536, 798))),
 ('gs-5801', VA, CV, '5801 pressure-reducing valve', 'Type 5801', 'Steam, gases and liquids',
  'Directly controlled pressure-reducing valve with large set-point ranges for steam, gases and liquids.',
  {}, W + 'control-valves/mechanical-pressure-regulators', '', (4, (206, 215, 279, 333))),
 ('gs-clorius', VA, CV, 'Clorius self-acting temperature control valves', 'Clorius', 'Steam, gas and liquids',
  'Self-acting temperature control valves, normal-acting or reverse-acting, with external sensor. For steam, gas and liquids.',
  {}, W + 'control-valves/mechanical-temperature-regulators', '', (4, (193, 322, 237, 434))),
 ('gs-701', VA, CV, 'Type 701 control valve', 'Type 701', 'DN 15–100 · PN 16/40',
  'Automatic control of level, temperature, pressure and flow of liquids in heat engineering and process technology. Pneumatic or electric actuators.',
  {'Sizes': 'DN 15-100', 'Pressure rating': 'PN 16/40', 'Actuator': 'Pneumatic or electric'}, '', '', (4, (186, 463, 274, 604))),
 ('gs-zk', VA, CV, 'ZK control valve for high differential pressures', 'Type ZK', 'DN 25–300 · up to PN 630 / CL 2500',
  'Control valve with multi-stage pressure reduction for differential pressures up to 560 barg, for water, condensate and steam. High wear resistance, low noise and leakage rate A / Class VI. Pneumatic, electric or hydraulic actuator, or handwheel.',
  {'Sizes': 'DN 25-300', 'Pressure rating': 'Up to PN 630 / CL 2500', 'Differential pressure': 'Up to 560 barg', 'Leakage rate': 'A / Class VI'},
  W + 'control-valves-for-severe-services/zk-type-control-valves-for-severe-service-applications', DB + 'dbl_810514_zk29-din_en.ashx?rev=8fa262e1ea794ecdb2b681e7d8d6a63d', (4, (200, 613, 276, 768))),
 ('gs-vhe', HX, 'Heat recovery', 'VHE vapour heat exchanger', 'VHE', 'Energy saving',
  'High-efficiency shell-and-tube heat exchanger that recovers energy from vapour.', {}, '', '', 'vhe-brochure.jpg'),
]

WHITE = {'gs-mpa': [(0, .86, .07, 1)], 'gs-clorius': [(.74, 0, 1, .08)]}


def flat(im):
    im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); return bg


doc = pymupdf.open(PDF)
for pg in doc:  # keep only the photos: drop captions, labels and separator rules
    pg.add_redact_annot(pg.rect)
    pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED)


def tight(pg, box):  # union of the embedded images inside the rough box, so separator lines stay out
    r, u = pymupdf.Rect(box) + (-4, -4, 4, 4), pymupdf.Rect()
    for i in doc[pg - 1].get_image_info():
        b = pymupdf.Rect(i['bbox'])
        if not b.is_empty and r.contains(b): u |= b
    return u + (-1, -1, 1, 1)


out = []
for slug, cat, sub, name, model, line, summary, specs, page, pdf, src in MAP:
    if isinstance(src, str):  # brochure photo: keep the product, drop the title band above it
        im = Image.open(os.path.join(D, 'img', src)); im = im.crop((0, 440, im.width, im.height))
    else:
        pg, box = src
        pix = doc[pg - 1].get_pixmap(clip=tight(pg, box), dpi=432, alpha=False)  # ~2x the embedded ~216 dpi
        im = Image.open(io.BytesIO(pix.tobytes('png')))
        for fx0, fy0, fx1, fy1 in WHITE.get(slug, []):  # edges of the neighbouring photo in the PDF layout
            ImageDraw.Draw(im).rectangle((fx0 * im.width, fy0 * im.height, fx1 * im.width, fy1 * im.height), fill='white')
        im.save(os.path.join(D, 'img', slug + '.png'))
    flat(im).save(os.path.join(R, 'public/a/cat', slug + '.webp'), quality=90)
    out.append(dict(slug=slug, name=name, model=model, cat=cat, sub=sub, line=line, summary=summary, specs=specs, page_url=page, datasheet_url=pdf))
json.dump(out, open(os.path.join(D, 'gestra.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
assert len(out) == len({o['slug'] for o in out}) == 20
print(len(out), 'GESTRA families')
