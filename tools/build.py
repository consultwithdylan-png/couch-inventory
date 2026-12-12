#!/usr/bin/env python3
"""Builds the static pages of dylanscouchdrops.com.

Edit the sources, then run:  python3 tools/build.py   and commit everything.
  src/site.json        phone, email, links, nav (used on every page)
  src/pages/*.html     one file per page. First line is a <!--meta {...}--> block
  src/products.json    the brand-new / pre-order couches (one product page each)
  src/archived_products.json  couches taken off the site; not loaded, never published
Never hand-edit the generated .html files in the repo root, pages/, products/,
collections/ or policies/; the next build overwrites them.
"""
import json, html, re, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
S = json.loads((SRC / "site.json").read_text())
PRODUCTS = json.loads((SRC / "products.json").read_text())  # do not load src/archived_products.json
TOWNS = json.loads((SRC / "towns.json").read_text())  # free couch removal town pages (src/town-template.html)
DOMAIN = S["domain"]
esc = html.escape
written = []


def money(v):
    return f"${v:,.0f}" if float(v).is_integer() else f"${v:,.2f}"


def page(path, title, desc, body, *, jsonld=None, canonical=None, noindex=False, og_image="/logo-360.png", scripts=""):
    url = DOMAIN + (path if path != "/" else "/")
    canonical = canonical or url
    ld = ""
    for block in (jsonld or []):
        ld += '<script type="application/ld+json">' + json.dumps(block, ensure_ascii=False) + "</script>\n"
    nav = "".join(f'<a href="{href}">{esc(label)}</a>' for label, href in S["nav"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{DOMAIN}{og_image}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#040a1f">
<link rel="icon" href="/logo-360.png">
<link rel="apple-touch-icon" href="/logo-360.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow+Condensed:wght@600&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{ld}<!-- Google Tag Manager (same container as the old Shopify site) -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{S["gtm"]}');</script>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={S["gtm"]}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<div class="bar"><a href="/pages/free-furniture-removal-service-columbus">Free couch removal in Georgia · Request a pickup</a></div>
<nav class="nav"><div class="wrap">
  <a class="brand" href="/"><img src="/logo-360.png" alt="" width="46" height="46">Dylan's Couch Drops</a>
  <button class="menu-btn" type="button" aria-expanded="false" onclick="var l=document.getElementById('navLinks');l.classList.toggle('open');this.setAttribute('aria-expanded',l.classList.contains('open'))">Menu</button>
  <div class="links" id="navLinks">{nav}<a class="cta" href="tel:{S['phone_e164']}">Call {S['phone']}</a></div>
</div></nav>
{body}
<footer><div class="wrap">
  <div class="cols">
    <div>
      <h4>Dylan's Couch Drops</h4>
      <p>Quality couches without the outrageous price tag, plus free couch removal across Columbus, GA, Phenix City, Fort Benning and the Chattahoochee Valley.</p>
      <p>{esc(S['legal_name'])}<br>{esc(S['address'])}</p>
    </div>
    <div>
      <h4>Shop</h4>
      <a href="/#inventory">Current inventory</a>
      <a href="/collections/all">Brand-new pre-orders</a>
      <a href="/pages/join-the-facebook-group">Facebook group (first dibs)</a>
      <a href="/pages/schedule-a-showing">Book a warehouse visit</a>
    </div>
    <div>
      <h4>Help</h4>
      <a href="/pages/free-furniture-removal-service-columbus">Free couch removal: Columbus</a>
      <a href="/pages/free-couch-removal-phenix-city-al">Free couch removal: Phenix City</a>
      <a href="/pages/free-couch-removal-fort-benning">Free couch removal: Fort Benning</a>
      <a href="/pages/free-couch-removal-smiths-station-al">Free couch removal: Smiths Station</a>
      <a href="/pages/free-furniture-removal-service-atlanta">Free couch removal: Atlanta</a>
      <a href="/pages/how-to-get-rid-of-a-couch-columbus-ga">How to get rid of a couch</a>
      <a href="/pages/frequently-asked-questions">FAQ</a>
      <a href="/pages/contact">Contact</a>
      <a href="tel:{S['phone_e164']}">{S['phone']}</a>
      <a href="mailto:{S['email']}">{S['email']}</a>
    </div>
  </div>
  <div class="bottom">© {datetime.date.today().year} {esc(S['legal_name'])} · <a style="display:inline" href="/policies/refund-policy">Refund policy</a> · <a style="display:inline" href="/policies/privacy-policy">Privacy</a> · <a style="display:inline" href="/policies/terms-of-service">Terms</a></div>
</div></footer>
<div class="mbar"><a class="btn sm" href="tel:{S['phone_e164']}">Call</a><a class="btn sm" href="sms:{S['phone_e164']}">Text</a><a class="btn sm ghost" href="/pages/free-furniture-removal-service-columbus">Free removal</a></div>
{scripts}
</body>
</html>
"""


def write(path, content):
    # /pages/contact -> pages/contact.html ; / -> index.html (Cloudflare Pages serves both without .html)
    rel = "index.html" if path == "/" else path.strip("/") + ".html"
    f = ROOT / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)
    written.append(path)


def fill(text):
    text = text.replace("{{featured_cards}}", FEATURED)
    for _ in range(2):  # parts can include other parts
        for part in (SRC / "parts").glob("*.html"):  # {{removal}}, {{form}}, {{qualify}}, {{areas}} ... reusable blocks in src/parts/
            text = text.replace("{{" + part.stem + "}}", part.read_text())
    text = text.replace("{{form}}", (SRC / "parts" / "form.html").read_text())
    for region in ("columbus", "corridor", "atlanta"):
        links = "".join(f'<a class="btn sm ghost" href="/pages/free-couch-removal-{t['slug']}">{t['town']}</a>' for t in TOWNS if t["region"] == region)
        text = text.replace("{{town_links_" + region + "}}", links)
    for k, v in S.items():
        if isinstance(v, str):
            text = text.replace("{{" + k + "}}", v)
    return text


LOCAL_BUSINESS = {
    "@context": "https://schema.org", "@type": "FurnitureStore", "name": "Dylan's Couch Drops",
    "url": DOMAIN + "/", "telephone": S["phone_e164"], "email": S["email"], "image": DOMAIN + "/logo-360.png",
    "address": {"@type": "PostalAddress", "streetAddress": S["street"], "addressLocality": S["city"],
                "addressRegion": S["region"], "postalCode": S["zip"], "addressCountry": "US"},
    "areaServed": ["Columbus, GA", "Phenix City, AL", "Fort Benning, GA", "Smiths Station, AL", "LaGrange, GA", "Newnan, GA", "Atlanta, GA"],
    "sameAs": [S["facebook_group"]],
}

# ---------- products ----------
def card(p):
    badge = '<span class="badge available">Brand new · pre-order</span>' if p["available"] else '<span class="badge out">Sold out</span>'
    lines = [l for l in p["description"].split("\n") if l.strip() and l.strip().lower() != p["title"].lower()]
    first = lines[0] if lines else "Brand new. Text or call Dylan to reserve."
    return f"""<a class="card" href="/products/{p['slug']}">
  <div class="thumb"><img src="{p['images'][0]}" loading="lazy" alt="{esc(p['title'])}">{badge}<span class="price-tag">{money(p['price'])}</span></div>
  <div class="body"><h3>{esc(p['title'])}</h3><p>{esc(first)}</p><div class="meta-row"><span>{len(p['images'])} photo{'s' if len(p['images'])!=1 else ''}</span><span>View details →</span></div></div>
</a>"""


avail = [p for p in PRODUCTS if p["available"]] + [p for p in PRODUCTS if not p["available"]]
FEATURED = "\n".join(card(p) for p in PRODUCTS if p["available"])  # {{featured_cards}}: every available pre-order couch, top of homepage

# ---------- content pages ----------
for f in sorted((SRC / "pages").glob("*.html")):
    raw = f.read_text()
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", raw, re.S)
    meta = json.loads(m.group(1))
    body = fill(raw[m.end():])
    extra = []
    if meta.get("jsonld") == "business":
        extra.append(LOCAL_BUSINESS)
    if meta.get("jsonld") == "removal":
        extra.append({"@context": "https://schema.org", "@type": "Service", "serviceType": "Free couch removal and furniture donation pickup",
                      "provider": LOCAL_BUSINESS, "areaServed": meta.get("area", "Columbus, GA"), "url": DOMAIN + meta["path"]})
    if meta.get("faq"):
        qs = re.findall(r"<details><summary>(.*?)</summary><div>(.*?)</div></details>", body, re.S)
        extra.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": html.unescape(re.sub("<.*?>", "", q)),
             "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<.*?>", " ", a)).strip()}} for q, a in qs]})
    scripts = ""
    if meta.get("script"):
        scripts = "<script>\n" + fill((SRC / meta["script"]).read_text()) + "\n</script>"
    write(meta["path"], page(meta["path"], meta["title"], meta["desc"], body, jsonld=extra,
                             canonical=(DOMAIN + meta["canonical"]) if meta.get("canonical") else None,
                             noindex=meta.get("noindex", False), scripts=scripts))


coll_body = f"""<header class="hero"><div class="wrap center">
  <div class="kicker">★ Brand new · Pre-order ★</div>
  <h1>Brand-New <span class="grad">Couches &amp; Sectionals</span></h1>
  <p class="sub" style="margin:0 auto">Brand-new pre-order pieces at prices the big stores can't touch. Text or call Dylan to reserve yours. Looking for gently used? <a href="/#inventory">See what's in stock now</a>.</p>
</div></header>
<section class="slide"><div class="wrap">
  <div class="cards">{''.join(card(p) for p in avail)}</div>
</div></section>"""
write("/collections/all", page("/collections/all", "Brand-New Couches & Sectionals (Pre-Order) | Dylan's Couch Drops",
      "Brand-new sectionals, sofa sets and recliners on pre-order in Columbus, GA and Phenix City, AL. Text or call Dylan to reserve.", coll_body,
      jsonld=[{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
          {"@type": "ListItem", "position": i + 1, "url": f"{DOMAIN}/products/{p['slug']}"} for i, p in enumerate(avail)]}]))

for p in PRODUCTS:
    imgs = "".join(f'<img src="{src}" alt="{esc(p["title"])} photo {i+1}"{" loading=lazy" if i else ""}>' for i, src in enumerate(p["images"]))
    thumbs = "".join(f'<img src="{src}" alt="" data-i="{i}" class="{"on" if i==0 else ""}">' for i, src in enumerate(p["images"])) if len(p["images"]) > 1 else ""
    sms = f"sms:{S['phone_e164']}?&body=" + re.sub(r"\s", "%20", esc(f"Hi Dylan! I'd like to reserve the {p['title']} ({money(p['price'])})."))
    status = ('<div class="boxtag">Brand new · pre-order</div>' if p["available"] else '<div class="boxtag" style="border-color:var(--red);color:var(--red)">Sold out</div>')
    buttons = (f'<a class="btn block" href="{sms}">Text Dylan to reserve</a><a class="btn block ghost" href="tel:{S["phone_e164"]}">Call {S["phone"]}</a>'
               if p["available"] else f'<a class="btn block" href="/collections/all">See couches still available</a>')
    body = f"""<section class="slide" style="padding-top:34px"><div class="wrap">
  <div class="crumbs"><a href="/">Home</a> / <a href="/collections/all">Brand-new couches</a></div>
  <div class="pdp">
    <div><div class="gallery" id="pg">{imgs}</div><div class="thumbs" id="pt">{thumbs}</div></div>
    <div>
      {status}
      <h1 style="font-size:clamp(36px,4.6vw,54px)">{esc(p['title'])}</h1>
      <div class="price">{money(p['price'])}</div>
      <div class="desc">{esc(p['description']) or 'Message Dylan for dimensions and details.'}</div>
      <div class="actions" style="flex-direction:column">{buttons}</div>
      <ul class="checks" style="margin-top:22px">
        <li>No online checkout. Text or call and Dylan will lock it in for you.</li>
        <li>Pickup in Phenix City, or delivery to Columbus, Phenix City, Smiths Station or Fort Benning.</li>
        <li>Want to see couches in person? <a href="/pages/schedule-a-showing">Book a warehouse visit</a>.</li>
      </ul>
    </div>
  </div>
</div></section>"""
    js = """<script>(function(){var g=document.getElementById('pg'),t=document.querySelectorAll('#pt img');t.forEach(function(im){im.onclick=function(){g.scrollTo({left:g.clientWidth*+im.dataset.i,behavior:'smooth'})}});g.addEventListener('scroll',function(){var i=Math.round(g.scrollLeft/g.clientWidth);t.forEach(function(x,j){x.classList.toggle('on',i===j)})})})();</script>"""
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["title"], "image": [DOMAIN + s for s in p["images"]],
          "description": p["description"] or p["title"], "brand": {"@type": "Brand", "name": "Dylan's Couch Drops"},
          "offers": {"@type": "Offer", "price": f"{p['price']:.2f}", "priceCurrency": "USD", "url": f"{DOMAIN}/products/{p['slug']}",
                     "availability": "https://schema.org/PreOrder" if p["available"] else "https://schema.org/OutOfStock",
                     "seller": {"@type": "Organization", "name": "Dylan's Couch Drops"}}}
    desc = (p["description"].replace("\n", " ")[:150] if p["description"] else p["title"])
    write(f"/products/{p['slug']}", page(f"/products/{p['slug']}", f"{p['title']} | Dylan's Couch Drops", desc, body,
          jsonld=[ld], og_image=p["images"][0], scripts=js))

# ---------- town pages ----------
TPL = (SRC / "town-template.html").read_text()
for t in TOWNS:
    body = TPL
    for k, v in t.items():
        body = body.replace("[[" + k + "]]", esc(v))
    body = fill(fill(body))
    path = f"/pages/free-couch-removal-{t['slug']}"
    place = f"{t['town']}, {t['state']}"
    ld = [{"@context": "https://schema.org", "@type": "Service", "serviceType": "Free couch removal and furniture donation pickup",
           "provider": LOCAL_BUSINESS, "areaServed": place, "url": DOMAIN + path}]
    write(path, page(path, f"Free Couch Removal in {place} | Dylan's Couch Drops",
          f"Free couch removal and furniture donation pickup in {place}. Gently used couches and sectionals picked up free, no distance fees. Request in 20 seconds.",
          body, jsonld=ld))

# ---------- sitemap ----------
today = datetime.date.today().isoformat()
urls = [u for u in written if not u.startswith("/pages/furnitureremovalsubmissionthankyoupage")]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{DOMAIN}{'' if u=='/' else u}{'/' if u=='/' else ''}</loc><lastmod>{today}</lastmod></url>\n" for u in sorted(urls)) + "</urlset>\n")
print(f"Built {len(written)} pages + sitemap.xml")
