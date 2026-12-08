# Deploying the EQ Technical boilers site on Cloudflare Pages

Same setup as eq-cooling.net: static files in `public/` plus one Pages Function, `functions/api/enquiry.ts`, that emails quote requests through Resend after a Turnstile spam check.
Deploy with Wrangler from this folder. **Do not drag and drop `public/` in the dashboard:** that skips the function and the form stops sending.

## Current state

- Cloudflare Pages project `eq-technical-website`, served at https://eq-technical.net (and www.eq-technical.net), custom domains on the Pages project; https://eq-technical-website.pages.dev still works. `npm run deploy` publishes there.
- Launched 2026-12-08 on eq-technical.net: indexing allowed, canonical URL https://eq-technical.net/. `datasheet.html` stays `noindex`.
- The form uses Cloudflare's **test** Turnstile key and has no mail settings yet, so it falls back to "open in your email app". That is expected until the steps below are done.

## First deploy

```
npm install
npx wrangler login            # only if this computer is not logged in already
npx wrangler pages project create eq-technical-website --production-branch main
npm run deploy
```

## Make the quote form send email

1. **Turnstile**: in the Cloudflare dashboard, Turnstile, the existing widget allows `eq-technical-website.pages.dev`, `eq-technical.net` and `www.eq-technical.net`; add any new hostname there or the form fails. Put its **site key** in `public/index.html` (done: `0x4AAAAAAGftTbzt6mLgOnao`).
2. **Resend**: add and verify the domain mail will be sent from (for example `eq-technical.com`) by adding the DNS records Resend shows. Until then you can send from the already verified `eq-cooling.net`.
3. **Settings**: Workers & Pages, eq-technical-website, Settings, Variables and Secrets, Production:
   - `RESEND_API_KEY` (Secret)
   - `TURNSTILE_SECRET` (Secret, from the widget in step 1)
   - `MAIL_FROM`: e.g. `EQ Technical website <website@eq-technical.com>`
   - `MAIL_TO`: `info@eq-technical.com`
4. Run `npm run deploy` again: settings apply only to new deploys.
5. Send one real request from the form and check it arrives.

## Launch on a domain

1. Pages project, Custom domains: add the domain and `www.` Cloudflare shows the DNS changes. HTTPS is automatic.
2. Add the domain to the Turnstile widget.
3. Remove `<meta name="robots" content="noindex">` from `public/index.html`, change `robots.txt` to allow crawling, and run `npm run deploy`.

## Every later update

```
npm run deploy
```

## Testing the form locally

Create `.dev.vars` (git-ignored) with the four names above. Cloudflare's test secret `1x0000000000000000000000000000000AA` always passes the spam check. Then run `npm run pages:dev` and open http://localhost:8788/#quote.
