#!/usr/bin/env python3
"""Check, render, mix and QA a video from its edit-plan.json.
  python3 build.py check  <video_folder>                 plan problems only (seconds)
  python3 build.py still  <video_folder> <sec> [<sec>..] real frames for a quick look -> output/stills.jpg
  python3 build.py render <video_folder> [--range a-b] [--chapter SEC] [--fresh]
        full render -> output/preview_vN.mp4 (never overwrites). Renders in chapters of ~120 s (cut on shot starts)
        and keeps each one in output/chapters/: next time only chapters whose shots, overlays, media files or
        template code changed are rendered again; the rest are reused and joined without re-encoding.
        --chapter 90 = other chapter length, --fresh = ignore saved chapters.
  python3 build.py qa     <video_folder> <file.mp4>      duration, loudness, black/frozen gaps, contact sheet"""
import hashlib, json, os, re, shutil, subprocess, sys, time, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; TPL = ROOT / "template"
os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")
os.environ["PATH"] = f"{Path.home()}/.local/bin:" + os.environ.get("PATH", "")
for n in sorted(Path.home().glob(".local/node-*/bin")): os.environ["PATH"] = f"{n}:{os.environ['PATH']}"
KINDS = {"v", "still", "card", "hero", "title", "museum", "object", "disc", "machines", "doc", "bars", "flow", "folder", "laser", "margin", "net", "numbers", "quote", "sess", "two", "wave"}; ELS = {"T12", "T3a", "T3b", "T1", "T4", "SUB", "STRIKE", "T2", "T5", "T13"}
run = lambda *a, **k: subprocess.run(list(map(str, a)), **k)


def dur(f): return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f, capture_output=True, text=True).stdout.strip() or 0)


def files(s):
    if s["kind"] == "v": return [f"clips/{s.get('f', s['id'])}.mp4"]
    if s["kind"] == "still": return [f"images/{s['f']}"]
    if s["kind"] in ("card", "hero"): return [f"images/{s['data']['image']}"]
    if s.get("data", {}).get("image"): return [f"images/{s['data']['image']}"]
    return []


def strings(x):
    if isinstance(x, list): return [v for y in x for v in strings(y)]
    if isinstance(x, dict): return [w for k, v in x.items() for w in ([v] if isinstance(v, str) and k in ("label", "title", "sub", "text") else strings(v) if isinstance(v, (list, dict)) else [])]
    return []


def check(d):
    plan = json.loads((d / "edit-plan.json").read_text()); err, warn = [], []; S = plan["shots"]; fps = plan["fps"]
    if S[0]["start"] != 0: err.append("first shot must start at 0")
    if abs(S[-1]["end"] - plan["duration"]) > .02: err.append("last shot must end at duration")
    if not plan.get("partial") and (d / "voiceover.mp3").exists() and plan["duration"] < dur(d / "voiceover.mp3"): err.append("video is shorter than the voiceover")
    short = 0
    for i, s in enumerate(S):
        L = s["end"] - s["start"]
        if s["kind"] not in KINDS: err.append(f"{s['id']}: unknown kind {s['kind']}"); continue
        if i and abs(S[i - 1]["end"] - s["start"]) > 1e-6: err.append(f"gap/overlap before {s['id']}")
        if L > 11: err.append(f"{s['id']}: {L:.1f}s is over 11s")
        short = short + 1 if L < .8 else 0
        if short > 3: warn.append(f"{s['id']}: more than 3 very short shots in a row")
        need = L + (S[i + 1].get("tr", 0) / fps if i + 1 < len(S) else 0)
        if s.get("tr", 0) / fps > L: err.append(f"{s['id']}: dissolve longer than the shot")
        for f in files(s):
            if not (d / f).exists(): err.append(f"{s['id']}: missing {f}")
            elif f.endswith(".mp4") and dur(d / f) + .02 < need: err.append(f"{s['id']}: {f} is {dur(d / f):.2f}s, needs {need:.2f}s (would freeze)")
    words = set(re.findall(r"[a-z0-9]+", (d / "script.txt").read_text().lower()))
    words |= set(plan.get("aliases", {}))              # e.g. {"99": "ninety nine"}: figures the script spells out
    for k, v in plan.get("aliases", {}).items():
        if v.lower() not in re.sub(r"[^a-z0-9]+", " ", (d / "script.txt").read_text().lower()): err.append(f"alias {k!r}: {v!r} is not in the script")
    texts = [o["text"] for o in plan["overlays"]] + [v for s in S for v in strings(s.get("data", {}))]
    for t in texts:
        miss = [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in words]
        if miss: err.append(f"on-screen text not in script: {t!r} ({', '.join(miss)})")
    for o in plan["overlays"]:
        if o["el"] not in ELS: err.append(f"unknown overlay {o['el']}")
    foot = sum(s["end"] - s["start"] for s in S if s.get("footage")) / plan["duration"]
    print(f"{len(S)} shots, {plan['duration']}s, marked footage {foot:.0%}")
    for w in warn: print("warning:", w)
    for e in err: print("PROBLEM:", e)
    if not err: print("plan OK")
    return plan, not err


def stage(d, plan):
    pub = TPL / ".public" / plan["slug"]; shutil.rmtree(pub, ignore_errors=True); (pub / plan["slug"]).mkdir(parents=True)
    for g in (TPL / "assets").glob("grain*.png"): shutil.copy(g, pub)
    for s in plan["shots"]:
        for f in files(s):
            t = pub / plan["slug"] / Path(f).name
            if t.exists(): continue
            try: os.link(d / f, t)                     # instant, no extra disk; copy if another disk
            except OSError: shutil.copy(d / f, t)
    return pub


def remotion(cmd, d, plan, out, *extra):
    pub = stage(d, plan)
    r = run("npx", "remotion", cmd, "src/index.tsx", "Doc", out, f"--props={(d / 'edit-plan.json').resolve()}", f"--public-dir={pub}", "--log=error", *extra, cwd=TPL)
    if r.returncode: sys.exit("Remotion failed")


RENDER_ARGS = ["--muted", "--codec=h264", "--crf=20"]


def template_hash():
    h = hashlib.sha1()
    for f in sorted([*(TPL / "src").rglob("*"), *(TPL / "assets").rglob("*"), TPL / "package.json"]):
        if f.is_file() and f.name != "plan.json": h.update(str(f.relative_to(TPL)).encode()); h.update(f.read_bytes())
    return h.hexdigest()


def chapters(plan, size):
    """Chapter edges on shot starts, about `size` seconds apart; the last chapter is never tiny."""
    cuts, D = [0.0], plan["duration"]
    for s in plan["shots"][1:]:
        if s["start"] - cuts[-1] >= size and D - s["start"] >= size / 3: cuts.append(s["start"])
    return list(zip(cuts, cuts[1:] + [D]))


def chapter_key(d, plan, a, b, tpl):
    """Everything that can change the pixels of seconds a-b: nearby shots (dissolves reach across edges), overlays,
    the media files they use (size + time changed), plan-wide settings, template code and encoder settings."""
    pad = 2.0; S = [s for s in plan["shots"] if s["end"] > a - pad and s["start"] < b + pad]
    O = [o for o in plan["overlays"] if o["end"] > a - pad and o["start"] < b + pad]
    st = [(f, (d / f).stat().st_size, (d / f).stat().st_mtime_ns) for s in S for f in files(s)]
    g = {k: v for k, v in plan.items() if k not in ("shots", "overlays", "aliases")}
    return hashlib.sha1(json.dumps([g, a, b, S, O, st, tpl, RENDER_ARGS], sort_keys=True).encode()).hexdigest()[:16]


def render_chapters(d, plan, mute, size, fresh):
    fps = plan["fps"]; total = round(plan["duration"] * fps); cdir = d / "output/chapters"; cdir.mkdir(parents=True, exist_ok=True)
    tpl = template_hash(); parts = []
    for a, b in chapters(plan, size):
        lo, hi = round(a * fps), (round(b * fps) if b < plan["duration"] else total)
        parts.append((a, b, lo, hi, cdir / f"{lo:06d}-{hi:06d}_{chapter_key(d, plan, a, b, tpl)}.mp4"))
    todo = [x for x in parts if fresh or not x[4].exists()]
    print(f"{len(parts)} chapters: {len(parts) - len(todo)} reused, {len(todo)} to render")
    if todo:
        pub = stage(d, plan); bundle = TPL / ".bundle" / plan["slug"]; shutil.rmtree(bundle, ignore_errors=True)
        r = run("npx", "remotion", "bundle", "src/index.tsx", f"--public-dir={pub}", f"--out-dir={bundle}", "--log=error", cwd=TPL)
        if r.returncode: sys.exit("Remotion bundle failed")
        for k, (a, b, lo, hi, f) in enumerate(todo, 1):
            t0 = time.time(); tmp = f.with_suffix(".part.mp4")
            print(f"  chapter {k}/{len(todo)}: {int(a) // 60}:{int(a) % 60:02d}-{int(b) // 60}:{int(b) % 60:02d}", end="", flush=True)
            r = run("npx", "remotion", "render", bundle, "Doc", tmp, f"--props={(d / 'edit-plan.json').resolve()}", "--log=error",
                    *RENDER_ARGS, f"--frames={lo}-{hi - 1}", cwd=TPL)
            if r.returncode: sys.exit(f"\nRemotion failed on chapter {a:.0f}-{b:.0f}s (finished chapters are kept; run again to continue)")
            tmp.rename(f); print(f"  {time.time() - t0:.0f}s")
        shutil.rmtree(bundle, ignore_errors=True)
    keep = {x[4] for x in parts}
    for f in cdir.glob("*.mp4"):
        if f not in keep: f.unlink()                   # chapters from older plans; finished previews stay in output/
    lst = cdir / "list.txt"; lst.write_text("".join(f"file '{x[4].name}'\n" for x in parts))
    run("ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mute, check=True)
    n = run("ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", mute, capture_output=True, text=True).stdout.strip()
    if str(total) != n: print(f"PROBLEM: joined video has {n} frames, expected {total}. Run again with --fresh.")


def sfx(d, plan):
    import numpy as np
    sr = 44100; t = np.zeros(int(sr * plan["duration"]) + sr); rng = np.random.default_rng(1984)
    def add(at, x): i = int(at * sr); t[i:i + len(x)] += x[:max(0, len(t) - i)]
    for o in plan["overlays"]:
        if o["el"] == "T12":
            for k in range(len(o["text"])):
                n = int(.045 * sr); add(o["start"] + .45 + .17 * k, (.1 + .02 * rng.random()) * rng.normal(0, 1, n) * np.exp(-np.arange(n) / (.006 * sr)))
        if o["el"] == "T13":
            n = int(.3 * sr); add(o["start"], .05 * rng.normal(0, 1, n) * (np.sin(2 * np.pi * 23 * np.arange(n) / sr) > 0) * np.exp(-np.arange(n) / (.1 * sr)))
    w = wave.open(str(d / "audio/sfx.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((t.clip(-1, 1) * 32767).astype("<i2").tobytes()); w.close()


def mix(d, plan):
    (d / "audio").mkdir(exist_ok=True); sfx(d, plan); v = d / "voiceover.mp3"; D = plan["duration"]
    e = run("ffmpeg", "-hide_banner", "-i", v, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-", capture_output=True, text=True).stderr
    m = json.loads(e[e.rindex("{"):e.rindex("}") + 1])
    vf = f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000,apad=whole_dur={D}"
    ins = ["-i", v, "-i", d / "audio/sfx.wav"]; g = f"[0:a]{vf}[v];[1:a]aresample=48000[s]"; lab = "[v][s]"; n = 2
    music = next((d / f"music.{x}" for x in ("mp3", "wav", "m4a") if (d / f"music.{x}").exists()), None)
    if music:                                       # a licensed track the user supplied: about 28 dB under the voice
        ins += ["-stream_loop", "-1", "-i", music]; g += f";[2:a]loudnorm=I=-43:TP=-12,aresample=48000,afade=t=out:st={D - 3}:d=3[m]"; lab += "[m]"; n = 3
    run("ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", f"{g};{lab}amix=inputs={n}:duration=first:normalize=0,alimiter=limit=0.84:level=false[a]", "-map", "[a]", "-ac", 2, "-t", D, d / "audio/mix.wav", check=True)


def qa(d, f):
    e = run("ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.15:pix_th=0.04,freezedetect=n=-70dB:d=0.5", "-af", "ebur128", "-f", "null", "-", capture_output=True, text=True).stderr
    D = dur(f); I = re.findall(r"\bI:\s+(-?[\d.]+) LUFS", e)[-1]
    print(f"{D:.1f}s, {I} LUFS {'OK' if -16 <= float(I) <= -14 else 'OUT OF -14..-16'}")
    for x in re.findall(r"black_start:\S+ black_end:\S+|freeze_start: \S+", e): print("look at:", x)
    step = max(1, D / 70); out = d / "output" / (Path(f).stem + "_sheet.jpg")
    run("ffmpeg", "-loglevel", "error", "-y", "-i", f, "-vf", f"fps=1/{step},scale=320:180,tile=7x10", "-frames:v", 1, "-update", 1, out); print("sheet:", out, f"(1 frame per {step:.1f}s)")


def main(a):
    d = Path(a[1]).resolve()
    if a[0] == "qa": return qa(d, Path(a[2]).resolve())
    plan, ok = check(d)
    if a[0] == "check" or not ok: sys.exit(0 if ok else 1)
    (d / "output").mkdir(exist_ok=True)
    if a[0] == "still":
        from PIL import Image
        L = []
        for t in a[2:]:
            o = d / "output" / f".s{t}.png"; remotion("still", d, plan, o, f"--frame={int(float(t) * plan['fps'])}"); L.append(o)
        sh = Image.new("RGB", (1600, 450 * ((len(L) + 1) // 2)))
        for k, o in enumerate(L): sh.paste(Image.open(o).convert("RGB").resize((800, 450)), ((k % 2) * 800, (k // 2) * 450)); o.unlink()
        sh.save(d / "output/stills.jpg"); print("saved", d / "output/stills.jpg")
    elif a[0] == "render":
        n = 1 + max([int(x) for f in (d / "output").glob("preview*.mp4") for x in re.findall(r"_v(\d+)", f.stem) or ["1"]] or [0])
        mute, out = d / "output/.mute.mp4", d / "output" / f"preview_v{n}.mp4"; ex = []
        if "--range" in a:
            lo, hi = [int(float(x) * plan["fps"]) for x in a[a.index("--range") + 1].split("-")]; ex = [f"--frames={lo}-{hi - 1}"]; out = d / "output/range_test.mp4"
        if ex: remotion("render", d, plan, mute, *RENDER_ARGS, *ex)
        else: render_chapters(d, plan, mute, float(a[a.index("--chapter") + 1]) if "--chapter" in a else 120, "--fresh" in a)
        mix(d, plan)
        if ex:
            run("ffmpeg", "-loglevel", "error", "-y", "-i", mute, "-ss", lo / plan["fps"], "-t", (hi - lo) / plan["fps"], "-i", d / "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out, check=True)
            mute.unlink(); print("saved", out); return
        run("ffmpeg", "-loglevel", "error", "-y", "-i", mute, "-i", d / "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", plan["duration"], out, check=True)
        mute.unlink(); print("saved", out); qa(d, out)


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 2 else print(__doc__)
