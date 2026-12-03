#!/usr/bin/env python3
"""
Animated map clip for tech documentaries.

  python3 map.py out.mp4 --focus "Canada" [--highlight "Canada,Taiwan"]
                 [--pins "Markham, Ontario:43.86,-79.34;Taipei:25.03,121.56"]
                 [--route "Markham, Ontario>Taipei"] [--style dark|paper|satellite]
                 [--seconds 4] [--start world|<country>] [--title "ATI GOES GLOBAL"]

- Starts wide and slowly pushes in to the focus country (or between pins).
- Highlighted countries fill in, pins pop in with labels, an optional route line draws on.
- Borders: Natural Earth (public domain). Satellite style: NASA Blue Marble (public domain).
"""
import argparse
import os
import json
import math
import subprocess
import sys
from pathlib import Path

os.environ["PATH"] = f"{Path.home()}/.local/bin:" + os.environ.get("PATH", "")      # ffmpeg, yt-dlp
os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")                    # static ffmpeg has no CA list

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOL_DIR = Path(__file__).resolve().parent
GEO = TOOL_DIR / "data" / "ne_50m_admin_0_countries.geojson"
GEO_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
           "geojson/ne_50m_admin_0_countries.geojson")
BM = TOOL_DIR / "data" / "blue_marble_5400.jpg"
BM_URL = ("https://eoimages.gsfc.nasa.gov/images/imagerecords/73000/73909/"
          "world.topo.bathy.200412.3x5400x2700.jpg")

STYLES = {  # colours from the channel style system
    "dark":      dict(bg="#0E0F16", land="#1C2030", border="#3A4058", hi="#D27D02", hi_border="#F2B24C",
                      text="#EBE3D2", pin="#EBE3D2", route="#D27D02", shadow=True),
    "paper":     dict(bg="#E8DABE", land="#D9C5A4", border="#9C8A66", hi="#9E2A1E", hi_border="#5A160F",
                      text="#1C1A17", pin="#1C1A17", route="#9E2A1E", shadow=False),
    "satellite": dict(bg="#05070D", land=None, border="#FFFFFF55", hi="#D27D0288", hi_border="#F2B24C",
                      text="#FFFFFF", pin="#FFFFFF", route="#F2B24C", shadow=True),
}


def fetch(url, dest):
    import urllib.request
    dest.parent.mkdir(parents=True, exist_ok=True)
    print("downloading", dest.name, "(once)...")
    req = urllib.request.Request(url, headers={"User-Agent": "TechDocMap/1.0"})
    dest.write_bytes(urllib.request.urlopen(req, timeout=300).read())


def load_world():
    if not GEO.exists():
        fetch(GEO_URL, GEO)
    feats = json.loads(GEO.read_text())["features"]
    world = []
    for f in feats:
        p = f["properties"]
        names = {str(p.get(k, "")).lower() for k in ("ADMIN", "NAME", "NAME_LONG", "SOVEREIGNT", "ISO_A3", "ADM0_A3")}
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        world.append({"names": names, "name": p.get("NAME", ""), "polys": polys})
    return world


def country(world, name):
    n = name.strip().lower()
    for c in world:
        if n in c["names"]:
            return c
    sys.exit(f"Country not found: {name}")


def bbox_of(c):
    xs, ys = [], []
    for poly in c["polys"]:
        ring = poly[0]
        # skip tiny far-away islands when measuring the main body (keeps France = mainland, US = lower 48 + AK)
        if len(ring) < 12 and len(c["polys"]) > 3:
            continue
        xs += [p[0] for p in ring]
        ys += [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def fit_view(b, aspect, pad=0.25):
    x0, y0, x1, y1 = b
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * (1 + pad * 2), (y1 - y0) * (1 + pad * 2)
    w = max(w, h * aspect, 8)
    return cx, cy, w                       # centre lon, centre lat, width in degrees


def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))


def font(size, serif=True, italic=False):
    cands = (["/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/Library/Fonts/PlayfairDisplay-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"] if serif else
             ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"])
    if italic:
        cands = ["/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf"] + cands
    for f in cands:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def render(out, focus=None, highlight=(), pins=(), route=None, style="dark", seconds=4.0,
           start="world", title=None, fps=30, W=1920, H=1080, view=None):
    st = STYLES[style]
    world = load_world()
    aspect = W / H
    if view:
        end_view = fit_view(tuple(view), aspect)
    elif pins and not focus:
        xs, ys = [p[2] for p in pins], [p[1] for p in pins]
        end_view = fit_view((min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3), aspect, 0.35)
    else:
        end_view = fit_view(bbox_of(country(world, focus)), aspect)
    start_view = (end_view[0], max(min(end_view[1], 50), -40), 330) if start == "world" else \
        fit_view(bbox_of(country(world, start)), aspect, 0.6)
    hi_set = [country(world, h) for h in highlight]
    sat = None
    if style == "satellite":
        if not BM.exists():
            fetch(BM_URL, BM)
        sat = Image.open(BM).convert("RGB")

    S = 2                                   # draw at 2x then downscale = smooth edges
    n = int(seconds * fps)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "17",
                           "-preset", "medium", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in range(n):
        t = f / max(n - 1, 1)
        e = ease(min(t / 0.8, 1))                       # camera arrives at 80%, then drifts slowly
        lw = math.exp(math.log(start_view[2]) + (math.log(end_view[2]) - math.log(start_view[2])) * e)
        lw *= 1 - 0.03 * max(0, t - 0.8) / 0.2          # tiny extra push at the end
        cx = start_view[0] + (end_view[0] - start_view[0]) * e
        cy = start_view[1] + (end_view[1] - start_view[1]) * e
        lh = lw / aspect
        # keep the camera inside the map (no empty space past the date line or the poles)
        if lw < 360:
            cx = min(max(cx, -180 + lw / 2), 180 - lw / 2)
        else:
            cx = 0
        if lh < 170:
            cy = min(max(cy, -85 + lh / 2), 85 - lh / 2)
        sx, sy = W * S / lw, H * S / lh

        def P(lon, lat):
            return ((lon - cx) * sx + W * S / 2, (cy - lat) * sy + H * S / 2)

        if sat is not None:
            bw, bh = sat.size
            x0, x1 = (cx - lw / 2 + 180) / 360 * bw, (cx + lw / 2 + 180) / 360 * bw
            y0, y1 = (90 - (cy + lh / 2)) / 180 * bh, (90 - (cy - lh / 2)) / 180 * bh
            canvas = sat.crop((int(x0), int(y0), int(x1), int(y1))).resize((W * S, H * S), Image.BICUBIC)
            canvas = Image.blend(canvas, Image.new("RGB", canvas.size, st["bg"]), 0.25)
        else:
            canvas = Image.new("RGB", (W * S, H * S), st["bg"])
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for c in world:
            for poly in c["polys"]:
                pts = [P(x, y) for x, y in poly[0]]
                if max(p[0] for p in pts) < 0 or min(p[0] for p in pts) > W * S:
                    continue
                if st["land"]:
                    d.polygon(pts, fill=st["land"])
                d.line(pts + [pts[0]], fill=st["border"], width=max(1, S))
        # highlight fades in from 25% to 55% of the clip
        a = ease((t - 0.25) / 0.3)
        if a > 0:
            hl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            hd = ImageDraw.Draw(hl)
            for c in hi_set:
                for poly in c["polys"]:
                    pts = [P(x, y) for x, y in poly[0]]
                    hd.polygon(pts, fill=st["hi"])
                    hd.line(pts + [pts[0]], fill=st["hi_border"], width=2 * S)
            hl.putalpha(hl.getchannel("A").point(lambda v: int(v * a)))
            layer = Image.alpha_composite(layer, hl)
            d = ImageDraw.Draw(layer)
        # route draws on from 45% to 85%
        if route:
            (a_lon, a_lat), (b_lon, b_lat) = route
            r = ease((t - 0.45) / 0.4)
            if r > 0:
                steps = 60
                pts = []
                for i in range(int(steps * r) + 1):
                    u = i / steps
                    lon = a_lon + (b_lon - a_lon) * u
                    lat = a_lat + (b_lat - a_lat) * u + math.sin(math.pi * u) * abs(b_lon - a_lon) * 0.12
                    pts.append(P(lon, lat))
                if len(pts) > 1:
                    d.line(pts, fill=st["route"], width=4 * S, joint="curve")
        # pins pop in one after another from 40%
        for i, (label, lat, lon) in enumerate(pins):
            pa = ease((t - 0.40 - i * 0.12) / 0.12)
            if pa <= 0:
                continue
            x, y = P(lon, lat)
            rad = 9 * S * (0.6 + 0.4 * pa)
            ring = 9 * S + 26 * S * ((t * 1.3 + i * 0.3) % 1)
            d.ellipse((x - ring, y - ring, x + ring, y + ring), outline=st["pin"] + "55", width=2 * S)
            d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=st["pin"])
            fnt = font(int(34 * S), serif=True, italic=True)
            tx, ty = x + 20 * S, y - 22 * S
            if st["shadow"]:
                d.text((tx + 2 * S, ty + 2 * S), label, font=fnt, fill=(0, 0, 0, int(160 * pa)))
            col = st["text"].lstrip("#")
            d.text((tx, ty), label, font=fnt, fill=tuple(int(col[k:k + 2], 16) for k in (0, 2, 4)) + (int(255 * pa),))
        canvas = Image.alpha_composite(canvas.convert("RGBA"), layer)
        if title:
            ta = ease((t - 0.1) / 0.2)
            td = ImageDraw.Draw(canvas)
            fnt = font(int(64 * S))
            tw = td.textlength(title, font=fnt)
            col = st["text"].lstrip("#")
            td.text(((W * S - tw) / 2, 70 * S), title, font=fnt,
                    fill=tuple(int(col[k:k + 2], 16) for k in (0, 2, 4)) + (int(255 * ta),))
        # vignette
        frame = canvas.convert("RGB").resize((W, H), Image.LANCZOS)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    print("saved", out)


def parse_pins(s):
    out = []
    for part in filter(None, (s or "").split(";")):
        label, coords = part.rsplit(":", 1)
        lat, lon = map(float, coords.split(","))
        out.append((label.strip(), lat, lon))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--focus")
    ap.add_argument("--highlight", default="")
    ap.add_argument("--pins", default="")
    ap.add_argument("--route", help='"Label A>Label B" using two pin labels')
    ap.add_argument("--style", default="dark", choices=list(STYLES))
    ap.add_argument("--seconds", type=float, default=4.0)
    ap.add_argument("--start", default="world")
    ap.add_argument("--title"); ap.add_argument("--view", help="lon0,lat0,lon1,lat1")
    a = ap.parse_args()
    pins = parse_pins(a.pins)
    route = None
    if a.route:
        A, B = [x.strip() for x in a.route.split(">")]
        pa = next(p for p in pins if p[0] == A)
        pb = next(p for p in pins if p[0] == B)
        route = ((pa[2], pa[1]), (pb[2], pb[1]))
    if not a.focus and not pins:
        sys.exit("Give --focus or --pins")
    render(a.out, a.focus, [h for h in a.highlight.split(",") if h.strip()], pins, route,
           a.style, a.seconds, a.start, a.title, view=[float(x) for x in a.view.split(",")] if a.view else None)


if __name__ == "__main__":
    main()
