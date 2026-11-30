#!/usr/bin/env python3
"""Word timings: voiceover.mp3 -> words.json, then compare with script.txt.
  ~/.local/python/bin/python3 timing.py <video_folder> [audio_or_video]      (that Python has faster_whisper)"""
import difflib, json, re, sys
from pathlib import Path
from faster_whisper import WhisperModel
d = Path(sys.argv[1]); src = Path(sys.argv[2]) if len(sys.argv) > 2 else d / "voiceover.mp3"
segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(str(src), word_timestamps=True)
w = [{"word": x.word.strip(), "start": round(float(x.start), 3), "end": round(float(x.end), 3)} for s in segs for x in s.words]
if len(sys.argv) > 2:                                   # sync check of a finished video
    a = json.loads((d / "words.json").read_text())["words"]
    drift = max(abs(p["start"] - q["start"]) for p, q in zip(a, w)) if len(a) == len(w) else None
    print(f"{len(w)} words heard, {len(a)} expected, max drift {drift}"); sys.exit()
(d / "words.json").write_text(json.dumps({"words": w}, indent=1))
tok = lambda s: [x for x in re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()]
a, b = tok((d / "script.txt").read_text()), tok(" ".join(x["word"] for x in w))
print(f"{len(w)} words, {w[-1]['end']:.1f} s")
for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if op != "equal": print("differs:", a[i:j], "->", b[k:l])
line = ""
for x in w:
    line += " " + x["word"]
    if x["word"][-1:] in ".,?!;:": print(f"{x['end']:8.2f} {line}"); line = ""
if line: print(f"{w[-1]['end']:8.2f} {line}")
