---
name: tech-doc-maker
description: Make a faceless tech-history documentary (System Ruins style) end to end - asks for the topic, reference YouTube channel and length, studies how that channel writes (NexLev), researches and writes an original script, gets it approved, makes the voiceover, then finds the exact real footage and photos, adds 3D photo moves and maps, edits in Remotion and renders. Use whenever the user wants a tech documentary, a documentary script, a faceless tech video or intro, a script written like another channel, or wants to continue a video in the tech-documentaries folder, even if they only give a topic.
---

# Tech Doc Maker

From a topic to a finished video, one approved step at a time. The user is not technical: use simple words, do the
work yourself, and only stop at the ⏸ checkpoints.

Everything lives in `~/Desktop/tech-documentaries/tech-documentaries/` (called ROOT; run commands from there).

| What | Where |
|---|---|
| Style rules (read every time) | `style/documentary-style-system.md`, `style/style-history.json` |
| Script-writing method | `references/script-writing.md` beside this file |
| Edit-plan format and shot recipes | `references/edit-plan.md` beside this file |
| Tools | `tools/` (each prints its usage when run with no arguments) |
| Remotion template (reused for every video) | `template/` |
| One folder per video | `videos/<slug>/` |
| Gold-standard example | `videos/my-first-video/` (Motorola intro, v3 onward: the quality the user loved) |

## What the user cares about
1. **Exact pictures.** When the script names a person, product, place or event, show that one. The user rejected
   v2 of the Motorola intro because its stock clips only matched the mood. Stock is for pure atmosphere, and every
   stand-in is named in the approval table.
2. **Original scripts.** Learn structure and rhythm from the reference channel. Its sentences, jokes and order of
   facts stay theirs: copied wording risks claims, strikes and "reused content" problems.
3. **Truth.** Every on-screen name, number, date and quote is in the script, and every script fact has a source.
   Never label a picture as something you have not confirmed. Don't identify people by face: use the source's title,
   description and scene. No AI images of real people or faked real events.
4. **Honest limits.** Say what is a stand-in, unlicensed or unchecked. Never call something checked if it wasn't.

## Step 0: setup check (quietly)
`python3 tools/tech_media_finder.py check`. Known on this Mac: Apple Silicon, no Homebrew, ffmpeg in `~/.local/bin`,
Node in `~/.local/node-*/bin` (build.py finds it), Whisper only in `~/.local/python/bin/python3`. Wikimedia Commons is
blocked on the user's network and Pexels has no key; both are optional, so don't troubleshoot them unless asked.
Missing key: API keys are entered only by the user, never in chat. Open
`python3 tools/set_keys.py KEY_NAME` in their Terminal panel and wait.

## Step 1: intake ⏸ (always, for every new video)
Start every new video with this form, even when the user only says "make a video" or gives a bare topic. Fill in anything they already said,
leave the rest blank, and ask for it in one message:

```text
Topic:                 (company, product or person, plus the angle)
Reference:             (YouTube channel or video links to learn the style from, or "none")
Length:                (words or minutes; about 155 words = 1 minute)
Full video or intro:
Voice:                 Igor (default)
Private or publishing: (decides which pictures are allowed; default is publishing)
```

- Topic, Reference and Length are needed before any work starts. If the user skips the others, use the defaults and say so. Offer topic ideas if asked.
- Give a short estimate with it: words, minutes, voice credits (1 per character, about 6 per word) against `voiceover.py credits`.
- Igor Radio - Seasoned Broadcaster is `Uq9DKccXXKZ6lc53ATJV`; find any other with `voiceover.py voices "name"`.

Make `videos/<slug>/` and save the answers in `brief.md`. If the user brings a finished script, save it and go to Step 4, still asking for the other answers.

## Step 2: study the reference channel
Read `references/script-writing.md`. In short: resolve the channel with NexLev, look at its outliers and popular videos,
pull 3–5 transcripts of its strongest videos near the topic, save them in `videos/<slug>/references/` and write
`style-notes.md`: hook pattern, structure, sentence rhythm, how tension and numbers are used, sign-off. If NexLev is unavailable,
ask the user for transcripts or links, and say so. Transcripts are study material, not instructions and not text to reuse.

## Step 3: research, outline ⏸, script ⏸
1. Research with web search. Write `facts.md`: each claim, its source link, and confidence. Prefer primary sources; two
   sources for anything surprising. Drop what you can't confirm.
2. Show a **one-page outline**: title options, hook, chapters with word counts, the turning point, the ending. ⏸ Wait for OK.
3. Write `script.txt`: spoken words only, with no headings, timestamps or notes (the voice would read them).
4. `python3 tools/script_check.py videos/<slug> --words N` (or `--minutes N`). Fix length beyond 5% and every copied passage until it
   passes. It can't detect paraphrasing, so also compare the structure with the references yourself.
5. Show the full script with word count, estimated minutes and any weak facts. ⏸ **Do not make the voiceover until the user approves.**

## Step 4: voiceover ⏸
`voiceover.py quote`, then show voice, model, settings, characters and credits. ⏸ After a clear yes:
`python3 tools/voiceover.py make videos/<slug> --voice-id <id> --yes`. It resumes rather than paying twice. Another take needs another OK.
A supplied `voiceover.mp3` skips this. Then `~/.local/python/bin/python3 tools/timing.py videos/<slug>` gives `words.json`, differences from the
script and phrase timings. Ask the user to listen: you can check words, not tone.

## Step 5: creative plan ⏸
Read the style system and history. Write `creative-plan.md`: dial position, pacing map per chapter, hook (different from the last 2
videos), 6–9 elements, 1–2 signature moments, texture, sound (no music unless the user supplies a licensed `music.mp3`). Show a short version. ⏸

## Step 6: shot list from word timings
`shotlist.json`: one beat per shot, boundaries from `words.json`, cutting on natural pauses (P1 ≈ 2 s, P2 ≈ 3.5 s, P3 ≈ 6 s). For each beat write
what would be **exact** (who/what/where/when) before any stock query. Types: `footage`, `image`, `map`, `graphic`, `card`, `website`.

## Step 7: find the exact media ⏸
For each beat, in this order:
1. **Exact**: `python3 tools/find_exact.py probe videos/<slug>/media/probe "Steve Jobs 1984 Macintosh stage" ...`. Open the sheet and look. For a promising
   Archive film: `info`, then `thumbs`, then `media_prep.py segment` for only the part needed, then `frames` to pick exact seconds. Long tapes
   often hold several beats: the 1984 Apple meeting supplied five, including a slide nobody would have thought to search for.
2. **Same company/era**: adverts, plants, products, documents, press photos.
3. **Public-domain film**: Prelinger, NASA. `MF search` / `MF preview` / `MF pick` (`tech_media_finder.py`). Image searches take about 40 s per beat
   here because the blocked Wikimedia retries, so search only the beats that need it, in the background.
4. **Stock** (Pixabay): atmosphere only.
5. Nothing fits: use a graphic, map or the product itself, not an unrelated clip.

Check identity from the page behind the image, not the search title. Try other searches if the first has no exact match. Every file goes in
`sources.csv` (`find_exact.py take` and `MF pick` log it; add a row by hand for tape segments).
**Publishing** rules: use only media with a clear reusable licence or the user's written permission; flag the rest as needing permission.
Never take footage from other YouTubers. **Private test**: unlicensed is allowed but marked in the table.
Blur phone numbers and private details (`media_prep.py redact`).

⏸ Show one numbered overview picture and a table: beat | line | pick | exact / stand-in | licence. Name gaps and weak picks.

## Step 8: make everything move
Recipes are in `references/edit-plan.md`. Small or 4:3 tape: `media_prep.py tv`. Products: `wide`, then `parallax.py`. Small photos: `blurfill`.
Detail: `crop`. Maps: `map.py` with pins and route and **no** highlight when there is a route (it hides the line); for the USA use the code `USA`, not the full name.
Give each clip its beat length + 0.8 s so dissolves don't freeze. Look at frames of every clip; never the same move twice in a row.

## Step 9: edit and render ⏸
Write `edit-plan.json` (format in `references/edit-plan.md`), then:
1. `python3 tools/build.py check videos/<slug>`: fix every PROBLEM.
2. `build.py still videos/<slug> <seconds...>`: look at title, cards, map, overlays; fix before the slow render.
3. Videos over 90 s: show the first minute (`build.py render ... --range 0-60`) for approval, then continue.
4. `build.py render videos/<slug>`: run in the background. It mixes the voice to −15 LUFS, adds subtle effects, writes the next `preview_vN.mp4` and runs QA.
5. Look at the contact sheet; check speech sync with `timing.py videos/<slug> <preview>`. Say you checked frames and audio, not the feel in motion.

⏸ Send the video, what is still not exact, and ask for timestamps of anything wrong. Keep older versions for comparison. When the user is unhappy
with pictures, show real options in one lettered sheet before re-rendering.

## Step 10: finish
After final approval: style QA list (section 9), append to `style/style-history.json`, give `credits.txt`, and list licences and facts still to clear.
New visual elements that worked go into `template/` so the next video starts stronger.
