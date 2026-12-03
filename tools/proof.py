#!/usr/bin/env python3
"""Proof sheets: one frame (85% through) of each graphic/captioned shot. python3 proof.py <video_folder> [all|ids...] -> output/proof_N.jpg"""
import json, sys, os, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); import build as b
from PIL import Image, ImageDraw
d = Path(sys.argv[1]).resolve(); plan = json.loads((d / "edit-plan.json").read_text()); want = sys.argv[2:]
pub = b.stage(d, plan); out = d / "output/.proof"; out.mkdir(parents=True, exist_ok=True); bun = b.TPL / ".bundle"
subprocess.run(["npx", "remotion", "bundle", "src/index.tsx", f"--out-dir={bun}", f"--public-dir={pub}", "--log=error"], cwd=b.TPL, check=True)
cap = lambda s: any(o["start"] < s["end"] - .2 and o["end"] > s["start"] + .2 and o["el"] != "T13" for o in plan["overlays"])
L = [s for s in plan["shots"] if (want and (want == ["all"] or s["id"] in want)) or (not want and (s["kind"] not in ("v", "still") or cap(s)))]
def one(s):
    t = s["start"] + (s["end"] - s["start"]) * (.85 if s["kind"] != "v" else .6); o = out / f"{s['id']}.jpg"
    subprocess.run(["npx", "remotion", "still", str(bun), "Doc", str(o), f"--props={d / 'edit-plan.json'}", f"--frame={int(t * plan['fps'])}", "--scale=0.25", "--image-format=jpeg", "--log=error"], cwd=b.TPL, capture_output=True)
    return s, o
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, L))
for k in range(0, len(R), 48):
    sh = Image.new("RGB", (6 * 320, 8 * 196), "black"); dr = ImageDraw.Draw(sh)
    for i, (s, o) in enumerate(R[k:k + 48]):
        x, y = (i % 6) * 320, (i // 6) * 196
        if o.exists(): sh.paste(Image.open(o).resize((320, 180)), (x, y + 16))
        dr.text((x + 3, y + 2), f"{s['id']} {s['start']:.0f}s {s['kind']}", fill="yellow")
    sh.save(d / f"output/proof_{k // 48 + 1}.jpg", quality=88); print(d / f"output/proof_{k // 48 + 1}.jpg")
