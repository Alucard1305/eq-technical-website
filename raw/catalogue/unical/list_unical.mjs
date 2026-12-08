import { createRequire } from 'module'; const { chromium } = createRequire('C:/Claude/elec-qatar-tracker/package.json')('playwright');
const B = 'https://www.unicalag.it/catalogo-prodotti/';
const START = ['industriale-369/1568/vapore', 'industriale-369/1569/acqua-surriscaldata', 'industriale-369/1570/olio-diatermico', 'industriale-369/1571/acqua-calda',
  'industriale-369/2082/centrale-termica-da-esterno', 'caldaie-professionali-300/5618/condensazione-alluminio', 'caldaie-professionali-300/5619/condensazione-inox',
  'caldaie-professionali-300/5620/pressurizzate-a-tubi-fumo', 'caldaie-professionali-300/349/bollitori-ad-accumulo', 'caldaie-professionali-300/6242/controlli-e-pannelli-comando'];
const b = await chromium.launch(); const p = await b.newPage({ userAgent: 'Mozilla/5.0' });
const seen = new Set(), prods = new Map(), queue = START.map((s) => [B + s, s.split('/')[0] + '/' + s.split('/')[2]]);
while (queue.length) {
  const [url, path] = queue.shift(); if (seen.has(url)) continue; seen.add(url);
  await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
  const links = await p.$$eval('a[href]', (as) => as.map((a) => [a.href, a.textContent.trim().replace(/\s+/g, ' ')]));
  const top = path.split('/')[0], sub = path.split('/')[1];
  for (const [h, t] of links) {
    if (h.includes('/prodotti/' + top + '/' + sub + '/') && !prods.has(h)) prods.set(h, { path, text: t });
    else if (h.includes('/catalogo-prodotti/' + top + '/' + sub + '/') && !seen.has(h)) queue.push([h, path + '/' + h.split('/').pop()]);
  }
}
await b.close();
const out = [...prods].map(([u, v]) => ({ url: u, ...v }));
console.log(JSON.stringify(out, null, 1));
