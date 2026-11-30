# TECH DOCUMENTARY STYLE SYSTEM — footage + images (with built-in variety)

For the System Ruins channel (tech history: rise-and-fall stories of companies, products and people).

Measured from two competitor videos (both 854x480, ~39–40 min):
- **REF-A "ATI"** — *The Fascinating Story of ATI…* → cinematic, footage-heavy, fast.
- **REF-B "AltaVista"** — *What Happened to AltaVista…* → archive scrapbook, image-heavy, calm.

Numbers come from cut detection on every frame, motion tracking, a 50-shot hand-labelled sample,
colour sampling and audio analysis. Sizes are converted to **1920x1080**; because the sources are
480p, sizes are approximate (±10%) — colours, timings and ratios are reliable.

**This is NOT a fixed recipe.** It is a style SYSTEM:
1. a **brand layer** that never changes (so the channel is recognisable),
2. a **toolbox** of elements, each with a spec and "use when" rules,
3. **pacing modes** to mix,
4. a **variety engine** that makes every video plan different,
5. a **sourcing guide** for footage and images.

Copy the STYLE only. Never reuse competitor footage, logos, wording or their channel name.

---

## 1. What the two references actually do (measured)

| | REF-A ATI (cinematic) | REF-B AltaVista (scrapbook) |
|---|---|---|
| Shots in ~40 min | 883 | 376 |
| Median shot length | **2.1 s** (10%: 0.6 s, 90%: 5.3 s) | **6.0 s** (25%: 4.1 s, 75%: 7.9 s) |
| Real video vs stills | **~80% video**, ~10% stills, ~10% designed cards | **~99% stills** (screenshots, photos, charts) |
| Hard cuts vs dissolves | 63% cuts / 37% dissolves | 77% cuts / 23% dissolves |
| Dissolve length | 0.33 s (10 frames) | 0.73 s (22 frames) |
| Still image motion | zoom 0.3–1.5 %/s, more zoom-in (268) than out (175) | zoom 0.4–1.6 %/s, more zoom-in (176 vs 97) |
| Look | dark, cinematic, saturated, strong vignette (corners ~28% darker), film grain/dust | bright, low saturation, white/grey, old-film scratches |
| Typography | editorial serif numbers + labels, clean sans cards, condensed caps under photo pairs | serif subtitles on torn paper, yellow italic serif labels |
| Captions | none (only occasional labels) | torn-paper subtitle strip on story moments |
| Music | very quiet bed under the voice | none |
| Sound effects | none on cuts | none |
| Voice | calm male documentary narrator (~125 Hz) | calm male narrator (~120 Hz) |
| Loudness | −15 LUFS | −21 LUFS (too quiet — don't copy) |

REF-A's real-video mix (from 50 random shots): archival TV/news and promo clips, hands-on hardware b-roll,
screen recordings, old game footage, interviews, and modern cinematic "period" scenes (90s offices, factories)
that look AI-generated. Stills are used for product close-ups and documents.

**Takeaway:** the two channels sit at opposite ends of a dial. Our system lets each video choose its
position on that dial (and change it per chapter), instead of copying either one.

---

## 2. Brand layer (pick once for the channel, then never change)

### 2.1 Palette (sampled)
| Token | Hex | Use |
|---|---|---|
| INK_DARK | `#0E0F16` | dark card backgrounds, chapter screens |
| SLATE | `#16171A` | comparison / versus backgrounds |
| PAPER | `#E8DABE` | paper-tape labels, quote cards |
| MUSEUM | `#E1D0B0` (edge `#D9C5A4`) | product "museum" cards |
| WARM_WHITE | `#EBE3D2` | big serif numbers and titles on footage |
| MARKER | `#D27D02` | highlight behind key words (subtitles) |
| LABEL_YELLOW | `#FDCB01` | italic place/date/stat labels (scrapbook mode) |
| TORN_WHITE | `#F4F4F2` | torn-paper subtitle strip |
| TEXT_BLACK | `#0A0A0A` | text on paper/cream |

Optional per-channel accent (choose ONE and keep it): e.g. a signal red `#C8102E` or a CRT green `#39FF88`
for small details (underlines, bullets).

### 2.2 Fonts (free, Google Fonts)
| Role | Font |
|---|---|
| Big numbers, chapter titles, names, place labels | **Playfair Display** (Bold / Bold Italic) — or DM Serif Display |
| Card body text, feature labels | **Inter** (Medium/SemiBold) |
| Condensed caps under photo pairs | **Oswald** SemiBold (or Bebas Neue) |
| Subtitles / quotes / paper labels | **Source Serif 4** (Regular/Semibold) |
| Document / typewriter text | **IBM Plex Mono** or **Special Elite** |

### 2.3 Always-on texture
- Film grain 4–8% + sparse dust specks; occasional thin vertical scratch (1–2 px, 3–6 frames, ~every 20–40 s).
- Vignette: cinematic shots corners ~25% darker; scrapbook shots ~8%.
- Grade: archival clips slightly warm; modern/AI clips teal-orange, contrast +10%.

### 2.4 Subscribe reminder
Once, at ~1:50: small red pill row (like • SUBSCRIBE • share • bell) centred low on the frame, 4 s, fade in/out.

---

## 3. The toolbox (elements + specs + when to use)

Positions are for 1920x1080. "Safe area" = 96 px from left/right, 60 px from top/bottom.

### Visual bases
| ID | Element | Spec | Use when |
|---|---|---|---|
| B1 | **Footage shot** | Fill 16:9 (crop, never letterbox unless the clip is archival 4:3 → put on blurred copy B3). Trim to 0.8–3.0 s (median 1.5 s). Speed 0.85–1.0x. Mute original audio unless it's a famous line. | Any action, place, era atmosphere, people working, products in use |
| B2 | **Still with motion** | Zoom 0.3–1.5 %/s, 60% zoom-in / 40% out, drift 6–20 px/s, start scale ≥1.06. | Photos of people, buildings, objects |
| B3 | **Blur-fill frame** | Image (or 4:3 clip) centred at ~80% height over a copy of itself blurred 40 px, darkened 35%. Soft shadow. | Portrait photos, 4:3 archive clips, small images |
| B4 | **Tilted document / screenshot** | Card ~60–70% width, rotated 3–8° in 3D (perspective), drop shadow 0 20px 40px 35%, on a light grey `#E6E6E6`→white gradient or blurred background. Slow push-in 1–2 %/s. | Websites (Wayback Machine), news articles, forms, letters |
| B5 | **Product 3D still** | Isolated object photo on a warm brown/grey gradient, slow 3D turn (±6°) + push-in. | Hardware, gadgets, books — anything "hero object" |
| B7 | **3D parallax photo** | Made with `tools/parallax.py` (Depth Anything V2 Small): near objects move more than the background, so a photo feels filmed. Moves: push, pull, pan, rise, orbit. Strength 0.6 for portraits, 1.0 default, 1.3 for wide rooms. | Photos of people, rooms, buildings, hardware on desks — the main way to turn stills into "footage" |
| B8 | **Animated map** | Made with `tools/map.py`: push-in from world view, highlighted countries fill in, pins pop with Playfair italic labels, optional route line. Styles: dark (cinematic), paper (scrapbook), satellite (NASA Blue Marble). | HQ locations, expansion, factories abroad, "from X to Y" moves |
| B6 | **Chart shot** | Real chart image (B4 style) OR animated line/bar drawn on dark INK_DARK grid; lines draw on over 1.5–2 s. | Share prices, market share, revenue over time |

### Text and card overlays
| ID | Element | Spec | Use when |
|---|---|---|---|
| T1 | **Big serif stat** | Playfair Display Bold, number ~120 px WARM_WHITE with soft shadow (0 4 20 px 60%); caption under it Source Serif 30 px. Centred on the shot (or on an empty area). Fade + rise 12 px over 10 frames; number can count up. | Any money figure, %, year, count said in the script ("$300", "C$1.15B", "+67%", "256-bit") |
| T2 | **Paper-tape label** | PAPER strip with torn ends, Source Serif Semibold 34 px TEXT_BLACK, slight rotation ±2°, small shadow. Pinned next to the thing it names. Slides in 20 px + fade, 8 frames. | Naming a part, a person in a crowd, a product on screen ("Custom gate array", "Benny Lau left ATI · 1999") |
| T3 | **Place / date label** | Two variants: (a) cinematic — Playfair Italic 42 px white, bottom-left, no box; (b) scrapbook — Playfair Bold Italic 52 px LABEL_YELLOW with 3 px dark outline, lower third. | First shot of a new location or date ("Santa Clara, California", "July 8, 2013") |
| T4 | **Name title** | Name in Playfair Display caps, letter-spacing 0.15 em, 80 px WARM_WHITE; role under it Playfair Italic 30 px. Left third of frame over a darkened portrait. | First appearance of a key person |
| T5 | **Chapter title** | Playfair Display caps, letter-spacing 0.2 em, 72–90 px, centred over darkened footage (−45%), 2.5–3.5 s. Fade in letters left→right over 15 frames. | Start of each chapter (roughly every 4–7 min) |
| T6 | **Feature card** | INK_DARK background (or blurred dark footage), sans Inter SemiBold 52 px text on the left ("Graphics Solution — ATI's first card"), product photo card on the right (~40% width) with 8 px radius + shadow. Photo slides in from right 40 px. | Introducing a product/milestone |
| T7 | **Two-up comparison** | Two photo cards side by side on SLATE or a blurred texture; under each: Oswald caps 44 px label, OR Playfair number 64 px with small caps "NET INCOME" 20 px + grey sub-line. | Rivals, before/after, two options ("ATI RADEON vs NVIDIA", "−$17M vs +$140M") |
| T8 | **Museum card** | MUSEUM cream background, centred product photo on white mat, title in Playfair 40 px at top, small caps meta left/right ("LAUNCH YEAR 1988", "PRICE $500"). | Each important product/model in a timeline |
| T9 | **Quote / clipping card** | PAPER background, photo top-left, body text in typewriter font 26 px, source line small caps ("PC Magazine, June 1997"). Slow push-in. | Real quotes, press reviews, awards |
| T10 | **Magazine collage** | 3–5 scanned clippings in a row on a stylised era background (e.g. 80s synthwave grid for 80s/90s tech), slow pan. Max once per video. | Showing a crowded market or many competitors |
| T11 | **Torn-paper subtitle strip** | Bottom 18% of frame: TORN_WHITE strip with a torn top edge; Source Serif 40 px TEXT_BLACK, 1–2 lines, text types in word by word with the voice; ONE key phrase gets a MARKER highlight (white text). | Story-telling stretches over photos (scrapbook mode), hook lines |
| T12 | **Typewriter headline** | Big Playfair or Plex Mono text typed letter by letter with a blinking cursor over dark footage, sub-line under it. | Turning points ("Revenue More Than Doubled") |
| T13 | **Glitch / VHS logo hit** | 6–10 frames of RGB split + scanlines + jitter on a brand logo or archival logo. Max 2 per video. | The first time a company logo appears, era jumps |
| T14 | **Diagram card** | Simple line diagram (block diagram / process) on PAPER or INK_DARK, parts draw on one by one. | Explaining how a technology works  |

---

## 4. Pacing modes (mix them; don't use one for a whole video)

| Mode | Shot length | Base mix | Transitions | When |
|---|---|---|---|---|
| **P1 Cinematic run** | median 1.8–2.4 s (0.6–5 s) | 75–85% footage | 65% cuts, 35% dissolves of 10 frames | Hooks, montages, booms, crashes, competition |
| **P2 Steady story** | median 3–4 s | 50/50 footage & stills | 70% cuts, dissolves 12–16 frames | Normal narration, explanations |
| **P3 Archive scrapbook** | median 5.5–6.5 s (4–8 s) | 90%+ stills/screenshots/documents | 75% cuts, dissolves 20–22 frames | Websites, documents, slow reflective parts, endings |

Hard rules: no shot over 11 s; never more than 3 shots in a row under 0.8 s; a dissolve never lasts longer
than the shots around it; cut on the voice's natural pauses where possible (use Whisper word gaps).

---

## 5. The variety engine (this is what stops videos looking copy-pasted)

### 5.1 Creative plan — written before editing, for every video
Claude reads the script and writes `creative-plan.md`, then waits for approval:
1. **Dial position:** overall footage share for this video (pick 35–85%), and per chapter.
2. **Pacing map:** which mode (P1/P2/P3) each chapter uses; at least 2 different modes per video.
3. **Hook format** (pick one, different from the last video):
   - H1 cold open on the most dramatic footage + T1 stat
   - H2 mystery question over slow archive photos with T11 subtitles
   - H3 "then vs now" T7 comparison
   - H4 typewriter headline T12 over darkness, then hard cut to footage
   - H5 museum card T8 of the "hero object" + quote T9
   - H6 rapid montage (P1, 12–20 shots in 20 s) ending on a T5 title
4. **Featured toolbox elements:** choose 6–9 elements from section 3 that suit THIS story, plus 1–2 "signature
   moments" (e.g. T10 collage, T13 glitch, T14 diagram). Not every element in every video.
5. **Texture variant:** cinematic look vs scrapbook look per chapter (section 2.3).
6. **Music mood** (or none) and where it changes.

### 5.2 Rotation memory
Keep `style-history.json` in the channel folder with each video's choices. Rules:
- Hook format must differ from the previous 2 videos.
- Featured-element set may overlap the previous video by at most 50%.
- Chapter title animation, label variant (T3a/T3b) and subtitle use alternate between videos.
- Signature moment must differ from the previous video.

### 5.3 Randomise within ranges (never fixed numbers)
Shot lengths, zoom direction and speed, drift direction, label side (left/right), stat position, dissolve vs cut,
rotation of tape labels, grain amount. Use a seeded random per video so renders are repeatable.

### 5.4 Script-driven choices (what triggers which element)
| Script says… | Use |
|---|---|
| a number, price, %, year, size | T1 (or T7 if two numbers are compared) |
| a person for the first time | T4 (key people) or T2 (minor people) |
| a new place or date | T3 |
| a product/model | T6 (first intro) or T8 (timeline/catalogue) |
| a rival or "vs" | T7 |
| a quote, review, headline | T9 or B4 |
| a website, article, document | B4 |
| a process / how it works | T14 |
| a place, HQ, country, expansion | B8 map (or T3 label for one city) |
| a photo of people/rooms/hardware | B7 parallax |
| a new chapter | T5 |
| big turning point | T12 |
Max density per 10 min (estimated from REF-A contact sheets, one frame every 10 s): 8–15 text overlays (T1–T3),
2–5 cards (T6–T9), 1–2 chapter titles, 1–2 signature moments per whole video.

---

## 6. Sourcing footage and images (automated — tools/tech_media_finder.py)

Order per beat, safest first:
1. **Media library** (images used before).
2. **Wikimedia Commons** — product photos, founders, buildings, logos. Licence is checked automatically
   (public domain, CC0, CC BY, CC BY-SA only); CC BY / BY-SA images are credited automatically in `credits.txt`.
3. **Pexels / Pixabay** — stock b-roll: offices, typing, data centres, circuit boards, city skylines.
4. **Internet Archive** — TRUSTED: Prelinger industrial films (1940s–70s computing, factories, offices) and
   government films. SELF-LABELLED items must be checked by eye (reject TV shows, films, cartoons, broadcasts).
5. **Wayback Machine** — screenshots of old websites (B4).
6. **Google Images via Serper** — specific people/products/headlines when 1–5 have nothing.
7. **AI period scenes** (Z-Image Turbo via an API) — generic atmosphere only, then made to move with B7.
8. **YouTube clips** — only unique moments (a famous keynote line, an old TV ad), 2–4 s.
Do NOT pull footage from other YouTubers' videos (retro-hardware channels, reviewers). REF-A appears to do this
and it is the fastest way to get claims and "reused content" problems.

Clip handling: reject under 720p (unless archival), burned-in captions, big watermarks, other channels' logos.
Everything is conformed to 1920x1080, 30 fps, muted, and logged in `sources.csv`.

## 7. Audio

- Voice: calm, authoritative male documentary narrator (~120–125 Hz), unhurried. AI voice is fine.
- Music: a very quiet bed (about 28–30 dB under the voice) that changes mood per chapter; silence is allowed
  in P3 sections (REF-B uses no music at all).
- No sound effects on normal cuts. Optional: soft typewriter clicks on T12, a short glitch noise on T13,
  paper rustle on T9/T10 — subtle.
- Master: −14 to −16 LUFS integrated (REF-A −15). Don't copy REF-B's −21 LUFS, it's too quiet.

---

## 8. Building it (Claude Code)

- Remotion for all graphics; FFmpeg for clip conforming and the final mix; Whisper word timestamps.
- One React component per toolbox ID (B1–B6, T1–T14), all values in `theme.ts` (section 2), all ranges in
  `variety.ts` (sections 4–5).
- Inputs per video: `script.txt`, `voiceover.mp3`, `creative-plan.md` (approved), `edit-plan.json`
  (shots + overlays with times), `media/` + `media-sources.csv`.
- Always render a 60-second preview first and compare it with both references before the full render.

## 9. QA checklist
- [ ] Creative plan approved; differs from last video per section 5.2.
- [ ] At least 2 pacing modes used; no shot > 11 s.
- [ ] Footage share within the plan's range (±10%).
- [ ] Every number/name on screen appears in the script. No invented facts.
- [ ] No competitor footage, no other YouTubers' footage, every source logged in sources.csv.
- [ ] credits.txt pasted into the YouTube description (needed for CC BY / CC BY-SA images).
- [ ] Parallax clips checked for edge smearing; no two identical camera moves in a row.
- [ ] No AI footage showing real identifiable people or fake real events.
- [ ] Audio −14 to −16 LUFS, music clearly under the voice.
