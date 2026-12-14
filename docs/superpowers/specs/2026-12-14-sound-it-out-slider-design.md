# Sound It Out slider — design

## Intent

An 11th game mode: a reading aid, not a quiz. One word is shown large,
with a slider underneath. Dragging it left-to-right sounds the word out
syllable by syllable, so an early reader can decode it at their own pace
instead of just hearing it once at full speed. Companion to Practice
mode (also no-pressure, no scoring) rather than to the quiz modes.

## Goals

- Help a kid sound out one of this week's words by dragging, not tapping.
- Reuse the site's existing syllable-chunk speech (`splitIntoSyllables`
  in `assets/logic.js`, already used by every mode's "sounded-out" style)
  instead of inventing new phonetic infrastructure.
- Fit the existing one-mode-per-panel structure in `index.html`/`script.js`
  with no build step and no new dependencies.

## Non-goals / anti-goals

- Not a quiz: no scoring, no results screen, no "perfect" star.
- Not true audio scrubbing: the Web Speech API can't seek into an
  utterance, and TTS engines can't speak an isolated letter's *sound*
  (only its *name*) - so dragging triggers discrete syllable playback at
  zone boundaries, it doesn't scrub continuous audio.
- Doesn't mask or quiz the spelling - the word stays fully visible the
  whole time.

## Approach (as discussed and picked)

Considered and rejected: letter-by-letter zones (speaks letter *names*,
not sounds - not real phonics, and slow for longer words). Considered
and rejected: continuous audio scrubbing (would need recorded phoneme
audio clips, a much bigger lift than this static TTS-only site takes
on elsewhere).

Picked: **syllable zones**, one word at a time, Next/Back through this
week's list.

- The slider's track is split into N equal zones, N = `splitIntoSyllables(word).length`.
- The word's full text is shown above the slider; the syllable chunk
  whose zone is currently active is highlighted (e.g. underlined/bolded)
  so the visual reading and the audio line up.
- Dragging the thumb from zone *i* into a new, higher-numbered zone
  speaks that syllable alone, at the existing slow "sounded-out" rate
  (`Speech.speak(syllable, 'sounded-out')` equivalent - speaks just the
  one chunk, not the whole word re-split).
- Dragging backward (into a lower-numbered zone) only updates the
  highlight; it never re-triggers speech, so jiggling the slider back
  and forth doesn't spam audio.
- Reaching the last zone additionally speaks the whole word once at
  normal pace (plain `Speech.speak(word)`), right after that last
  syllable - a clean "that's how it all sounds together" after the
  piece-by-piece decode.
- Releasing/moving the slider back to zero and dragging forward again
  replays the same sequence from the start (re-arms every zone).

## UI shape

New panel, same pattern as `flash-card-panel`/`missing-letter-panel`:

```
┌─────────────────────────────┐
│  ← Home        1 of 10       │   (existing game-progress/home-btn)
│                               │
│          f l i p ping         │   word, current syllable highlighted
│                               │
│   ●━━━━━━━━━━━━━━━━━━━━━━━━   │   slider, one zone per syllable
│                               │
│   [ ← Back ]      [ Next → ] │
└─────────────────────────────┘
```

Added to the home screen's mode list as an 11th button, grouped next to
Practice (both are reading aids, not quizzes):
`🐢 Sound It Out` (placeholder emoji/label - pick whatever reads well
next to the existing mode titles).

A word with only one syllable still works: `splitIntoSyllables` already
returns `[word]` for those, so the slider has a single zone that speaks
the whole word once and does the normal-pace replay at the same time
(both happen at the only/last zone).

## What's left to the builder

- Exact slider styling (reuse `styles.css` conventions already used for
  other controls - `.plan-btn`, `.hint`, etc.) and the mode's emoji/label.
- Whether the slider is a native `<input type="range">` (simplest,
  accessible, but discrete zones mean `step`/zone-boundary math in JS
  rather than free dragging) or a custom draggable element - native
  range input is the right default here, matching the zero-build,
  framework-free style of the rest of the site.
- New pure-logic helper(s) in `assets/logic.js` for mapping a slider
  value (0-100 or 0-N) to a zone index, unit tested alongside the
  existing `splitIntoSyllables` tests in `tests/logic.test.js`.
- Next/Back semantics past the ends of the list: Back on the first word
  and Next on the last - loop, or disable the button - follow whatever
  existing modes that have a fixed word order already do (check
  Flash Cards/Missing Letter for precedent) rather than inventing a new
  convention.
