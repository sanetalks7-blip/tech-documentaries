#!/usr/bin/env python3
"""Make a thumbnail background image with OpenAI's image model (no text in it; we add text ourselves).
  python3 thumb_ai.py <out.png> "prompt" [--size 1536x1024] [--quality high] [--model gpt-image-1]
Key: OPENAI_API_KEY in tools/.env. Each call costs money (high 1536x1024 is roughly $0.25)."""
import argparse, base64, json, sys, urllib.request, urllib.error
from pathlib import Path
a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("prompt"); a.add_argument("--size", default="1536x1024")
a.add_argument("--quality", default="high"); a.add_argument("--model", default="gpt-image-1"); x = a.parse_args()
k = next(l.split("=", 1)[1].strip() for l in (Path(__file__).parent / ".env").read_text().splitlines() if l.startswith("OPENAI_API_KEY="))
body = {"model": x.model, "prompt": x.prompt, "size": x.size, "quality": x.quality, "n": 1}
r = urllib.request.Request("https://api.openai.com/v1/images/generations", json.dumps(body).encode(), {"Authorization": "Bearer " + k, "Content-Type": "application/json"})
try: d = json.load(urllib.request.urlopen(r, timeout=300))
except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code}: {e.read(400).decode(errors='replace').replace(k, '***')}")
Path(x.out).write_bytes(base64.b64decode(d["data"][0]["b64_json"])); print("saved", x.out, d.get("usage", ""))
