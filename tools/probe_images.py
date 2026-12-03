#!/usr/bin/env python3
"""Fast image-only probe: python3 probe_images.py <out_folder> <per_query> "query" ...  (same probe.json as find_exact, works with 'take')"""
import sys, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tech_media_finder as m
argv = sys.argv; sys.argv = ["x"]
import importlib.util
from PIL import Image, ImageDraw
out, per, qs = Path(argv[1]), int(argv[2]), argv[3:]
out.mkdir(parents=True, exist_ok=True)
def one(q):
    res = [i for i in (m.safe(lambda: m.serper_images(q, 20), "images") or []) if i["width"] >= 600][:per + 5]
    got = []
    for it in res:
        if len(got) >= per: break
        try: got.append((dict(it, query=q), m.fetch_image(it["url"]).convert("RGB")))
        except Exception: pass
    return got
with ThreadPoolExecutor(5) as ex: all_ = [x for g in ex.map(one, qs) for x in g]
(out / "probe.json").write_text(json.dumps([a for a, _ in all_], indent=1))
o = Image.new("RGB", (6 * 310, ((len(all_) + 5) // 6) * 240), "black"); d = ImageDraw.Draw(o)
for k, (it, im) in enumerate(all_):
    im.thumbnail((304, 212)); x, y = (k % 6) * 310, (k // 6) * 240
    o.paste(im, (x, y + 20)); d.text((x + 2, y + 2), f"{k+1} {it['width']}x{it['height']} {it['query'][:26]}", fill="yellow", font=m.font(13))
    print(k + 1, it["query"], "|", it["title"][:70], "|", it["page"][:80])
o.save(out / "probe.jpg", quality=85)
