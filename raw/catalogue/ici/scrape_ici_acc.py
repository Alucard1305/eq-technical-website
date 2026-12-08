"""ICI Caldaie boiler accessories (Dad #219): fetch the accessory pages of icicaldaie.com/en into acc-raw.json + acc-img/.
Left out: ladders and platforms, accessorized supports, and the three Italian 'exemption from continuous supervision' service pages."""
import html, json, os, re, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
B = 'https://www.icicaldaie.com/en/boiler-accessories/'
PAGES = ['steam-boilers/condensate-separator', 'steam-boilers/sample-cooler', 'all-boilers/backup-supply-pump', 'all-boilers/salinity-control-unit',
         'all-boilers/eterm-easy-manager-panel', 'steam-boilers/automatic-purging-system', 'steam-boilers/modulating-feed-water-system',
         'all-boilers/self-monitoring-high-level-alarm-kit', 'hot-water-boilers/return-water-temperature-control-system']
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
out = []
for p in PAGES:
    url = B + p + '/'
    s = get(url).decode('utf-8')
    title = html.unescape(re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1)).strip()
    t = re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<header.*?</header>|<footer.*?</footer>', '', s, flags=re.S)
    lines = [l.strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', t)).split('\n') if l.strip()]
    i = max(k for k, l in enumerate(lines[:30]) if l == title)
    text = [l for l in lines[i + 1:i + 25] if len(l) > 40]
    img = re.search(r'og:image" content="([^"]+)', s).group(1)
    slug = 'ici-' + p.split('/')[1]
    f = os.path.join(H, 'acc-img', slug + os.path.splitext(img)[1].lower())
    open(f, 'wb').write(get(img))
    out.append(dict(slug=slug, url=url, title=title, text=text, image_url=img, img=os.path.basename(f)))
    print(slug, title, len(text), img)
json.dump(out, open(os.path.join(H, 'acc-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
