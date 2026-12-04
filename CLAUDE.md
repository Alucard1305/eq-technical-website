# EQ Technical website

Single-page landing site for EQ Technical boilers. Everything lives in `public/index.html` (HTML, CSS, JS), with images in `public/a/` and videos in `public/v/`. `functions/api/enquiry.ts` handles the quote form on Cloudflare Pages.

- Design: Apple-style dark theme from the owner's spec (black/#1d1d1f surfaces, 28px radii, #0071e3 only on calls to action, Inter as the SF Pro substitute).
- Images come from Boiler Catalogue R6. They must have transparent backgrounds: no white catalogue background may show on the black theme.
- Catalogue section (`#catalogue`): its data block between the `/*CAT*/` markers is built from `raw/catalogue/products.json` and `LIST.md`; product cutouts live in `public/a/cat/` (`<slug>.webp`, second view `<slug>_2.webp`).
- Deploy: from the owner's PC, `git pull` then `npm run deploy` (Wrangler, Pages project `eq-technical-website`). See DEPLOY.md.
