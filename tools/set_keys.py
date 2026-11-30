#!/usr/bin/env python3
"""Ask for keys with hidden input and save them to tools/.env. Values are never printed.
  python3 set_keys.py SERPER_API_KEY PIXABAY_API_KEY GENAIPRO_API_KEY
Enter alone skips a key; typing  clear  empties it. Run it in the user's own terminal."""
import getpass, os, sys
from pathlib import Path
env = Path(__file__).resolve().parent / ".env"
if not env.exists():
    env.write_text((env.parent / "env.example").read_text())
for key in sys.argv[1:]:
    val = getpass.getpass(f"{key} (hidden, paste ONCE, Enter skips): ").strip()
    if not val:
        print("   skipped"); continue
    val = "" if val == "clear" else val
    lines = [l for l in env.read_text().splitlines() if not l.startswith(key + "=")]
    env.write_text("\n".join(lines + [f"{key}={val}"]) + "\n")
    os.chmod(env, 0o600)
    print(f"   saved ({len(val)} characters)")
print("All done. Go back to the chat.")
