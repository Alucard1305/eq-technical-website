"""Fetches Caleffi safety relief valves (caleffi.com en-int, the range Dad linked) into caleffi-raw.json + cover photos in img/.
Run: python -I raw/catalogue/caleffi/scrape_caleffi.py   (from the repo root)"""
import html, json, os, re, subprocess, time

D = os.path.dirname(os.path.abspath(__file__))
UA = 'Mozilla/5.0 (EQ Technical catalogue build)'
B = 'https://www.caleffi.com'
SUBS = ['standard-safety-relief-valves', 'tuv-certified-safety-relief-valves', 'nf-certified-safety-relief-valves', 'accessories-safety-relief-valves']


def get(url):  # curl uses the Windows certificate store (this Python's CA bundle is stale)
    time.sleep(1)
    return subprocess.run(['curl', '-sfL', '--max-time', '60', '-A', UA, url], capture_output=True, check=True).stdout


def lines(s):
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s))
    return [x.strip() for x in t.split('\n') if x.strip()]


out = []
for sub in SUBS:
    page = get(B + '/en-int/products/' + sub).decode('utf-8')
    for path in sorted(set(re.findall(r'href="(/en-int/[a-z0-9-]+-caleffi-[a-z0-9-]+)"', page))):
        p = get(B + path).decode('utf-8')
        code = path.rsplit('-caleffi-', 1)[1].upper()
        L = lines(re.sub(r'<script.*?</script>|<style.*?</style>', '', p, flags=re.S))
        series = L[L.index('Series') + 1] if 'Series' in L else ''
        sh = L.index('Share')
        i = L.index('Product Description', sh)
        end = next((n for n in range(i + 1, len(L)) if L[n] in ('Technical data', 'Certifications', 'Drawings and')), len(L))
        desc = L[i + 1:end]
        j = end if L[end:end + 1] == ['Technical data'] else None  # accessories have no technical data
        k = (L.index('Certifications', j) if 'Certifications' in L[j:] else len(L)) if j is not None else end
        j = k - 1 if j is None else j
        tech = {}
        T = L[j + 1:k]
        for n in range(len(T) - 2):
            if T[n + 1] == ':': tech[T[n]] = T[n + 2]
        img = re.search(r'(/sites/default/files/product/cover/[^"?]+\.(?:jpg|png))', p)
        pdfs = re.findall(r'href="(/sites/default/files/media/external-file/[^"]+\.pdf)"', p)
        o = dict(code=code, series=series, sub=sub, url=B + path, title=desc[0] if desc else '', desc=desc[1:], tech=tech,
                 image=B + img.group(1) if img else '', brochure=B + pdfs[0] if pdfs else '')
        if o['image']:
            f = os.path.join(D, 'img', code + os.path.splitext(img.group(1))[1])
            if not os.path.exists(f): open(f, 'wb').write(get(o['image']))
        out.append(o)
        print(code, series, o['title'], len(tech))
json.dump(out, open(os.path.join(D, 'caleffi-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'items')
