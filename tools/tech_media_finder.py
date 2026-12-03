#!/usr/bin/env python3
"""
Tech-Doc Media Finder
---------------------
Finds images, footage and website screenshots for every beat of a tech documentary,
checks licences, builds contact sheets for Claude to choose from, then downloads/cuts
the chosen media and writes source + credit logs.

Sources (safest first):
  images   : Openverse (Wikimedia Commons + Flickr CC, licence-checked, no key) -> NASA (public domain)
             -> Pexels photos -> Serper (Google Images). Direct Commons search only if COMMONS_DIRECT=1
             (Commons search is blocked on this network; Openverse reaches the same files).
  footage  : Pexels videos -> Pixabay videos -> Internet Archive (PD/CC only) -> YouTube (Serper + yt-dlp)
  website  : Wayback Machine snapshot -> screenshot (needs Playwright, optional)
  ai_scene : prompt is written to ai-prompts.md (generated later by the AI image step)

Commands
  python3 tech_media_finder.py check
  python3 tech_media_finder.py search   <project> [beat_ids e.g. 03,07] [--include-unlicensed]
  python3 tech_media_finder.py preview  <project> <beat_id> <candidate e.g. a2>     (long archive/YouTube videos)
  python3 tech_media_finder.py pick     <project>                                   (reads picks.json)
  python3 tech_media_finder.py credits  <project>                                   (writes credits.txt)
  python3 tech_media_finder.py library-search "<words>"                          (same as library.py search)
  python3 tech_media_finder.py images "<query>" <out_folder>                      quick licensed-photo sheet (Openverse + NASA)

Project files
  shotlist.json  (input)       picks.json (Claude's choices)
  media/candidates/<beat>/     media/sheets/<beat>.jpg
  images/NN.jpg  clips/NN.mp4  screens/NN.png
  sources.csv   credits.txt    ai-prompts.md
"""

import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

os.environ["PATH"] = f"{Path.home()}/.local/bin:" + os.environ.get("PATH", "")      # ffmpeg, yt-dlp
os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")                    # static ffmpeg has no CA list
TOOL_DIR = Path(__file__).resolve().parent
ROOT = TOOL_DIR.parent
LIBRARY_DIR = ROOT / "media-library"

SET = {
    "min_image_width": 1000,
    "images_per_beat": 8,
    "clips_per_beat": 6,
    "min_clip_height": 720,
    "max_archive_minutes": 60,
    "max_youtube_minutes": 25,
    "wiki_pause": 1.2,          # seconds between Wikimedia requests (they rate-limit)
}

BLOCKED_IMAGE_DOMAINS = [
    "gettyimages", "istockphoto", "shutterstock", "alamy", "dreamstime", "depositphotos", "123rf",
    "agefotostock", "bigstockphoto", "stock.adobe", "pinterest", "pinimg", "facebook.com", "fbsbx",
    "instagram", "tiktok", "ytimg.com", "redd.it", "etsy", "ebay", "amazon", "aliexpress",
]

# Wikimedia licences that are fine for a monetised channel (attribution where required)
OK_LICENCE = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[- ]by(?![- ]?nc)(?![- ]?nd)|cc[- ]by[- ]sa)", re.I)
BAD_LICENCE = re.compile(r"(nc|nd|non-?commercial|no ?deriv|fair use|non-?free|copyrighted)", re.I)

UA_BASE = "TechDocMediaFinder/1.0"


# ------------------------------------------------------------------ basics

def load_env():
    f = TOOL_DIR / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env(name):
    load_env()
    return os.environ.get(name, "").strip()


def ua(url=""):
    """Only Wikimedia gets the contact address; every other site gets a generic name."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host.endswith((".wikimedia.org", ".wikipedia.org")):
        return f"{UA_BASE} ({env('WIKI_CONTACT') or 'no-contact-set'})"
    return UA_BASE


def http(url, data=None, headers=None, timeout=40, tries=4, as_json=True):
    h = {"User-Agent": ua(url)}
    h.update(headers or {})
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                return json.loads(raw.decode()) if as_json else raw
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < tries - 1:
                wait = int(e.headers.get("Retry-After", 0) or 0) or (3 * (attempt + 1) ** 2)
                print(f"   (rate-limited, waiting {wait}s)")
                time.sleep(min(wait, 60))
                continue
            if e.code in (401, 403):
                raise
            if attempt == tries - 1:
                raise
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def safe(fn, label):
    try:
        return fn()
    except urllib.error.HTTPError as e:
        print(f"   ! {label}: HTTP {e.code}" + (" (check API key)" if e.code in (401, 403) else ""))
    except Exception as e:  # noqa
        print(f"   ! {label}: {str(e)[:90]}")
    return []


def words(t):
    return [w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2]


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def blocked(url):
    u = (url or "").lower()
    return any(b in u for b in BLOCKED_IMAGE_DOMAINS)


def need_pil():
    try:
        from PIL import Image  # noqa
    except ImportError:
        sys.exit("Pillow missing: python3 -m pip install --user Pillow")


def font(size):
    from PIL import ImageFont
    for f in ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/Library/Fonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def dhash(img, n=8):
    g = img.convert("L").resize((n + 1, n))
    p = list(g.getdata())
    v = 0
    for r in range(n):
        for c in range(n):
            v = (v << 1) | (p[r * (n + 1) + c] > p[r * (n + 1) + c + 1])
    return v


def hamming(a, b):
    return bin(a ^ b).count("1")


def load_shotlist(project):
    p = Path(project) / "shotlist.json"
    if not p.exists():
        sys.exit(f"No shotlist.json in {project}")
    d = json.loads(p.read_text())
    return d.get("beats", d if isinstance(d, list) else [])


def append_source(project, row):
    p = Path(project) / "sources.csv"
    new = not p.exists()
    with open(p, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["file", "beat", "kind", "source", "title", "author", "licence", "page", "media_url", "note"])
        w.writerow([row.get(k, "") for k in ["file", "beat", "kind", "source", "title", "author",
                                             "licence", "page", "media_url", "note"]])


def ytdlp():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("yt-dlp missing: python3 -m pip install --user -U yt-dlp")


def fmt_dur(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


# -------------------------------------------------------------- image sources

def wikimedia_images(query, n=20):
    time.sleep(SET["wiki_pause"])
    q = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": n, "prop": "imageinfo",
        "iiprop": "url|size|extmetadata", "iiurlwidth": 1920, "format": "json"})
    r = http("https://commons.wikimedia.org/w/api.php?" + q)
    out = []
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = strip_html(md.get("LicenseShortName", {}).get("value", ""))
        if not lic or BAD_LICENCE.search(lic) or not OK_LICENCE.search(lic):
            continue
        out.append({
            "source": "wikimedia", "title": p.get("title", "").replace("File:", ""),
            "width": ii.get("width", 0), "height": ii.get("height", 0),
            "url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl", ""),
            "author": strip_html(md.get("Artist", {}).get("value", ""))[:120] or "Unknown",
            "licence": lic, "licence_url": md.get("LicenseUrl", {}).get("value", ""),
            "credit_needed": not re.match(r"(public domain|pd|cc0)", lic, re.I),
        })
    return out


def openverse_images(query, n=20):
    """Openverse: Wikimedia Commons, Flickr and museum images with commercial + modification rights. No key."""
    q = urllib.parse.urlencode({"q": query, "page_size": n, "license_type": "commercial,modification",
                                "mature": "false"})
    r = http("https://api.openverse.org/v1/images/?" + q, tries=2)
    out = []
    for it in r.get("results", []):
        lic = f"{'CC ' if it.get('license') not in ('pdm', 'cc0') else ''}{(it.get('license') or '').upper()} {it.get('license_version') or ''}".strip()
        lic = {"PDM": "Public domain", "CC0 1.0": "CC0"}.get(lic, lic)
        if BAD_LICENCE.search(it.get("license") or "") or not it.get("url"):
            continue
        out.append({"source": "wikimedia" if it.get("source") == "wikimedia" else "openverse",
                    "title": it.get("title") or query, "width": it.get("width") or 0, "height": it.get("height") or 0,
                    "url": it["url"], "page": it.get("foreign_landing_url") or "",
                    "author": (it.get("creator") or "Unknown")[:120], "licence": lic,
                    "licence_url": it.get("license_url", ""), "via": f"openverse/{it.get('source')}",
                    "thumb": it.get("thumbnail") or it["url"],
                    "credit_needed": it.get("license") not in ("pdm", "cc0")})
    return out


def nasa_images(query, n=15):
    """NASA Image and Video Library: public domain (NASA logos and identifiable people still need care). No key."""
    q = urllib.parse.urlencode({"q": query, "media_type": "image", "page_size": n})
    r = http("https://images-api.nasa.gov/search?" + q, tries=2)
    out = []
    for it in r.get("collection", {}).get("items", [])[:n]:
        d = (it.get("data") or [{}])[0]
        thumb = next((l["href"] for l in it.get("links", []) if l.get("rel") == "preview"), "")
        if not thumb:
            continue
        out.append({"source": "nasa", "title": f"{d.get('title', '')} ({(d.get('date_created') or '')[:4]})",
                    "width": 0, "height": 0, "url": thumb.replace("~thumb", "~large"),
                    "page": f"https://images.nasa.gov/details/{d.get('nasa_id', '')}",
                    "author": d.get("photographer") or d.get("center") or "NASA",
                    "licence": "Public domain (NASA)", "credit_needed": False})
    return out


def pexels_photos(query, n=15):
    key = env("PEXELS_API_KEY")
    if not key:
        return []
    q = urllib.parse.urlencode({"query": query, "per_page": n, "orientation": "landscape"})
    r = http("https://api.pexels.com/v1/search?" + q, headers={"Authorization": key})
    return [{"source": "pexels", "title": p.get("alt", "") or query, "width": p["width"], "height": p["height"],
             "url": p["src"].get("large2x") or p["src"]["original"], "page": p["url"],
             "author": p.get("photographer", ""), "licence": "Pexels License", "credit_needed": False}
            for p in r.get("photos", [])]


def serper_images(query, n=20):
    key = env("SERPER_API_KEY")
    if not key:
        return []
    r = http("https://google.serper.dev/images", data=json.dumps({"q": query, "num": n}).encode(),
             headers={"X-API-KEY": key, "Content-Type": "application/json"})
    out = []
    for it in r.get("images", []):
        if blocked(it.get("imageUrl")) or blocked(it.get("link")):
            continue
        out.append({"source": "google", "title": it.get("title", ""), "width": it.get("imageWidth", 0),
                    "height": it.get("imageHeight", 0), "url": it.get("imageUrl"), "page": it.get("link", ""),
                    "author": it.get("source", ""), "licence": "unknown (web)", "credit_needed": False})
    return out


def score_image(it, beat):
    title = (it.get("title", "") + " " + it.get("page", "")).lower()
    s = {"wikimedia": 6, "openverse": 5, "nasa": 5, "pexels": 3, "google": 0}.get(it["source"], 0)    # prefer clearly licensed
    for t in beat.get("must_include", []):
        s += 10 if t.lower() in title else -12
    s += 0.5 * len(set(words(beat.get("line", ""))) & set(words(title)))
    w, h = it.get("width", 0), it.get("height", 0)
    s += 3 if w >= 1920 else 1.5 if w >= 1280 else 0
    if h and w / max(h, 1) >= 1.3:
        s += 2
    return s


# ------------------------------------------------------------ footage sources

def pexels_videos(query, n=12):
    key = env("PEXELS_API_KEY")
    if not key:
        return []
    q = urllib.parse.urlencode({"query": query, "per_page": n, "orientation": "landscape"})
    try:
        r = http("https://api.pexels.com/v1/videos/search?" + q, headers={"Authorization": key})
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        r = http("https://api.pexels.com/videos/search?" + q, headers={"Authorization": key})
    out = []
    for v in r.get("videos", []):
        files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("height")]
        hd = [f for f in files if 720 <= f["height"] <= 1440] or files
        if not hd:
            continue
        best = max(hd, key=lambda f: f["height"])
        out.append({"source": "pexels", "kind": "stock", "title": v.get("url", "").rstrip("/").split("/")[-1].replace("-", " "),
                    "duration": v.get("duration", 0), "height": best["height"], "width": best.get("width", 0),
                    "url": best["link"], "thumb": v.get("image", ""), "page": v.get("url", ""),
                    "author": (v.get("user") or {}).get("name", ""), "licence": "Pexels License"})
    return out


def pixabay_videos(query, n=12):
    key = env("PIXABAY_API_KEY")
    if not key:
        return []
    q = urllib.parse.urlencode({"key": key, "q": query[:100], "per_page": max(n, 3), "safesearch": "true"})
    r = http("https://pixabay.com/api/videos/?" + q)
    out = []
    for v in r.get("hits", []):
        vids = v.get("videos", {})
        best = vids.get("large") if vids.get("large", {}).get("url") else vids.get("medium", {})
        if not best or not best.get("url"):
            continue
        out.append({"source": "pixabay", "kind": "stock", "title": v.get("tags", ""), "duration": v.get("duration", 0),
                    "height": best.get("height", 0), "width": best.get("width", 0), "url": best["url"],
                    "thumb": best.get("thumbnail", "") or vids.get("medium", {}).get("thumbnail", ""),
                    "page": v.get("pageURL", ""), "author": v.get("user", ""), "licence": "Pixabay Content License"})
    return out


IA_OK = re.compile(r"(publicdomain|/licenses/by/|/licenses/by-sa/|/zero/)", re.I)
# collections whose rights are reliable (old industrial films, US government works)
TRUSTED_IA = {"prelinger", "prelinger_library", "nasa", "usgovernmentdocuments", "fedflix", "ntis",
              "computerhistory", "national_archives"}
SUSPECT_TITLE = re.compile(r"(full series|season \d|s\d{1,2}\s?e\d{1,3}|episode \d|full movie|\bdvd\b|1080p|720p|bluray)", re.I)


def archive_videos(query, n=10, include_unlicensed=False):
    terms = " ".join(w for w in re.findall(r"[A-Za-z0-9]+", query))
    q = f"(title:({terms}) OR subject:({terms}) OR description:({terms})) AND mediatype:movies"
    params = [("q", q), ("rows", 40), ("output", "json"), ("sort[]", "downloads desc")]
    for f in ["identifier", "title", "year", "licenseurl", "collection", "creator"]:
        params.append(("fl[]", f))
    r = http("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    out = []
    for d in r.get("response", {}).get("docs", []):
        if d["identifier"].startswith("youtube-"):
            continue                       # re-uploaded YouTube videos: uploader often isn't the owner
        coll = d.get("collection", [])
        coll = coll if isinstance(coll, list) else [coll]
        lic = d.get("licenseurl", "") or ""
        prelinger = "prelinger" in coll
        trusted = prelinger or any(c in TRUSTED_IA for c in coll)
        ok = trusted or bool(IA_OK.search(lic))
        if not ok and not include_unlicensed:
            continue
        title = d.get("title", "") or ""
        if SUSPECT_TITLE.search(title) and not trusted:
            continue                       # TV series / films labelled "free" by random uploaders
        out.append({"source": "archive", "kind": "long", "title": title, "year": d.get("year", ""),
                    "trust": "trusted" if trusted else ("self-labelled" if ok else "none"),
                    "id": d["identifier"], "page": f"https://archive.org/details/{d['identifier']}",
                    "author": d.get("creator", "") if isinstance(d.get("creator", ""), str) else ", ".join(d.get("creator", [])),
                    "licence": ("Public domain (Prelinger)" if prelinger and not lic else lic) or "NO LICENCE - RISK",
                    "thumb": f"https://archive.org/services/img/{d['identifier']}"})
        if len(out) >= n:
            break
    return out


def archive_files(identifier):
    md = http(f"https://archive.org/metadata/{identifier}")
    vids = []
    for f in md.get("files", []):
        name = f.get("name", "")
        if name.lower().endswith((".mp4", ".mpeg4", ".m4v", ".ogv")):
            vids.append({"name": name, "size": int(f.get("size", 0) or 0),
                         "length": float(f.get("length", 0) or 0) if re.match(r"^[\d.]+$", str(f.get("length", ""))) else 0})
    vids.sort(key=lambda x: x["size"])
    return [dict(v, url=f"https://archive.org/download/{identifier}/{urllib.parse.quote(v['name'])}") for v in vids]


def archive_strip(identifier, k=4):
    """2x2 preview from Internet Archive's own frame snapshots (no video download). Returns (img, seconds)."""
    from PIL import Image, ImageDraw
    md = http(f"https://archive.org/metadata/{identifier}")
    thumbs = sorted(f["name"] for f in md.get("files", []) if f.get("format") == "Thumbnail" and ".thumbs/" in f["name"])
    length = 0.0
    for f in md.get("files", []):
        if f["name"].lower().endswith(".mp4") and re.match(r"^[\d.]+$", str(f.get("length", ""))):
            length = max(length, float(f["length"]))
    if not thumbs:
        return None, length
    pick = [thumbs[int(i * (len(thumbs) - 1) / max(k - 1, 1))] for i in range(k)]
    W, H = 240, 135
    strip = Image.new("RGB", (W * 2, H * 2), "black")
    d = ImageDraw.Draw(strip)
    for i, name in enumerate(pick):
        try:
            im = fetch_image(f"https://archive.org/download/{identifier}/{urllib.parse.quote(name)}")
            im.thumbnail((W, H))
            x, y = (i % 2) * W, (i // 2) * H
            strip.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
            m = re.search(r"_(\d{6})\.jpg$", name)
            if m:
                sec = int(m.group(1))
                d.rectangle((x, y, x + 52, y + 18), fill="black")
                d.text((x + 3, y + 2), f"{sec // 60}:{sec % 60:02d}", fill="yellow", font=font(14))
        except Exception:
            pass
    return strip, length


def youtube_videos(query, n=5):
    key = env("SERPER_API_KEY")
    if not key:
        return []
    r = http("https://google.serper.dev/videos", data=json.dumps({"q": query, "num": 10}).encode(),
             headers={"X-API-KEY": key, "Content-Type": "application/json"})
    out = []
    for v in r.get("videos", []):
        link = v.get("link", "")
        if "youtube.com/watch" not in link and "youtu.be/" not in link:
            continue
        parts = [int(p) for p in str(v.get("duration", "0")).split(":") if p.isdigit()]
        sec = 0
        for p in parts:
            sec = sec * 60 + p
        if sec and sec > SET["max_youtube_minutes"] * 60:
            continue
        out.append({"source": "youtube", "kind": "long", "title": v.get("title", ""), "duration": sec,
                    "page": link, "url": link, "author": v.get("channel", ""), "licence": "YouTube - short clip only",
                    "thumb": v.get("imageUrl", "")})
        if len(out) >= n:
            break
    return out


# ------------------------------------------------------------- website shots

def wayback_snapshot(site, year=None):
    params = {"url": site, "output": "json", "limit": 1, "filter": "statuscode:200"}
    if year:
        params.update({"from": f"{year}0101", "to": f"{year}1231"})
    r = http("https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode(params), timeout=60)
    if not r or len(r) < 2:
        return None
    ts, orig = r[1][1], r[1][2]
    return {"timestamp": ts, "url": f"https://web.archive.org/web/{ts}if_/{orig}",
            "page": f"https://web.archive.org/web/{ts}/{orig}"}


def screenshot(url, out_png, width=1280, height=900):
    """Uses Playwright if installed. Returns True on success."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": width, "height": height})
        pg.goto(url, wait_until="load", timeout=90000)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=str(out_png), full_page=False)
        b.close()
    return True


# ----------------------------------------------------------- contact sheets

def contact_sheet(tiles, out_path, title):
    from PIL import Image, ImageDraw
    cols = 4 if len(tiles) > 4 else max(len(tiles), 1)
    rows = (len(tiles) + cols - 1) // cols
    tw, th, lab = 480, 270, 72
    sheet = Image.new("RGB", (cols * tw, rows * (th + lab) + 50), "white")
    d = ImageDraw.Draw(sheet)
    d.text((10, 10), title[:160], fill="black", font=font(22))
    for i, (img, lines) in enumerate(tiles):
        x, y = (i % cols) * tw, 50 + (i // cols) * (th + lab)
        if img is not None:
            im = img.copy()
            im.thumbnail((tw - 8, th - 8))
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        else:
            d.rectangle((x + 4, y + 4, x + tw - 4, y + th - 4), outline="grey")
            d.text((x + 20, y + th // 2), "no preview", fill="grey", font=font(18))
        for j, ln in enumerate(lines[:3]):
            d.text((x + 6, y + th + 2 + j * 22), str(ln)[:58], fill="red" if j == 0 else "black", font=font(17))
    sheet.save(out_path, quality=85)


def fetch_preview(it):
    """Small preview for a sheet: Openverse's thumbnail, or the original when its thumbnail service fails (often for Commons)."""
    for u in dict.fromkeys([it.get("thumb"), it["url"]]):
        if u:
            try:
                return fetch_image(u)
            except Exception:
                pass
    raise OSError("no preview")


def fetch_image(url):
    from PIL import Image
    data = http(url, as_json=False, headers={"Accept": "image/*,*/*"}, timeout=30, tries=2)
    img = Image.open(io.BytesIO(data))
    img.load()
    return img.convert("RGB")


# ------------------------------------------------------------------- search

def search_images(project, beat, cand_dir, sheets):
    pool, seen = [], set()
    for q in beat.get("queries", []):
        srcs = [(openverse_images, "openverse"), (nasa_images, "nasa"), (pexels_photos, "pexels"), (serper_images, "google")]
        if env("COMMONS_DIRECT") == "1":
            srcs.insert(0, (wikimedia_images, "wikimedia"))
        for fn, lab in srcs:
            if lab == "pexels" and not beat.get("allow_stock_photos", True):
                continue
            for it in safe(lambda: fn(q), lab):
                if it["url"] in seen or (it.get("width") or 10 ** 5) < SET["min_image_width"]:
                    continue
                seen.add(it["url"])
                it["query"] = q
                pool.append(it)
    pool.sort(key=lambda it: score_image(it, beat), reverse=True)
    kept, hashes, tiles = [], [], []
    for it in pool:
        if len(kept) >= SET["images_per_beat"]:
            break
        try:
            if it["source"] == "wikimedia" and "via" not in it:
                time.sleep(SET["wiki_pause"])
            img = fetch_image(it["url"])
        except Exception:
            continue
        if img.width < SET["min_image_width"]:
            continue
        h = dhash(img)
        if any(hamming(h, x) <= 6 for x in hashes):
            continue
        hashes.append(h)
        cid = f"i{len(kept) + 1}"
        f = cand_dir / f"{cid}.jpg"
        img.save(f, quality=92)
        it.update({"id": cid, "file": str(f.relative_to(project)), "width": img.width, "height": img.height})
        kept.append(it)
        tiles.append((img, [f"{cid} {it['source']} {img.width}x{img.height}", it["licence"][:40], it["title"][:58]]))
    return kept, tiles


def search_footage(project, beat, cand_dir, include_unlicensed):
    from PIL import Image
    pool = []
    for q in beat.get("queries", []):
        pool += safe(lambda: pexels_videos(q), "pexels")
        pool += safe(lambda: pixabay_videos(q), "pixabay")
        if beat.get("archive", True):
            pool += safe(lambda: archive_videos(q, include_unlicensed=include_unlicensed), "archive")
    if beat.get("allow_youtube") or len(pool) < 3:
        for q in beat.get("queries", [])[:2]:
            pool += safe(lambda: youtube_videos(q), "youtube")
    seen, uniq = set(), []
    for c in pool:
        k = c.get("url") or c.get("page")
        tkey = (c["source"], (c.get("title") or "").strip().lower())
        if k in seen or (c["source"] == "archive" and tkey in seen):
            continue
        seen.add(tkey)
        if c.get("kind") == "stock" and c.get("height", 0) < SET["min_clip_height"]:
            continue
        seen.add(k)
        uniq.append(c)
    bw = set(words(beat.get("line", "")))

    def sc(c):
        s = {"pexels": 4, "pixabay": 3, "archive": 3, "youtube": 0}[c["source"]]
        t = (c.get("title", "") + " " + c.get("page", "")).lower()
        s += 0.6 * len(bw & set(words(t)))
        for m in beat.get("must_include", []):
            s += 8 if m.lower() in t else -6
        if c.get("licence", "").startswith("NO LICENCE"):
            s -= 10
        if c.get("trust") == "self-labelled":
            s -= 3
        return s
    uniq.sort(key=sc, reverse=True)
    kept, tiles = [], []
    for c in uniq[:SET["clips_per_beat"]]:
        cid = f"v{len(kept) + 1}" if c["kind"] == "stock" else f"a{len(kept) + 1}"
        c["id"] = cid
        img = None
        if c["source"] == "archive":
            img, length = safe(lambda: archive_strip(c["page"].split("/")[-1]), "archive preview") or (None, 0)
            c["duration"] = length
        elif c.get("thumb"):
            try:
                img = fetch_image(c["thumb"])
            except Exception:
                img = None
        dur = fmt_dur(c.get("duration", 0)) if c.get("duration") else "?"
        res = f"{c['height']}p" if c.get("height") else (str(c.get("year", "")) if c.get("year") else "")
        trust = {"trusted": "TRUSTED", "self-labelled": "SELF-LABELLED: check", "none": "NO LICENCE"}.get(c.get("trust"), "")
        tiles.append((img, [f"{cid} {c['source']} {dur} {res} {trust}".replace("  ", " ").strip(),
                            c.get("licence", "")[:40], c.get("title", "")[:58]]))
        kept.append(c)
    return kept, tiles


def cmd_search(project, only=None, include_unlicensed=False):
    need_pil()
    project = Path(project)
    beats = [b for b in load_shotlist(project) if not only or str(b["id"]) in only]
    sheets = project / "media" / "sheets"
    sheets.mkdir(parents=True, exist_ok=True)
    ai_lines, empty = [], []
    for beat in beats:
        bid, typ = str(beat["id"]), beat.get("type", "image")
        print(f"[{bid}] {typ:8s} {beat.get('line', '')[:64]}")
        cand_dir = project / "media" / "candidates" / bid
        if cand_dir.exists():
            shutil.rmtree(cand_dir)
        cand_dir.mkdir(parents=True)
        kept, tiles = [], []
        if typ == "image":
            kept, tiles = search_images(project, beat, cand_dir, sheets)
        elif typ == "footage":
            kept, tiles = search_footage(project, beat, cand_dir, include_unlicensed)
        elif typ == "website":
            snap = safe(lambda: wayback_snapshot(beat["site"], beat.get("year")), "wayback") or None
            if snap:
                png = cand_dir / "w1.png"
                ok = safe(lambda: screenshot(snap["url"], png), "screenshot")
                if ok:
                    from PIL import Image
                    kept = [{"id": "w1", "source": "wayback", "title": f"{beat['site']} {snap['timestamp'][:8]}",
                             "file": str(png.relative_to(project)), "page": snap["page"],
                             "licence": "Wayback Machine screenshot", "author": "Internet Archive"}]
                    tiles = [(Image.open(png).convert("RGB"), ["w1 wayback " + snap["timestamp"][:8], snap["page"][:58]])]
                else:
                    print("   ! Playwright not installed: falling back to image search for this website")
            if not kept:
                beat.setdefault("queries", [f"{beat['site']} {beat.get('year', '')} homepage screenshot"])
                kept, tiles = search_images(project, beat, cand_dir, sheets)
        elif typ == "ai_scene":
            ai_lines.append(f"- [{bid}] {beat.get('prompt') or beat.get('line')}")
            print("   -> AI scene prompt saved to ai-prompts.md")
            continue
        elif typ in ("graphic", "map", "card"):
            print("   -> made in the edit (no media search)")
            continue
        (cand_dir / "candidates.json").write_text(json.dumps(kept, indent=2))
        if tiles:
            contact_sheet(tiles, sheets / f"{bid}.jpg", f"Beat {bid} [{typ}]: {beat.get('line', '')}")
        print(f"   -> {len(kept)} candidates" + ("" if kept else "  (NONE)"))
        if not kept:
            empty.append(bid)
    if ai_lines:
        with open(project / "ai-prompts.md", "a") as f:
            f.write("\n".join(ai_lines) + "\n")
    print("\nContact sheets:", sheets)
    if empty:
        print("No candidates for:", ", ".join(empty), "-> rewrite queries, change type, or use a graphic.")


# ------------------------------------------------------------------ preview

def find_candidate(project, bid, cid):
    p = Path(project) / "media" / "candidates" / str(bid) / "candidates.json"
    c = next((x for x in json.loads(p.read_text()) if x["id"] == cid), None)
    if not c:
        sys.exit(f"{cid} not found for beat {bid}")
    return c


def cmd_preview(project, bid, cid):
    """Storyboard (one frame every 3 s) for long archive/YouTube videos."""
    need_pil()
    from PIL import Image
    project = Path(project)
    c = find_candidate(project, bid, cid)
    d = project / "media" / "candidates" / str(bid)
    prev = d / f"{cid}_preview.mp4"
    if not prev.exists():
        if c["source"] == "archive":
            files = archive_files(c["id_ia"] if "id_ia" in c else c["page"].split("/")[-1])
            if not files:
                sys.exit("No video files in this archive item")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", files[0]["url"], "-t",
                            str(SET["max_archive_minutes"] * 60), "-vf", "scale=-2:360", "-an",
                            "-c:v", "libx264", "-preset", "veryfast", str(prev)], check=True)
        else:
            subprocess.run(ytdlp() + ["-f", "bv*[height<=360][ext=mp4]/b[height<=360]/worst", "--no-playlist",
                                      "-o", str(prev), c["url"]], check=True)
    frames = d / f"{cid}_frames"
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(prev), "-vf",
                    "select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,3)',scale=480:-2",
                    "-fps_mode", "vfr", str(frames / "f%04d.jpg")], check=True)
    files = sorted(frames.glob("f*.jpg"))
    sheets = project / "media" / "sheets"
    for s in range(0, len(files), 24):
        tiles = [(Image.open(f).convert("RGB"), [f"{(s + i) * 3 // 60}:{(s + i) * 3 % 60:02d} ({(s + i) * 3}s)"])
                 for i, f in enumerate(files[s:s + 24])]
        out = sheets / f"{bid}_{cid}_part{s // 24 + 1}.jpg"
        contact_sheet(tiles, out, f"Beat {bid} {cid}: {c['title']}")
        print("sheet:", out)


# --------------------------------------------------------------------- pick

def cut_clip(src_url, out, start, dur, is_youtube=False):
    tmp = Path(str(out) + ".raw.mp4")
    if is_youtube:
        subprocess.run(ytdlp() + ["-f", "bv*[height<=1080][ext=mp4]/b[height<=1080]/best", "--no-playlist",
                                  "--download-sections", f"*{start}-{start + dur}", "--force-keyframes-at-cuts",
                                  "-o", str(tmp), src_url], check=True)
        src, ss = str(tmp), []
    else:
        src, ss = src_url, ["-ss", str(start)]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ss, "-i", src, "-t", str(dur), "-an",
                    "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], check=True)
    tmp.unlink(missing_ok=True)


def cmd_pick(project):
    """picks.json:
       {"01": "i3",                                  image candidate
        "05": "v2",                                  stock clip (cut from start, beat length)
        "06": {"id": "v1", "start": 4.0},            stock clip from 4 s
        "07": {"id": "a1", "start": 734, "end": 737.5},  archive / YouTube moment
        "09": "w1"}                                  website screenshot
    """
    project = Path(project)
    picks = json.loads((project / "picks.json").read_text())
    beats = {str(b["id"]): b for b in load_shotlist(project)}
    for sub in ("images", "clips", "screens"):
        (project / sub).mkdir(exist_ok=True)
    lib = load_library()
    for bid, p in picks.items():
        p = {"id": p} if isinstance(p, str) else p
        c = find_candidate(project, bid, p["id"])
        beat = beats.get(bid, {})
        beat_len = max(1.0, float(beat.get("end", 0)) - float(beat.get("start", 0))) if beat.get("end") else 3.0
        row = {"beat": bid, "source": c["source"], "title": c.get("title", ""), "author": c.get("author", ""),
               "licence": c.get("licence", ""), "page": c.get("page", ""), "media_url": c.get("url", "")}
        if p["id"].startswith("i"):
            name = f"images/{bid}.jpg"
            shutil.copy(project / c["file"], project / name)
            row.update(file=name, kind="image")
            save_to_library(lib, project / name, c, beat)
        elif p["id"].startswith("w"):
            name = f"screens/{bid}.png"
            shutil.copy(project / c["file"], project / name)
            row.update(file=name, kind="website")
        else:
            start = float(p.get("start", 0))
            end = float(p.get("end", start + beat_len + 0.6))     # +0.6 s spare for the dissolve
            name = f"clips/{bid}.mp4"
            if c["source"] == "archive":
                files = archive_files(c["page"].split("/")[-1])
                src = files[-1]["url"]                            # largest = best quality
            else:
                src = c["url"]
            cut_clip(src, project / name, start, end - start, is_youtube=(c["source"] == "youtube"))
            row.update(file=name, kind="clip", note=f"{start:.1f}-{end:.1f}s")
            if c["source"] == "youtube" and end - start > 6:
                print(f"! [{bid}] YouTube clip is {end - start:.0f}s - keep borrowed clips short")
        append_source(project, row)
        print(f"[{bid}] -> {row['file']}  ({c['source']}, {row['licence'][:30]})")
    save_library(lib)
    cmd_credits(project)


# ------------------------------------------------------------------ credits

def cmd_credits(project):
    project = Path(project)
    p = project / "sources.csv"
    if not p.exists():
        return
    rows = list(csv.DictReader(open(p)))
    lines, seen = ["CREDITS", ""], set()
    wiki = [r for r in rows if r["source"] == "wikimedia" and not re.match(r"(public domain|pd|cc0)", r["licence"], re.I)]
    if wiki:
        lines.append("Images from Wikimedia Commons:")
        for r in wiki:
            k = r["page"]
            if k in seen:
                continue
            seen.add(k)
            lines.append(f"- \"{r['title']}\" by {r['author']}, {r['licence']} - {r['page']}")
        lines.append("")
    ov = [r for r in rows if r["source"] == "openverse" and not re.match(r"(public domain|cc0)", r["licence"], re.I)]
    if ov:
        lines.append("Openly licensed images (via Openverse):")
        for r in ov:
            if r["page"] not in seen:
                seen.add(r["page"])
                lines.append(f"- \"{r['title']}\" by {r['author']}, {r['licence']} - {r['page']}")
        lines.append("")
    if any(r["source"] == "nasa" for r in rows):
        lines += ["Images courtesy of NASA.", ""]
    arch = [r for r in rows if r["source"] == "archive"]
    if arch:
        lines.append("Archive footage courtesy of the Internet Archive:")
        for r in arch:
            if r["page"] not in seen:
                seen.add(r["page"])
                lines.append(f"- {r['title']} ({r['licence']}) - {r['page']}")
        lines.append("")
    if any(r["source"] in ("pexels", "pixabay") for r in rows):
        lines.append("Stock footage: Pexels and Pixabay contributors.")
    if any(r["source"] == "wayback" for r in rows):
        lines.append("Website captures: Internet Archive Wayback Machine.")
    yt = [r for r in rows if r["source"] == "youtube"]
    if yt:
        lines += ["", "Short clips used for commentary and criticism:"]
        lines += [f"- {r['title']} ({r['author']}) - {r['page']}" for r in yt]
    (project / "credits.txt").write_text("\n".join(lines) + "\n")
    print("credits.txt updated")


# ------------------------------------------------------------------ library

def load_library():
    import library
    return library.load()


def save_library(lib):
    import library
    library.save(lib)


def save_to_library(lib, path, c, beat):
    import library
    library.add(path, {"title": c.get("title", ""), "source": c["source"], "licence": c.get("licence", ""),
                       "author": c.get("author", ""), "page": c.get("page", ""), "media_url": c.get("url", ""),
                       "videos": [Path(path).resolve().parent.parent.name]},
                f"{beat.get('line', '')} {' '.join(beat.get('must_include', []))}", lib)


def cmd_library_search(text):
    import library
    library.search(text)


def cmd_images(query, out):
    """Licensed photos only (Openverse + NASA) as one numbered sheet + images.json, for find_exact.py take."""
    need_pil()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    keep, tiles = [], []
    for fn, lab in [(openverse_images, "openverse"), (nasa_images, "nasa")]:
        for it in safe(lambda: fn(query), lab):
            if len([k for k in keep if k["source"] in (lab, "wikimedia" if lab == "openverse" else lab)]) >= 10:
                break
            try:
                img = fetch_preview(it)
            except Exception:
                continue
            W, H = it.get("width") or img.width, it.get("height") or img.height
            it.update(query=query); keep.append(it)
            tiles.append((img, [f"{len(keep)} {it['source']} {W}x{H}", it["licence"][:40], it["title"][:58]]))
            print(f"IMAGE {len(keep)} {it['source']:9} {W}x{H} | {it['licence'][:22]:22} | {it['title'][:60]} | {it['page'][:80]}")
    (out / "images.json").write_text(json.dumps(keep, indent=1))
    if tiles:
        contact_sheet(tiles, out / "images.jpg", f"Licensed photos: {query}")
        print("sheet:", out / "images.jpg", "| save one with: find_exact.py take <video> " + str(out / "images.json") + " <number> <name> <beat>")
    else:
        print("No licensed photos found.")


# -------------------------------------------------------------------- check

def cmd_check():
    print("Keys:")
    for k, need in [("SERPER_API_KEY", "required"), ("PEXELS_API_KEY", "required"),
                    ("PIXABAY_API_KEY", "optional"), ("WIKI_CONTACT", "required (email or channel URL)")]:
        print(f"  {k:16s} {'OK' if env(k) else 'MISSING'}  ({need})")
    print("Tools:")
    for t in ["ffmpeg", "ffprobe"]:
        print(f"  {t:16s} {'OK' if shutil.which(t) else 'MISSING'}")
    for mod, pipn in [("PIL", "Pillow"), ("yt_dlp", "yt-dlp"), ("playwright", "playwright (optional)"),
                      ("onnxruntime", "onnxruntime"), ("cv2", "opencv-python-headless")]:
        try:
            __import__(mod)
            print(f"  {pipn:16s} OK")
        except ImportError:
            print(f"  {pipn:16s} MISSING -> python3 -m pip install --user {pipn.split()[0]}")
    print("Live tests:")
    print("  openverse ", "OK" if safe(lambda: openverse_images("IBM PC", 3), "openverse") else "FAILED")
    print("  nasa      ", "OK" if safe(lambda: nasa_images("apollo computer", 3), "nasa") else "FAILED")
    if env("COMMONS_DIRECT") == "1":
        print("  wikimedia ", "OK" if safe(lambda: wikimedia_images("IBM PC", 3), "wikimedia") else "FAILED")
    print("  archive   ", "OK" if safe(lambda: http("https://archive.org/advancedsearch.php?q=computer&rows=1&output=json"), "archive") else "FAILED")
    if env("PEXELS_API_KEY"):
        print("  pexels    ", "OK" if safe(lambda: pexels_videos("computer", 3), "pexels") else "FAILED")
    if env("PIXABAY_API_KEY"):
        print("  pixabay   ", "OK" if safe(lambda: pixabay_videos("computer", 3), "pixabay") else "FAILED")
    if env("SERPER_API_KEY"):
        print("  serper    ", "OK" if safe(lambda: serper_images("IBM PC 1981", 5), "serper") else "FAILED")


def main():
    a = sys.argv[1:]
    flags = {x for x in a if x.startswith("--")}
    a = [x for x in a if not x.startswith("--")]
    if not a:
        print(__doc__)
        return
    c = a[0]
    if c == "check":
        cmd_check()
    elif c == "search" and len(a) in (2, 3):
        cmd_search(a[1], a[2].split(",") if len(a) == 3 else None, "--include-unlicensed" in flags)
    elif c == "preview" and len(a) == 4:
        cmd_preview(a[1], a[2], a[3])
    elif c == "pick" and len(a) == 2:
        cmd_pick(a[1])
    elif c == "credits" and len(a) == 2:
        cmd_credits(a[1])
    elif c == "images" and len(a) == 3:
        cmd_images(a[1], a[2])
    elif c == "library-search" and len(a) == 2:
        cmd_library_search(a[1])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
