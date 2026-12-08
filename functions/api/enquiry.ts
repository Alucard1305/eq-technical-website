// POST /api/enquiry: Cloudflare Pages Function behind the contact and quotation forms.
// Checks the Turnstile spam token, validates the fields, then emails the enquiry (with any drawings attached)
// to EQ Technical through Resend. Settings live in the Pages project, never in the code:
//   RESEND_API_KEY   secret, from resend.com (the sending domain must be verified there)
//   TURNSTILE_SECRET secret, from the Turnstile widget in the Cloudflare dashboard
//   MAIL_FROM        e.g. "EQ Technical website <website@eq-technical.com>"
//   MAIL_TO          e.g. "info@eq-technical.com"
// Local testing: put the same names in .dev.vars and run `npm run pages:dev`.

interface Env { RESEND_API_KEY?: string; TURNSTILE_SECRET?: string; MAIL_FROM?: string; MAIL_TO?: string }

const MAX_FILES = 5;
const MAX_TOTAL = 10 * 1024 * 1024; // 10 MB of attachments in total; Resend allows 40 MB per email
const FILE_TYPES = /\.(pdf|dwg|dxf|jpe?g|png|webp|xlsx?|docx?|zip)$/i;
const LIMITS: Record<string, number> = {
  name: 120, company: 160, email: 200, phone: 40, industry: 80, type: 80, location: 120,
  capacity: 20, unit: 4, product: 160, message: 5000, mode: 10,
};
const REQUIRED = ['name', 'email', 'phone'];
const LABELS: [string, string][] = [
  ['name', 'Name'], ['company', 'Company'], ['email', 'Email'], ['phone', 'Phone'], ['industry', 'Industry'],
  ['type', 'Project type'], ['location', 'Delivery / location'], ['capacity', 'Estimated capacity'], ['product', 'Product'],
];

const json = (status: number, body: object) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json' } });
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const oneLine = (s: string) => s.replace(/[\r\n]+/g, ' ');

export async function onRequestPost({ request, env }: { request: Request; env: Env }) {
  const unset = (['RESEND_API_KEY', 'TURNSTILE_SECRET', 'MAIL_FROM', 'MAIL_TO'] as const).filter((k) => !env[k]?.trim());
  if (unset.length) return json(503, { ok: false, error: 'not-configured', unset }); // names only, never values

  let form: FormData;
  try { form = await request.formData(); } catch { return json(400, { ok: false, error: 'bad-request' }); }
  const get = (k: string) => String(form.get(k) ?? '').trim();

  // Honeypot: a hidden field people never see. Bots that fill it get a fake success and nothing is sent.
  if (get('website')) return json(200, { ok: true });

  const ip = request.headers.get('cf-connecting-ip') ?? '';
  const check = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
    method: 'POST',
    body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: get('cf-turnstile-response'), remoteip: ip }),
  }).then((r) => r.json() as Promise<{ success: boolean; 'error-codes'?: string[] }>).catch(() => ({ success: false, 'error-codes': ['siteverify-unreachable'] }));
  // the codes tell a bad secret (invalid-input-secret) from a bad or missing visitor token
  if (!check.success) return json(403, { ok: false, error: 'spam-check', codes: check['error-codes'] ?? [] });

  const v: Record<string, string> = {};
  for (const [k, max] of Object.entries(LIMITS)) {
    v[k] = get(k);
    if (v[k].length > max) return json(400, { ok: false, error: 'too-long', field: k });
  }
  const missing = REQUIRED.filter((k) => !v[k]);
  if (missing.length) return json(400, { ok: false, error: 'missing', fields: missing });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) return json(400, { ok: false, error: 'email', fields: ['email'] });

  const files = form.getAll('attachments').filter((f): f is File => f instanceof File && f.size > 0);
  if (files.length > MAX_FILES) return json(400, { ok: false, error: 'files-count' });
  if (files.reduce((a, f) => a + f.size, 0) > MAX_TOTAL) return json(400, { ok: false, error: 'files-size' });
  if (files.some((f) => !FILE_TYPES.test(f.name))) return json(400, { ok: false, error: 'files-type' });
  const attachments = await Promise.all(files.map(async (f) => ({ filename: f.name, content: toBase64(await f.arrayBuffer()) })));

  const quote = v.mode === 'quote';
  const subject = oneLine(v.mode === 'order'
    ? `Order request from ${v.company || v.name}: ${v.product || 'enquiry'}`
    : quote
    ? `Boiler quotation request: ${v.product || 'not sure yet'}${v.company ? `, ${v.company}` : ''}`
    : `Website enquiry from ${v.name}`);
  const rows = LABELS.filter(([k]) => v[k]).map(([k, label]) => `<tr><td style="padding:4px 16px 4px 0;color:#6e6e73">${label}</td><td>${esc(v[k])}</td></tr>`).join('');
  const html = `<table style="font:15px/1.5 sans-serif">${rows}</table><p style="font:15px/1.6 sans-serif;white-space:pre-wrap">${esc(v.message)}</p>`
    + (files.length ? `<p style="font:13px sans-serif;color:#6e6e73">${files.length} attachment(s)</p>` : '');
  const text = [...LABELS.filter(([k]) => v[k]).map(([k, label]) => `${label}: ${v[k]}`), '', v.message].join('\n');

  const sent = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: `Bearer ${env.RESEND_API_KEY}`, 'content-type': 'application/json' },
    body: JSON.stringify({ from: env.MAIL_FROM, to: [env.MAIL_TO], reply_to: v.email, subject, html, text, attachments }),
  }).catch(() => null);
  if (!sent || !sent.ok) {
    console.error('resend failed', sent?.status, sent && (await sent.text()));
    return json(502, { ok: false, error: 'send-failed' });
  }
  return json(200, { ok: true });
}

function toBase64(buf: ArrayBuffer) {
  const bytes = new Uint8Array(buf);
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}
