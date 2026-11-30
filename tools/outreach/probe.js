// probe.js — run INSIDE a business's website (javascript_tool in Claude in Chrome / built-in browser) after it has loaded.
// Returns an object (NOT a string — the browser tool truncates long strings at ~1000 chars, so keep each field short): {score, reasons, name, tagline, about, services[], phone, email, address, city, state, hours{}, photos[], social{}, url, title, category}
// score: 0 = modern, 100 = painful. Pitch anything >= 35.
(() => {
  const D = document, low = (D.documentElement.outerHTML || "").toLowerCase();
  const text = (D.body && D.body.innerText) ? D.body.innerText.replace(/\s+/g, " ") : "";
  const reasons = []; let pts = 0; const add = (p, w) => { pts += p; reasons.push(w); };
  // ---- score ----
  if (location.protocol !== "https:") add(18, "no HTTPS");
  const vp = D.querySelector('meta[name="viewport"]');
  if (!vp) add(22, "not mobile-responsive (no viewport meta)");
  else if (!/@media|max-width|min-width/.test(low) && !/wix|squarespace|shopify/.test(low)) add(6, "no responsive CSS");
  const yrs = [...low.matchAll(/(?:©|&copy;|copyright)\D{0,14}((?:19|20)\d\d)/g)].map(m => +m[1]);
  if (yrs.length && Math.max(...yrs) <= 2022) add(Math.min(20, (2026 - Math.max(...yrs)) * 3), "copyright says " + Math.max(...yrs));
  const gen = (D.querySelector('meta[name="generator"]') || {}).content || "";
  const builders = [["wix.com", "Wix template"], ["weebly", "Weebly"], ["godaddy", "GoDaddy builder"], ["websitebuilder", "GoDaddy Website Builder"], ["homestead", "Homestead"], ["yola", "Yola"], ["webs.com", "Webs.com"], ["thryv", "Thryv page"], ["yp.com", "Yellow Pages page"], ["blogspot", "Blogspot"], ["tripod", "Tripod"], ["site123", "Site123"], ["jimdo", "Jimdo"], ["frontpage", "FrontPage"], ["dreamweaver", "Dreamweaver"], ["microsoft word", "Word export"], ["vistaprint", "Vistaprint builder"], ["web.com", "Web.com builder"]];
  for (const [s, w] of builders) if (low.includes(s) || gen.toLowerCase().includes(s) || location.host.includes(s)) { add(10, w); break; }
  const old = [[/<frameset|<frame /, "frames"], [/\.swf|shockwave/, "Flash"], [/<marquee/, "marquee"], [/<font /, "<font> tags"], [/<center>/, "<center> tags"], [/bgcolor=/, "bgcolor"], [/<table[^>]*width=["']?(100%|[789]\d\d)/, "table layout"], [/comic sans/, "Comic Sans"], [/under construction|coming soon/, "'under construction'"], [/hit counter|visitor counter/, "hit counter"], [/best viewed/, "'best viewed in'"], [/document\.write\(/, "document.write"]];
  for (const [re, w] of old) if (re.test(low)) add(9, w);
  const imgs = [...D.images];
  if (imgs.length === 0) add(8, "no images");
  const words = text.split(" ").filter(Boolean).length;
  if (words < 60) add(12, "almost no content (" + words + " words)");
  if (/jquery[\/-]1\./.test(low)) add(6, "jQuery 1.x");
  if (!D.doctype) add(8, "no doctype (quirks mode)");
  else if (D.compatMode === "BackCompat") add(6, "quirks mode");
  const fonts = getComputedStyle(D.body).fontFamily.toLowerCase();
  if (/times|arial|verdana|tahoma|georgia/.test(fonts) && !/woff|fonts\.googleapis|typekit/.test(low)) add(5, "default system fonts");
  if (!/facebook\.com\/|instagram\.com\//.test(low)) add(3, "no social links");
  const hiddenOverflow = D.documentElement.scrollWidth > innerWidth + 40; if (hiddenOverflow && innerWidth < 500) add(6, "overflows on mobile");
  // design-era signals
  const els = [...D.querySelectorAll("body *")].slice(0, 400);
  const modernLayout = els.some(e => /flex|grid/.test(getComputedStyle(e).display));
  if (!modernLayout) add(12, "pre-flexbox layout");
  const bigImg = imgs.some(im => (im.naturalWidth || im.width) >= 900) || els.some(e => e.getBoundingClientRect().width >= 900 && /url\(/.test(getComputedStyle(e).backgroundImage));
  if (!bigImg) add(6, "no hero photo");
  const hs = [...D.querySelectorAll("h1,h2")].map(h => parseFloat(getComputedStyle(h).fontSize) || 0);
  if (hs.length && Math.max(...hs) < 26) add(5, "tiny headings");
  if (imgs.some(im => /screen[\s_+-]?shot/i.test(im.src))) add(4, "screenshots used as images");
  if (!/transition|animation|transform/.test(low)) add(4, "no CSS motion at all");
  const score = Math.max(0, Math.min(100, pts));
  // ---- content ----
  const skip = /logo|icon|sprite|badge|button|arrow|spacer|pixel|facebook|instagram|yelp|google|payment|visa|mastercard|paypal|blank|\.gif$|\.svg$|1x1|tracking|avatar|placeholder|loading|data:/i;
  const photos = [];
  const og = (D.querySelector('meta[property="og:image"]') || {}).content; if (og && !skip.test(og)) photos.push(new URL(og, location.href).href);
  for (const im of imgs) { const s = im.currentSrc || im.src; if (!s || skip.test(s) || skip.test(im.alt || "")) continue; if ((im.naturalWidth || im.width) < 320 || (im.naturalHeight || im.height) < 200) continue; if (!photos.includes(s)) photos.push(s); }
  for (const el of D.querySelectorAll("*")) { if (photos.length > 20) break; const bg = getComputedStyle(el).backgroundImage; const m = bg && bg.match(/url\(["']?([^"')]+)/); if (m && !skip.test(m[1]) && el.getBoundingClientRect().width > 400) { const u = new URL(m[1], location.href).href; if (!photos.includes(u)) photos.push(u); } }
  const NAV = new Set(["home", "about", "about us", "contact", "contact us", "services", "gallery", "menu", "reviews", "testimonials", "faq", "blog", "login", "privacy policy", "terms", "sitemap", "more", "read more", "learn more"]);
  const heads = [...D.querySelectorAll("h1,h2,h3,h4")].map(h => [h.tagName.toLowerCase(), h.innerText.replace(/\s+/g, " ").trim()]).filter(([, t]) => t && t.length < 120);
  let name = "", phone = "", address = "", city = "", state = "", hours = {};
  for (const s of D.querySelectorAll('script[type="application/ld+json"]')) { try { const j = JSON.parse(s.textContent); const nodes = [].concat(...(Array.isArray(j) ? j : [j]).map(x => x["@graph"] || [x])); for (const n of nodes) { if (!n || typeof n !== "object") continue; if (n.name && !name && /Business|Organization|Store|Restaurant|Service|Dentist|Salon|Shop|Company/.test(String(n["@type"]))) name = n.name; if (n.telephone && !phone) phone = n.telephone; const a = n.address; if (a && typeof a === "object" && !address) { address = [a.streetAddress, a.addressLocality, a.addressRegion, a.postalCode].filter(Boolean).join(", "); city = a.addressLocality || ""; state = a.addressRegion || ""; } } } catch (e) {} }
  const title = D.title || "";
  if (!name) { const nm = title.split(/\s[|\-–—:]\s|\s\|\s/)[0].trim(); const h1 = (heads.find(([t, x]) => t === "h1" && x.length > 2 && x.length < 60) || [])[1]; name = (nm.length > 2 && nm.length < 60) ? nm : (h1 || title.slice(0, 60)); }
  const tagline = (heads.find(([t, x]) => (t === "h1" || t === "h2") && x.length > 8 && x.length < 90 && x.toLowerCase() !== name.toLowerCase() && !NAV.has(x.toLowerCase()) && !/welcome to|copyright/i.test(x)) || [])[1] || ((D.querySelector('meta[name="description"]') || {}).content || "").slice(0, 120);
  const paras = [...D.querySelectorAll("p,li,td,blockquote,div")].map(e => (e.children.length > 2 ? "" : e.innerText.replace(/\s+/g, " ").trim())).filter(t => t.length > 60 && t.length < 900 && !/cookie|privacy|copyright|all rights reserved|javascript/i.test(t));
  paras.sort((a, b) => b.length - a.length);
  const about = [...new Set(paras)].slice(0, 2).join(" ").slice(0, 900);
  const lists = [...D.querySelectorAll("ul,ol")].map(l => [...l.querySelectorAll(":scope > li")].map(i => i.innerText.replace(/\s+/g, " ").trim()).filter(i => i.length >= 3 && i.length <= 60 && !NAV.has(i.toLowerCase()) && !/\d{3}[-.) ]\d{3}/.test(i))).filter(l => l.length >= 3 && l.length <= 20);
  let svc = lists.length ? lists.reduce((a, b) => (b.length > a.length ? b : a)) : heads.filter(([t, x]) => (t === "h3" || t === "h4") && x.length >= 3 && x.length <= 50 && !NAV.has(x.toLowerCase())).map(([, x]) => x);
  const seen = new Set(); const services = [];
  for (const s of svc) { const k = s.toLowerCase().replace(/[.:]+$/, ""); if (seen.has(k) || /copyright|click|read more|learn more|call|email|^home$/.test(k)) continue; seen.add(k); services.push({ name: s.replace(/[.:]+$/, ""), desc: "" }); }
  const pm = text.match(/(?:\+?1[\s.-]?)?\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-]?(\d{4})\b/); if (pm && !phone) phone = `(${pm[1]}) ${pm[2]}-${pm[3]}`;
  const em = text.match(/[\w.+-]+@[\w-]+\.[\w.-]+/); const email = em ? em[0].replace(/\.$/, "") : "";
  const am = text.match(/\b(\d{1,6}\s+[A-Z][\w.'-]*(?:\s+[A-Z][\w.'-]*){0,4}\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Way|Pike|Highway|Hwy|Route|Rt|Court|Ct|Place|Pl|Terrace|Ter|Parkway|Pkwy|Circle|Cir|Trail|Trl)\.?(?:,?\s+(?:Suite|Ste|Unit|#)\s*\w+)?)[,\s]+([A-Z][\w .'-]+?),?\s+([A-Z]{2})\s+(\d{5})/i);
  if (am && !address) { address = `${am[1]}, ${am[2].trim()}, ${am[3].toUpperCase()} ${am[4]}`; city = am[2].trim(); state = am[3].toUpperCase(); }
  const DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"], AB = { mon: "monday", tue: "tuesday", wed: "wednesday", thu: "thursday", fri: "friday", sat: "saturday", sun: "sunday" };
  const t2 = text.replace(/[–—]/g, "-"); const TIME = "(closed|\\d{1,2}(?::\\d{2})?\\s*(?:am|pm|a\\.m\\.|p\\.m\\.)?\\s*(?:-|to)\\s*\\d{1,2}(?::\\d{2})?\\s*(?:am|pm|a\\.m\\.|p\\.m\\.))";
  for (const m of t2.matchAll(new RegExp("\\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\\.?\\s*(?:-|to|through|thru)\\s*(mon|tue|wed|thu|fri|sat|sun)[a-z]*\\.?\\s*:?\\s*" + TIME, "gi"))) { const i = DAYS.indexOf(AB[m[1].toLowerCase().slice(0, 3)]), j = DAYS.indexOf(AB[m[2].toLowerCase().slice(0, 3)]); const span = i <= j ? DAYS.slice(i, j + 1) : DAYS.slice(i).concat(DAYS.slice(0, j + 1)); for (const d of span) if (!hours[d]) hours[d] = m[3].trim(); }
  for (const m of t2.matchAll(new RegExp("\\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\\.?\\s*:?\\s*" + TIME, "gi"))) { const d = AB[m[1].toLowerCase().slice(0, 3)]; if (!hours[d]) hours[d] = m[2].trim(); }
  const social = {}; for (const a of D.querySelectorAll("a[href]")) for (const k of ["facebook", "instagram", "yelp", "tiktok", "youtube"]) if (a.href.includes(k + ".com") && !social[k] && !/share|sharer/.test(a.href)) social[k] = a.href;
  const strip = u => u.split("?")[0].split("#")[0];
  return ({ score, reasons: reasons.length ? reasons : ["looks modern"], url: location.href, title, name, tagline, about, services: services.slice(0, 12), phone, email, address, city, state, hours, photos: [...new Set(photos.map(strip))].slice(0, 12), social, category: "", meta_description: ((D.querySelector('meta[name="description"]') || {}).content || "").slice(0, 300) });
})()
