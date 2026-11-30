#!/usr/bin/env python3
"""Build a modern preview site from probe.js output.

Pipeline (the sandbox cannot fetch business websites, so scoring/extraction happen in the browser):
  1. open the business site in the browser, run probe.js with javascript_tool -> JSON string
  2. save it to content.json (one business per file)
  3. python3 run.py content.json [--out /path/to/straga-previews] [--family bold|warm|fresh|sharp|editorial]
         [--name "Override"] [--category "Pizza"] [--city X --state NJ] [--phone ..] [--address ..]
         [--rating 4.7 --reviews 212] [--min-score 35] [--download]
  4. git add previews/<slug> && commit && push  -> https://derekhybrid.github.io/straga-previews/previews/<slug>/

Photos are hot-linked from the business's own site by default (works on GitHub Pages; most small sites don't block
referers). --download tries to fetch them into previews/<slug>/img/ instead (only works where the network allows).
Prints JSON {slug, dir, preview_url, score, reasons, family, photos, message, content}. Exit 2 if below --min-score,
3 if no business name."""
import json, os, sys, hashlib, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen3

REPO_URL = "https://derekhybrid.github.io/straga-previews/previews/{slug}/"

def arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default

def dl_photos(urls, dest, maxn=6):
    import ssl, urllib.request
    try: from PIL import Image
    except ImportError: Image = None
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    os.makedirs(dest, exist_ok=True); kept = []
    for u in urls:
        if len(kept) >= maxn: break
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Referer": u})
            with urllib.request.urlopen(req, timeout=12, context=ctx) as r: raw = r.read(8_000_000)
            if len(raw) < 12_000: continue
            name = "p" + hashlib.md5(u.encode()).hexdigest()[:8]
            if Image:
                im = Image.open(io.BytesIO(raw)); im.load()
                if im.width < 500 or im.height < 350 or im.width / im.height > 3.2: continue
                im = im.convert("RGB")
                if im.width > 1800: im = im.resize((1800, int(im.height * 1800 / im.width)))
                im.save(os.path.join(dest, name + ".jpg"), quality=84, optimize=True, progressive=True)
            else:
                open(os.path.join(dest, name + ".jpg"), "wb").write(raw)
            kept.append("img/" + name + ".jpg")
        except Exception:
            continue
    return kept

def message(name, preview_url):
    return (f"Hey, I'm Derek, a local web developer. I came across {name} and your current site looked like it could use a refresh, "
            f"so I rebuilt it as a free preview: {preview_url}\n\nIf you like it, it's yours for a one-time $899, no monthly fees. If not, no worries at all.")

def clean(c):
    """Normalise probe output into gen3's content dict."""
    c = dict(c)
    c.setdefault("services", []); c.setdefault("hours", {}); c.setdefault("photos", []); c.setdefault("social", {})
    c["services"] = [s if isinstance(s, dict) else {"name": str(s), "desc": ""} for s in c["services"]]
    for k in ("name", "tagline", "about", "phone", "email", "address", "city", "state", "category", "meta_description", "url"):
        c[k] = (c.get(k) or "").strip()
    c["name"] = c["name"].replace("Welcome to ", "").strip(" -|:")
    # drop photos that are obviously not photos (tiny, tracking, data URIs)
    c["photos"] = [p for p in c["photos"] if p.startswith("http") and not p.lower().endswith((".gif", ".svg"))]
    return c

def main():
    src = sys.argv[1]
    c = clean(json.load(open(src)))
    out = arg("--out", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    minscore = float(arg("--min-score", 35))
    score = float(c.get("score", 100)); reasons = c.get("reasons", [])
    if score < minscore:
        print(json.dumps({"skipped": True, "reason": f"site scores {score} (< {minscore}): " + "; ".join(reasons), "score": score})); sys.exit(2)
    for k in ("name", "category", "city", "state", "phone", "address", "tagline"):
        if arg("--" + k): c[k] = arg("--" + k)
    if not c["name"]:
        print(json.dumps({"skipped": True, "reason": "could not determine business name"})); sys.exit(3)
    s = gen3.slug(c["name"]); d = os.path.join(out, "previews", s); os.makedirs(d, exist_ok=True)
    photos = dl_photos(c["photos"], os.path.join(d, "img")) if "--download" in sys.argv else c["photos"][:9]
    fam = gen3.family_for(c, arg("--family"))
    html = gen3.build(c, fam, photos, rating=arg("--rating"), reviews=arg("--reviews"))
    open(os.path.join(d, "index.html"), "w").write(html)
    json.dump({"content": c, "score": score, "reasons": reasons, "family": fam, "photos": photos}, open(os.path.join(d, "source.json"), "w"), indent=1)
    purl = REPO_URL.format(slug=s)
    print(json.dumps({"slug": s, "dir": d, "preview_url": purl, "score": score, "reasons": reasons, "family": fam, "photos": photos,
                      "message": message(c["name"], purl),
                      "content": {k: c.get(k) for k in ("name", "phone", "address", "city", "state", "email", "social", "tagline", "url")}}, indent=1))

if __name__ == "__main__":
    main()
