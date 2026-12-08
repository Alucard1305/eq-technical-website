// WIKA pressure, level and flow product lines (Dad #251 #253 #255). wika.com builds its product lists with JavaScript,
// so each product-line page of wika.com/en-ae is rendered with Playwright. Writes wika-raw.json (line text + every model card)
// and the 700x700 photos of the first three models of each line into img/.
import fs from 'fs'; import { createRequire } from 'module';
const { chromium } = createRequire('C:/Claude/elec-qatar-tracker/package.json')('playwright');
const H = import.meta.dirname, B = 'https://www.wika.com/en-ae/';
const LINES = {
  pressure: ['pressure_gauges', 'digital_pressure_gauges', 'pressure_sensors', 'pressure_transmitters', 'pressure_gauges_with_output_signal',
    'pressure_switches', 'contact_pressure_gauges', 'diaphragm_seals', 'diaphragm_seal_systems', 'valves_and_protective_devices',
    'mounting_accessories', 'electrical_accessories'],
  level: ['level_indicators', 'glass_level_gauges', 'submersible_pressure_sensors', 'continuous_measurement_with_float', 'radar_sensors',
    'float_switches', 'optoelectronic_switches', 'vibrating_level_switches', 'external_chambers', 'accessories_level'],
  flow: ['primary_flow_elements', 'flow_switches', 'air_flow_sensors', 'ultrasonic_flow_meters'],
};
const b = await chromium.launch(); const p = await b.newPage({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36' });
const out = [];
for (const [group, keys] of Object.entries(LINES)) for (const k of keys) {
  const url = B + k + '.WIKA';
  await p.goto(url, { waitUntil: 'networkidle', timeout: 90000 }).catch(() => {});
  const d = await p.evaluate(() => {
    const t = s => (s || '').replace(/\s+/g, ' ').trim();
    const cards = [...document.querySelectorAll('.productContainer')].map(c => ({
      model: t(c.querySelector('[data-bind*="productType"]')?.textContent), name: t(c.querySelector('[data-bind*="productHeader"]')?.textContent),
      desc: t(c.querySelector('[data-bind*="productDescription"]')?.textContent), href: c.querySelector('a[href]')?.href,
      img: (c.querySelector('img')?.src || '').replace(/_rs_w\d+_h\d+_image/, '') }));
    const paras = [...document.querySelectorAll('p')].map(x => t(x.textContent))
      .filter(x => x.length > 80 && !/cookie|calibrate and repair|consent/i.test(x));
    const more = [...document.querySelectorAll('button, a')].map(x => t(x.textContent)).filter(x => /^(show|load) more|results/i.test(x));
    return { title: t(document.querySelector('h1')?.textContent), paras: [...new Set(paras)].slice(0, 4), cards, more };
  });
  const cards = []; const seen = new Set();
  for (const c of d.cards) if (c.href && !seen.has(c.href)) { seen.add(c.href); cards.push(c); }
  const imgs = [];
  for (const c of cards.filter(c => c.img).slice(0, 3)) {
    const f = `${k}-${imgs.length + 1}${c.img.match(/\.\w+$/)[0]}`;
    const r = await fetch(c.img); if (!r.ok) continue;
    fs.writeFileSync(`${H}/img/${f}`, Buffer.from(await r.arrayBuffer())); imgs.push({ file: f, model: c.model });
  }
  out.push({ key: k, group, url, title: d.title, paras: d.paras, models: cards, imgs, more: d.more });
  console.log(group, k, '|', d.title, '|', cards.length, 'models |', imgs.length, 'photos |', d.more.join(';'));
}
await b.close();
fs.writeFileSync(`${H}/wika-raw.json`, JSON.stringify(out, null, 1));
