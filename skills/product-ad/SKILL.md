---
name: product-ad
description: Content Studio product page to ad or review, one feature per slide or scene, exact price, maker claims labelled. Product link plus "make an ad about this", "product review", "إعلان عن هالمنتج".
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

When the **Design** type is listed, lay the ad slides out as an editable Design artifact as well as the rendered files (`../studio-hub/references/claude-features.md`).

## Rules

- Never invent a feature, spec, price, discount or review.
- Comparisons with competitors only with sources, and never disparaging.
- Never use the em-dash character.

## Tools: chain of command

Jobs here: `editable_design`, `stills`, `web_research`. Use the doer saved in `settings/studio.setup.providers.<job>`; if none is saved, pick with `install/route.py --job <job>` (the first available that fits: paid the user has, then free with a key, then free). One tool per job run, recorded in `blocks.<step>.tools` as `{job, doer, tier, why}`; on two failures step down the chain (`why: "stepped_down: <error>"`) and say so in one line. Org chart and RACI: `../setup/references/tool-org.md`.

## Live updates

If `install/live.py ensure` returned `live: true` in this chat, a newer release is in its `root`: read `<root>/skills/product-ad/SKILL.md` and follow it instead of this text, and run scripts from `<root>`.
