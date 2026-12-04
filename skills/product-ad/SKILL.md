---
name: product-ad
description: Turns a product page into an on-brand ad or review for Content Studio, as a carousel or reel where each feature gets its own slide or scene in the page's order, with the real product media where the rights allow, the price exactly as stated, and claims labelled as the maker's. Used when the user sends a product link and says "make an ad about this", "product review", "إعلان عن هالمنتج", "سو لي مراجعة", "سو بوست عن منتجنا الجديد".
---

# Product page to ad

Output: a brief (motive `sell` for the user's own products, `inform` or `teach` for reviews of other makers' products), a feature list in page order, a carousel or reel through the normal flow (script, production, QA, approval), and a rights record for every picture or clip used. Free.

Script: `scripts/product_page.py` in this skill's folder. Reference: `references/rights.md`.

## Step 1: Read the page

`python3 scripts/product_page.py <url> --out product.json --download media/`
It returns the name, brand, maker's description, price, the page's headings and feature lines in order, and the images and videos (largest version of each). If the page cannot be fetched from where Claude runs (blocked site, or content built by scripts), read it with web fetch instead, or ask the user to save the page (File, Save as) or send screenshots, and run the script on the saved file.

## Step 2: Whose product, and what may be used

Use `references/rights.md`:
- **The user's own product** (their shop, their restaurant): everything on their page is theirs to use.
- **Another maker's product** (a review, a recommendation, a news post): use the user's own photos or screen recordings first. Official media only when the maker's press kit or media page allows editorial use; record the page that says so. Never present another maker's media as the user's own work.
- **Affiliate or paid** relationship with the maker: it's a collab. Follow the `collab` skill's disclosure rules.

## Step 3: Build the feature list

1. Turn the page's sections into features **in the page's own order**: what it is, then each feature (one line each), then the price and where to get it.
2. Keep the maker's wording for specs and numbers exactly.
3. Label claims as the maker's ("according to the maker", «حسب الشركة»). A health, safety or performance claim needs the `scripting` research step before it appears as fact. Otherwise it stays attributed or is dropped.
4. Price only as written on the page, with the date read. Remind the user to recheck it on posting day.

## Step 4: Script and produce

Hand over to `scripting` with:
- the preset (`carousel_list` or `explainer_reel`)
- one slide or beat per feature, with the matching picture or clip per slide
- a hook from the brand's winning styles
- the CTA (link in bio, shop name, or "where to buy")

Production uses the downloaded media as `photo` with `photo_source` set to `user` for the user's own product, or to `maker` with `photo_credit` naming the page. For packshots on the brand colour, use the cutout tool. Then `qa` and `publish` as usual.

## Rules

- Never invent a feature, spec, price, discount or review.
- Comparisons with competitors only with sources, and never disparaging.
- Never use the em-dash character.
