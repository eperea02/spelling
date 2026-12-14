# Sound It Out Slider Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an 11th game mode, "Sound It Out" — one word at a time, with a slider that sounds out the word syllable-by-syllable as it's dragged left to right, as a no-pressure reading aid (no scoring, no results screen).

**Architecture:** Follows the site's existing one-panel-per-mode structure exactly (`index.html`/`script.js`, no build step). One new pure function in `assets/logic.js` maps the native range-input's value to a syllable-zone index; everything else is DOM wiring in `script.js` in the same untested style as every other mode's DOM wiring (only `assets/logic.js` and `assets/storage.js` have automated tests in this repo).

**Tech Stack:** Plain HTML/CSS/JS, no framework, no build step. Node's built-in test runner (`node --test`) for `assets/logic.js`. Web Speech API via the existing `assets/speech.js` wrapper.

**Spec:** `docs/superpowers/specs/2026-12-14-sound-it-out-slider-design.md`

## Global Constraints

- No build step, no new dependencies — plain HTML/CSS/JS only.
- No scoring, no results screen, no "perfect" star for this mode — it's a reading aid, not a quiz.
- Word's spelling is always fully visible — never masked.
- Reuses `splitIntoSyllables` (already in `assets/logic.js`) for syllable chunks — no new phonetic/dictionary infrastructure.
- The slider is a native `<input type="range">` (matches the site's framework-free style).
- Dragging backward only updates the highlight; it never re-triggers speech, *except* landing exactly back on slider value 0, which re-arms every zone.
- Reaching the last zone also speaks the whole word once at normal pace, right after that syllable.
- Word order for this mode is NOT shuffled (`state.words` in original list order) — pairs conceptually with Practice mode, which is also unshuffled.
- Next/Back wrap around (Back from the first word goes to the last, Next from the last goes to the first) — there is no existing "end of round" precedent to follow here (every other mode either auto-advances via scoring or, like Practice, has no navigation at all), so this plan treats it as a free-running carousel consistent with having no results screen.

## Review Focus

- A single-syllable word (`splitIntoSyllables` returns one chunk) must map every slider value to zone 0 without dividing by zero or going out of range — exercised by automated tests in Task 1.
- Slider value exactly 100 must map to the last zone index (`zoneCount - 1`), never `zoneCount` (off-by-one/out-of-bounds) — exercised by automated tests in Task 1.
- Dragging backward then forward again, without the value passing through exactly 0, must not re-speak a zone already reached — no automated harness for `script.js` exists in this repo (only `assets/logic.js`/`assets/storage.js` are node-tested), so this is a manual verification step in Task 3.
- Switching word via Next/Back mid-drag must fully reset: slider back to 0, highlight on the first syllable, no leftover queued speech from the previous word — manual verification step in Task 3.
- A browser without Web Speech API support must not throw when the slider is dragged, and must show a fallback hint instead of silently doing nothing — manual verification step in Task 3 (mirrors the existing `hear-type` fallback-hint precedent).

---

### Task 1: `zoneIndexForSliderValue` pure helper

**Files:**
- Modify: `assets/logic.js` (add function + export)
- Test: `tests/logic.test.js`

**Interfaces:**
- Produces: `zoneIndexForSliderValue(value: number, zoneCount: number) -> number` — `value` is a slider reading in `[0, 100]`; `zoneCount` is the number of syllables (`>= 1`); returns an integer zone index in `[0, zoneCount - 1]`.

- [ ] **Step 1: Write the failing tests**

```js
test('zoneIndexForSliderValue maps 0 to the first zone', () => {
  assert.strictEqual(zoneIndexForSliderValue(0, 3), 0);
});

test('zoneIndexForSliderValue maps 100 to the last zone, not past it', () => {
  assert.strictEqual(zoneIndexForSliderValue(100, 3), 2);
});

test('zoneIndexForSliderValue divides the track evenly across zones', () => {
  assert.strictEqual(zoneIndexForSliderValue(49, 2), 0);
  assert.strictEqual(zoneIndexForSliderValue(50, 2), 1);
});

test('zoneIndexForSliderValue always returns zone 0 for a single-syllable word', () => {
  assert.strictEqual(zoneIndexForSliderValue(0, 1), 0);
  assert.strictEqual(zoneIndexForSliderValue(50, 1), 0);
  assert.strictEqual(zoneIndexForSliderValue(100, 1), 0);
});
```

Add these alongside the other `splitIntoSyllables` tests, and add `zoneIndexForSliderValue` to the `require('../assets/logic.js')` destructure at the top of `tests/logic.test.js`.

- [ ] **Step 2: Run tests to verify they fail**

Run: `node --test tests/logic.test.js`
Expected: FAIL — `zoneIndexForSliderValue is not defined` (or not a function).

- [ ] **Step 3: Implement `zoneIndexForSliderValue(value, zoneCount)` in `assets/logic.js`**

Place it near `splitIntoSyllables`. Approach: `Math.floor(value / 100 * zoneCount)`, clamped to `zoneCount - 1` so `value === 100` can't land one past the last zone.

- [ ] **Step 4: Run tests to verify they pass**

Run: `node --test tests/logic.test.js`
Expected: PASS, all tests including the four new ones.

- [ ] **Step 5: Add `zoneIndexForSliderValue` to the `module.exports` block** at the bottom of `assets/logic.js`, alongside `splitIntoSyllables`.

- [ ] **Step 6: Run the full test suite to verify nothing else broke**

Run: `node --test tests/data.test.js tests/logic.test.js tests/storage.test.js`
Expected: PASS.

- [ ] **Step 7: Commit**

```bash
git add assets/logic.js tests/logic.test.js
git commit -m "Add zoneIndexForSliderValue for the Sound It Out slider"
```

---

### Task 2: Static markup and styling

**Files:**
- Modify: `index.html`
- Modify: `styles.css`

**Interfaces:**
- Produces: DOM elements `sound-it-out-panel`, `sound-it-out-hint`, `sound-it-out-word`, `sound-it-out-slider`, `sound-it-out-back-btn`, `sound-it-out-next-btn`, and a mode button with `data-mode="sound-it-out"` — Task 3's `cacheDom()` wires all of these up by these exact ids.

- [ ] **Step 1: Add the mode button to the home screen's `#mode-list`** in `index.html`, right after the Practice button (it pairs with Practice as a no-pressure mode, so no `mode-star` span, matching Practice's button):

```html
<button type="button" class="mode-btn" data-mode="sound-it-out">
  <span class="mode-title">🐢 Sound It Out</span>
</button>
```

- [ ] **Step 2: Add the panel to `#game-screen`** in `index.html`, after `#practice-panel`:

```html
<div id="sound-it-out-panel" class="mode-panel" hidden>
  <p class="hint">Slide left to right to sound out the word.</p>
  <p id="sound-it-out-hint" class="hint" hidden></p>
  <p id="sound-it-out-word" class="sound-out-word"></p>
  <input type="range" id="sound-it-out-slider" class="sound-out-slider" min="0" max="100" value="0" />
  <div class="sound-out-controls">
    <button type="button" id="sound-it-out-back-btn" class="plan-btn plan-btn-secondary">← Back</button>
    <button type="button" id="sound-it-out-next-btn" class="plan-btn">Next →</button>
  </div>
</div>
```

- [ ] **Step 3: Add styling to `styles.css`**, near `.masked-word`/`.practice-word`:

```css
.sound-out-word {
  width: 100%;
  padding: 24px;
  font-size: 1.8rem;
  font-weight: 700;
  text-align: center;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--card);
}
.sound-out-syllable.active { color: var(--accent); text-decoration: underline; }
.sound-out-slider { width: 100%; }
.sound-out-controls { display: flex; gap: 10px; width: 100%; }
.sound-out-controls .plan-btn { flex: 1; }
```

- [ ] **Step 4: Verify the new ids and mode button are present and unique**

Run: `grep -o 'id="sound-it-out-[a-z-]*"\|data-mode="sound-it-out"' index.html | sort | uniq -c`
Expected: each of `sound-it-out-panel`, `sound-it-out-hint`, `sound-it-out-word`, `sound-it-out-slider`, `sound-it-out-back-btn`, `sound-it-out-next-btn`, and `data-mode="sound-it-out"` appears exactly once (count 1).

- [ ] **Step 5: Commit**

```bash
git add index.html styles.css
git commit -m "Add Sound It Out panel markup and styling"
```

---

### Task 3: Wire up the mode in `script.js`, sync docs

**Files:**
- Modify: `script.js`
- Modify: `index.html:7` (meta description word count), `README.md` (game modes list + file structure description)

**Interfaces:**
- Consumes: `splitIntoSyllables(word) -> string[]` and `zoneIndexForSliderValue(value, zoneCount) -> number` from `assets/logic.js` (Task 1); `Speech.isSupported() -> boolean`, `Speech.speak(text, style)`, `Speech.speakSequence(parts)`, `Speech.cancel()` from `assets/speech.js` (existing).

- [ ] **Step 1: Cache the new DOM elements** in `cacheDom()` in `script.js`, after the `el.practiceList` lines:

```js
el.soundItOutPanel = document.getElementById('sound-it-out-panel');
el.soundItOutHint = document.getElementById('sound-it-out-hint');
el.soundItOutWord = document.getElementById('sound-it-out-word');
el.soundItOutSlider = document.getElementById('sound-it-out-slider');
el.soundItOutBackBtn = document.getElementById('sound-it-out-back-btn');
el.soundItOutNextBtn = document.getElementById('sound-it-out-next-btn');
```

- [ ] **Step 2: Add state fields** to the `state` object at the top of `script.js`:

```js
soundOutZoneCount: 1,
soundOutMaxZoneReached: -1,
soundOutSyllableEls: [],
```

- [ ] **Step 3: Wire the new event listeners** in `init()`, after the `el.gameHomeBtn.addEventListener(...)` line:

```js
el.soundItOutSlider.addEventListener('input', onSoundItOutSliderInput);
el.soundItOutBackBtn.addEventListener('click', function () { stepSoundItOut(-1); });
el.soundItOutNextBtn.addEventListener('click', function () { stepSoundItOut(1); });
```

- [ ] **Step 4: Hook the mode into `startRound()`**

Add `el.soundItOutWord.innerHTML = '';` to the stale-content cleanup block (next to the other `el.*.innerHTML = ''` lines). Add `el.soundItOutPanel.hidden = mode !== 'sound-it-out';` alongside the other panel-visibility lines. Immediately after the existing `state.order = shuffleWords(state.words);` line, add:

```js
if (mode === 'sound-it-out') state.order = state.words.slice();
```

Add a branch to the mode dispatch `if/else if` chain (before the final `else { showCurrentWord(); }`):

```js
} else if (mode === 'sound-it-out') {
  setupSoundItOut();
```

- [ ] **Step 5: Implement the mode's functions**, placed near `setupPractice()`:

```js
function setupSoundItOut() {
  state.index = 0;
  showSoundItOutWord();
}

function showSoundItOutWord() {
  var word = state.order[state.index];
  state.soundOutZoneCount = splitIntoSyllables(word).length;
  state.soundOutMaxZoneReached = -1;
  el.soundItOutSlider.value = 0;
  el.gameProgress.textContent = 'Word ' + (state.index + 1) + ' of ' + state.order.length;
  el.soundItOutHint.hidden = Speech.isSupported();
  el.soundItOutHint.textContent = 'Audio not supported on this browser — slide to reveal each part.';
  renderSoundItOutWord(word);
}

function renderSoundItOutWord(word) {
  el.soundItOutWord.innerHTML = '';
  state.soundOutSyllableEls = splitIntoSyllables(word).map(function (syllable) {
    var span = document.createElement('span');
    span.className = 'sound-out-syllable';
    span.textContent = syllable;
    el.soundItOutWord.appendChild(span);
    return span;
  });
  highlightSoundItOutZone(0);
}

function highlightSoundItOutZone(zoneIndex) {
  state.soundOutSyllableEls.forEach(function (span, i) {
    span.classList.toggle('active', i === zoneIndex);
  });
}

function onSoundItOutSliderInput() {
  var value = Number(el.soundItOutSlider.value);
  if (value === 0) state.soundOutMaxZoneReached = -1;
  var zoneIndex = zoneIndexForSliderValue(value, state.soundOutZoneCount);
  highlightSoundItOutZone(zoneIndex);
  if (zoneIndex > state.soundOutMaxZoneReached) {
    speakSoundItOutZone(zoneIndex);
    state.soundOutMaxZoneReached = zoneIndex;
  }
}

function speakSoundItOutZone(zoneIndex) {
  if (!Speech.isSupported()) return;
  var word = state.order[state.index];
  var syllable = state.soundOutSyllableEls[zoneIndex].textContent;
  if (zoneIndex === state.soundOutZoneCount - 1) {
    Speech.speakSequence([
      { text: syllable, style: 'sounded-out' },
      { text: word },
    ]);
  } else {
    Speech.speak(syllable, 'sounded-out');
  }
}

function stepSoundItOut(delta) {
  Speech.cancel();
  state.index = (state.index + delta + state.order.length) % state.order.length;
  showSoundItOutWord();
}
```

- [ ] **Step 6: Sync documentation counts and add the new mode to the list**

In `index.html`'s `<meta name="description">`: change "ten quick game modes" to "eleven quick game modes". In `script.js`'s top-of-file comment: change "all ten game modes" to "all eleven game modes". In `README.md`: change "DOM rendering and event wiring for all ten game modes" to "eleven game modes", and add an entry to the numbered "Game modes" list (after Practice, renumbering the rest):

```markdown
2. **Sound It Out** — one word at a time; drag the slider left to right to
   sound it out syllable by syllable (reusing the same `splitIntoSyllables`
   chunks every other mode speaks), with the syllable currently under the
   slider highlighted. Reaching the end also plays the whole word once at
   normal pace. No scoring — step through this week's list with Back/Next,
   wrapping from the last word back to the first.
```

- [ ] **Step 7: Run the full automated test suite**

Run: `node --test tests/data.test.js tests/logic.test.js tests/storage.test.js`
Expected: PASS (confirms this task didn't break the pure-logic layer it depends on).

- [ ] **Step 8: Manual verification in a browser**

Run: `python3 -m http.server 8000`, open `http://localhost:8000/`.

Check each of these (ties back to this plan's Review Focus):
- Open "Sound It Out" from the home screen: the first word of the week's list appears, slider at the far left, first syllable highlighted, no sound yet.
- Drag the slider slowly left to right: each syllable highlights and is spoken once as you enter its zone; reaching the far right also speaks the whole word.
- Drag back to the left, then forward again without returning all the way to 0: no syllable re-speaks until you pass the point you'd already reached.
- Drag all the way back to 0, then forward again: the first syllable speaks again (re-armed).
- Tap Next: moves to the next word, slider resets to 0, first syllable highlighted, nothing auto-speaks until you drag.
- Tap Back from the first word: wraps to the last word in the list.
- Tap Back/Next rapidly a few times: no leftover/overlapping speech from a previous word.
- In a browser/profile with speech synthesis disabled (or check devtools: `delete window.speechSynthesis` in the console, then reload): the hint text appears and dragging the slider still highlights syllables without throwing a console error.

- [ ] **Step 9: Commit**

```bash
git add script.js index.html README.md
git commit -m "Wire up the Sound It Out mode"
```
