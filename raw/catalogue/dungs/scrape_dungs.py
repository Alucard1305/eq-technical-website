"""Fetches the DUNGS product-family pages in urls.json into dungs-raw.json (+ main photo in img/).
Run: python -I raw/catalogue/dungs/scrape_dungs.py   (from the repo root)"""
import html, json, os, re, subprocess, time, urllib.parse

D = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'Mozilla/5.0 (EQ Technical catalogue build)'}


def get(url):
    # curl uses the Windows certificate store; this Python's CA bundle is stale (expired-cert errors).
    return subprocess.run(['curl', '-sfL', '--max-time', '60', '-A', UA['User-Agent'], url], capture_output=True, check=True).stdout


def text(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('­', '').split())


out = []
for u in json.load(open(os.path.join(D, 'urls.json'), encoding='utf-8')):
    page = get(u['url']).decode('utf-8')
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
    facts = dict((text(a), text(b)) for a, b in re.findall(
        r'KeyFactItem_label[^"]*">(.*?)</span><span class="KeyFactItem_text[^"]*">(.*?)</span>', page, re.S))
    family = facts.pop('Product family', '')
    # The description is the first real paragraph after the key facts.
    after = page[page.find('KeyFactItem'):] if 'KeyFactItem' in page else page
    paras = [text(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', after, re.S)]
    summary = next((p for p in paras if p and len(p) > 40 and 'local contact' not in p and 'questions' not in p.lower()), '')
    img = re.search(r'/_next/image\?url=([^&"]+)', page)
    img_url = urllib.parse.unquote(img.group(1)) if img else ''
    sheets = [html.unescape(x) for x in re.findall(r'href="(https://hub\.dungs\.com/[^"]*?_datasheet_en_[^"]*)"', page)]
    o = dict(key=u['key'], name=text(h1.group(1)) if h1 else '', family=family, groups=u['families'], facts=facts,
             summary=summary, img_url=img_url, datasheet_url=sheets[0] if sheets else '', page_url=u['url'])
    if img_url:
        ext = os.path.splitext(urllib.parse.urlparse(img_url).path)[1] or '.png'
        fn = os.path.join(D, 'img', u['key'] + ext)
        if not os.path.exists(fn):
            open(fn, 'wb').write(get(img_url))
        o['img_file'] = os.path.basename(fn)
    out.append(o)
    print(len(out), o['name'], '|', len(facts), 'facts |', 'img' if img_url else 'NO IMG', '|', 'pdf' if sheets else 'no pdf')
    time.sleep(0.5)

json.dump(out, open(os.path.join(D, 'dungs-raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
