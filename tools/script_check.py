#!/usr/bin/env python3
"""Check a script: length against the target, and wording copied from reference transcripts.
  python3 script_check.py <video_folder> [--words 1500 | --minutes 10] [--wpm 155]
Reads script.txt and references/*.txt. Flags any run of 7+ identical words."""
import argparse, re, sys
from pathlib import Path
N = 7
norm = lambda s: re.findall(r"[a-z0-9']+", s.lower())


def main():
    p = argparse.ArgumentParser(); p.add_argument("folder"); p.add_argument("--words", type=int)
    p.add_argument("--minutes", type=float); p.add_argument("--wpm", type=int, default=155); a = p.parse_args()
    d = Path(a.folder); raw = (d / "script.txt").read_text(); w = norm(raw); n = len(raw.split())
    print(f"{n} words, {len(raw.strip())} characters, about {n / a.wpm:.1f} min at {a.wpm} wpm")
    bad = False
    target = a.words or (a.minutes and a.minutes * a.wpm)
    if target:
        off = (n - target) / target * 100
        ok = abs(off) <= 5; bad |= not ok
        print(f"target {target:.0f} words: {off:+.1f}%  {'OK' if ok else 'OUT OF RANGE (5%)'}")
    if re.search(r"\d+:\d\d|\[[^\]]*\]|^\s*#", raw, re.M):
        bad = True; print("! timestamps, [notes] or # headings found: the voice would read them aloud")
    for f in sorted((d / "references").glob("*.txt")):
        r = norm(f.read_text()); grams = {tuple(r[i:i + N]) for i in range(len(r) - N + 1)}
        hits, i = [], 0
        while i <= len(w) - N:
            if tuple(w[i:i + N]) in grams:
                j = i + N
                while j < len(w) and tuple(w[j - N + 1:j + 1]) in grams: j += 1
                hits.append(" ".join(w[i:j])); i = j
            else: i += 1
        bad |= bool(hits)
        print(f"{f.name}: {len(hits)} copied passages")
        for h in hits[:10]: print("   ->", h)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
