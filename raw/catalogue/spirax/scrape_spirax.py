"""Fetch Spirax Sarco range pages (spiraxsarco.com/global/en-GB) into spirax-raw.json + img/ (Dad #117).

One record per range page in the boiler-room categories (CATS). A category link that is itself a product page
(e.g. SP7, STS17) is kept as a record too; a range page without an overview but with sub-range links is followed
one level down. Per record: title, breadcrumb category, overview text, the first product photo and the
document table (name, TI/SB reference, PDF link). The site needs browser-like headers; plain requests get a stub.
Run: python scrape_spirax.py   (then make_spirax.py)
"""
import html, json, os, re, time, urllib.request

H = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://www.spiraxsarco.com'
P = '/global/en-GB/products/'
CATS = ['steam-traps', 'boiler-controls-and-systems', 'condensate-and-heat-recovery-systems', 'control-systems',
        'pipeline-ancillaries', 'isolation-valves', 'flowmetering', 'heat-transfer-solutions']
HDR = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
       'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en-GB,en;q=0.9'}


def get(url, binary=False):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=60) as r:
                b = r.read()
            if binary or len(b) > 10000:
                return b if binary else b.decode('utf-8', 'replace')
        except Exception as e:
            err = e
        time.sleep(2)
    raise RuntimeError('fetch failed %s' % url)


def text(s):
    s = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', s)
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '\n', s)
    s = re.sub(r'[ \t\xa0]+', ' ', html.unescape(s))
    return [l.strip() for l in s.split('\n') if l.strip()]


def kids(s, path):
    return list(dict.fromkeys(m for m in re.findall(r'href="(%s/[a-z0-9-]+)"' % re.escape(path), s)))


def parse(url, s):
    t = text(s)
    h1 = re.search(r'<h1[^>]*>([^<]+)</h1>', s)
    title = html.unescape(h1.group(1)).strip() if h1 else ''
    ov = []
    if any(l.startswith('Overview of') for l in t):
        i = next(i for i, l in enumerate(t) if l.startswith('Overview of')) + 1
        for l in t[i:]:
            if l in ('Close', 'Product brochure', 'Technical documentation', 'Installation documentation') or l.startswith('Benefits of'):
                break
            ov.append(l)
    docs = []
    for row in re.findall(r'(?s)<tr>(.*?)</tr>', s):
        n = re.search(r'download-name">([^<]+)<', row)
        ref = re.search(r'data-th="Reference number">([^<]*)<', row)
        a = re.search(r'href="(https://content\.spiraxsarco\.com/[^"]+)"', row)
        if n and a:
            docs.append(dict(name=html.unescape(n.group(1)).strip(), ref=(ref.group(1).strip() if ref else ''), url=html.unescape(a.group(1))))
    imgs = []
    for m in re.findall(r'(content\.spiraxsarco\.com/-/media/spiraxsarco/global/products/[^"\'&\s]+\.ashx\?rev=[0-9a-f]+)', s):
        if m not in imgs: imgs.append(m)
    return dict(url=url, title=title, overview=ov, docs=docs, imgs=['https://' + i + '&extension=jpg' for i in imgs])


out, seen = [], set()
for c in CATS:
    cs = get(SITE + P + c)
    todo = [(u, 0) for u in kids(cs, P + c)]
    while todo:
        u, depth = todo.pop(0)
        if u in seen: continue
        seen.add(u)
        s = get(SITE + u)
        r = parse(SITE + u, s)
        sub = [k for k in kids(s, u) if k not in seen]
        if not r['overview'] and not r['docs'] and sub and depth < 2:
            todo = [(k, depth + 1) for k in sub] + todo
            continue
        r['cat'] = c
        slug = u.rstrip('/').split('/')[-1]
        r['img'] = ''
        for iu in r['imgs']:
            if 'installation' in iu or 'background' in iu: continue
            fn = slug + '.jpg'
            p = os.path.join(H, 'img', fn)
            if not os.path.exists(p):
                try: open(p, 'wb').write(get(iu, True))
                except Exception: continue
            r['img'] = fn
            break
        out.append(r)
        print(c, '|', r['title'], '|', len(' '.join(r['overview'])), 'chars |', len(r['docs']), 'docs |', r['img'])
        time.sleep(0.5)

os.makedirs(os.path.join(H, 'img'), exist_ok=True)
json.dump(out, open(os.path.join(H, 'spirax-raw.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(out), 'range pages')
