#!/usr/bin/env python3
"""Numbered sheet of everything picked: python3 overview.py <video_folder>"""
from PIL import Image, ImageDraw
import glob, os, subprocess, sys, tempfile
V = sys.argv[1].rstrip("/") + "/"; T = tempfile.mkdtemp(); FF = os.path.expanduser("~/.local/bin/ffmpeg")
items = [(os.path.basename(f)[:-4], f) for f in sorted(glob.glob(V + "images/*.jpg"))]
for kind, pat in (("FILM", "media/ia/*.mp4"), ("STOCK", "media/clips/*.mp4")):
    for f in sorted(glob.glob(V + pat)):
        n = os.path.basename(f)[:-4]
        for k, s in enumerate((4, 20, 40, 70) if kind == "FILM" else (3,)):
            o = f"{T}/{n}{k}.jpg"
            subprocess.run([FF, "-y", "-v", "error", "-ss", str(s), "-i", f, "-frames:v", "1", "-vf", "scale=480:-2,format=yuvj420p", o], capture_output=True)
            if os.path.exists(o): items.append((f"{kind} {n} {s}s", o))
            elif k == 0: print("NO FRAME", f)
W, H, C = 236, 176, 8
o = Image.new("RGB", (C * W, ((len(items) + C - 1) // C) * H), (14, 15, 22)); d = ImageDraw.Draw(o)
for i, (n, f) in enumerate(items):
    im = Image.open(f).convert("RGB"); im.thumbnail((W - 8, H - 28)); x, y = (i % C) * W, (i // C) * H
    o.paste(im, (x + 4, y + 22)); d.text((x + 4, y + 6), f"{i+1} {n}", fill="#FDCB01")
o.save(V + "media/picks-overview.jpg", quality=88); print(len(items), o.size)
