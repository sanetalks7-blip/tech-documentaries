#!/usr/bin/env python3
"""Shared media library: every photo and clip used in a video is kept in media-library/ so later videos can
reuse it straight from this Mac (no new search, no new download, licence info kept with it).
  python3 library.py search "<words>" [--kind image|clip] [--sheet out.jpg]   find saved media (sheet = picture board)
  python3 library.py use    <video_folder> <library_path> <name> <beat>       copy into images/ or clips/ + log in sources.csv
  python3 library.py import <video_folder>                                    save every file in that video's sources.csv
  python3 library.py list   [--kind image|clip]                               everything, newest first
Files are hard-linked when possible, so the library takes no extra disk space for media that is still in a video folder."""
import csv, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "media-library"; INDEX = LIB / "index.json"
os.environ["PATH"] = f"{Path.home()}/.local/bin:" + os.environ.get("PATH", "")
IMG = (".jpg", ".jpeg", ".png", ".webp"); VID = (".mp4", ".mov", ".m4v", ".webm")
STOP = {"the", "and", "for", "with", "from", "this", "that", "jpg", "png", "mp4", "file", "image", "photo", "www", "com", "https", "http"}


def words(t): return [w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 2 and w not in STOP]


def load():
    lib = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    moved = False
    for k in [k for k in lib if "/" not in k]:          # old flat layout -> images/
        (LIB / "images").mkdir(parents=True, exist_ok=True)
        if (LIB / k).exists(): shutil.move(LIB / k, LIB / "images" / k)
        lib["images/" + k] = dict(lib.pop(k), kind="image"); moved = True
    if moved: save(lib)
    return lib


def save(lib):
    LIB.mkdir(exist_ok=True); tmp = INDEX.with_suffix(".tmp"); tmp.write_text(json.dumps(lib, indent=1)); tmp.replace(INDEX)


def sha(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def link(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists(): return
    try: os.link(src, dst)
    except OSError: shutil.copy2(src, dst)


def kind_of(p): return "clip" if Path(p).suffix.lower() in VID else "image" if Path(p).suffix.lower() in IMG else "other"


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    try: return round(float(r.stdout.strip()), 2)
    except ValueError: return 0


def add(path, meta, tags="", lib=None):
    """Save one file with its source/licence. Same file twice = one entry with merged tags. Returns its library path."""
    path = Path(path); own = lib is None; lib = load() if own else lib
    if not path.exists(): return None
    h = sha(path); k = kind_of(path)
    old = next((r for r, m in lib.items() if m.get("sha1") == h), None)
    t = set(words(" ".join([meta.get("title", ""), meta.get("author", ""), tags])))
    if old:
        lib[old]["tags"] = sorted(set(lib[old]["tags"]) | t)
        for f in ("videos",): lib[old][f] = sorted(set(lib[old].get(f, [])) | set(meta.get(f, [])))
        rel = old
    else:
        name = (re.sub(r"[^a-z0-9]+", "_", (meta.get("title") or path.stem).lower()).strip("_")[:50] or "media") + f"_{h[:8]}{path.suffix.lower()}"
        rel = f"{k}s/{name}"; link(path, LIB / rel)
        lib[rel] = {"kind": k, "tags": sorted(t), "sha1": h, "added": time.strftime("%Y-%m-%d"),
                    **{f: meta.get(f, "") for f in ("title", "source", "author", "licence", "page", "media_url", "note")},
                    "videos": sorted(set(meta.get("videos", [])))}
        if k == "clip": lib[rel]["seconds"] = dur(path)
    if own: save(lib)
    return rel


def import_video(folder):
    d = Path(folder).resolve(); src = d / "sources.csv"
    if not src.exists(): sys.exit(f"No sources.csv in {d}")
    lines = {}
    for f in ("shotlist.json", "beats.json"):
        if (d / f).exists():
            j = json.loads((d / f).read_text()); j = j.get("beats", j) if isinstance(j, dict) else j
            for b in j if isinstance(j, list) else []:
                if isinstance(b, dict) and "id" in b: lines[str(b["id"])] = " ".join(str(b.get(x, "")) for x in ("line", "text", "exact", "what"))
    lib = load(); n0 = len(lib); done = 0
    for r in csv.DictReader(open(src)):
        p = d / r["file"]
        if not r.get("file") or not p.exists() or kind_of(p) == "other": continue
        add(p, dict(r, videos=[d.name]), f"{r.get('beat', '')} {lines.get(str(r.get('beat')), '')} {d.name.replace('-', ' ')}", lib); done += 1
    save(lib); print(f"{done} files from {d.name}: {len(lib) - n0} new in the library, the rest already there ({len(lib)} total)")


def find(text, kind=None, n=24, strict=False):
    """strict: at least 2 query words must match (1 for a one-word query), so 'Motorola DynaTAC' skips other Motorola parts."""
    q = set(words(text)); lib = load(); hits = []; need = min(2, len(q)) if strict else 0
    for rel, m in lib.items():
        if kind and m.get("kind") != kind: continue
        title = (m.get("title") or "").lower()
        s = len(q & set(m["tags"])) + 0.5 * sum(w in title for w in q)
        if s and len(q & (set(m['tags']) | set(words(title)))) >= need: hits.append((s, rel, m))
    return sorted(hits, key=lambda x: -x[0])[:n]


def warn(m): return "" if re.match(r"(public domain|pd|cc0|cc[- ]?by|pixabay|pexels|by\b|by-sa)", m.get("licence", ""), re.I) else "  LICENCE UNCLEAR"


def search(text, kind=None, sheet=None):
    hits = find(text, kind)
    if not hits: return print("No matches in the library.")
    for i, (s, rel, m) in enumerate(hits, 1):
        extra = f"{m.get('seconds', 0):.1f}s" if m["kind"] == "clip" else ""
        print(f"{i:2} {rel}  {extra} | {m.get('title', '')[:60]} | {m.get('source')} {m.get('licence', '')[:28]}{warn(m)} | used in {', '.join(m.get('videos', [])) or '-'}")
    if sheet: board(hits, sheet)


def board(hits, out):
    from PIL import Image, ImageDraw, ImageFont
    w, h, cols = 380, 214, 4; o = Image.new("RGB", (cols * w, ((len(hits) + cols - 1) // cols) * (h + 24)), "black"); d = ImageDraw.Draw(o)
    try: fnt = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
    except OSError: fnt = ImageFont.load_default()
    for i, (_, rel, m) in enumerate(hits):
        p = LIB / rel; x, y = (i % cols) * w, (i // cols) * (h + 24)
        try:
            if m["kind"] == "clip":
                f = Path(out).with_suffix(f".{i}.jpg")
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(min(1, m.get("seconds", 2) / 2)), "-i", str(p), "-frames:v", "1", str(f)], check=True)
                im = Image.open(f).convert("RGB"); f.unlink()
            else: im = Image.open(p).convert("RGB")
            im.thumbnail((w - 4, h)); o.paste(im, (x, y + 22))
        except Exception: pass
        d.text((x + 3, y + 3), f"{i + 1} {'CLIP ' if m['kind'] == 'clip' else ''}{m.get('title', '')[:40]}", fill="yellow", font=fnt)
    o.save(out, quality=85); print("sheet:", out)


def use(folder, rel, name, beat):
    d = Path(folder).resolve(); lib = load()
    if rel not in lib: sys.exit(f"Not in the library: {rel} (copy the path from  library.py search)")
    m = lib[rel]; ext = Path(rel).suffix; sub = "clips" if m["kind"] == "clip" else "images"
    out = d / sub / f"{name}{'.mp4' if sub == 'clips' else ext}"
    if out.exists(): sys.exit(f"{out} already exists: pick another name")
    out.parent.mkdir(exist_ok=True); shutil.copy2(LIB / rel, out)
    row = {k: m.get(k, "") for k in ("source", "title", "author", "licence", "page", "media_url")}
    row.update(file=f"{sub}/{out.name}", beat=beat, kind="clip" if sub == "clips" else "image",
               note=f"from library ({', '.join(m.get('videos', [])) or 'earlier search'}){'; ' + m['note'] if m.get('note') else ''}")
    p = d / "sources.csv"; new = not p.exists()
    with open(p, "a", newline="") as f:
        w = csv.writer(f); cols = ["file", "beat", "kind", "source", "title", "author", "licence", "page", "media_url", "note"]
        if new: w.writerow(cols)
        w.writerow([row.get(k, "") for k in cols])
    m["videos"] = sorted(set(m.get("videos", [])) | {d.name}); save(lib)
    print(f"saved {out} | {m.get('title', '')[:60]} | {m.get('licence')}{warn(m)}")


def main(a):
    flags = dict(zip(a[::1], a[1::1])); kind = flags.get("--kind"); sheet = flags.get("--sheet")
    a = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    if len(a) == 2 and a[0] == "search": search(a[1], kind, sheet)
    elif len(a) == 5 and a[0] == "use": use(*a[1:])
    elif len(a) == 2 and a[0] == "import": import_video(a[1])
    elif a[:1] == ["list"]:
        for rel, m in sorted(load().items(), key=lambda x: x[1].get("added", ""), reverse=True):
            if not kind or m.get("kind") == kind: print(f"{rel} | {m.get('title', '')[:60]} | {m.get('licence', '')[:28]}{warn(m)}")
    else: print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
