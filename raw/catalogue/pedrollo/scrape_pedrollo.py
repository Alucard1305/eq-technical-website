"""Pedrollo product pages (pedrollo.com, English) -> pedrollo-raw.json + img/.
One page = one family. Only the families agreed with the owner 2026-12-07 (no submersible, pool, peripheral or self-priming pumps).
Run: python -I raw/catalogue/pedrollo/scrape_pedrollo.py   (from the repo root)"""
import html, json, os, re, subprocess

D = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (EQ Technical catalogue build)'
KEEP = ('surface/circulation-pumps/', 'surface/multistage-centrifugal', 'surface/single-and-double-impeller-centrifugal',
        'surface/standardized-centrifugal', 'surface/automatic-pressure-increasing-systems', 'pressure-groups/',
        'panels-and-control-devices/control-panels', 'panels-and-control-devices/control-systems',
        'panels-and-control-devices/protection-device', 'accessories/expansion-tanks')


def get(url, dest=None):  # curl: this Python's CA bundle is stale
    args = ['curl', '-sSL', '--fail', '-A', UA, url] + (['-o', dest] if dest else [])
    r = subprocess.run(args, capture_output=True, check=True)
    return r.stdout.decode('utf-8', 'replace')


def text(s):
    s = re.sub(r'<br\s*/?>', '; ', s)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip(' ;')


def table(s, pane):
    m = re.search(r'id="%s"[^>]*>(.*?)</table>' % pane, s, re.S)
    rows = re.findall(r'<td class="fw-bold[^"]*">(.*?)</td>\s*<td[^>]*>(.*?)</td>', m.group(1), re.S) if m else []
    return {text(k): text(v) for k, v in rows if text(v)}


urls = re.findall(r'<loc>(https://www\.pedrollo\.com/en/product/[^<]+)</loc>', get('https://www.pedrollo.com/product-sitemap.xml'))
urls = [u for u in urls if u.split('/en/product/')[1].startswith(KEEP) and not u.rstrip('/').endswith('-copy')]
assert len(urls) == 53, len(urls)
os.makedirs(os.path.join(D, 'img'), exist_ok=True)
out = []
for u in urls:
    s = get(u)
    meta = lambda p: html.unescape(re.search(r'<meta property="%s" content="([^"]*)"' % p, s).group(1))
    body = re.search(r'product-subtitle[^>]*>.*?</h2>(.*?)<ul class="nav', s, re.S).group(1)
    desc = text(re.split(r'<ul', body, maxsplit=1)[0])
    apps = [text(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S) if text(x)]
    pdf = re.search(r'href="([^"]+_EN-datasheet_50Hz\.pdf)"', s)
    big = re.search(r'class="wp-post-image"[^>]*data-large_image="([^"]+)"', s)  # og:image is missing on some pages
    img = big.group(1) if big else meta('og:image'); slug = u.rstrip('/').rsplit('/', 1)[1]
    dest = os.path.join(D, 'img', slug + os.path.splitext(img)[1])
    if not os.path.exists(dest): get(img, dest)
    out.append(dict(slug=slug, url=u, path=u.split('/en/product/')[1], name=meta('og:title').split(' | ')[0].strip(),
                    type=meta('og:description'), desc=desc, apps=apps, tech=table(s, 'caratteristiche-tecniche-pane'),
                    materials=table(s, 'materiale-pane'), image=img, datasheet=pdf.group(1) if pdf else ''))
    print(slug, len(out[-1]['tech']), 'specs', 'pdf' if pdf else 'NO PDF')
json.dump(out, open(os.path.join(D, 'pedrollo-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'families')
