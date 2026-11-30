# edit-plan.json

```json
{"slug": "ati-story", "fps": 30, "duration": 68.0, "fadeStart": 66.9,
 "shots": [
  {"id": "01", "start": 0, "end": 1.84, "kind": "title"},
  {"id": "02", "start": 1.84, "end": 4.3, "kind": "v", "f": "02_jobs", "zoom": 1.0, "footage": true},
  {"id": "03", "start": 4.3, "end": 8.0, "kind": "still", "f": "03.jpg", "tr": 12, "grade": "sepia(.15) contrast(1.05)"},
  {"id": "04", "start": 8.0, "end": 12.0, "kind": "card", "data": {"image": "04.jpg", "label": "MOTOROLA", "title": "68000", "sub": "Designed in Austin"}},
  {"id": "05", "start": 12.0, "end": 68.0, "kind": "hero", "data": {"image": "05.jpg", "w": 800, "h": 904}}],
 "overlays": [{"el": "T12", "start": 0, "end": 1.84, "text": "1984"}]}
```
- Shots are contiguous: each `end` equals the next `start`; first starts at 0, last ends at `duration` (voice length + about 1 s).
- `tr` = dissolve-in frames (10–14 normal, 22 reflective). Omit for a hard cut. The previous clip must be long enough to cover it.
- `kind`: `v` plays `clips/<f>.mp4`; `still` slow-moves `images/<f>`; `card` (T6) and `hero` (B5) use `images/<data.image>`; `title` is empty, for a full-screen overlay.
- `zoom` 1.0 for framed tape, 1.02 default, 1.1–1.36 to crop away baked-in black bars. `grade` is a CSS filter. Mark real video `"footage": true`.

| Overlay | Use |
|---|---|
| T12 | typed year/headline, full screen |
| T3a | place/date label, bottom left |
| STRIKE | a word struck through ("not an Intel chip") |
| T2 | paper label naming something confirmed on screen |
| T13 | 8–10 frame glitch, 0.05 s before a reveal (max 2 per video) |
| T5 | chapter or film title |

Other toolbox elements (T1, T4, T7–T11, T14, B4, B6) are **not built yet**: add a component to `template/src` using the spec in the style system, run
`npx tsc -p .` in `template/`, add its name to `ELS`/`KINDS` in `tools/build.py`, and show a still before relying on it.

## Recipes that worked
| Material | Recipe |
|---|---|
| 240p/4:3 event tape | `media_prep.py tv file start seconds out [gamma]`: gamma 1.25–1.5 for dark stages; check the exact cut with `frames` |
| Product on plain background | `wide`, then parallax push/pull/orbit 1.0 |
| Wide real place or factory | parallax push, rise or pan, 1.0–1.1 |
| Painting or illustration | parallax 0.8 |
| Small photo (under 900 px) | `blurfill` then `still` |
| Circuit board or chip | `crop` details; three crops each darker = a strong "decline" moment |
| White-background photo | grade `brightness(.72) contrast(1.12) sepia(.12)` |
| Desert/skyline ending + T5 | grade `brightness(.62) contrast(1.1)`, `tr` 22 |

Signature ideas from the Motorola intro: typed year → hard cut; real slide → glitch → product card; "for sale" sign → demolished site for "lost the war".
Colour and font tokens are in `template/src/theme.ts`; the brand layer never changes between videos.
