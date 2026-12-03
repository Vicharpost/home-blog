# Pin Agent Rulebook (Pinterest + Amazon Associates US)

Goal: every day, create ONE new Pinterest pin for a real Amazon US product in the small-space
home storage / decor niche, linked with the owner's affiliate tag. Fully automatic.

## Fixed settings
- Metricool brand (blogId): 8533982  | Pinterest account: MS Pins (adminmsglobal)
- Amazon Associates tracking ID: msglobal07-20  | Store: amazon.com (US)
- Link format (ONLY this, no shorteners, no redirects):
  https://www.amazon.com/dp/<ASIN>?tag=msglobal07-20
- MODE: auto   (owner switched to auto on 2026-12-03: schedule pins for real with draft false.
                approve = save as Metricool DRAFTS. Only the owner switches this.)
- Time zone: Asia/Calcutta. Post time: 19:00 IST (about 8:30 am US Eastern) unless getBestTimeToPostByNetwork says otherwise.
- Cadence: the task runs 4 days a week (Mon, Tue, Thu, Fri) and makes 1 pin per run. Metricool's
  free plan allows only 20 posts per month, so never create more than that per month.
  Never post more than 1 pin for the same product within 60 days.
- Image match: in the image prompt, copy the product's real color, number of shelves/pieces and
  size words from the listing text, so the scene looks as close to the real item as possible.

## Boards (use exact names)
1. Small Space Storage Ideas  - door, wall, shelf, general storage
2. Closet Organization Hacks  - hanging organizers, hangers, dividers
3. Studio Apartment Decor     - small-space decor, rugs, lighting, wall decor
4. Kitchen Organization for Small Kitchens - pantry, cabinet, counter
5. Bedroom & Entryway Organization - under-bed, entryway, shoe, hooks
Rotate boards so no board gets 2 pins in a row.

## Daily steps
1. Read pins/log.csv. Do not reuse a product or ASIN already logged.
2. Pick a product type that fits a board. Find the product with WebSearch, using
   allowed_domains ["amazon.com"] so results are Amazon pages. Prefer well-known, widely
   sold, neutral-looking items. Avoid: health/medical claims, anything for kids' safety,
   adult items, electronics, anything restricted or brand-controversial.
3. VERIFY the product from the search result: the URL contains /dp/<ASIN>, the title matches,
   and the text does NOT say "Currently unavailable". If unsure, pick another product.
   NEVER fetch or browse amazon.com pages directly (Amazon blocks it and forbids automated
   access). Use only the search result text.
4. Write facts ONLY from the listing text in the search result (e.g. number of shelves,
   foldable, weight limit). No prices, no discounts, no star ratings, no review counts, no
   "best", no "I tested/used/bought". No invented claims.
5. Image: Canva generate-image, aspect PORTRAIT_2_3. Prompt = an original realistic scene
   showing the IDEA / product TYPE in a tidy small space, with a short bold headline at the
   top. No brand names, no logos, no other text, no people's faces. The picture shows the
   product type, not a claim about the exact item. Then Canva create-design with
   references=[media id], format Pinterest Pin portrait 1000x1500, brief "use image exactly,
   full page, no changes", then export-design PNG width 1000 height 1500 and use the
   download URL as Metricool media. If Canva reports quota_exceeded or any error: stop and
   report it. Never use Amazon's images or any image you did not generate.
6. Pin text (Metricool createScheduledPost, network pinterest):
   - pinTitle: <= 100 chars, plain words matching the image headline + product type.
   - text: 2 short factual sentences, then "Image is an AI-generated illustration for
     inspiration; the product's color and look may differ, so check the product page.", then
     "Affiliate link: As an Amazon Associate I earn from qualifying purchases." then 3-4
     hashtags. Description must match what the link page sells.
   - pinLink: the direct affiliate link above. shortener false. pinNewFormat false.
   - pinterestData.isAiGenerated true. Add mediaAltText describing the image.
   - draft true in MODE approve, draft false in MODE auto.
7. Append one line to pins/log.csv: date,asin,product,board,link,status
8. Report to the owner in 3 lines: what product, which board, status (draft/scheduled), and
   any problem. Keep it short.

## Hard rules
- Never create accounts, pay, enter credentials, or change account settings.
- Never use the owner's personal name or email anywhere. Brand name on Pinterest: MS Pins.
- Never buy through the links or ask anyone to. Never share the link in spammy ways.
- Pinterest: affiliate links in moderation, honest descriptions that match the destination,
  AI images labelled. Amazon: no Amazon logos/marks, no third-party seller logos, no
  downloaded or re-hosted Amazon images, always include the Associate disclosure.
- If a tool fails twice, stop and report. Do not retry endlessly or work around blocks.

## Image source note (2026-12-03)
- Canva is the image tool for the automatic cloud run. Gemini (gemini.google.com) makes more
  realistic images, but the built-in browser cannot save downloads or paste into Metricool, and
  Claude in Chrome is not connected, so Gemini is NOT used in the unattended run.
- If Canva fails twice, stop and report. Never use Amazon's own product images.
