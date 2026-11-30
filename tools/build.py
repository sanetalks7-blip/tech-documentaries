#!/usr/bin/env python3
"""Check, render, mix and QA a video from its edit-plan.json.
  python3 build.py check  <video_folder>                 plan problems only (seconds)
  python3 build.py still  <video_folder> <sec> [<sec>..] real frames for a quick look -> output/stills.jpg
  python3 build.py render <video_folder> [--range a-b]   full render -> output/preview_vN.mp4 (never overwrites)
  python3 build.py qa     <video_folder> <file.mp4>      duration, loudness, black/frozen gaps, contact sheet"""
import json, os, re, shutil, subprocess, sys, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; TPL = ROOT / "template"
os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")
os.environ["PATH"] = f"{Path.home()}/.local/bin:" + os.environ.get("PATH", "")
for n in sorted(Path.home().glob(".local/node-*/bin")): os.environ["PATH"] = f"{n}:{os.environ['PATH']}"
KINDS = {"v", "still", "card", "hero", "title"}; ELS = {"T12", "T3a", "STRIKE", "T2", "T5", "T13"}
run = lambda *a, **k: subprocess.run(list(map(str, a)), **k)


def dur(f): return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f, capture_output=True, text=True).stdout.strip() or 0)


def files(s):
    if s["kind"] == "v": return [f"clips/{s.get('f', s['id'])}.mp4"]
    if s["kind"] == "still": return [f"images/{s['f']}"]
    if s["kind"] in ("card", "hero"): return [f"images/{s['data']['image']}"]
    return []


def check(d):
    plan = json.loads((d / "edit-plan.json").read_text()); err, warn = [], []; S = plan["shots"]; fps = plan["fps"]
    if S[0]["start"] != 0: err.append("first shot must start at 0")
    if abs(S[-1]["end"] - plan["duration"]) > .02: err.append("last shot must end at duration")
    if (d / "voiceover.mp3").exists() and plan["duration"] < dur(d / "voiceover.mp3"): err.append("video is shorter than the voiceover")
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
    texts = [o["text"] for o in plan["overlays"]] + [str(v) for s in S for k, v in s.get("data", {}).items() if k in ("label", "title", "sub")]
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
        for f in files(s): shutil.copy(d / f, pub / plan["slug"] / Path(f).name)
    return pub


def remotion(cmd, d, plan, out, *extra):
    pub = stage(d, plan)
    r = run("npx", "remotion", cmd, "src/index.tsx", "Doc", out, f"--props={(d / 'edit-plan.json').resolve()}", f"--public-dir={pub}", "--log=error", *extra, cwd=TPL)
    if r.returncode: sys.exit("Remotion failed")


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
        remotion("render", d, plan, mute, "--muted", "--codec=h264", "--crf=20", *ex)
        mix(d, plan)
        if ex:
            run("ffmpeg", "-loglevel", "error", "-y", "-i", mute, "-ss", lo / plan["fps"], "-t", (hi - lo) / plan["fps"], "-i", d / "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out, check=True)
            mute.unlink(); print("saved", out); return
        run("ffmpeg", "-loglevel", "error", "-y", "-i", mute, "-i", d / "audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", plan["duration"], out, check=True)
        mute.unlink(); print("saved", out); qa(d, out)


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 2 else print(__doc__)
