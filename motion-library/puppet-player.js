/**
 * motion-library/puppet-player.js
 * ============================================================================
 * Tactile 6-12 fps NB3 stop-motion puppet frame-swapper extracted from
 * clip-forge Episodes #01 (serpent & silver-ringed hand), #02 (archivist hands),
 * and #03 (6-state Manly P. Hall portrait, 3-state rose, 3-state prism, 4-state wax seal).
 *
 * Key Guarantees:
 * - Zero dependencies; 100% deterministic (zero Math.random()) for HyperFrames seeking.
 * - Single-active-frame switching (`showOnly`) prevents double-exposure ghosting
 *   even under arbitrary backward/forward timeline seeks.
 * - Compiles Whisper `words.json` directly into tactile 6-12 fps speech-driven
 *   puppet schedules: natural blinks on pauses, vowel/consonant mouth alternation,
 *   and expressive gesture holds on trigger words.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.PuppetPlayer = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const OPEN_VOWEL_RE = /[ao]|ou|aw|ow|ai|oi/i;
  const CLOSED_CONS_RE = /^[bmpfv]/i;

  function clampFps(fps) {
    const n = Number(fps);
    if (!Number.isFinite(n) || n <= 0) return 8;
    return Math.max(4, Math.min(15, n));
  }

  function normalizeWord(w) {
    return String(w || "").toLowerCase().replace(/[^a-z0-9']/g, "");
  }

  /**
   * Resolves a frame specifier into a canonical list of selectors or DOM nodes.
   * Accepts:
   * - Array of selectors/elements: ["#portrait-1", "#portrait-2", ...]
   * - Object `{ prefix: "#portrait-", count: 6, startIndex: 1 }`
   */
  function resolveFrames(framesSpec) {
    if (Array.isArray(framesSpec)) return framesSpec.slice();
    if (framesSpec && typeof framesSpec === "object" && framesSpec.prefix && framesSpec.count) {
      const startIdx = framesSpec.startIndex != null ? framesSpec.startIndex : 1;
      const out = [];
      for (let i = 0; i < framesSpec.count; i++) {
        out.push(framesSpec.prefix + (startIdx + i));
      }
      return out;
    }
    return [];
  }

  /**
   * Creates a discrete multi-frame stop-motion puppet rig.
   * Frame indices can be referenced by 1-based state index (matching Ep #03
   * `PUPPET_EVENTS` `[t, 1..6]`) OR exact selector string.
   */
  function createRig(framesSpec, opts) {
    const o = Object.assign({
      oneBased: true,
      initialState: 1
    }, opts);

    const frames = resolveFrames(framesSpec);

    function resolveTarget(stateOrSelector) {
      if (typeof stateOrSelector === "number") {
        const idx = o.oneBased ? stateOrSelector - 1 : stateOrSelector;
        return frames[Math.max(0, Math.min(frames.length - 1, idx))];
      }
      if (frames.indexOf(stateOrSelector) !== -1) {
        return stateOrSelector;
      }
      return frames[0];
    }

    /**
     * Deterministically displays ONLY `activeState` at `atTime` and hides all siblings.
     */
    function showOnly(tl, activeState, atTime) {
      const activeTarget = resolveTarget(activeState);
      const t = atTime != null ? atTime : 0;
      for (let i = 0; i < frames.length; i++) {
        tl.set(frames[i], { opacity: frames[i] === activeTarget ? 1 : 0 }, t);
      }
    }

    /**
     * Schedules an array of `[timeSec, state]` events (like Ep #03 `PUPPET_EVENTS`).
     * Deduplicates redundant consecutive states for lean GSAP timelines while
     * preserving full backward/forward seek safety.
     */
    function scheduleEvents(tl, events) {
      if (!events || !events.length) {
        showOnly(tl, o.initialState, 0);
        return;
      }
      const sorted = events.slice().sort((a, b) => a[0] - b[0]);
      let lastKey = null;

      // Always initialize at t = 0 cleanly
      const firstAtZero = sorted[0][0] <= 0.001;
      if (!firstAtZero) {
        showOnly(tl, o.initialState, 0);
        lastKey = resolveTarget(o.initialState);
      }

      for (let i = 0; i < sorted.length; i++) {
        const t = Math.max(0, Number(sorted[i][0]) || 0);
        const target = resolveTarget(sorted[i][1]);
        if (target === lastKey && i > 0) continue;
        showOnly(tl, target, t);
        lastKey = target;
      }
    }

    /**
     * Plays a stepped frame sequence (e.g., wax seal 1->2->3->4 or rose 1->2->3)
     * at a tactile 6-12 fps cadence.
     */
    function scheduleSequence(tl, startTime, seqOpts) {
      const so = Object.assign({
        fps: 8,
        order: null, // defaults to all frames in order
        yoyo: false,
        loops: 1,
        holdLast: true,
        returnToState: null
      }, seqOpts);

      const stepSec = 1 / clampFps(so.fps);
      const baseOrder = Array.isArray(so.order) && so.order.length
        ? so.order.slice()
        : frames.map((_, idx) => (o.oneBased ? idx + 1 : idx));

      let cycle = baseOrder.slice();
      if (so.yoyo && baseOrder.length > 2) {
        cycle = cycle.concat(baseOrder.slice(1, -1).reverse());
      }

      let t = startTime;
      for (let l = 0; l < Math.max(1, so.loops); l++) {
        for (let i = 0; i < cycle.length; i++) {
          showOnly(tl, cycle[i], Number(t.toFixed(4)));
          t += stepSec;
        }
      }

      if (!so.holdLast) {
        const ret = so.returnToState != null ? so.returnToState : o.initialState;
        showOnly(tl, ret, Number(t.toFixed(4)));
      }
      return t;
    }

    return {
      frames,
      showOnly,
      scheduleEvents,
      scheduleSequence
    };
  }

  /**
   * Matches a spoken word against a gesture trigger rule.
   */
  function matchesGesture(rule, cleanWord, rawWord, wordIndex, wordStart) {
    if (typeof rule.time === "number" && Math.abs(wordStart - rule.time) <= 0.12) {
      return true;
    }
    if (typeof rule.wordIndex === "number" && rule.wordIndex === wordIndex) {
      return true;
    }
    const m = rule.match;
    if (!m) return false;
    if (m instanceof RegExp) return m.test(rawWord) || m.test(cleanWord);
    if (typeof m === "string") return cleanWord === normalizeWord(m);
    if (Array.isArray(m)) {
      for (let i = 0; i < m.length; i++) {
        if (m[i] instanceof RegExp) {
          if (m[i].test(rawWord) || m[i].test(cleanWord)) return true;
        } else if (cleanWord === normalizeWord(m[i])) {
          return true;
        }
      }
    }
    return false;
  }

  /**
   * Compiles Whisper `words.json` (`[{ word, start, end }, ...]`) into tactile
   * 6-12 fps stop-motion puppet events `[[timeSec, state], ...]`.
   *
   * Features:
   * - Blinks cleanly during natural speech pauses (`gap >= pauseBlinkThreshold`)
   *   and periodic intervals during extended continuous speech.
   * - Alternates talking mouth/head shapes (`talkStates`) weighted by open vowels
   *   vs. closed consonants, subdivided on long words at `fps` cadence.
   * - Raises expressive gesture/emphatic states on trigger words (`gestureMap`).
   * - Optional `overrideWindows` (`[{ start, end, state }]`) for sustained dramatic poses
   *   (e.g., Ep #03 state 5 awe gaze during the dragon reveal).
   */
  function compileSpeechPuppetEvents(words, config) {
    const cfg = Object.assign({
      fps: 8,
      idleState: 1,
      blinkState: 2,
      talkStates: [3, 4],
      gestureMap: [],
      overrideWindows: [],
      pauseBlinkThreshold: 0.42,
      blinkDuration: 0.22,
      periodicBlinkSec: 4.2,
      startIdleDuration: 0.16,
      duration: null
    }, config);

    const fps = clampFps(cfg.fps);
    const stepSec = 1 / fps;
    const talkStates = Array.isArray(cfg.talkStates) && cfg.talkStates.length ? cfg.talkStates : [3, 4];
    const events = [[0.0, cfg.idleState]];

    if (!Array.isArray(words) || !words.length) {
      return events;
    }

    function pushEvent(t, state) {
      const rt = Math.max(0, Number(t.toFixed(3)));
      if (events.length && Math.abs(events[events.length - 1][0] - rt) < 0.015) {
        events[events.length - 1][1] = state;
        return;
      }
      if (events.length && events[events.length - 1][1] === state) return;
      events.push([rt, state]);
    }

    function activeOverride(t) {
      for (let i = 0; i < cfg.overrideWindows.length; i++) {
        const win = cfg.overrideWindows[i];
        if (t >= win.start && t < win.end) return win;
      }
      return null;
    }

    // Optional opening blink right before first speech if there's breathing room
    const firstStart = Number(words[0].start) || 0;
    if (firstStart >= cfg.startIdleDuration + 0.04) {
      pushEvent(Math.max(0.05, firstStart - cfg.blinkDuration), cfg.blinkState);
    }

    let lastBlinkTime = 0;
    let talkCursor = 0;
    let gestureLockUntil = -1;

    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      const wStart = Number(w.start) || 0;
      const wEnd = Math.max(wStart + 0.06, Number(w.end) || wStart + 0.2);
      const prevEnd = i > 0 ? Math.max(0, Number(words[i - 1].end) || 0) : 0;
      const gap = wStart - prevEnd;

      // 1. Check override windows (e.g. silent awe hold)
      const ov = activeOverride(wStart);
      if (ov) {
        pushEvent(ov.start, ov.state);
        continue;
      }

      // 2. Natural blink in speech pauses
      if (i > 0 && gap >= cfg.pauseBlinkThreshold && wStart > gestureLockUntil) {
        const blinkAt = prevEnd + Math.min(gap * 0.42, 0.32);
        const blinkEnd = Math.min(wStart - 0.04, blinkAt + cfg.blinkDuration);
        if (blinkEnd - blinkAt >= 0.12 && !activeOverride(blinkAt)) {
          pushEvent(blinkAt, cfg.blinkState);
          pushEvent(blinkEnd, talkStates[talkStates.length - 1]);
          lastBlinkTime = blinkAt;
        }
      } else if (
        cfg.periodicBlinkSec > 0 &&
        wStart - lastBlinkTime >= cfg.periodicBlinkSec &&
        wStart > gestureLockUntil
      ) {
        // Subtle mid-speech blink right on word onset
        pushEvent(wStart, cfg.blinkState);
        pushEvent(Math.min(wEnd, wStart + Math.min(0.18, cfg.blinkDuration)), talkStates[0]);
        lastBlinkTime = wStart;
        continue;
      }

      // 3. Check gesture trigger words
      const rawWord = String(w.word || "");
      const cleanWord = normalizeWord(rawWord);
      let triggeredRule = null;
      for (let g = 0; g < cfg.gestureMap.length; g++) {
        if (matchesGesture(cfg.gestureMap[g], cleanWord, rawWord, i, wStart)) {
          triggeredRule = cfg.gestureMap[g];
          break;
        }
      }

      if (triggeredRule) {
        pushEvent(wStart, triggeredRule.state);
        const holdSec = triggeredRule.holdSec != null ? triggeredRule.holdSec : Math.max(0.65, wEnd - wStart);
        gestureLockUntil = wStart + holdSec;
        continue;
      }

      if (wStart < gestureLockUntil) {
        continue;
      }

      // 4. Vowel / consonant weighted talk alternation + tactile fps subdivision on long words
      let stateIdx;
      if (talkStates.length >= 2) {
        if (CLOSED_CONS_RE.test(cleanWord)) {
          stateIdx = 0;
        } else if (OPEN_VOWEL_RE.test(cleanWord)) {
          stateIdx = talkCursor % 2 === 0 ? 1 : 0;
        } else {
          stateIdx = talkCursor % talkStates.length;
        }
      } else {
        stateIdx = 0;
      }

      pushEvent(wStart, talkStates[stateIdx]);
      talkCursor++;

      // Subdivide sustained words (> 2.2 steps) at tactile 6-12 fps cadence
      const wordDur = wEnd - wStart;
      if (wordDur > stepSec * 2.4 && talkStates.length >= 2) {
        let subT = wStart + stepSec * 2.0;
        let subFlip = 1;
        while (subT < wEnd - stepSec * 0.7) {
          if (activeOverride(subT)) break;
          const nextIdx = (stateIdx + subFlip) % talkStates.length;
          pushEvent(subT, talkStates[nextIdx]);
          subFlip++;
          subT += stepSec * 2.0;
        }
      }
    }

    // Apply any override windows that fall in silence between words
    for (let i = 0; i < cfg.overrideWindows.length; i++) {
      const win = cfg.overrideWindows[i];
      events.push([Number(win.start.toFixed(3)), win.state]);
      if (win.exitState != null) {
        events.push([Number(win.end.toFixed(3)), win.exitState]);
      }
    }

    // Sort and settle back to idleState for clean seamless looping
    events.sort((a, b) => a[0] - b[0]);
    const lastWordEnd = Number(words[words.length - 1].end) || 0;
    const totalDur = cfg.duration != null ? cfg.duration : lastWordEnd + 0.4;
    if (totalDur > lastWordEnd + 0.08) {
      events.push([Number(Math.min(totalDur - 0.05, lastWordEnd + 0.18).toFixed(3)), cfg.idleState]);
    }

    // Final dedupe pass
    const clean = [];
    for (let i = 0; i < events.length; i++) {
      const ev = events[i];
      if (clean.length && Math.abs(clean[clean.length - 1][0] - ev[0]) < 0.015) {
        clean[clean.length - 1][1] = ev[1];
      } else if (!clean.length || clean[clean.length - 1][1] !== ev[1]) {
        clean.push(ev);
      }
    }
    return clean;
  }

  /**
   * One-liner: creates a rig, compiles Whisper `words.json` into tactile
   * 6-12 fps puppet events, and schedules them onto a GSAP timeline.
   */
  function attachSpeechPuppet(tl, framesSpec, words, config) {
    const rig = createRig(framesSpec, config);
    const events = compileSpeechPuppetEvents(words, config);
    rig.scheduleEvents(tl, events);
    return { rig, events };
  }

  /**
   * Steps a target element across discrete keyframes at 6-12 fps stop-motion
   * cadence (e.g., Ep #01 Alan Moore's hand gripping the paper lip in 5 tactile holds,
   * or flickering flame cards).
   * @param {Object} tl - GSAP timeline
   * @param {string|HTMLElement} target
   * @param {Array.<Object>} poses - array of GSAP transform props [{x, y, rotation, scale}, ...]
   * @param {number} startTime
   * @param {Object} [opts]
   */
  function scheduleSteppedMotion(tl, target, poses, startTime, opts) {
    const o = Object.assign({ fps: 8, stepSec: null }, opts);
    const dt = o.stepSec != null ? o.stepSec : 1 / clampFps(o.fps);
    let t = startTime;
    for (let i = 0; i < poses.length; i++) {
      tl.set(target, poses[i], Number(t.toFixed(4)));
      t += dt;
    }
    return t;
  }

  return {
    createRig,
    compileSpeechPuppetEvents,
    attachSpeechPuppet,
    scheduleSteppedMotion
  };
});
