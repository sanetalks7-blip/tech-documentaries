#!/usr/bin/env python3
"""Voiceover through Lumenon (the user's "GenAI Pro"). Key: GENAIPRO_API_KEY in tools/.env.
  python3 voiceover.py credits
  python3 voiceover.py voices "Igor Radio"
  python3 voiceover.py quote <video_folder>
  python3 voiceover.py make  <video_folder> --voice-id ID [--model multilingual_v2] [--speed 1.0]
                             [--stability 0.75] [--similarity 0.5] [--style 0] --yes
'make' spends credits (measured: 1 per character) and needs --yes, given only after the user agreed."""
import argparse, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
API, UA = "https://lumenon.ai/api", "tts-client/1.0"


def key():
    f = Path(__file__).resolve().parent / ".env"
    for l in f.read_text().splitlines():
        if l.startswith("GENAIPRO_API_KEY=") and l.split("=", 1)[1].strip():
            return l.split("=", 1)[1].strip()
    sys.exit("GENAIPRO_API_KEY missing: run tools/set_keys.py GENAIPRO_API_KEY in the terminal")


def call(path, body=None):
    k = key()
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + k, "User-Agent": UA, "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(r, timeout=60))
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read(300).decode(errors='replace').replace(k, '***')}")


def left():
    now = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())
    return sum(c["amount"] for c in call("/v1/labs/credits") if c["expire_at"] > now)


def text(folder):
    return (Path(folder) / "script.txt").read_text().strip()


def make(a):
    d = Path(a.folder); out = d / "voiceover.mp3"; state = d / ".voice_task"
    if out.exists():
        sys.exit("voiceover.mp3 already exists: rename it first (nothing was spent)")
    t = text(d); before = left()
    if len(t) > before:
        sys.exit(f"Not enough credits: need about {len(t)}, have {before:.0f}")
    if not a.yes:
        sys.exit(f"{len(t)} characters, about {len(t)} of {before:.0f} credits. Re-run with --yes after the user agrees.")
    if state.exists():                       # resume instead of paying twice
        tid = state.read_text()
    else:
        tid = call("/v1/labs/task", {"input": t, "voice_id": a.voice_id, "model_id": a.model, "stability": a.stability,
                                     "similarity": a.similarity, "style": a.style, "speed": a.speed, "use_speaker_boost": True})["task_id"]
        state.write_text(tid)
    for _ in range(240):
        r = call(f"/v1/labs/task/{tid}")
        if r.get("status") == "completed" and r.get("result"):
            break
        if r.get("status") in ("failed", "error") or r.get("error"):
            state.unlink(); sys.exit(f"Voice task failed: {r.get('error') or r.get('status')}")
        time.sleep(5)
    else:
        sys.exit("Still processing. Run the same command again: it resumes without paying twice.")
    out.write_bytes(urllib.request.urlopen(urllib.request.Request(r["result"], headers={"User-Agent": UA}), timeout=180).read())
    state.unlink(); after = left()
    print(f"saved {out}  cost {before - after:.0f} credits, {after:.0f} left")


def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="c", required=True)
    s.add_parser("credits"); v = s.add_parser("voices"); v.add_argument("search")
    q = s.add_parser("quote"); q.add_argument("folder")
    m = s.add_parser("make"); m.add_argument("folder"); m.add_argument("--voice-id", required=True)
    m.add_argument("--model", default="multilingual_v2")
    for n, dflt in (("speed", 1.0), ("stability", .75), ("similarity", .5), ("style", 0.0)):
        m.add_argument("--" + n, type=float, default=dflt)
    m.add_argument("--yes", action="store_true")
    a = p.parse_args()
    if a.c == "credits": print(f"{left():.0f} credits")
    elif a.c == "quote": print(f"{len(text(a.folder))} characters, about that many credits; {left():.0f} available")
    elif a.c == "voices":
        r = call("/v1/labs/voices?include_custom_rates=false&page_size=20&search=" + urllib.parse.quote(a.search))
        for x in r if isinstance(r, list) else r.get("voices", []):
            print(x["voice_id"], "|", x["name"], "|", x.get("gender"), x.get("accent"), x.get("locale"))
    else: make(a)


if __name__ == "__main__":
    main()
