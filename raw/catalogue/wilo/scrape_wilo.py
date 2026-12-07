"""Wilo product series pages (Wilo Middle East catalogue, wilo.com/ae/en, 50 Hz) -> wilo-raw.json + img/.
One page = one series. Batch A (heating and cooling) and B (water supply, boosting, fire sets), agreed with the owner 2026-12-07.
The catalogue list only paginates in the browser, so the series are named here; each name is looked up in the 50 Hz list per design type.
Run: python -I raw/catalogue/wilo/scrape_wilo.py [b]   (from the repo root; no argument = batch A -> wilo-raw.json, b -> wilo-b-raw.json)"""
import html, json, os, re, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (EQ Technical catalogue build)'
BASE = 'https://wilo.com/ae/en/Catalogue/en/'
BATCH_A = ['Atmos PICO', 'Stratos PICO', 'Stratos PICO-Z', 'Yonos PICO', 'Yonos PICO1.0', 'Yonos PICO-D', 'Yonos PICO-Z', 'Yonos PICO-ZD',
           'Varios PICO-STG', 'Star-Z NOVA', 'Star-RS', 'Star-STG', 'Star-Z', 'Star-ZD', 'Stratos MAXO', 'Stratos MAXO-D', 'Stratos MAXO-Z',
           'Yonos MAXO', 'Yonos MAXO-D', 'Yonos MAXO-Z', 'TOP-S', 'TOP-SD', 'TOP-Z', 'TOP-RL',
           'Stratos GIGA2.0-I', 'Stratos GIGA2.0-D', 'Stratos GIGA', 'Yonos GIGA2.0-I', 'Yonos GIGA2.0-D', 'VeroTwin-DP-E', 'Atmos GIGA-I',
           'Atmos GIGA-D', 'VeroLine-IPL', 'VeroTwin-DPL', 'VeroLine-IPL-Z', 'VeroTwin-DPL-Z', 'VeroLine-IP-Z', 'VeroLine-IPH-O', 'VeroLine-IPH-W',
           'Stratos GIGA2.0-B', 'Yonos GIGA2.0-B', 'Atmos GIGA-B', 'BM', 'BAC', 'Atmos BST',
           'Yonos GIGA-N', 'Atmos GIGA-N', 'Atmos GIGA-NHT', 'CronoNorm-NLG', 'Atmos GIGA-NX', 'VeroNorm NPG',
           'Atmos TERA-SCH', 'SCP', 'SiFlux']
BATCH_B = ['Helix FIRST V', 'Helix2.0-VE', 'Helix VE', 'Helix V', 'Helix VF', 'Multivert MVIS', 'Multivert MVISE', 'Medana CV1-L',
           'Economy MHI', 'HiMulti 3', 'HiMulti 5', 'Medana CH1-L', 'Medana CH1-LC', 'Medana CH3-LE', 'Medana CH1-LSP', 'Zeox FIRST H', 'Zeox FIRST V',
           'Isar BOOST5', 'SiBoost2.0 Smart 1 Helix VE', 'SiBoost2.0 Smart Helix VE', 'Isar MODH1-E-1', 'Isar MODH1-E-2/3', 'Comfort CO-/COR-Helix V.../CC',
           'Comfort CO-/COR-MVI.../CC', 'Comfort-Vario COR MVIE.../SCe', 'Comfort-Vario COR-1 MVIE...-GE', 'Economy CO-1 Helix V.../EC', 'Economy CO/T-1 Helix V',
           'HiMulti 3 C', 'HiMulti 3 H', 'Isar MODH1-1', 'Isar MODH1-2/3', 'Isar MODV1-1', 'Isar MODV1-2/3', 'SiBoost Smart (FC) Helix V', 'SiBoost Smart 1 Helix VE',
           'SiBoost Smart 1 MVISE', 'SiBoost Smart MVISE', 'Comfort-Vario COR/T-1 Helix2.0 VE...-GE', 'Isar 1ECH1-L', 'Isar 2ECH1-L',
           'SiFire EN', 'SiFire Easy', 'SiFire FIRST', 'FireSet']
B = sys.argv[1] if len(sys.argv) > 1 else 'a'
NAMES = {'a': BATCH_A, 'b': BATCH_B}[B]
K = '8ae2819c8e9774cf018ea36fa2c86c6b_SM_8ae2819c89cdcef00189e3827dff2b12_SF'  # 'Design type' filter


def get(url, dest=None):  # curl: this Python's CA bundle is stale
    r = subprocess.run(['curl', '-sSL', '-g', '--fail', '-A', UA, url] + (['-o', dest] if dest else []), capture_output=True, check=True)
    return r.stdout.decode('utf-8', 'replace')


def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace(' :', ':').strip()


def section(s, h):  # <h4>h</h4> ... up to the end of its block
    m = re.search(r'<h4>%s</h4>(.*?)</div></div>' % re.escape(h), s, re.S)
    if not m: return []
    lis = re.findall(r'<li>(.*?)</li>', m.group(1), re.S)
    return [text(x) for x in lis] if lis else [text(m.group(1))]


# series name -> page path, from the 50 Hz list filtered by each design type (every type has under 40 series, so one page each)
first = get(BASE + 'products?rcre1=50hz')
found = {}
for t in sorted(set(re.findall(r'8ae2819c89cdcef00189e3827dff2b12_SF=(\d+)', first))):
    s = get(BASE + 'products?rcre1=50hz&psx=%s|%s=%s' % (K, K, t))
    for path, card in re.findall(r'href="/ae/en/Catalogue/en/products/([^"?]+)\?rcre1=50hz"[^>]*>(.*?)</a>', s, re.S):
        found.setdefault(path, text(card))
paths = {}
for n in NAMES:
    hit = [p for p, c in found.items() if c.startswith(n + ' ') and not any(c.startswith(m + ' ') for m in NAMES if len(m) > len(n) and m.startswith(n))]
    assert len(hit) == 1, (n, hit)
    paths[n] = hit[0]

os.makedirs(os.path.join(D, 'img'), exist_ok=True)
out = []
for n, path in paths.items():
    url = BASE + 'products/' + path + '?rcre1=50hz'
    s = get(url)
    title = html.unescape(re.search(r'<meta property="og:title" content="([^"]*)"', s).group(1))
    img = html.unescape(re.search(r'<meta property="og:image" content="([^"]*)"', s).group(1))
    slug = re.sub(r'_id\d+$', '', path)
    dest = os.path.join(D, 'img', slug + os.path.splitext(img)[1])
    if not os.path.exists(dest): get(img, dest)
    out.append(dict(slug=slug, name=n, url=url, type=title.split(' | ', 1)[1] if ' | ' in title else '', design=' '.join(section(s, 'Design')),
                    application=' '.join(section(s, 'Application')), tech=section(s, 'Technical data'), materials=section(s, 'Materials'), image=img))
    print(slug, len(out[-1]['tech']), 'tech', len(out[-1]['materials']), 'mat')
assert len(out) == len(NAMES), len(out)
json.dump(out, open(os.path.join(D, 'wilo-raw.json' if B == 'a' else 'wilo-%s-raw.json' % B), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'series')
