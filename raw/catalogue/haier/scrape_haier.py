"""Haier water heaters and solar water heaters (Dad #214): read the 14 series pages of haier.com/ae (Haier UAE, the Gulf market)
into haier-raw.json + img/. Each page gives a few headline specs, a 'Specifications' list and one user-guide PDF."""
import html, json, os, re, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
B = 'https://www.haier.com/ae/water-heaters/'
PAGES = ['vacuumtubetyperembseries', 'flatplatetypeflatroof', 'flatplatetypesloperoof', 'splittypes1series', 'atwtypelinkwarmseries',
         'floorstandingtypem1series', 'floorstandingtypem3series', 'floorstandingtypem7bseries', 'wallhangingtypem8bseries', 'minitypesqm1series',
         'verticaltypea3series', 'horizontaltypeck1series', 'horizontaltypehybridseries', 'freestandingtypejtldseries']
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
def pairs(xs):
    out, k = {}, None
    for x in xs:
        if x.endswith(':'): k = x[:-1].strip()
        elif k: out[k] = x; k = None
    return out
out = []
for p in PAGES:
    url = B + p + '.shtml'
    s = get(url).decode('utf-8', 'ignore')
    title, group = [x.strip() for x in html.unescape(re.search(r'<title>(.*?)</title>', s).group(1)).replace('\xa0', ' ').split('-')[:2]]
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    L = [l.replace('\xa0', ' ').strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', t)).split('\n') if l.strip()]
    name = title.replace('Haier ', '').strip()
    i = L.index('Share'); j = max(k for k in range(i) if re.sub(r'\s+', ' ', L[k]) == re.sub(r'\s+', ' ', name))
    feats = L[j + 1:i]
    e = L.index('Similar Products', i); head = dict(zip(L[i + 1:e:2], L[i + 2:e:2]))
    a = L.index('-->', e); b = L.index('User Guides', a) if 'User Guides' in L[a:] else len(L)
    specs = pairs(L[a:b])
    img = re.search(r'og:image" content="([^"]+)', s).group(1)
    pdf = (re.findall(r'href="(https://download\.haier\.com[^"]+\.pdf)"', s) or [''])[0]
    f = os.path.join(H, 'img', p + os.path.splitext(img)[1].lower()); open(f, 'wb').write(get(img))
    out.append(dict(key=p, url=url, name=name, group=group, features=feats, head=head, specs=specs, pdf=pdf, image_url=img, img=os.path.basename(f)))
    print(p, '|', name, '|', group, '|', head, '|', len(specs))
json.dump(out, open(os.path.join(H, 'haier-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
