// Menu teaser photo of every WIKA product line (the nav menu pairs each line link with a 738x410 product shot). Adds `teaser` to wika-raw.json.
import fs from 'fs'; import { createRequire } from 'module';
const { chromium } = createRequire('C:/Claude/elec-qatar-tracker/package.json')('playwright');
const H = import.meta.dirname; const raw = JSON.parse(fs.readFileSync(`${H}/wika-raw.json`, 'utf8'));
const b = await chromium.launch(); const p = await b.newPage({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36' });
await p.goto('https://www.wika.com/en-ae/products.WIKA', { waitUntil: 'networkidle', timeout: 90000 }).catch(() => {});
const pairs = await p.$$eval('a[href]', as => as.map(a => [a.href.split('?')[0], (a.querySelector('img')?.src || '')]).filter(x => /Header_Teaser/.test(x[1])));
const map = Object.fromEntries(pairs.map(([h, s]) => [h, s.replace(/_rs_w\d+_h\d+_image/, '')]));
await b.close();
for (const r of raw) {
  r.teaser = map[r.url] || ''; if (!r.teaser) { console.log('no teaser', r.key); continue; }
  const f = `${r.key}-t${r.teaser.match(/\.\w+$/)[0]}`; const res = await fetch(r.teaser);
  if (res.ok) { fs.writeFileSync(`${H}/img/${f}`, Buffer.from(await res.arrayBuffer())); r.teaser_file = f; } else console.log('fail', r.key, res.status);
}
fs.writeFileSync(`${H}/wika-raw.json`, JSON.stringify(raw, null, 1));
console.log(raw.filter(r => r.teaser_file).length, 'of', raw.length);
