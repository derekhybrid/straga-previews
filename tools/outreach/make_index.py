#!/usr/bin/env python3
"""Rebuild previews/index.html (private review gallery for Derek) from previews/*/source.json + contacted.json."""
import json, os, glob, html, sys
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
led = os.path.join(root, "tools", "outreach", "contacted.json")
contacted = {r["slug"]: r for r in (json.load(open(led)) if os.path.exists(led) else [])}
rows = []
for sj in sorted(glob.glob(os.path.join(root, "previews", "*", "source.json")), key=os.path.getmtime, reverse=True):
    slug = os.path.basename(os.path.dirname(sj)); d = json.load(open(sj)); c = d["content"]; r = contacted.get(slug, {})
    rows.append(f'<tr><td><a href="{slug}/" target="_blank">{html.escape(c.get("name",slug))}</a><br><small>{html.escape(c.get("city",""))} {html.escape(c.get("state",""))} · {html.escape(c.get("category",""))}</small></td>'
                f'<td>{int(d.get("score",0))}</td><td><a href="{html.escape(c.get("url",""))}" target="_blank">old site</a></td>'
                f'<td>{html.escape(r.get("date",""))}</td><td>{html.escape(r.get("platform",""))} {html.escape(r.get("status",""))}</td></tr>')
page = f"""<!doctype html><meta charset=utf-8><meta name=robots content=noindex><meta name=viewport content="width=device-width,initial-scale=1">
<title>Straga previews</title><style>body{{font:15px/1.5 system-ui;margin:40px auto;max-width:960px;padding:0 16px;color:#111}}table{{border-collapse:collapse;width:100%}}td,th{{padding:10px 8px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top}}small{{color:#666}}a{{color:#0a58ca}}</style>
<h1>Straga website-refresh previews</h1><p>{len(rows)} previews. Score = how dated the old site was (35+ gets pitched).</p>
<table><tr><th>Business</th><th>Score</th><th>Old</th><th>Sent</th><th>Channel / status</th></tr>{''.join(rows)}</table>"""
open(os.path.join(root, "previews", "index.html"), "w").write(page)
print("previews/index.html:", len(rows), "rows")
