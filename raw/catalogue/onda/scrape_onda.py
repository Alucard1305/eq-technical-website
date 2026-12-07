"""Fetch the Wieland Onda heat-exchanger family pages (onda-it.com/eng) into onda-raw.json + img/ (Dad #121).

Reads the five product category pages (with their /page/N/ pagination), keeps every family page link,
and stores per family: title, the intro text, the og:image photo and the 'Technical Datasheet PDF' link.
Run: python scrape_onda.py   (then make_onda.py)
"""
import html, json, os, re, urllib.request

H = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://www.onda-it.com/eng/products/'
CATS = ['shell-and-tube-heat-exchangers', 'brazed-plate-heat-exchangers', 'plate-heat-exchangers',
        'air-heat-exchangers', 'special-heat-exchangers']


def get(url, binary=False):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b if binary else b.decode('utf-8', 'replace')


def text(s):
    s = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', s)
    s = re.sub(r'<[^>]+>', '\n', s)
    return re.sub(r'\n\s*\n+', '\n', html.unescape(s))


links = []
for c in CATS:
    for n in range(1, 6):
        url = BASE + c + '/' + ('' if n == 1 else 'page/%d/' % n)
        try:
            s = get(url)
        except Exception:
            break
        found = re.findall(r'href="(%s%s/[a-z0-9-]+/?)"' % (re.escape(BASE), c), s)
        new = [u.rstrip('/') + '/' for u in found if 'page/' not in u and u.rstrip('/') + '/' not in links]
        if not new and n > 1:
            break
        links += list(dict.fromkeys(new))

out = []
for u in links:
    s = get(u)
    t = text(s)
    title = html.unescape(re.search(r'<title>([^<]*)', s).group(1)).split(' - ')[0]
    name = re.sub(r'^[^,]*, ', '', title).strip()
    # intro: the lines after the family name up to the datasheet / request block
    body = t.split('\nSearch\n', 1)[-1]
    body = body.split('Technical Datasheet', 1)[0].split('Require information', 1)[0]
    lines = [l.strip() for l in body.split('\n') if l.strip()]
    if lines and lines[0].lower() == name.lower(): lines = lines[1:]
    img = re.search(r'og:image" content="([^"]+)"', s)
    pdfs = re.findall(r'href="(https://www\.onda-it\.com/wp-content/uploads/[^"]+\.pdf)"', s)
    rec = dict(url=u, cat=u[len(BASE):].split('/')[0], name=name, text=' '.join(lines), img_url=img.group(1) if img else '',
               pdfs=list(dict.fromkeys(pdfs)))
    if rec['img_url']:
        fn = u.rstrip('/').split('/')[-1] + os.path.splitext(rec['img_url'].split('?')[0])[1]
        p = os.path.join(H, 'img', fn)
        if not os.path.exists(p):
            open(p, 'wb').write(get(rec['img_url'], True))
        rec['img'] = fn
    out.append(rec)
    print(rec['cat'], '|', name, '|', len(rec['text']), 'chars |', rec.get('img'), '|', len(rec['pdfs']), 'pdf')

json.dump(out, open(os.path.join(H, 'onda-raw.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'families')
