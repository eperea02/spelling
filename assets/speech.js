// assets/speech.js
// Wraps the browser's Web Speech API so the rest of the app never touches
// `window.speechSynthesis` directly. Browser-only — not loaded in Node tests.
// Browser: exposes a global `Speech` object built by an IIFE. No Node export.

var Speech = (function () {
  function isSupported() {
    return typeof window !== 'undefined' &&
      'speechSynthesis' in window &&
      typeof SpeechSynthesisUtterance !== 'undefined';
  }

  // Some engines (iOS Safari especially) can silently garbage-collect a
  // SpeechSynthesisUtterance before it's actually spoken if nothing keeps a
  // reference to it after speak() returns - speak() is fire-and-forget, and
  // the native engine doesn't always get to it immediately, so a GC cycle in
  // that window drops it with no error. Keeping every pending utterance in
  // this array (cleared once it starts, ends, or errors) prevents that.
  var pending = [];

  // TEMPORARY, for debugging the iOS no-audio report - remove once resolved.
  // Lets a caller observe what actually happens to each utterance
  // (queued/started/ended/errored), since speak() itself gives no feedback.
  var debugHook = null;
  function setDebugHook(fn) { debugHook = fn; }
  function notifyDebug(type, text, detail) {
    if (debugHook) debugHook(type, text, detail);
  }

  function queueUtterance(text, rate) {
    var utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = rate;
    pending.push(utterance);
    function unpend() {
      var i = pending.indexOf(utterance);
      if (i !== -1) pending.splice(i, 1);
    }
    utterance.onstart = function () { notifyDebug('start', text); };
    utterance.onend = function () { unpend(); notifyDebug('end', text); };
    utterance.onerror = function (e) { unpend(); notifyDebug('error', text, e && e.error); };
    window.speechSynthesis.speak(utterance);
    notifyDebug('queued', text);
    return utterance;
  }

  // style: undefined/'word' speaks it plainly; 'spelled' names each letter
  // ("F. L. I. P. P. E. D."); 'sounded-out' speaks it broken into syllable
  // chunks ("flip. ping.") at a slower rate, for a young reader decoding it.
  function speakOne(text, style) {
    if (style === 'spelled') {
      queueUtterance(spellOutWord(text), 0.65);
    } else if (style === 'sounded-out') {
      queueUtterance(splitIntoSyllables(text).join('. ') + '.', 0.45);
    } else {
      queueUtterance(text, 0.65);
    }
  }

  function speak(word, style) {
    if (!isSupported()) return false;
    window.speechSynthesis.cancel();
    speakOne(word, style);
    return true;
  }

  // Speaks several parts in sequence (e.g. word, then a sentence at normal
  // pace, then the word again) without cancelling between them, so they
  // play back to back as one logical utterance. Each part is
  // { text, style }; style follows the same rules as speak()'s style arg.
  function speakSequence(parts) {
    if (!isSupported()) return false;
    window.speechSynthesis.cancel();
    parts.forEach(function (part) { speakOne(part.text, part.style); });
    return true;
  }

  function cancel() {
    if (isSupported()) window.speechSynthesis.cancel();
  }

  // Queues one utterance after whatever's already queued, without cancelling
  // it first — unlike speak()/speakSequence(). For callers that fire many
  // times in quick succession (e.g. a slider dragged across several zones)
  // and want each one to finish instead of cutting off the last.
  function enqueue(text, style) {
    if (!isSupported()) return false;
    speakOne(text, style);
    return true;
  }

  return { isSupported: isSupported, speak: speak, speakSequence: speakSequence, enqueue: enqueue, cancel: cancel, setDebugHook: setDebugHook };
})();
