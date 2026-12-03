#!/usr/bin/env python3
"""Find the EXACT person, product, place or event before falling back on stock.
  python3 find_exact.py probe  <out_folder> "query" ["query" ...]     library + Archive + YouTube list; sheet of licensed photos
                                                                     (Openverse/NASA, marked LIC) then Google Images
  python3 find_exact.py thumbs <archive_id> <out.jpg> [from_s to_s]   frame board of an Archive video (no download)
  python3 find_exact.py info   <archive_id>                           description, rights, files
  python3 find_exact.py take   <video_folder> <probe.json> <number> <image_name> <beat>    save + log one image"""
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tech_media_finder as m


def board(rows, out, cols=5, w=380, h=260):
    from PIL import Image, ImageDraw
    o = Image.new("RGB", (cols * w, ((len(rows) + cols - 1) // cols) * (h + 22)), "black"); d = ImageDraw.Draw(o)
    for k, (label, im) in enumerate(rows):
        im = im.convert("RGB"); im.thumbnail((w - 4, h)); x, y = (k % cols) * w, (k // cols) * (h + 22)
        o.paste(im, (x, y + 20)); d.text((x + 3, y + 2), label[:46], fill="yellow", font=m.font(15))
    o.save(out, quality=86); print("sheet:", out)


def probe(out, queries):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); rows, keep = [], []
    for q in queries:
        import library
        for sc, rel, x in library.find(q, n=5, strict=True):
            print(f"LIBRARY [{q}] {rel} | {x.get('title', '')[:60]} | {x.get('licence', '')[:28]}{library.warn(x)}  -> library.py use")
        n = 0
        for it in m.safe(lambda: m.openverse_images(q, 12), "openverse") + m.safe(lambda: m.nasa_images(q, 6), "nasa"):
            if n >= 4 or (it["width"] and it["width"] < 400): continue          # small ones still work with blurfill
            try: im = m.fetch_preview(it)
            except Exception: continue
            n += 1; keep.append(dict(it, query=q)); rows.append((f"{len(keep)} LIC {it['source']} {it['width'] or im.width}x{it['height'] or im.height}", im))
            print(f"IMAGE {len(keep)} [{q}] LICENSED {it['licence'][:20]} | {it['title'][:60]} | {it['page'][:90]}")
        for c in m.safe(lambda: m.archive_videos(q, 6, include_unlicensed=True), "archive"):
            print(f"ARCHIVE [{q}] {c['trust']:13} {c['year']} | {c['title'][:70]} | {c['page'].split('/')[-1]} | {c['licence'][:34]}")
        for c in m.safe(lambda: m.youtube_videos(q, 5), "youtube"):
            print(f"YOUTUBE [{q}] {c.get('duration')}s | {c['title'][:70]} | {c['url']}")
        n = 0
        for it in m.safe(lambda: m.serper_images(q, 20), "images"):
            if it["width"] < 640 or n >= 6: continue
            try: im = m.fetch_image(it["url"])
            except Exception: continue
            n += 1; keep.append(dict(it, query=q)); rows.append((f"{len(keep)} {it['width']}x{it['height']} {it['author']}", im))
            print(f"IMAGE {len(keep)} [{q}] {it['width']}x{it['height']} | {it['title'][:70]} | {it['page'][:90]}")
        time.sleep(3)
    (out / "probe.json").write_text(json.dumps(keep, indent=1))
    if rows: board(rows, out / "probe.jpg")


def meta(i):
    md = m.http("https://archive.org/metadata/" + i)
    if "files" not in md: sys.exit(f"No such Archive item (or it is closed): {i}")
    return md


def thumbs(i, out, lo=0, hi=10 ** 9):
    t = {}
    for f in meta(i)["files"]:
        g = re.search(r"_(\d{6})\.jpg$", f["name"])
        if f.get("format") == "Thumbnail" and g: t.setdefault(f["name"].split("/")[0], []).append((int(g.group(1)), f["name"]))
    rows = []
    for name, l in t.items():
        l = [x for x in sorted(l) if lo <= x[0] <= hi]
        for sec, f in l[::max(1, len(l) // 60)][:60]:
            try: rows.append((f"{sec}s {name[:24] if len(t) > 1 else ''}", m.fetch_image(f"https://archive.org/download/{i}/{urllib.parse.quote(f)}")))
            except Exception: pass
    board(rows, out, 7, 270, 200) if rows else print("no thumbnails")


def info(i):
    md = meta(i); x = md["metadata"]
    print("title:", x.get("title"), "\nrights:", x.get("licenseurl") or x.get("rights") or "NONE STATED", "\nabout:", re.sub("<[^>]+>", " ", str(x.get("description")))[:600])
    for f in md["files"]:
        if f["name"].lower().endswith((".mp4", ".mov", ".mpeg", ".mpg", ".avi", ".ogv")):
            print(f"  https://archive.org/download/{i}/{urllib.parse.quote(f['name'])}  {f.get('height')}p {f.get('length')}s {int(f.get('size') or 0) // 10 ** 6}MB")


def take(folder, pj, n, name, beat):
    it = json.loads(Path(pj).read_text())[int(n) - 1]; d = Path(folder); (d / "images").mkdir(exist_ok=True)
    m.fetch_image(it["url"]).convert("RGB").save(d / "images" / f"{name}.jpg", quality=95)
    row = {"file": f"images/{name}.jpg", "beat": beat, "kind": "image", "source": it["source"], "title": it["title"], "author": it["author"],
           "licence": it["licence"], "page": it["page"], "media_url": it["url"], "note": "" if it["source"] in ("wikimedia", "openverse", "nasa") else "licence unchecked"}
    m.append_source(d, row)
    import library; library.add(d / "images" / f"{name}.jpg", dict(row, videos=[d.name]), f"{beat} {it.get('query', '')}")
    print("saved", d / "images" / f"{name}.jpg", "|", it["title"][:70])


a = sys.argv[1:]
if len(a) >= 3 and a[0] == "probe": probe(a[1], a[2:])
elif len(a) in (3, 5) and a[0] == "thumbs": thumbs(a[1], a[2], *map(int, a[3:]))
elif len(a) == 2 and a[0] == "info": info(a[1])
elif len(a) == 6 and a[0] == "take": take(*a[1:])
else: print(__doc__)
