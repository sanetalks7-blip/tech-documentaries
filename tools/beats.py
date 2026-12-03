#!/usr/bin/env python3
"""Split words.json into shot-length beats, cutting at pauses and punctuation. python3 beats.py <video_folder> [target_seconds]"""
import json, sys
from pathlib import Path
d = Path(sys.argv[1]); target = float(sys.argv[2]) if len(sys.argv) > 2 else 4.6
w = json.loads((d / "words.json").read_text()); w = w if isinstance(w, list) else w["words"]
beats, i = [], 0
while i < len(w):
    best, j = None, i
    while j < len(w) and w[j]["end"] - w[i]["start"] < 9.5:
        gap = (w[j + 1]["start"] - w[j]["end"]) if j + 1 < len(w) else 9
        p = w[j]["word"].strip()[-1:]
        bonus = 3 if p in ".?!" else 1.6 if p in ",;:" else 0
        dur = w[j]["end"] - w[i]["start"]
        score = min(gap, 1.0) * 3 + bonus - abs(dur - target) * .8 - (6 if dur < 1.6 else 0)
        if best is None or score > best[0]: best = (score, j)
        j += 1
    j = best[1]
    beats.append((i, j)); i = j + 1
out = []
for n, (a, b) in enumerate(beats):
    start = 0 if n == 0 else out[-1]["end"]
    end = (w[b]["end"] + w[b + 1]["start"]) / 2 if b + 1 < len(w) else w[b]["end"]
    out.append({"n": n + 1, "start": round(start, 2), "end": round(end, 2), "text": " ".join(x["word"].strip() for x in w[a:b + 1])})
(d / "beats.json").write_text(json.dumps(out, indent=0))
for b in out: print(b["n"], f'{b["start"]:.1f}', f'{b["end"]-b["start"]:.1f}', b["text"])
