// Shopify product URLs ended in a couch emoji (…-sectional-%F0%9F%9B%8B%EF%B8%8F).
// The new pages use the same address without the emoji. This sends the old address
// to the new one with a permanent (301) redirect so Google keeps the ranking.
//
// /products/* is handled by this Function, so _redirects rules for these paths
// never run. Couches Lacey no longer has in stock are listed here and sent to
// the brand-new collection (the same 301s are also in _redirects).
const OUT_OF_STOCK = new Set([
  "libby-6pc-sectional-laf-chaise-charcoal",
  "zack-double-chaise-sectional-black",
  "percy-chocolate-sofa-and-loveseat",
  "copy-percy-chocolate-sofa-and-loveseat",
  "marcus-reclining-sofa-loveseat-and-chair",
  "kama-brown-big-fluffy-sectional",
  "javis-dark-grey-corner-sectional",
  "melon-navy-sectional",
  "max-reclining-sofa-loveseat-and-chair-trend-fluffy-black-corduroy-fabric",
  "libby-6pc-modular-sectional-with-reversible-chaise-very-light-grey",
  "libby-option-6-light-gray",
  "copy-christina-sectional-black",
  "brand-new-large-galactic-charcoal-double-chaise-sectional",
  "desmond-sectional-black",
  "max-reclining-sofa-loveseat-and-chair-trend-fluffy-grey-corduroy-fabric",
  "christina-sectional-black",
  "libby-option-1-black",
  "libby-option-2-black",
  "libby-option-5-black",
  "libby-option-6-black",
  "libby-option-7-black",
  "libby-option-8-black",
  "libby-option-9-black",
]);

export async function onRequest({ params, request, next }) {
  let slug = String(params.slug || "");
  try { slug = decodeURIComponent(slug); } catch (e) {}
  const clean = slug.toLowerCase().replace(/[^a-z0-9.-]/g, "").replace(/-+$/, "");
  if (OUT_OF_STOCK.has(clean)) {
    const url = new URL(request.url);
    url.pathname = "/collections/all";
    url.search = "";
    return Response.redirect(url.toString(), 301);
  }
  if (clean && clean !== slug) {
    const url = new URL(request.url);
    url.pathname = "/products/" + clean;
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
