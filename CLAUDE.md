# EQ Technical website

Catalogue-first shop for EQ Technical (boilers, burners, spare parts): visitors browse, filter and add products to an order list that is emailed to EQ Technical. No prices or payment. Everything lives in `public/index.html` (HTML, CSS, JS), with images in `public/a/` and videos in `public/v/`. `functions/api/enquiry.ts` handles the quote form on Cloudflare Pages.

- Design: Elec Qatar / EQ Cooling palette (sister site, repo Alucard1305/aermec-website): white and #f5f5f7 surfaces, #161617 header bar, green #94c23c buttons with dark ink, #3f6a0a for green text, logo yellow only in the logo. Inter.
- Images come from Boiler Catalogue R6. They must have transparent backgrounds and be checked at full size; no crops that cut off the product.
- Catalogue section (`#catalogue`): the page fetches `public/catalogue.json`, built by `python3 tools/build_catalogue.py` from `raw/catalogue/LIST.md` (one line per product), `products.json` (maker data) and `overrides.json` (names, spec lines, fixes). One cutout per product at `public/a/cat/<slug>.webp`; check every new cutout on black at full size before adding it.
- Deploy: from the owner's PC, `git pull` then `npm run deploy` (Wrangler, Pages project `eq-technical-website`). See DEPLOY.md.
- Riello burners: `raw/catalogue/riello/riello.json` (one entry per Riello family, sourced from riello.com) is merged into Burners by the build; cutouts made with rembg `birefnet-general-lite`. `raw/catalogue/datasheets.json` maps slugs to maker PDF links.
- PHE Thermal plate heat exchangers: `raw/catalogue/phe/phe.json` (from the Wayback copy of phethermal.biz) merged into Heat exchangers.
- Product images: where the maker photo is on plain white, use the original with its background flattened to white (no cutout, so nothing gets eaten); cutouts only for photos on coloured or gradient backgrounds.
- `public/datasheet.html#<slug>` is the printable EQ Technical technical sheet for any product (linked from the product sheet).
