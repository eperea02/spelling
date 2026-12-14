# Spelling Practice

A phone-friendly spelling practice game for weekly word lists. Static
site — plain HTML/CSS/JS, no build tools, ready to publish as-is with
GitHub Pages.

## Structure

- `index.html` — the whole page: home screen, game screen, results screen
- `styles.css` — shared styling
- `script.js` — DOM rendering and event wiring for all eleven game modes
- `assets/logic.js` — pure game logic (shuffling, answer checking,
  multiple-choice distractor generation, letter scrambling, word search
  grid generation and selection matching, crossword layout generation
  and slot lookup, word masking, memory-match deck building,
  sentence-prompt building, scoring, streak calculation), unit tested
  with Node's built-in test runner
- `assets/storage.js` — localStorage progress persistence, schema
  versioned, unit tested with an injected fake store
- `assets/speech.js` — Web Speech API wrapper (browser-only)
- `data/words.json` — the current week's word list

## Updating the weekly word list

The word list updates itself automatically: a cron job on the family
Pi (`spelling_words_sync` in the `automation` repo, not part of this
repo) checks Kim Robinson's weekly FACTS email, and when it finds a
new "Spelling words for next week: ..." list it overwrites
`data/words.json` here, commits, and pushes straight to `main` — no
review step, no secrets stored in this repo. To set the list by hand
instead — or to add example sentences, which the automation doesn't
fill in — edit `data/words.json`:

```json
{
  "week": "2026-09-21",
  "words": ["example", "words", "here"],
  "sentences": {
    "example": "This is an example sentence."
  }
}
```

`week` is a free-text label shown on the home screen and used as the
key for "best score" tracking, so a new week naturally starts fresh
best scores without losing history for prior weeks.

`sentences` is optional and only used by the **Spell It in a Sentence**
mode: a map from word to one example sentence that contains that word
(any case). Words without a sentence still work in every mode —
Spell It in a Sentence just falls back to repeating the word instead
of using it in context. Commit and push — no other changes needed.

## Game modes

1. **Practice** — just a clean list of this week's words, each with a
   🔊 button to hear it spoken; no scoring, no round to finish. Meant
   as a no-pressure first look before trying one of the quiz modes.
2. **Sound It Out** — one word at a time; drag the slider left to right to
   sound it out syllable by syllable (reusing the same `splitIntoSyllables`
   chunks every other mode speaks), with the syllable currently under the
   slider highlighted. Reaching the end also plays the whole word once at
   normal pace. No scoring — step through this week's list with Back/Next,
   wrapping from the last word back to the first.
3. **Hear It, Type It** — the word is spoken aloud (Web Speech API);
   type the spelling. Falls back to a length/first-letter hint if
   speech isn't supported on the browser.
4. **Multiple Choice** — pick the correct spelling among a few
   algorithmically generated near-miss options.
5. **Unscramble** — tap scrambled letter tiles into the correct order.
6. **Word Search** — tap the first letter of a word, then its last
   letter, to find every word hidden in the grid (in any of 8
   directions, forwards or backwards).
7. **Crossword** — a grid is generated from the week's word list
   (words intersect on shared letters where possible). Tap a slot to
   hear it spoken aloud, then type the letters; a slot locks in green
   once it's filled correctly. Finishing every slot completes the
   round.
8. **Flash Cards** — tap the card to hear the word and reveal its
   spelling, then self-grade with "I Knew It" / "Missed It".
9. **Missing Letter** — the word appears with about 40% of its letters
   blanked out; type the full word.
10. **Spell It in a Sentence** — spelling-bee style: the word is spoken,
    used in a sentence, then spoken again (with the sentence also shown
    on screen, word blanked out); type the word.
11. **Memory Match** — flip two cards at a time to pair each word's
    spoken-word card with its written-spelling card.

Every mode speaks words "sounded out": broken into syllable-ish chunks
("flip. ping.") at a slower rate (`splitIntoSyllables` in
`assets/logic.js`, a dictionary-free heuristic — vowel groups are
syllable nuclei, with the common silent-e and regular-"-ed" patterns
folded in so simple words like "flipped" or "there" aren't
over-split), so an early reader can decode it rather than just
re-hearing it at normal speed. In Spell It in a Sentence, only the
target word is sounded out this way — the example sentence itself is
spoken at normal pace for natural context.

Progress (best score per week/mode, and a daily play streak) is saved
in the browser's localStorage — private to that phone/browser, no
account needed.

## Running the tests

```bash
node --test tests/data.test.js
node --test tests/logic.test.js
node --test tests/storage.test.js
```

## Running locally

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/`.

## Publishing

This site is designed to be served directly by GitHub Pages from the
repository root (no build step): Settings → Pages → deploy from the
`main` branch, root folder.
