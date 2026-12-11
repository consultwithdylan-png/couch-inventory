// Shopify product URLs ended in a couch emoji (…-sectional-%F0%9F%9B%8B%EF%B8%8F).
// The new pages use the same address without the emoji. This sends the old address
// to the new one with a permanent (301) redirect so Google keeps the ranking.
export async function onRequest({ params, request, next }) {
  let slug = String(params.slug || "");
  try { slug = decodeURIComponent(slug); } catch (e) {}
  const clean = slug.toLowerCase().replace(/[^a-z0-9.-]/g, "").replace(/-+$/, "");
  if (clean && clean !== slug) {
    const url = new URL(request.url);
    url.pathname = "/products/" + clean;
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
