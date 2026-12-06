# EQ Technical website

Catalogue-first shop for EQ Technical (boilers, burners, spare parts): visitors browse, filter and add products to an order list that is emailed to EQ Technical. No prices or payment. Everything lives in `public/index.html` (HTML, CSS, JS), with images in `public/a/` and videos in `public/v/`. `functions/api/enquiry.ts` handles the quote form on Cloudflare Pages.

- Design: Elec Qatar / EQ Cooling palette (sister site, repo Alucard1305/aermec-website): white and #f5f5f7 surfaces, #161617 header bar, green #94c23c buttons with dark ink, #3f6a0a for green text, logo yellow only in the logo. Inter.
- Product photos: no part of the product may be cut off or eaten; check every image at full size against its source before adding it.
- Catalogue section (`#catalogue`): the page fetches `public/catalogue.json`, built by `python3 tools/build_catalogue.py` from `raw/catalogue/LIST.md` (one line per product), `products.json` (maker data) and `overrides.json` (names, spec lines, fixes). One cutout per product at `public/a/cat/<slug>.webp`.
- Deploy: from the owner's PC, `git pull` then `npm run deploy` (Wrangler, Pages project `eq-technical-website`). See DEPLOY.md.
- Riello burners: `raw/catalogue/riello/riello.json` (one entry per Riello family, sourced from riello.com) is merged into Burners by the build; cutouts made with rembg `birefnet-general-lite`. `raw/catalogue/datasheets.json` maps slugs to maker PDF links.
- PHE Thermal plate heat exchangers: `raw/catalogue/phe/phe.json` (from the Wayback copy of phethermal.biz) merged into Heat exchangers.
- Product images: where the maker photo is on plain white, use the original with its background flattened to white (no cutout, so nothing gets eaten); cutouts only for photos on coloured or gradient backgrounds.
- `public/datasheet.html#<slug>` is the printable EQ Technical technical sheet for any product (linked from the product sheet).
- ICI Caldaie, Coterm and KLINGER Schöneberg: `raw/catalogue/{ici,coterm,klinger}/*.json` plus source photos in `img/`, merged by the build (category maps at the top of that block; ICI_SKIP lists ICI models already in the main list). Extra photos `<slug>-2/-3` go to `public/a/cat/g/` and become the product's gallery. Small maker photos were upscaled with Real-ESRGAN (realesr-general-x4v3) and saved at 2x; level gauges are rotated upright.
- Product galleries: `imgs` in overrides.json (or the g/ extras above) adds thumbnails under the main photo on the product sheet.
- Country of origin: ORIGIN map in tools/build_catalogue.py gives brands an `origin` ("Italian product", "German product" etc.), shown as a pill on cards, the product sheet and the technical sheet. EQ Technical's own items get none.
- Ecoflam burners and Jeremias chimney systems: `raw/catalogue/{ecoflam,jeremias}/*.json` + `img/`, merged by the build into Burners and Chimneys; photos in `public/a/cat/<slug>.webp` with gallery extras `g/<slug>-N.webp` (Jeremias main photo is a component shot, installation drawings go in the gallery; industrial chimneys use the maker's site photos). A. O. Smith was removed at the owner's request (skip in overrides.json).
