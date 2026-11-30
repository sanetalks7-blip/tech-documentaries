# Creative plan: Motorola intro (private test)

Length 66.9 s (hold the last frame to about 68 s) · 1920x1080, 30 fps · Voice: Igor Radio
Status: **waiting for approval**. No media searched for this video yet.

## The idea in one line
A machine everyone knows hides a chip nobody remembers. We go from the crowd, into the computer, down to the chip, out to the desert, then watch it slip away.

## Dial position
- Overall footage share: **55%** (Pixabay + Internet Archive). The rest is parallax photos, one map and graphics.
- Look: cinematic for the whole intro (dark, grain, vignette). The scrapbook look stays out of this test.

## Hook: H4, typewriter then hard cut
"1984" is typed over darkness with a blinking cursor, then a hard cut on "Steve Jobs walks". First video, so nothing to avoid repeating.

## Pacing map (about 25 shots)
| Time | Story | Mode | What we see |
|---|---|---|---|
| 0.0–1.8 | The year is 1984 | – | T12 typewriter "1984" on INK_DARK |
| 1.8–13.0 | The reveal | P1 | Stage/crowd/CRT footage, Macintosh photos with parallax; T3a "Cupertino" |
| 13.0–20.1 | Inside the machine | P2 | Push into the Macintosh, the screen, the mouse, then circuit-board macro |
| 20.1–24.1 | Not Intel, not a startup | P1 | Two quick chip shots; the word "Intel" is struck through |
| 24.1–27.9 | The Motorola 68000 | P2 | **Signature 1:** T13 glitch into T6 feature card "Motorola 68000" |
| 27.9–31.8 | Austin to Arizona | P2 | B8 dark map, pins "Austin" and "Arizona", route line |
| 31.8–36.1 | Most elegant microprocessor | P2 | B5 hero chip, slow turn. Hold through the 0.6 s pause |
| 36.1–43.2 | Two decades of Macintosh | P1 | Fast run of Macintosh photos and desk footage |
| 43.2–50.0 | Transistors, NASA, Apollo | P2 | Archive: 1950s transistor film, Apollo/NASA film; T2 label "Apollo" only (no transistor is visible in the film found) |
| 50.0–55.4 | Piece by piece… clock cycle by clock cycle | P1 | **Signature 2:** three cuts on the three phrases, each darker, the chip losing its lights |
| 55.4–59.1 | Lost the war | P2 | Empty factory or desert footage, slow |
| 59.1–66.9 | This is the story of… | P2 | T5 title "MOTOROLA SEMICONDUCTOR" over desert dusk, fade out |

## Featured elements
T12, T3a, T13, T6, T2, T5, plus bases B1, B5, B7, B8.
No T11 subtitles. No T1 stat: the only numbers (1984, 68000, 9-inch) are covered by T12 and T6.

## Sound
- Voice raised to −15 LUFS. **No music** in this test: no licensed track has been supplied.
- Soft typewriter clicks on T12 and a short glitch on T13, both generated, subtle.

## Sources, given what works here
- Pixabay: CRT, typing, circuit boards, desert, audience.
- Internet Archive: a test search found trusted transistor films (1950s) and NASA/Apollo film. It found almost nothing for "Motorola".
- Google Images: Macintosh, Motorola 68000 chip. **Licences often unclear, flagged per image.**
- Not available: Wikimedia Commons, Pexels, AI image API.
- The 1984 Macintosh launch: no AI recreation (style rules). A 2–4 s YouTube clip or a self-labelled Archive upload is possible but not cleared for reuse. Default: **skip it** and use product photos plus generic audience footage.

## Check before any publishing
1. The script appears to be another video's transcript.
2. "Next two decades… nearly every Macintosh": Macs moved to PowerPC in 1994, and IBM made some of those chips.
3. "Manufactured in the Arizona desert": not verified.
4. "Built the silicon that helped NASA talk to the Apollo astronauts": not verified.

## Needed before the render
- Parallax model (about 100 MB, Hugging Face, one time).
- Remotion template: npm packages, plus five free Google Fonts. The size is not known yet.
