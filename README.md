# Spelling Practice

A phone-friendly spelling practice game for weekly word lists. Static
site — plain HTML/CSS/JS, no build tools, ready to publish as-is with
GitHub Pages.

## Structure

- `index.html` — the whole page: home screen, game screen, results screen
- `styles.css` — shared styling
- `script.js` — DOM rendering and event wiring for all ten game modes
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
- `data/spelling_email_state.json` — IDs of the weekly-update emails
  already imported, so the automation never double-applies one
- `scripts/check_spelling_email.py` — reads Kim Robinson's weekly FACTS
  email over IMAP, pulls out the "Spelling words for next week: ..."
  line, and overwrites `data/words.json`
- `scripts/send_update_notification.py` — emails a confirmation once a
  new word list has been committed
- `.github/workflows/weekly-spelling-check.yml` — runs the check daily
  and auto-publishes a new list the day it's found (see "Automatic
  weekly updates")

## Updating the weekly word list

The word list updates itself automatically (see below) whenever Kim's
weekly email includes one. To set it by hand instead — or to add
example sentences, which the automation doesn't fill in — edit
`data/words.json`:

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
2. **Hear It, Type It** — the word is spoken aloud (Web Speech API);
   type the spelling. Falls back to a length/first-letter hint if
   speech isn't supported on the browser.
3. **Multiple Choice** — pick the correct spelling among a few
   algorithmically generated near-miss options.
4. **Unscramble** — tap scrambled letter tiles into the correct order.
5. **Word Search** — tap the first letter of a word, then its last
   letter, to find every word hidden in the grid (in any of 8
   directions, forwards or backwards).
6. **Crossword** — a grid is generated from the week's word list
   (words intersect on shared letters where possible). Tap a slot to
   hear it spoken aloud, then type the letters; a slot locks in green
   once it's filled correctly. Finishing every slot completes the
   round.
7. **Flash Cards** — tap the card to hear the word and reveal its
   spelling, then self-grade with "I Knew It" / "Missed It".
8. **Missing Letter** — the word appears with about 40% of its letters
   blanked out; type the full word.
9. **Spell It in a Sentence** — spelling-bee style: the word is spoken,
   used in a sentence, then spoken again (with the sentence also shown
   on screen, word blanked out); type the word.
10. **Memory Match** — flip two cards at a time to pair each word's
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

## Automatic weekly updates

A GitHub Actions workflow checks Kim Robinson's inbox (the "First Grade
Weekly Update" emails from FACTS) once a day. When it finds a word list
in an email it hasn't imported yet, it **publishes it immediately** —
overwrites `data/words.json`, runs the tests, commits, and pushes
straight to `main` — then emails a confirmation to the same inbox
("Spelling words updated: week of ..."). There's no review step: the
notification email *is* the record of what changed, so glance at it
each week in case a word got misread.

The parser looks for a sentence shaped like "Spelling words for next
week: word, word, word." anywhere in the email body and takes the
comma-separated list up to the first period. The new week is labeled
with the Monday following the email's date. Sentences aren't set by
the automation — add them by hand afterward if you want
**Spell It in a Sentence** to use real examples that week.

One-time setup (your Google account, then the repository):

1. Turn on 2-Step Verification on the Gmail account these updates
   arrive at (myaccount.google.com/security), if it isn't already on.
2. Create an **App Password** (search "App Passwords" in your Google
   Account, choose "Mail" / "Other (Custom name)") — a 16-character
   password just for this workflow.
3. **Settings → Secrets and variables → Actions → New repository
   secret**, add two secrets: `GMAIL_ADDRESS` (the full email address)
   and `GMAIL_APP_PASSWORD` (the 16-character password from step 2).

Until both secrets are set, the daily run simply fails (red ✗ in the
**Actions** tab) without touching the repo. To run it on demand, or to
test the setup, open **Actions → Weekly spelling word check → Run
workflow**.

## Running the tests

```bash
node --test tests/data.test.js
node --test tests/logic.test.js
node --test tests/storage.test.js
python3 -m unittest discover -s tests -p "test_*.py" -v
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
