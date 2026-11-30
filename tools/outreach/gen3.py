#!/usr/bin/env python3
"""gen3 -- rebuild a small-business website from ITS OWN content (extract.py output) in one of five modern design families.
usage: python3 gen3.py content.json outdir [--family bold|warm|fresh|sharp|editorial] [--photos p1.jpg,p2.jpg]
Importable: build(content, family=None, photos=None, preview=True) -> html string; family_for(content) -> family name."""
import json, re, sys, os, html, urllib.parse

PAYPAL = "https://www.paypal.com/ncp/payment/DQ8ZK6BDPR9L6"
DEREK_PHONE, DEREK_TEL = "(609) 277-6221", "+16092776221"
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

FAM_WORDS = {
    "bold": ["auto", "mechanic", "tire", "towing", "roof", "contractor", "construction", "electric", "plumb", "hvac", "heating", "cooling", "paving", "concrete", "garage", "welding", "fence", "moving", "junk", "demolition", "excavat", "masonry", "siding", "gutter", "body shop", "collision", "diesel", "truck", "tow", "handyman", "remodel", "builder", "carpent", "flooring", "painting", "painter", "pressure", "power wash"],
    "warm": ["pizza", "restaurant", "cafe", "coffee", "bakery", "deli", "diner", "grill", "bar", "tavern", "pub", "bistro", "catering", "ice cream", "bagel", "donut", "sub", "hoagie", "taco", "sushi", "chinese", "italian", "mexican", "thai", "bbq", "barbecue", "steak", "seafood", "winery", "brew", "chocolate", "candy", "florist", "flower", "salon", "spa", "nail", "barber", "hair", "beauty", "lash", "brow", "massage", "boutique", "gift", "antique", "inn", "bed and breakfast", "hotel", "motel"],
    "fresh": ["landscap", "lawn", "tree", "garden", "nursery", "pool", "clean", "maid", "janitorial", "pet", "dog", "groom", "vet", "kennel", "daycare", "child", "preschool", "tutor", "yoga", "pilates", "farm", "produce", "organic", "pest", "irrigation", "sprinkler", "window", "car wash", "detail", "laundry", "dry clean"],
    "sharp": ["law", "attorney", "legal", "cpa", "account", "tax", "insurance", "realt", "real estate", "mortgage", "financial", "dental", "dentist", "ortho", "chiro", "physical therapy", "medical", "clinic", "doctor", "pediatric", "optom", "eye", "pharmacy", "hearing", "consult", "engineer", "architect", "surveyor", "title", "notary", "funeral", "cemetery", "church", "school", "academy"],
    "editorial": ["photo", "studio", "gym", "fitness", "crossfit", "martial", "jiu", "karate", "boxing", "dance", "music", "tattoo", "piercing", "gallery", "art", "design", "vintage", "record", "skate", "surf", "bike", "cycle", "apparel", "clothing", "sneaker", "brewery", "distill", "cigar", "vape", "smoke"],
}
ACCENTS = {  # keyword -> accent override
    "auto": "#e63b2e", "tire": "#e63b2e", "electric": "#ffc400", "plumb": "#2d8cff", "hvac": "#ff7a1a", "roof": "#c9452a", "pool": "#1f8fc9",
    "landscap": "#2f9e5a", "lawn": "#2f9e5a", "tree": "#2f7a3d", "clean": "#1fa3c9", "pizza": "#c0392b", "coffee": "#8a5a2b", "bakery": "#c77d2e",
    "salon": "#b5467a", "barber": "#c0392b", "dental": "#0b8bd6", "law": "#1a3b8f", "realt": "#0b5fff", "gym": "#c6ff2e", "tattoo": "#ff2d55", "pet": "#f29a2e", "dog": "#f29a2e",
}

def family_for(c, override=None):
    if override: return override
    blob = " ".join([c.get("name", ""), c.get("category", ""), c.get("tagline", ""), c.get("about", "")[:300], " ".join(s["name"] for s in c.get("services", []))]).lower()
    best, bestn = "sharp", 0
    for fam, words in FAM_WORDS.items():
        n = sum(1 for w in words if w in blob)
        if n > bestn: best, bestn = fam, n
    return best

def accent_for(c, fam):
    blob = " ".join([c.get("name", ""), c.get("category", "")]).lower()
    for k, v in ACCENTS.items():
        if k in blob: return v
    return {"bold": "#ff6a00", "warm": "#b8702f", "fresh": "#2f9e5a", "sharp": "#0b5fff", "editorial": "#c6ff2e"}[fam]

FONTS = {
    "bold": "https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;800&family=Barlow:wght@400;500;700&display=swap",
    "warm": "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;1,9..144,400&family=Inter:wght@400;500;600&display=swap",
    "fresh": "https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;700;800&display=swap",
    "sharp": "https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=DM+Serif+Display&display=swap",
    "editorial": "https://fonts.googleapis.com/css2?family=Syne:wght@500;700;800&family=Inter:wght@400;500&display=swap",
}
THEME = {
    "bold":      dict(bg="#0f1115", ink="#f3f1ec", mute="#a8a39a", card="#171a20", line="rgba(255,255,255,.1)", disp="'Barlow Condensed',Impact,sans-serif", body="'Barlow',system-ui,sans-serif", radius="6px", upper="uppercase", weight="800", ls="-.01em", scheme="dark"),
    "warm":      dict(bg="#fbf6ee", ink="#2a1f14", mute="#7d6b5a", card="#ffffff", line="rgba(42,31,20,.12)", disp="'Fraunces',Georgia,serif", body="'Inter',system-ui,sans-serif", radius="18px", upper="none", weight="600", ls="-.02em", scheme="light"),
    "fresh":     dict(bg="#f6f8f4", ink="#10231a", mute="#5e6f66", card="#ffffff", line="rgba(16,35,26,.1)", disp="'Outfit',system-ui,sans-serif", body="'Outfit',system-ui,sans-serif", radius="22px", upper="none", weight="800", ls="-.03em", scheme="light"),
    "sharp":     dict(bg="#ffffff", ink="#0b1f3a", mute="#5b6b80", card="#f4f7fb", line="rgba(11,31,58,.1)", disp="'DM Serif Display',Georgia,serif", body="'Manrope',system-ui,sans-serif", radius="10px", upper="none", weight="400", ls="-.01em", scheme="light"),
    "editorial": dict(bg="#0a0a0a", ink="#f5f5f5", mute="#9a9a9a", card="#141414", line="rgba(255,255,255,.12)", disp="'Syne',system-ui,sans-serif", body="'Inter',system-ui,sans-serif", radius="0", upper="uppercase", weight="800", ls="-.04em", scheme="dark"),
}

def pretty_hours(h):
    rows = []
    for d in DAYS:
        v = h.get(d)
        if v: rows.append((d.title(), re.sub(r"\s*-\s*", " – ", v).replace("a.m.", "am").replace("p.m.", "pm")))
    return rows

def tel(p): return "+1" + re.sub(r"\D", "", p)[-10:] if p else ""

def build(c, family=None, photos=None, preview=True, claim_url=None, rating=None, reviews=None, city=None, state=None):
    fam = family_for(c, family); T = THEME[fam]; ac = accent_for(c, fam)
    acink = "#111" if fam in ("editorial",) or ac in ("#ffc400", "#c6ff2e") else "#fff"
    n = c.get("name", "").strip(); city = city or c.get("city", ""); state = state or c.get("state", "")
    cat = (c.get("category") or "").strip()
    phone = c.get("phone", ""); addr = c.get("address", ""); email = c.get("email", "")
    photos = [p for p in (photos if photos is not None else c.get("photos", [])) if p][:9]
    services = [s for s in c.get("services", []) if s.get("name")][:9]
    tag = c.get("tagline") or (f"{cat} in {city}, {state}" if cat and city else cat or "Local, family-run, and proud of it.")
    about = c.get("about") or f"{n} is a local {cat.lower() or 'business'} serving {city or 'the area'} and the surrounding towns. Call us and we'll take care of you."
    hrs = pretty_hours(c.get("hours", {}))
    maps = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(f"{n} {addr or (city + ' ' + state)}")
    social = c.get("social", {})
    hero_photo = photos[0] if photos else ""
    gallery = photos[1:7] if len(photos) > 3 else []
    about_photo = photos[1] if len(photos) > 1 else ""
    cl = claim_url or PAYPAL
    # name split for accent
    w = n.split()
    h1 = (E(" ".join(w[:-1])) + " <em>" + E(w[-1]) + "</em>") if len(w) > 1 else f"<em>{E(n)}</em>"
    stars = f"{float(rating):.1f}" if rating else ""
    trust = []
    if stars: trust.append(f"<div><b>{stars}★</b><span>Google rating{(' · ' + str(reviews) + ' reviews') if reviews else ''}</span></div>")
    if hrs: trust.append(f"<div><b>{len([1 for _, v in hrs if 'closed' not in v.lower()])} days</b><span>open every week</span></div>")
    if city: trust.append(f"<div><b>{E(city)}</b><span>{E(state)} · locally owned</span></div>")
    if phone: trust.append(f"<div><b><a href='tel:{tel(phone)}'>{E(phone)}</a></b><span>call or text</span></div>")
    bar = ""
    if preview:
        bar = (f'<div class="pv"><div><b>A new site for {E(n)}</b> — built by Straga Marketing as a preview. Not live until you say so. <b>$899 one time, no monthly fees.</b></div>'
               f'<div class="b"><a class="c" href="{E(cl)}">Claim this site</a><a class="p" href="tel:{DEREK_TEL}">Call Derek {DEREK_PHONE}</a></div></div>')
    svc_html = ""
    if services:
        cards = "".join(f'<div class="card rv" style="--d:{i*70}ms"><span class="num">0{i+1}</span><h3>{E(s["name"])}</h3>{("<p>"+E(s["desc"])+"</p>") if s.get("desc") else ""}</div>' for i, s in enumerate(services))
        svc_html = f'<section id="services" class="wrap"><div class="hd rv"><span class="kick">What we do</span><h2>Services</h2></div><div class="grid">{cards}</div></section>'
    gal_html = ""
    if gallery:
        gal_html = '<section class="wrap gal rv"><div class="hd"><span class="kick">Our work</span><h2>Take a look</h2></div><div class="masonry">' + "".join(f'<img src="{E(g)}" alt="" loading="lazy">' for g in gallery) + '</div></section>'
    hrs_html = ""
    if hrs:
        hrs_html = '<div class="hrs" id="hrs">' + "".join(f'<div class="{"x" if "closed" in v.lower() else ""}"><span>{E(d)}</span><span>{E(v)}</span></div>' for d, v in hrs) + "</div>"
    soc = "".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{k.title()}</a>' for k, u in social.items())
    hero_bg = (f'<div class="mesh"></div><div class="ph" style="background-image:url(\'{E(hero_photo)}\')"></div>'
               f'<img src="{E(hero_photo)}" alt="" hidden onerror="this.previousElementSibling.remove()">') if hero_photo else '<div class="mesh"></div>'
    about_img = f'<div class="aimg"><img src="{E(about_photo)}" alt="" loading="lazy"></div>' if about_photo else '<div class="aimg stripe"></div>'
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": n, "telephone": phone, "address": addr, "url": c.get("url", "")}
    if rating and reviews: ld["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": rating, "reviewCount": reviews}
    title = f"{n} | {cat + ' in ' if cat else ''}{city}{', ' + state if state else ''}".strip(" |")
    desc = (c.get("meta_description") or f"{n}. {tag}")[:160]
    css = f"""
:root{{--bg:{T['bg']};--ink:{T['ink']};--mute:{T['mute']};--card:{T['card']};--line:{T['line']};--ac:{ac};--acink:{acink};--r:{T['radius']}}}
*{{box-sizing:border-box;margin:0;padding:0}}html{{scroll-behavior:smooth}}body{{background:var(--bg);color:var(--ink);font:16px/1.6 {T['body']};-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit;text-decoration:none}}img{{max-width:100%;display:block}}
.pv{{position:sticky;top:0;z-index:100;background:#111;color:#fff;display:flex;gap:10px;flex-wrap:wrap;align-items:center;justify-content:space-between;padding:10px 18px;font:13px/1.4 system-ui,sans-serif}}
.pv .b{{display:flex;gap:8px;flex-wrap:wrap}}.pv a.c{{background:var(--ac);color:var(--acink);padding:9px 18px;border-radius:99px;font-weight:700}}.pv a.p{{border:1.5px solid #fff;padding:8px 14px;border-radius:99px;font-weight:600}}
nav{{position:sticky;top:0;z-index:50;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:16px 5vw;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}}
nav .logo{{font-family:{T['disp']};font-weight:{T['weight']};font-size:22px;letter-spacing:{T['ls']};text-transform:{T['upper']}}}nav .logo em{{font-style:normal;color:var(--ac)}}
nav ul{{display:flex;gap:26px;list-style:none;font-weight:500;font-size:15px}}nav ul a:hover{{color:var(--ac)}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:var(--ac);color:var(--acink);padding:14px 24px;border-radius:99px;font-weight:700;transition:.2s;white-space:nowrap}}.btn:hover{{transform:translateY(-2px);filter:brightness(1.08)}}
.btn.g{{background:transparent;color:var(--ink);border:1.5px solid var(--ink)}}
.hero{{position:relative;min-height:88vh;display:grid;align-items:end;padding:120px 5vw 70px;overflow:hidden;isolation:isolate}}
.hero .ph{{position:absolute;inset:0;z-index:-2;background-size:cover;background-position:center;transform:scale(1.04);animation:kb 18s ease-in-out infinite alternate}}
@keyframes kb{{to{{transform:scale(1.12)}}}}
.hero::after{{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(to top,{T['bg']} 0%,color-mix(in srgb,{T['bg']} 55%,transparent) 45%,transparent 80%)}}
.hero .mesh{{position:absolute;inset:0;z-index:-2;background:radial-gradient(900px 600px at 15% 20%,color-mix(in srgb,var(--ac) 45%,transparent),transparent 60%),radial-gradient(700px 500px at 85% 70%,color-mix(in srgb,var(--ac) 22%,transparent),transparent 60%),var(--bg)}}
.hero .in{{max-width:980px}}
.kick{{display:inline-flex;align-items:center;gap:10px;font-size:13px;letter-spacing:.2em;text-transform:uppercase;color:var(--ac);font-weight:700}}.kick::before{{content:"";width:36px;height:2px;background:var(--ac)}}
h1{{font-family:{T['disp']};font-weight:{T['weight']};font-size:clamp(46px,8.4vw,124px);line-height:.95;letter-spacing:{T['ls']};text-transform:{T['upper']};margin:18px 0 20px;overflow-wrap:anywhere}}h1 em{{font-style:{'italic' if fam in ('warm','sharp') else 'normal'};color:var(--ac)}}
.lead{{max-width:560px;font-size:clamp(17px,1.6vw,21px);color:var(--mute)}}.cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:30px}}
.trust{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1px;background:var(--line);border-block:1px solid var(--line)}}.trust div{{background:var(--bg);padding:26px 3.5vw;min-width:0}}.trust b{{display:block;font-family:{T['disp']};font-size:clamp(20px,2.1vw,30px);font-weight:{T['weight']};line-height:1;white-space:nowrap}}.trust span{{font-size:13px;color:var(--mute);text-transform:uppercase;letter-spacing:.12em}}
.wrap{{padding:100px 5vw;max-width:1240px;margin:0 auto}}.hd{{margin-bottom:44px}}h2{{font-family:{T['disp']};font-weight:{T['weight']};font-size:clamp(36px,5.2vw,68px);line-height:1;letter-spacing:{T['ls']};text-transform:{T['upper']};margin-top:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:28px;transition:.25s;position:relative}}.card:hover{{transform:translateY(-4px);border-color:var(--ac)}}
.card .num{{font-size:12px;letter-spacing:.2em;color:var(--ac);font-weight:700}}.card h3{{font-family:{T['disp']};font-weight:{T['weight']};font-size:26px;margin:10px 0 6px;line-height:1.1;text-transform:{T['upper']}}}.card p{{color:var(--mute);font-size:15px}}
.about{{display:grid;grid-template-columns:1.1fr .9fr;gap:60px;align-items:center}}.about p{{font-size:18px;color:var(--mute);margin-top:18px}}.aimg{{aspect-ratio:4/5;border-radius:var(--r);overflow:hidden;background:var(--card)}}.aimg img{{width:100%;height:100%;object-fit:cover}}.aimg.stripe{{background:repeating-linear-gradient(135deg,var(--ac) 0 10px,transparent 10px 40px);opacity:.25}}
.masonry{{columns:3 260px;gap:14px}}.masonry img{{border-radius:var(--r);margin-bottom:14px;width:100%}}
.contact{{display:grid;grid-template-columns:1fr 1fr;gap:40px;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:48px}}.contact .big{{font-family:{T['disp']};font-weight:{T['weight']};font-size:clamp(28px,3.6vw,44px);line-height:1.1}}
.hrs div{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--line);font-size:15px}}.hrs div.x{{color:var(--mute)}}.hrs div.t{{color:var(--ac);font-weight:700}}
.soc{{display:flex;gap:14px;margin-top:18px;font-weight:600}}.soc a{{border-bottom:2px solid var(--ac)}}
footer{{padding:40px 5vw;color:var(--mute);font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;border-top:1px solid var(--line)}}
.bar{{position:fixed;left:12px;right:12px;bottom:12px;display:none;background:var(--ac);color:var(--acink);text-align:center;padding:16px;border-radius:99px;font-weight:800;font-size:18px;z-index:90;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.rv{{opacity:0;transform:translateY(28px);transition:.8s cubic-bezier(.2,.7,.2,1) var(--d,0ms)}}.rv.on{{opacity:1;transform:none}}
@media(max-width:820px){{nav ul{{display:none}}.about,.contact{{grid-template-columns:1fr}}.hero{{min-height:78vh;padding-top:90px}}.bar{{display:block}}footer{{padding-bottom:90px}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}.rv{{opacity:1;transform:none}}}}
"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="{FONTS[fam]}"><style>{css}</style></head><body>
{bar}
<nav><a class="logo" href="#top">{h1}</a><ul><li><a href="#services">Services</a></li><li><a href="#about">About</a></li><li><a href="#contact">Contact</a></li></ul>{f'<a class="btn" href="tel:{tel(phone)}">Call {E(phone)}</a>' if phone else ''}</nav>
<header class="hero" id="top">{hero_bg}<div class="in"><span class="kick">{E(cat or 'Welcome')}{(' · ' + E(city)) if city else ''}</span><h1>{h1}</h1><p class="lead">{E(tag)}</p>
<div class="cta">{f'<a class="btn" href="tel:{tel(phone)}">Call {E(phone)}</a>' if phone else ''}<a class="btn g" href="#contact">Get in touch</a></div></div></header>
{('<div class="trust">' + ''.join(trust) + '</div>') if trust else ''}
{svc_html}
<section id="about" class="wrap"><div class="about"><div class="rv"><span class="kick">About</span><h2>{E(city) + ' knows us.' if city else 'Who we are'}</h2><p>{E(about)}</p>{('<div class="soc">' + soc + '</div>') if soc else ''}</div>{about_img}</div></section>
{gal_html}
<section id="contact" class="wrap"><div class="contact rv"><div><span class="kick">Contact</span><div class="big">{E(n)}</div><p style="margin:14px 0 6px;color:var(--mute)">{E(addr) if addr else E(city + (', ' + state if state else ''))}</p>
{f'<p><a href="tel:{tel(phone)}" style="font-size:22px;font-weight:700">{E(phone)}</a></p>' if phone else ''}{f'<p><a href="mailto:{E(email)}">{E(email)}</a></p>' if email else ''}
<div class="cta"><a class="btn" href="{E(maps)}" target="_blank" rel="noopener">Get directions</a>{f'<a class="btn g" href="tel:{tel(phone)}">Call now</a>' if phone else ''}</div></div>
<div>{('<span class="kick">Hours</span>' + hrs_html) if hrs_html else '<span class="kick">Hours</span><p style="color:var(--mute);margin-top:10px">Call for current hours.</p>'}</div></div></section>
<footer><span>&copy; 2026 {E(n)}</span><span>Site by Straga Marketing</span></footer>
{f'<a class="bar" href="tel:{tel(phone)}">Call {E(phone)}</a>' if phone else ''}
<script type="application/ld+json">{json.dumps(ld)}</script>
<script>
const io=new IntersectionObserver(e=>e.forEach(x=>x.isIntersecting&&x.target.classList.add('on')),{{threshold:.12}});document.querySelectorAll('.rv').forEach(e=>io.observe(e));setTimeout(()=>document.querySelectorAll('.rv').forEach(e=>e.classList.add('on')),3000);
const rs=document.querySelectorAll('#hrs div'),i=(new Date().getDay()+6)%7;if(rs[i])rs[i].classList.add('t');
</script></body></html>"""

def slug(n):
    return re.sub(r"[^a-z0-9]+", "-", n.lower().replace("’", "").replace("'", "")).strip("-")[:48]

if __name__ == "__main__":
    c = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    fam = sys.argv[sys.argv.index("--family") + 1] if "--family" in sys.argv else None
    ph = sys.argv[sys.argv.index("--photos") + 1].split(",") if "--photos" in sys.argv else None
    open(f"{out}/index.html", "w").write(build(c, fam, ph)); print(out, family_for(c, fam))
