# Tech Documentaries

The `tech-doc-maker` Claude skill: from a topic to a finished faceless tech-history documentary.

| Folder | What it is |
|---|---|
| `.claude/skills/tech-doc-maker/` | The skill Claude uses (a copy of `skill/`: edit `skill/`, then copy) |
| `style/` | Style rules and variety history |
| `tools/` | Media search, voiceover, timing, parallax, maps, build and QA |
| `template/` | Remotion template |
| `videos/my-first-video/` | Example plans only |

Not stored here: API keys, videos, photos, voiceovers, scripts, the depth model and npm packages.

## Set up on another Mac
The skill expects the repo at `~/Desktop/tech-documentaries/tech-documentaries`.

1. `python3 -m pip install --user -r tools/requirements.txt`
2. ffmpeg, ffprobe and yt-dlp in `~/.local/bin`; Node in `~/.local/node-*/bin`
3. `cd template && npm ci`
4. `python3 tools/set_keys.py SERPER_API_KEY PIXABAY_API_KEY GENAIPRO_API_KEY WIKI_CONTACT`
5. `faster_whisper` in `~/.local/python/bin/python3`
6. `python3 tools/tech_media_finder.py check`

The depth model (about 100 MB) downloads on the first parallax render. `SETUP.md` is the original first-time note and is out of date about Intel.
