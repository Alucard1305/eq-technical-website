"""Unical industrial and professional ranges (Dad #219, scope agreed with Alberto 2026-12-08): read the product pages listed in urls.json
(made by list_unical.mjs, which renders unicalag.it's JavaScript category pages) into unical-raw.json + img/. Unical's product pages are
Italian only. Photos: the page's own 'foto1/foto2' images (X<page id>foto<n>-...)."""
import html, json, os, re, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
get = lambda u: urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
STOP = ('Caratteristiche', 'Composizione', 'Dati tecnici', 'Documentazione', 'Video', 'Prodotti correlati', 'Download')
out = []
for it in json.load(open(os.path.join(H, 'urls.json'), encoding='utf-8')):
    url = it['url']; pid = re.search(r'/(\d+)/[^/]+$', url).group(1)
    s = get(url).decode('latin-1')
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    L = [l.strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', t)).replace('\xa0', ' ').split('\n') if l.strip()]
    i = L.index('Fuori Listino', 20) + 1  # page title follows the menu
    name = L[i]; text = []
    for l in L[i + 1:i + 60]:
        if l.startswith(STOP) or l.endswith(':') and len(l) < 40: break
        if not re.fullmatch(r'\(\d\)', l): text.append(l)
    imgs = list(dict.fromkeys(re.findall(r'src="(https://www\.unicalag\.it/upload/blocchi/X%sfoto\d[^"]+)"' % pid, s)))
    pdfs = list(dict.fromkeys(re.findall(r'href="(https://www\.unicalag\.it/upload/blocchi/X%sallegatoDEPLIANT[^"]+\.pdf)"' % pid, s)))
    files = []
    for k, u in enumerate(imgs[:3]):
        f = 'u%s-%d%s' % (pid, k + 1, os.path.splitext(u)[1].lower()); open(os.path.join(H, 'img', f), 'wb').write(get(u)); files.append(f)
    out.append(dict(key=url.rstrip('/').split('/')[-1], pid=pid, path=it['path'], url=url, name=name, text=text, pdfs=pdfs, image_urls=imgs[:3], imgs=files))
    print(pid, name, len(text), len(files), len(pdfs))
json.dump(out, open(os.path.join(H, 'unical-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
