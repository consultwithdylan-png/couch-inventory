# Couch Drops public website: instructions for AI assistants (ChatGPT/Codex, Claude, anyone)

> **Big picture:** Dylan's HQ repo `consultwithdylan-png/dylan-hq` (private) has the cross-project handoff, registry and context. Read its `handoff.md` first if you can reach it, and update it when you finish.

The public inventory website for **Dylan's Couch Drops**, a couch reselling business in Columbus, GA / Phenix City / Fort Benning. Customers browse available couches, open a couch to see photos, video and details, read reviews, and book a warehouse visit. Dylan isn't a developer and edits from his phone, so keep explanations plain and short.

- Live: https://couch-inventory.pages.dev. Becoming **https://dylanscouchdrops.com** (moving off Shopify, Dec 2026; see "dylanscouchdrops.com" below).
- Hosting: Cloudflare Pages, **free plan**. **Merging to `main` deploys within about a minute.** Work on a branch and open a PR. Cloudflare also builds a preview link for each branch, so check that before merging.
- **This repo is public.** Never commit secrets, PINs, tokens, API keys or private business numbers.

## Start here
- The shared notebook of what's in progress, what's next and recent changes is `STATUS.md` in the **couch-drops-fast** repo. Read it first. When you change this site, add a line to its Recent changes. If you can't reach that repo, put the line in your PR description so it can be copied over.

## Files
- **Pages are generated.** Edit `src/`, run `python3 tools/build.py`, commit the source and the output together. Never hand-edit the generated `index.html`, `pages/`, `products/`, `collections/`, `policies/` or `sitemap.xml`; the next build overwrites them. The build is plain Python with no packages; Cloudflare just serves the committed files (no build step there).
  - `src/site.json`: phone, email, address, links, nav, GTM id, form ids. Change contact info here once.
  - `src/pages/*.html`: one file per page. The first line is a `<!--meta {...}-->` block with the URL, title and Google description.
  - `src/parts/*.html`: reusable blocks, dropped in with `{{removal}}`, `{{form}}`.
  - `src/home.js`: live inventory + reviews script for the homepage.
  - `src/towns.json` + `src/town-template.html`: the free couch removal town pages (`/pages/free-couch-removal-<slug>`). Add a town by adding one entry (slug, town, state, tag, region: columbus|corridor|atlanta, blurb, nearby). It's linked automatically in the Areas block.
  - `src/products.json`: the brand-new pre-order couches (imported from Shopify). Photos in `img/products/`.
- `site.css`: shared styles. Same look as Couch Flipping Academy (`cfa-workshop/styles.css`): dark navy, electric blue, Bebas Neue headings, Barlow Condensed labels, Inter body.
- `_redirects`: permanent redirects from old Shopify addresses. `functions/products/[slug].js` sends the old emoji product URLs to the new ones.
- `functions/api/reviews.js`: a Cloudflare Pages Function at `/api/reviews`. It forwards to the admin app's `/public/reviews` (positive Facebook reviews).
- `app/index.html`: a shortcut page that sends Dylan to his admin app (https://couch-drops.consultwithdylan.workers.dev). It's what's saved on his home screen.
- `logo-web.png`: the logo.

## Where the data comes from
- **Inventory:** `CSV_URL` = `https://couch-drops.consultwithdylan.workers.dev/public/live.csv`. That's the admin app (repo `couch-drops-fast`), which is the source of truth. The columns are Timestamp, Couch Title, Things to note, Price ($), Photos, Video (optional), Status, Dimensions, Listing ID. The site reads columns by header name and shows an on-page error if a required column is missing. It refreshes every 60 seconds and hides sold couches.
- **Photos:** in `driveImageUrl(id)`, an ID shaped like a UUID loads from the admin app (`/img/<id>?w=1000`). Older IDs are Google Drive files, loaded from Drive thumbnails.
- **Videos:** a UUID ID plays from the admin app (`/video/<id>`, a `<video>` tag). An older Drive ID uses a Drive preview iframe.
- **Booking:** `BOOKING_URL` is Dylan's LeadConnector/GoHighLevel booking widget.

To change what data exists (new fields, prices, statuses), change the admin app (`couch-drops-fast`), not this site. The old Google Sheet and Apps Script are retired, so don't point anything back at them.

## dylanscouchdrops.com (SEO: read before changing URLs)
- The site took over dylanscouchdrops.com from Shopify. Google traffic comes mostly from the free removal pages, so **never rename or delete these URLs**: `/pages/free-furniture-removal-service-columbus`, `/pages/free-furniture-removal-service-atlanta`, `/pages/freecouchremoval`, `/products/<slug>`, `/collections/all`. If a page has to go, add a 301 in `_redirects`.
- The removal request form is our own form (`src/parts/form.html`, styles at the end of `site.css`). It posts to the admin app's `/public/pickup` (repo `couch-drops-fast`), which saves the request (Pickups page in the app), alerts Dylan, and forwards it to GHL through an Inbound Webhook workflow. Photos are shrunk in the browser first. After submit it goes to `/pages/furnitureremovalsubmissionthankyoupage` and pushes GTM event `pickup_request_submitted`; keep that page. The old GHL form id is still `removal_form_id` in `src/site.json` (unused) in case it's needed back.
- No online checkout. Pre-order couches use "Text Dylan to reserve" / Call buttons.
- Google Tag Manager `GTM-M8934FG6` (same container as Shopify) is on every page.

## Ground rules
- No npm packages and no build step on Cloudflare. Use the Python build above.
- Check it on a phone-width screen. Most visitors are on phones.
- Don't change Dylan's wording (headlines, delivery and pickup info, church rebate) unless he asks.
