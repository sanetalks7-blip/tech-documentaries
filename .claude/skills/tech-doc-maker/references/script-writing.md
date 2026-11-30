# Writing the script

## Study the channel (NexLev connector)
Load the tools in one ToolSearch call, then:
1. `channel_resolver` (channel URL → id). A result with no `channelId` (url ends in "undefined") means a wrong handle: ask for the exact link. For a video link, `youtube_video_details`.
2. `youtube_channel_outliers` and `youtube_channel_videos` (`sort_by: popular`): which topics and titles beat the channel's own average.
3. Pick 3–5 strong videos close to the topic and length → `get_bulk_video_transcripts` (or `get_video_transcript`).
4. Save each as plain text in `videos/<slug>/references/<videoId>.txt`. Strip timestamps and caption noise.
   Very long transcripts: study the first 90 s, one middle chapter and the last 60 s closely, and skim the rest.

## style-notes.md: what to extract
- **Hook**: what happens in the first 10, 30 and 60 seconds; where the title promise is stated.
- **Structure**: chapters, approximate words each, where the turn and payoff come, how it loops back.
- **Rhythm**: average sentence length, short punch lines, lists of three, questions, direct address.
- **Tension**: open loops, foreshadowing, stakes, cliff-hangers between chapters.
- **Evidence**: how numbers, quotes and dates are introduced and made human.
- **Voice**: calm/dramatic, humour, vocabulary, tense, what they avoid.
- **Retention clues**: what the outliers share that ordinary videos don't (say it is a pattern, not proof).
Describe patterns in your own words. Don't keep lines to reuse.

## Write something original
- Pick an angle, opening scene and order of events the references didn't use. If the reference covers the same topic, that matters most.
- Open in a concrete scene (place, year, object, person), then widen. Name the machine or person early.
- One idea per sentence. Mix short and long. Write for the ear: read it aloud in your head.
- Every chapter: scene → complication → consequence → open question.
- Numbers need a human meaning. Quotes must be real, short and sourced.
- Avoid superlatives you can't support ("most important war in history") and vague claims ("nearly every").
- Write lines that can be **shown**: named products, places, dates and events are easier to illustrate exactly.
- End by answering the opening question, with no generic call to action unless the user wants one.

## Length
Words ÷ 155 ≈ minutes (measured: 171 words = 67 s). Stay within 5%. Long scripts: write chapter by chapter against the outline's word counts.

## Text the voice can read
Plain sentences. Write symbols as words if they could be misread ("per cent", "US dollars"). Use punctuation for pauses. No headings, brackets, links, emoji or stage directions.

## Present for approval
Word count and minutes, the script in full, then: facts to double-check, copied-wording result, and one or two alternative hooks.
