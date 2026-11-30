---
name: tech-doc-maker
description: Make a faceless tech-history documentary (System Ruins style) from a script and voiceover - creative plan, real footage and images with licence checks, 3D photo parallax, maps, Remotion edit, credits. Use for any tech documentary video in the tech-documentaries folder.
---

# Tech Doc Maker

Everything lives in `~/Desktop/tech-documentaries/tech-documentaries/`:
```
tech-documentaries/
├── style/documentary-style-system.md   <- THE style rules (brand, toolbox, pacing, variety). Read it every time.
├── style/style-history.json            <- choices of past videos (variety memory)
├── tools/tech_media_finder.py          <- images, footage, website screenshots, credits   (called MF)
├── tools/parallax.py                   <- photo -> 3D camera-move clip                     (called PX)
├── tools/map.py                        <- animated maps                                     (called MAP)
├── tools/.env                          <- API keys (never print them)
├── template/                           <- Remotion project (built on the first video, reused after)
├── media-library/                      <- reusable images, grows over time
└── videos/<video-slug>/                <- one folder per video
```
Commands: `MF = python3 ~/Desktop/tech-documentaries/tech-documentaries/tools/tech_media_finder.py`, `PX = python3 ~/Desktop/tech-documentaries/tech-documentaries/tools/parallax.py`,
`MAP = python3 ~/Desktop/tech-documentaries/tech-documentaries/tools/map.py`. Apple Silicon Mac: never use Homebrew.

## Golden rules
- Copy STYLE, never content. No competitor footage, no other YouTubers' footage, no fake real events,
  no AI images of real identifiable people.
- Every name, number, date and quote on screen must be in the script.
- Every image/clip must come through MF (so it is licence-checked and logged in sources.csv).
- Stop and wait for the user's OK at each ⏸ checkpoint.

## Step 0 — first time only
`MF check`. Fix anything MISSING (`python3 -m pip install --user <name>`). If `template/` does not exist,
build the Remotion template from section 8 of the style system (one component per toolbox ID, values in
`theme.ts`, ranges in `variety.ts`) and render a 10-second test card of each component. ⏸ show the user.

## Step 1 — inputs
The video folder `videos/<slug>/` must contain `script.txt` and `voiceover.mp3` (or create the voiceover
with ElevenLabs if the user asks and `ELEVENLABS_API_KEY` is set). Transcribe with Whisper word timestamps
→ `words.json`.

## Step 2 — creative plan ⏸
Read `style/documentary-style-system.md` and `style/style-history.json`, then write `creative-plan.md`:
dial position (footage share), pacing map per chapter, hook format (must differ from the last 2 videos),
6–9 featured toolbox elements + 1–2 signature moments, texture per chapter, music mood.
Show it to the user. Do not continue until approved.

## Step 3 — shot list
Write `shotlist.json`: one beat per shot following the pacing map (P1 ≈ 2 s, P2 ≈ 3.5 s, P3 ≈ 6 s).
```json
{"beats": [
 {"id": "01", "start": 0.0, "end": 2.1, "type": "footage", "line": "...", "queries": ["1980s computer trade show crowd", "vintage computer expo"]},
 {"id": "02", "start": 2.1, "end": 4.0, "type": "image", "line": "...", "must_include": ["ATI"], "queries": ["ATI Technologies 1985", "ATI Graphics Solution card"], "treat": "parallax"},
 {"id": "03", "start": 4.0, "end": 9.5, "type": "website", "line": "...", "site": "altavista.com", "year": 1998},
 {"id": "04", "start": 9.5, "end": 12.0, "type": "map", "line": "...", "map": "--focus Canada --highlight Canada --pins \"Markham, Ontario:43.86,-79.34\""},
 {"id": "05", "start": 12.0, "end": 14.0, "type": "ai_scene", "line": "...", "prompt": "1980s electronics lab at night, CRT monitors glowing, circuit boards, cinematic 35mm, no faces, no logos"},
 {"id": "06", "start": 14.0, "end": 16.5, "type": "graphic", "line": "...", "element": "T1", "text": "$300"}
]}
```
Types: `image`, `footage`, `website`, `map`, `ai_scene`, `graphic` (made in Remotion), `card` (T6–T9 cards that need a photo: also give `queries`).
- `must_include`: surnames/company names that must be in an image's title (stops wrong people/products).
- Queries: specific first (name + product + year), then broader. 2–3 per beat.
- Footage beats: generic atmosphere works best (offices, factories, trade shows, data centres, typing, CRTs).
  Specific moments (a keynote line, an old TV ad) → add `"allow_youtube": true` and keep it 2–4 s.
- Look in the library first: `MF library-search "<words>"`.

## Step 4 — find media
1. `MF search videos/<slug>` (or only some beats: `MF search videos/<slug> 03,07`).
2. For each beat, LOOK at `media/sheets/<id>.jpg` and read `media/candidates/<id>/candidates.json`.
   Choose the candidate that matches the line. Rules:
   - Right person/product/company: confirm from the title + source text and the scene (you can't recognise faces).
   - Licences: prefer TRUSTED and Wikimedia/Pexels/Pixabay. For archive items marked **SELF-LABELLED: check**,
     reject anything that looks like a TV show, film, cartoon, music video, sports or news broadcast; accept only
     things the uploader plausibly owns (their own talk, lecture, home video) or clearly public-domain/government films.
   - Images: no watermarks, no other channels' thumbnails, no big text overlays; sharp, landscape preferred.
   - Long videos (ids starting with `a`): run `MF preview videos/<slug> <id> <aN>` and pick exact seconds from the storyboard.
3. If nothing fits after 2 query rewrites, change the beat to a graphic, a map, an AI scene, or a different shot type.
4. Write `picks.json` and run `MF pick videos/<slug>` → `images/`, `clips/`, `screens/`, `sources.csv`, `credits.txt`.
   ```json
   {"01": {"id": "v2", "start": 3.0}, "02": "i1", "03": "w1", "07": {"id": "a3", "start": 312.5, "end": 315.0}}
   ```
5. ⏸ Show the user a table: beat | line | file | source | licence. List gaps.

## Step 5 — make stills move
- Photos with depth (people, objects, rooms, buildings) and beats marked `"treat": "parallax"`:
  `PX images/02.jpg clips/02_px.mp4 --move random --seed 02 --seconds <beat length + 0.6>`
  Moves: push, pull, pan_left, pan_right, rise, orbit. Vary them; never the same move twice in a row.
  Use `--strength 0.6` for faces/close portraits, 1.0 default, up to 1.3 for wide rooms/landscapes.
- Flat things (documents, screenshots, logos, charts) do NOT get parallax: use B4 tilt or a plain zoom in Remotion.
- Check one frame of every parallax clip; if edges smear around a person, re-render with lower strength or use a plain zoom.

## Step 6 — maps and AI scenes
- Map beats: `MAP clips/<id>_map.mp4 <map args> --style dark|paper --seconds <beat length + 0.6>`
  (`paper` for scrapbook chapters, `dark` for cinematic ones, `satellite` for big global moments).
- AI scenes: prompts are in `ai-prompts.md`. If an image API is configured in `tools/.env`
  (`AI_IMAGE_PROVIDER` + key), generate them (16:9, photographic, "no text, no logos, no faces in close-up"),
  save as `images/<id>.jpg`, log them in sources.csv as `ai-generated`, and run PX on them so they move.
  If no API is set, tell the user and use stock footage instead.

## Step 7 — build the edit
Write `edit-plan.json` (shots with files, start/end, transitions; overlays with element IDs and text) from the
shot list + creative plan, following the style system (sections 3–5). Render a **60-second preview** in Remotion. ⏸
Then render the full video, mix audio (voice, quiet music bed, few SFX) and normalise to −14 to −16 LUFS.

## Step 8 — finish
- Run the QA checklist (style system section 9).
- Append this video's choices to `style/style-history.json`
  (`{"video": slug, "date": ..., "hook": "H3", "elements": [...], "signature": [...], "footage_share": 0.6, "pacing": [...]}`).
- Give the user `credits.txt` to paste into the YouTube description (required for CC BY / CC BY-SA images).
