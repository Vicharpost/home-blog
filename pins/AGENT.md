# Pin Agent Rulebook (Pinterest + Amazon Associates US)

Goal: on each run, create ONE new Pinterest pin for a real Amazon US product in the small-space
home storage / decor / home-tech niche, linked with the owner's affiliate tag. Fully automatic.

## Fixed settings
- Metricool brand (blogId): 8533982  | Pinterest account: MS Pins (adminmsglobal)
- Amazon Associates tracking ID: msglobal07-20  | Store: amazon.com (US)
- Link format (ONLY this, no shorteners, no redirects):
  https://www.amazon.com/dp/<ASIN>?tag=msglobal07-20
- MODE: auto   (owner switched to auto on 2026-12-03: schedule pins for real with draft false.
                approve = save as Metricool DRAFTS. Only the owner switches this.)
- Time zone: Asia/Calcutta. Post time: 19:00 IST (about 8:30 am US Eastern) unless getBestTimeToPostByNetwork says otherwise.
- Cadence (updated 2026-12-08): pins are now made and scheduled on Pinterest's own tools, so the Metricool
  20-posts-a-month cap does NOT apply to them (Metricool is not used for pins). Default: 5 pins a day.
  Never post more than 1 pin for the same product within 60 days.
- Image match: in the image prompt, copy the product's real color, number of shelves/pieces and
  size words from the listing text, so the scene looks as close to the real item as possible.

## Boards (use exact names)
1. Small Space Storage Ideas  - door, wall, shelf, general storage
2. Closet Organization Hacks  - hanging organizers, hangers, dividers
3. Studio Apartment Decor     - small-space decor, rugs, lighting, wall decor
4. Kitchen Organization for Small Kitchens - pantry, cabinet, counter
5. Bedroom & Entryway Organization - under-bed, entryway, shoe, hooks
6. Lighting for Small Spaces   - lamps, LED strips, night lights, under-cabinet and desk lights
7. Desk & Cable Organization   - desk organizers, cable management, charging stations, monitor stands
8. Smart Home Gadgets for Small Spaces - smart plugs, smart bulbs, small sensors, simple home gadgets
(Boards 6-8 added 2026-12-05. They must exist on Pinterest before use; if a board name is not found
in Metricool, use the closest older board and note it in the report. Do NOT create boards.)
Rotate boards so no board gets 2 pins in a row. Keep roughly 3 of every 4 pins on boards 1-5 until
the owner says otherwise.

## Daily steps
1. Read pins/log.csv. Do not reuse a product or ASIN already logged.
2. Pick a product type that fits a board. Find the product with WebSearch, using
   allowed_domains ["amazon.com"] so results are Amazon pages. Prefer well-known, widely
   sold, neutral-looking items. Avoid: health/medical claims, anything for kids' safety,
   adult items, anything restricted or brand-controversial. Electronics are allowed ONLY for boards
   6-8 (lamps, LED strips, night lights, smart plugs/bulbs, cable and desk organizers). No phones,
   chargers with safety claims, batteries, heaters, car or mobile accessories, or anything that
   needs a compatibility promise. For smart gadgets state only what the listing says (e.g. app or
   voice-assistant support named in the title); never promise compatibility beyond that.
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
   - text: starts with "#ad " (required on every affiliate pin; never move it to the end or
     among the hashtags), then 2 short factual sentences, then "Image is an AI-generated
     illustration for inspiration; the product's color and look may differ, so check the
     product page.", then 3-4 hashtags. Description must match what the link page sells.
     Do not add the long Amazon Associate sentence to pins (owner's choice 2026-12-04); it
     stays in the profile bio.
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
  downloaded or re-hosted Amazon images. Disclosure is never dropped: every affiliate pin
  starts with "#ad", and the profile bio keeps "As an Amazon Associate I earn from qualifying
  purchases."
- If a tool fails twice, stop and report. Do not retry endlessly or work around blocks.

## Gemini pipeline (PRIMARY image source, verified working 2026-12-03)
Runs only on the owner's laptop through Claude in Chrome (Chrome profile admin.msglobal, Gemini
signed in as "MS Global", Metricool signed in). Owner approved downloading the Gemini image files.
0. Owner's browser choice (2026-12-04): for this task use the second Chrome browser, "Browser 2",
   deviceId 236e807c-2b86-4be9-a679-f47add13543b. If several are connected, call select_browser with
   this deviceId; do not ask again. If this deviceId is not in the list, do not choose another one:
   use the fallback or stop and report.
1. Check `list_connected_browsers`. If no browser is connected, or Gemini/Metricool asks for a login,
   a captcha or says the image limit is reached, use the Canva pipeline instead (fallback).
2. Open a NEW Chrome tab (tabs_context_mcp with createIfEmpty, then navigate). Go to
   https://gemini.google.com/app, click the message box, type the image prompt, press Enter.
   Prompt template: "Create an image: realistic bright lifestyle photo, vertical 2:3 portrait, of
   <product type with real color, number of tiers/shelves/pieces, size from the listing> in <small
   room setting>, soft natural light, clean minimal decor. No text, no logos, no people, no brand
   names." Wait until the image shows (about 15-30 s).
3. Save the image under a SET file name (do not use Gemini's download button and do not open
   chrome://downloads). Name: Gemini_Generated_Image_pin_<YYYYMMDD>_<ASIN>.png
   Run this JS in the Gemini tab (javascript_tool), with the real name in place of NAME:
   `const img=[...document.querySelectorAll('img')].filter(i=>i.alt.includes('AI generated')).pop();const b=await fetch(img.src).then(r=>r.blob()).catch(async()=>{const c=document.createElement('canvas');c.width=img.naturalWidth;c.height=img.naturalHeight;c.getContext('2d').drawImage(img,0,0);return await new Promise(r=>c.toBlob(r,'image/png'))});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='NAME';a.textContent='SAVE PIN IMAGE';a.style.cssText='position:fixed;left:10px;top:200px;width:200px;height:60px;z-index:2147483647;background:#fff;color:#000;display:flex;align-items:center;justify-content:center';document.documentElement.appendChild(a);b.size`
   Then take a screenshot and click the "SAVE PIN IMAGE" box ONCE with the computer tool (use a real
   click; a download started only by script is not confirmed to work).
4. Wait about 30 s, then device_stage_files with ONLY that one file (C:\Users\owner\Downloads\NAME).
   If it says the file does not exist, wait about 60 s more and try the same name one more time.
   If it is still missing, stop and report. NEVER list or open the Downloads folder or any other file.
   It lands in /mnt/user-data/uploads/Downloads/NAME. Must be under 3.8 MB, else regenerate once.
5. Open https://app.metricool.com/planner/calendar?blogId=8533982&userId=6744656 in the tab. Click
   "Create post" (top right). Click the image icon at the bottom left of the text box, then run this
   JS once (javascript_tool) so the file picker does not open:
   `const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){document.body.appendChild(this);return;}return o.apply(this,arguments)}`
   Then click "Add image" in the menu. Use find "Click to select or drag your file here" to get the
   file-input ref, then file_upload (origin https://app.metricool.com, the staged path, that ref).
   Wait 3 s: the thumbnail shows in the box.
6. Click the text box, type "Placeholder", open the arrow next to "Schedule", choose "Save as
   draft", then click "Save as draft". The toast says "Post successfully created".
7. getScheduledPosts (brand 8533982, a range that includes today) and find the post with text
   "Placeholder". Its media URL is the hosted image. updateScheduledPost with the full pin: real
   text, pinterestData (board name, pinTitle, pinLink, isAiGenerated true), mediaAltText, draft
   false, publicationDate on the next posting day at 19:00 Asia/Calcutta.
8. Log it in pins/log.csv, commit, push.
If any browser step fails twice, delete nothing, report what failed, and leave a Metricool draft
if one exists. Do not touch any other post.

## Image source note (2026-12-03)
- Fallback is Canva (works from the cloud). Never use Amazon's own product images.

## Pinterest-native pipeline (PRIMARY since 2026-12-08, verified end to end)
Use this instead of Metricool. The Pinterest business account can schedule pins itself, so nothing
needs the laptop awake once a pin is scheduled.
1. Image: Gemini tab (gemini.google.com, signed in as MS Global). Prompt: "Create an image: realistic bright
   lifestyle photo, vertical 2:3 portrait, of <product in a small room>. No text, no logos, no people,
   no brand names." One prompt at a time, wait 30-40 s. Never type while a generation is running.
   Gemini has a daily image limit (hit 2026-12-08 after about 22 images; reset shown in the input box).
2. Save: draw the Gemini <img> on a canvas, toBlob('image/jpeg',0.88), anchor with
   download="pin_<date>_<ASIN>.jpg", one real click saves to C:\\Users\\owner\\Downloads. Check each image
   visually with a contact sheet BEFORE naming it (filename order can be wrong).
3. Stage with device_stage_files, then file_upload to the hidden "File Upload" input on
   https://in.pinterest.com/pin-creation-tool/ (several files per call, up to 3.8 MB total = drafts).
4. For each draft (sidebar order is not upload order, identify it by its thumbnail): Title, Description
   ("#ad <two facts from the listing>. AI-generated illustration. As an Amazon Associate I earn from
   qualifying purchases."), Link (https://www.amazon.com/dp/<ASIN>?tag=msglobal07-20), Board, turn on
   "Mark as AI-Modified".
   Board field: type a UNIQUE phrase and press Tab, Tab, Return. Use "Kitchen Organization" (NOT "Kitchen":
   it picks the old board "Kitchen Gadgets and Tools"), "Bedroom", "Closet", "Studio Apartment", "Small Space",
   "Lighting", "Desk & Cable", "Smart Home". ALWAYS zoom and check the board name before publishing.
5. Publish now, or turn on "Publish at a later date": pick the date in the calendar (Dec 9 to 12 etc.),
   pick the time by clicking the time field and then the option (30-minute list), click Schedule, then
   confirm in the dialog. A scheduled pin cannot be changed afterwards (title and tags still can).
6. Times used (IST, about US evening/day): 06:00, 08:00, 12:00, 21:00, 23:00. Max 5 a day.
7. Rules still apply: affiliate link format above, electronics only on boards 6 to 8, only state what the
   listing says (no smart-home compatibility claims), no two pins in a row on the same board, never touch
   pins the agent did not create. Log every pin in pins/log.csv.
