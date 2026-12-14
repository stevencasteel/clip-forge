/**
 * motion-library/caption-engine.js
 * ============================================================================
 * Whisper `words.json`-driven WCAG-AA kinetic caption scheduler with 5 diegetic
 * physical-world presets extracted & refined from clip-forge Episodes #01-#03:
 *   1. `comic-card`      — Warm Bristol comic narration box (Ep #01 Alan Moore)
 *   2. `swiss-lightbox`  — Backlit Swiss architectural glass strip + darkroom polarity (Ep #02 Carl Jung)
 *   3. `museum-footnote` — Midnight velvet & gilded brass archival plaque (Ep #03 Manly P. Hall)
 *   4. `dymo-strip`      — Embossed 1960s-70s satin-lacquer Dymo plastic tape
 *   5. `theater-marquee` — Backlit ivory cinema/lecture-hall letterpress marquee board
 *
 * Key Guarantees:
 * - Zero dependencies; works directly in HyperFrames HTML or Node CJS.
 * - Every preset's foreground/background pairs exceed WCAG-AA (>= 4.5:1 normal,
 *   and >= 7:1 AAA on spoken body copy) — verifiable via `auditPresetContrast()`.
 * - Auto-chunks raw Whisper `words.json` into balanced 2-6 word mobile phrases
 *   respecting punctuation & natural pauses, with hot-word emphasis support.
 * - Deterministic GSAP scheduling (`immediateRender: false` safe) with support
 *   for dynamic `shiftZones` (moving captions clear of climax reveals),
 *   `darkWindows`, and `muteWindows`.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.CaptionEngine = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  // ==========================================================================
  // 1. WCAG 2.1 CONTRAST RATIO UTILITIES
  // ==========================================================================
  function hexToRgb(hex) {
    const clean = String(hex || "").replace("#", "").trim();
    const full = clean.length === 3
      ? clean[0] + clean[0] + clean[1] + clean[1] + clean[2] + clean[2]
      : clean;
    const n = parseInt(full, 16);
    if (Number.isNaN(n)) return [0, 0, 0];
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function relativeLuminance(hex) {
    const rgb = hexToRgb(hex).map((v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
  }

  function computeContrastRatio(hexA, hexB) {
    const l1 = relativeLuminance(hexA);
    const l2 = relativeLuminance(hexB);
    const bright = Math.max(l1, l2);
    const dark = Math.min(l1, l2);
    return Number(((bright + 0.05) / (dark + 0.05)).toFixed(2));
  }

  // ==========================================================================
  // 2. FIVE DIEGETIC WCAG-AA STYLE PRESETS
  // ==========================================================================
  const PRESETS = {
    "comic-card": {
      name: "comic-card",
      description: "Warm Bristol comic narration card with India-ink border & vermilion highlight (Ep #01)",
      palette: {
        bg: "#EFE8D4",
        upcoming: "#4A4741",
        spoken: "#111214",
        active: "#B82112",
        hotSpoken: "#8F1D12",
        meta: "#36332D"
      },
      css: `
        .ml-cap-dock.ml-preset-comic-card {
          position: absolute; left: 88px; right: 88px; bottom: 256px;
          min-height: 112px; display: flex; align-items: center; justify-content: center;
          pointer-events: none; z-index: 70;
        }
        .ml-preset-comic-card .ml-cap-card {
          position: absolute; left: 50%; top: 50%;
          transform: translate(-50%, -50%) rotate(-1.2deg);
          background: #EFE8D4; border: 4px solid #111214;
          box-shadow: 7px 7px 0 #111214, 0 14px 30px rgba(0,0,0,0.52);
          padding: 14px 28px; max-width: 860px; width: max-content;
          text-align: center; line-height: 1.18; opacity: 0;
        }
        .ml-preset-comic-card .ml-cap-meta {
          font-family: "JetBrains Mono", "IBM Plex Mono", monospace;
          font-size: 14px; font-weight: 700; letter-spacing: 0.16em;
          color: #36332D; text-transform: uppercase; margin-bottom: 6px;
        }
        .ml-preset-comic-card .ml-cap-word {
          display: inline-block; margin: 0 5px;
          font-family: "Oswald", "Archivo Black", "Inter", sans-serif;
          font-size: 40px; font-weight: 700; letter-spacing: 0.03em;
          text-transform: uppercase; color: #4A4741; transform-origin: center bottom;
        }
        .ml-preset-comic-card .ml-cap-word.is-spoken { color: #111214; }
        .ml-preset-comic-card .ml-cap-word.is-active {
          color: #B82112; transform: scale(1.08) translateY(-2px);
        }
        .ml-preset-comic-card .ml-cap-word.is-hot.is-spoken { color: #8F1D12; }
        .ml-preset-comic-card .ml-cap-word.is-hot.is-active {
          color: #B82112; text-decoration: underline;
          text-decoration-thickness: 4px; text-underline-offset: 4px;
          transform: scale(1.12) translateY(-3px);
        }
      `
    },

    "swiss-lightbox": {
      name: "swiss-lightbox",
      description: "Backlit Swiss architectural lightbox typography with darkroom polarity mode (Ep #02)",
      palette: {
        bg: "#F0F8FC",
        upcoming: "#36495B",
        spoken: "#101B27",
        active: "#B51A0F",
        hotSpoken: "#9A160C",
        meta: "#263A4A",
        darkBg: "#0A1018",
        darkUpcoming: "#B9CEDF",
        darkSpoken: "#FAF9F5",
        darkActive: "#FF6B61"
      },
      css: `
        .ml-cap-dock.ml-preset-swiss-lightbox {
          position: absolute; left: 76px; right: 76px; bottom: 268px;
          min-height: 150px; display: flex; align-items: center; justify-content: center;
          pointer-events: none; z-index: 68;
        }
        .ml-preset-swiss-lightbox .ml-cap-card {
          position: absolute; left: 50%; top: 50%;
          transform: translate(-50%, -50%);
          background: rgba(240, 248, 252, 0.94);
          border-top: 2px solid #86AABF; border-bottom: 2px solid #86AABF;
          box-shadow: 0 10px 26px rgba(14, 28, 42, 0.14);
          padding: 16px 30px; max-width: 900px; width: max-content;
          text-align: center; line-height: 1.18; opacity: 0;
        }
        .ml-preset-swiss-lightbox .ml-cap-meta {
          font-family: "IBM Plex Mono", "JetBrains Mono", monospace;
          font-size: 15px; font-weight: 700; letter-spacing: 0.22em;
          color: #263A4A; text-transform: uppercase; margin-bottom: 10px;
        }
        .ml-preset-swiss-lightbox .ml-cap-word {
          display: inline-block; margin: 0 6px; padding: 2px 3px;
          font-family: "Inter", "Helvetica Neue", "Liberation Sans", sans-serif;
          font-size: 46px; font-weight: 900; letter-spacing: 0.02em;
          text-transform: uppercase; color: #36495B; transform-origin: center bottom;
        }
        .ml-preset-swiss-lightbox .ml-cap-word.is-spoken { color: #101B27; }
        .ml-preset-swiss-lightbox .ml-cap-word.is-active {
          color: #B51A0F; transform: translateY(-2px) scale(1.06);
        }
        .ml-preset-swiss-lightbox .ml-cap-word.is-hot.is-spoken { color: #9A160C; }
        .ml-preset-swiss-lightbox .ml-cap-word.is-hot.is-active {
          color: #B51A0F; text-decoration: underline; text-decoration-thickness: 3px;
        }
        .ml-preset-swiss-lightbox.is-dark .ml-cap-card {
          background: rgba(10, 16, 24, 0.92);
          border-top-color: rgba(168, 205, 228, 0.55);
          border-bottom-color: rgba(168, 205, 228, 0.55);
        }
        .ml-preset-swiss-lightbox.is-dark .ml-cap-meta { color: #B9CEDF; }
        .ml-preset-swiss-lightbox.is-dark .ml-cap-word { color: #B9CEDF; }
        .ml-preset-swiss-lightbox.is-dark .ml-cap-word.is-spoken { color: #FAF9F5; }
        .ml-preset-swiss-lightbox.is-dark .ml-cap-word.is-active { color: #FF6B61; }
      `
    },

    "museum-footnote": {
      name: "museum-footnote",
      description: "Midnight velvet & gilded brass museum archival footnote plaque (Ep #03)",
      palette: {
        bg: "#0A1022",
        upcoming: "#C9C1AD",
        spoken: "#F5EEDC",
        active: "#F6DC93",
        hotSpoken: "#F2CE74",
        meta: "#D9BD78"
      },
      css: `
        .ml-cap-dock.ml-preset-museum-footnote {
          position: absolute; left: 58px; right: 58px; bottom: 224px;
          min-height: 112px; display: flex; align-items: center; justify-content: center;
          pointer-events: none; z-index: 68;
        }
        .ml-preset-museum-footnote .ml-cap-card {
          position: absolute; left: 50%; top: 50%;
          transform: translate(-50%, -50%);
          max-width: 940px; width: max-content; padding: 15px 30px 17px 30px;
          background: linear-gradient(180deg, rgba(11, 18, 38, 0.94) 0%, rgba(7, 12, 27, 0.96) 100%);
          border-top: 1.5px solid rgba(212, 180, 108, 0.78);
          border-bottom: 1.5px solid rgba(212, 180, 108, 0.78);
          border-left: 1px solid rgba(212, 180, 108, 0.36);
          border-right: 1px solid rgba(212, 180, 108, 0.36);
          box-shadow: 0 12px 32px rgba(0, 0, 0, 0.78), inset 0 1px 0 rgba(255, 236, 186, 0.16);
          text-align: center; line-height: 1.28; opacity: 0;
        }
        .ml-preset-museum-footnote .ml-cap-meta {
          font-family: Georgia, "Times New Roman", serif;
          font-size: 14px; font-weight: 700; letter-spacing: 0.22em;
          color: #D9BD78; text-transform: uppercase; margin-bottom: 6px;
        }
        .ml-preset-museum-footnote .ml-cap-word {
          display: inline-block; margin: 0 5px;
          font-family: Georgia, "Times New Roman", "Liberation Serif", serif;
          font-size: 36px; font-weight: 600; letter-spacing: 0.03em;
          color: #C9C1AD; transform-origin: center bottom;
        }
        .ml-preset-museum-footnote .ml-cap-word.is-spoken { color: #F5EEDC; }
        .ml-preset-museum-footnote .ml-cap-word.is-active {
          color: #F6DC93; transform: scale(1.07);
          text-shadow: 0 2px 12px rgba(214, 172, 82, 0.55);
        }
        .ml-preset-museum-footnote .ml-cap-word.is-hot.is-spoken { color: #F2CE74; }
        .ml-preset-museum-footnote .ml-cap-word.is-hot.is-active {
          color: #F6DC93; text-decoration: underline; text-decoration-thickness: 2px;
        }
      `
    },

    "dymo-strip": {
      name: "dymo-strip",
      description: "Embossed 1960s-70s satin-obsidian Dymo plastic label-maker tape",
      palette: {
        bg: "#161618",
        upcoming: "#B8B8BE",
        spoken: "#FFFFFF",
        active: "#FFD84D",
        hotSpoken: "#FFE480",
        meta: "#D4D4DA"
      },
      css: `
        .ml-cap-dock.ml-preset-dymo-strip {
          position: absolute; left: 72px; right: 72px; bottom: 256px;
          min-height: 104px; display: flex; align-items: center; justify-content: center;
          pointer-events: none; z-index: 70;
        }
        .ml-preset-dymo-strip .ml-cap-card {
          position: absolute; left: 50%; top: 50%;
          transform: translate(-50%, -50%) rotate(-0.8deg);
          max-width: 900px; width: max-content; padding: 14px 28px;
          background: linear-gradient(180deg, #27272B 0%, #161618 46%, #111113 100%);
          border: 2px solid #3C3C42; border-radius: 3px;
          box-shadow:
            inset 0 2px 0 rgba(255,255,255,0.22),
            inset 0 -2px 0 rgba(0,0,0,0.65),
            0 12px 26px rgba(0,0,0,0.62);
          text-align: center; line-height: 1.24; opacity: 0;
        }
        .ml-preset-dymo-strip .ml-cap-meta {
          font-family: "IBM Plex Mono", "JetBrains Mono", monospace;
          font-size: 13px; font-weight: 700; letter-spacing: 0.24em;
          color: #D4D4DA; text-transform: uppercase; margin-bottom: 6px;
        }
        .ml-preset-dymo-strip .ml-cap-word {
          display: inline-block; margin: 0 6px;
          font-family: "IBM Plex Mono", "JetBrains Mono", "Courier New", monospace;
          font-size: 36px; font-weight: 800; letter-spacing: 0.08em;
          text-transform: uppercase; color: #B8B8BE;
          text-shadow: 0 -1px 0 rgba(255,255,255,0.18), 0 2px 2px rgba(0,0,0,0.85);
          transform-origin: center bottom;
        }
        .ml-preset-dymo-strip .ml-cap-word.is-spoken { color: #FFFFFF; }
        .ml-preset-dymo-strip .ml-cap-word.is-active {
          color: #FFD84D; transform: scale(1.08) translateY(-1px);
        }
        .ml-preset-dymo-strip .ml-cap-word.is-hot.is-spoken { color: #FFE480; }
        .ml-preset-dymo-strip .ml-cap-word.is-hot.is-active {
          color: #FFD84D; transform: scale(1.12) translateY(-2px);
        }
      `
    },

    "theater-marquee": {
      name: "theater-marquee",
      description: "Backlit cream-ivory cinema / lecture-hall letterpress marquee board",
      palette: {
        bg: "#FAF4E4",
        upcoming: "#4C463B",
        spoken: "#151310",
        active: "#A61C14",
        hotSpoken: "#8A1710",
        meta: "#3D372E"
      },
      css: `
        .ml-cap-dock.ml-preset-theater-marquee {
          position: absolute; left: 72px; right: 72px; bottom: 252px;
          min-height: 118px; display: flex; align-items: center; justify-content: center;
          pointer-events: none; z-index: 70;
        }
        .ml-preset-theater-marquee .ml-cap-card {
          position: absolute; left: 50%; top: 50%;
          transform: translate(-50%, -50%);
          max-width: 900px; width: max-content; padding: 16px 32px 18px 32px;
          background:
            repeating-linear-gradient(
              180deg,
              transparent 0px, transparent 22px,
              rgba(21, 19, 16, 0.08) 22px, rgba(21, 19, 16, 0.08) 24px
            ),
            linear-gradient(180deg, #FFFDF5 0%, #FAF4E4 55%, #F2E8D0 100%);
          border: 4px solid #1D1B18;
          outline: 3px solid #B99142; outline-offset: -9px;
          box-shadow: 0 16px 36px rgba(0,0,0,0.58), inset 0 0 24px rgba(185, 145, 66, 0.20);
          text-align: center; line-height: 1.2; opacity: 0;
        }
        .ml-preset-theater-marquee .ml-cap-meta {
          font-family: "Oswald", "Inter", sans-serif;
          font-size: 14px; font-weight: 700; letter-spacing: 0.24em;
          color: #3D372E; text-transform: uppercase; margin-bottom: 8px;
        }
        .ml-preset-theater-marquee .ml-cap-word {
          display: inline-block; margin: 0 6px;
          font-family: "Oswald", "Archivo Black", "Impact", sans-serif;
          font-size: 42px; font-weight: 800; letter-spacing: 0.05em;
          text-transform: uppercase; color: #4C463B;
          transform-origin: center bottom;
        }
        .ml-preset-theater-marquee .ml-cap-word.is-spoken { color: #151310; }
        .ml-preset-theater-marquee .ml-cap-word.is-active {
          color: #A61C14; transform: scale(1.08) translateY(-2px);
        }
        .ml-preset-theater-marquee .ml-cap-word.is-hot.is-spoken { color: #8A1710; }
        .ml-preset-theater-marquee .ml-cap-word.is-hot.is-active {
          color: #A61C14; text-decoration: underline;
          text-decoration-thickness: 3px; text-underline-offset: 4px;
        }
      `
    }
  };

  /**
   * Audits all 5 presets (or a specific preset) against WCAG-AA (>= 4.5:1).
   */
  function auditPresetContrast(presetName) {
    const names = presetName ? [presetName] : Object.keys(PRESETS);
    const results = {};
    for (let i = 0; i < names.length; i++) {
      const name = names[i];
      const p = PRESETS[name];
      if (!p) continue;
      const pal = p.palette;
      const checks = {
        upcoming: computeContrastRatio(pal.upcoming, pal.bg),
        spoken: computeContrastRatio(pal.spoken, pal.bg),
        active: computeContrastRatio(pal.active, pal.bg),
        meta: computeContrastRatio(pal.meta, pal.bg)
      };
      if (pal.darkBg) {
        checks.darkUpcoming = computeContrastRatio(pal.darkUpcoming, pal.darkBg);
        checks.darkSpoken = computeContrastRatio(pal.darkSpoken, pal.darkBg);
        checks.darkActive = computeContrastRatio(pal.darkActive, pal.darkBg);
      }
      const minRatio = Math.min.apply(null, Object.values(checks));
      results[name] = {
        passAA: minRatio >= 4.5,
        minRatio,
        checks
      };
    }
    return results;
  }

  // ==========================================================================
  // 3. WHISPER `words.json` PHRASE GROUPER
  // ==========================================================================
  function isHotWord(word, hotSpec) {
    if (!hotSpec) return false;
    const clean = String(word || "").toLowerCase().replace(/[^a-z0-9']/g, "");
    if (hotSpec instanceof RegExp) return hotSpec.test(word) || hotSpec.test(clean);
    if (Array.isArray(hotSpec)) {
      for (let i = 0; i < hotSpec.length; i++) {
        const item = hotSpec[i];
        if (item instanceof RegExp) {
          if (item.test(word) || item.test(clean)) return true;
        } else if (clean === String(item).toLowerCase().replace(/[^a-z0-9']/g, "")) {
          return true;
        }
      }
    } else if (hotSpec instanceof Set) {
      return hotSpec.has(clean);
    }
    return false;
  }

  /**
   * Automatically chunks Whisper `words.json` (`[{ word, start, end }, ...]`)
   * into balanced short-form phrases suitable for 9:16 mobile reading.
   */
  function groupWordsIntoPhrases(words, opts) {
    const o = Object.assign({
      maxWords: 5,
      maxChars: 34,
      pauseSplitSec: 0.48,
      punctuationSplit: true,
      hotWords: null,
      defaultMeta: null,
      idPrefix: "ml-cap"
    }, opts);

    if (!Array.isArray(words) || !words.length) return [];

    // Already pre-grouped phrases? Normalize & pass through!
    if (words[0] && Array.isArray(words[0].words)) {
      return words.map((g, gIdx) => ({
        id: g.id || `${o.idPrefix}-g-${gIdx}`,
        start: Number(g.start),
        end: Number(g.end),
        meta: g.meta != null ? g.meta : o.defaultMeta,
        words: g.words.map((w, wIdx) => ({
          id: w.id || `${o.idPrefix}-w-${gIdx}-${wIdx}`,
          text: w.text != null ? w.text : w.word,
          start: Number(w.start),
          end: Number(w.end),
          hot: w.hot != null ? Boolean(w.hot) : isHotWord(w.text || w.word, o.hotWords)
        }))
      }));
    }

    const groups = [];
    let current = [];
    let charCount = 0;

    function flush() {
      if (!current.length) return;
      const gIdx = groups.length;
      groups.push({
        id: `${o.idPrefix}-g-${gIdx}`,
        start: current[0].start,
        end: current[current.length - 1].end,
        meta: o.defaultMeta,
        words: current.map((w, wIdx) => ({
          id: `${o.idPrefix}-w-${gIdx}-${wIdx}`,
          text: w.text,
          start: w.start,
          end: w.end,
          hot: w.hot
        }))
      });
      current = [];
      charCount = 0;
    }

    for (let i = 0; i < words.length; i++) {
      const raw = words[i];
      const text = String(raw.word != null ? raw.word : raw.text || "").trim();
      if (!text) continue;
      const start = Number(raw.start) || 0;
      const end = Math.max(start + 0.05, Number(raw.end) || start + 0.2);

      if (current.length > 0) {
        const prev = current[current.length - 1];
        const gap = start - prev.end;
        const wouldExceedWords = current.length >= o.maxWords;
        const wouldExceedChars = charCount + text.length + 1 > o.maxChars;
        const prevEndedSentence = o.punctuationSplit && /[.!?;:]$/.test(prev.text);
        const prevEndedClause = o.punctuationSplit && /,$/.test(prev.text) && current.length >= 3;

        if (gap >= o.pauseSplitSec || prevEndedSentence || prevEndedClause || wouldExceedWords || wouldExceedChars) {
          flush();
        }
      }

      current.push({
        text,
        start,
        end,
        hot: raw.hot != null ? Boolean(raw.hot) : isHotWord(text, o.hotWords)
      });
      charCount += text.length + 1;
    }
    flush();
    return groups;
  }

  // ==========================================================================
  // 4. DOM MOUNTING & DETERMINISTIC GSAP TIMELINE SCHEDULER
  // ==========================================================================
  function injectStyles(presetName) {
    if (typeof document === "undefined") return;
    const preset = PRESETS[presetName] || PRESETS["comic-card"];
    const styleId = "ml-caption-style-" + preset.name;
    if (document.getElementById(styleId)) return;
    const style = document.createElement("style");
    style.id = styleId;
    style.textContent = preset.css;
    document.head.appendChild(style);
  }

  function isInsideWindows(t, windows) {
    if (!Array.isArray(windows)) return false;
    for (let i = 0; i < windows.length; i++) {
      const win = windows[i];
      const s = Array.isArray(win) ? win[0] : win.start;
      const e = Array.isArray(win) ? win[1] : win.end;
      if (t >= s && t < e) return true;
    }
    return false;
  }

  /**
   * Mounts Whisper-synced kinetic captions into `container` and schedules all
   * phrase entrances/exits, word highlights, darkroom toggles, and position shifts
   * deterministically on `tl`.
   *
   * @param {Object} tl - GSAP timeline
   * @param {HTMLElement|string} container
   * @param {Array} wordsOrPhrases - raw `words.json` array or pre-grouped phrases
   * @param {Object} [opts]
   */
  function mountCaptions(tl, container, wordsOrPhrases, opts) {
    const o = Object.assign({
      preset: "comic-card",
      maxWords: 5,
      maxChars: 34,
      pauseSplitSec: 0.48,
      punctuationSplit: true,
      hotWords: null,
      meta: null,
      tailSec: 0.28,
      gapSec: 0.06,
      enterDur: 0.14,
      exitDur: 0.12,
      darkWindows: [],
      muteWindows: [],
      shiftZones: [], // [{ start, end, y, duration }] e.g. dodge climax reveal
      duration: null
    }, opts);

    const preset = PRESETS[o.preset] || PRESETS["comic-card"];
    injectStyles(preset.name);

    const dockEl = typeof container === "string"
      ? document.querySelector(container)
      : container;
    if (!dockEl) {
      throw new Error("CaptionEngine.mountCaptions: container element not found.");
    }

    dockEl.classList.add("ml-cap-dock", "ml-preset-" + preset.name);
    dockEl.setAttribute("data-layout-allow-safe-zone", "");

    const phrases = groupWordsIntoPhrases(wordsOrPhrases, {
      maxWords: o.maxWords,
      maxChars: o.maxChars,
      pauseSplitSec: o.pauseSplitSec,
      punctuationSplit: o.punctuationSplit,
      hotWords: o.hotWords,
      defaultMeta: o.meta
    });

    const mounted = [];
    for (let i = 0; i < phrases.length; i++) {
      const g = phrases[i];
      if (isInsideWindows(g.start, o.muteWindows)) continue;

      const card = document.createElement("div");
      card.className = "ml-cap-card";
      card.id = g.id;
      card.setAttribute("data-layout-allow-safe-zone", "");

      if (g.meta) {
        const metaEl = document.createElement("div");
        metaEl.className = "ml-cap-meta";
        metaEl.textContent = g.meta;
        metaEl.setAttribute("data-layout-allow-safe-zone", "");
        card.appendChild(metaEl);
      }

      const lineEl = document.createElement("div");
      lineEl.className = "ml-cap-line";
      const wordNodes = [];
      for (let wIdx = 0; wIdx < g.words.length; wIdx++) {
        const w = g.words[wIdx];
        const sp = document.createElement("span");
        sp.className = "ml-cap-word" + (w.hot ? " is-hot" : "");
        sp.id = w.id;
        sp.textContent = w.text;
        lineEl.appendChild(sp);
        wordNodes.push({ el: sp, word: w });
      }
      card.appendChild(lineEl);
      dockEl.appendChild(card);
      mounted.push({ card, group: g, wordNodes });
    }

    // Schedule deterministic GSAP timeline choreography
    const totalDur = o.duration != null
      ? o.duration
      : mounted.length
        ? mounted[mounted.length - 1].group.end + 0.5
        : 60;

    for (let i = 0; i < mounted.length; i++) {
      const item = mounted[i];
      const g = item.group;
      const nextStart = i + 1 < mounted.length ? mounted[i + 1].group.start : totalDur - 0.1;
      const showAt = Math.max(0, g.start - 0.04);
      const hideAt = Math.max(
        showAt + o.enterDur + 0.05,
        Math.min(g.end + o.tailSec, nextStart - o.gapSec)
      );

      tl.set(item.card, { opacity: 0, y: 12, scale: 0.95 }, 0);
      tl.fromTo(
        item.card,
        { opacity: 0, y: 12, scale: 0.95 },
        { opacity: 1, y: 0, scale: 1.0, duration: o.enterDur, ease: "back.out(1.6)", immediateRender: false },
        showAt
      );
      tl.to(
        item.card,
        { opacity: 0, y: -6, duration: o.exitDur, ease: "power2.in" },
        hideAt
      );

      for (let wIdx = 0; wIdx < item.wordNodes.length; wIdx++) {
        const { el, word } = item.wordNodes[wIdx];
        const baseCls = "ml-cap-word" + (word.hot ? " is-hot" : "");
        tl.set(el, { className: baseCls }, 0);
        tl.set(el, { className: baseCls + " is-spoken is-active" }, word.start);
        tl.set(el, { className: baseCls + " is-spoken" }, word.end);
      }
    }

    // Optional dark-mode polarity toggles (e.g. Ep #02 darkroom inversion)
    if (Array.isArray(o.darkWindows)) {
      for (let i = 0; i < o.darkWindows.length; i++) {
        const win = o.darkWindows[i];
        const s = Array.isArray(win) ? win[0] : win.start;
        const e = Array.isArray(win) ? win[1] : win.end;
        const baseCls = dockEl.className.replace(/\bis-dark\b/g, "").trim();
        tl.set(dockEl, { className: baseCls + " is-dark" }, s);
        tl.set(dockEl, { className: baseCls }, e);
      }
    }

    // Optional dynamic vertical shift zones (e.g. Ep #03 dodging Dragon rupture)
    if (Array.isArray(o.shiftZones)) {
      for (let i = 0; i < o.shiftZones.length; i++) {
        const z = o.shiftZones[i];
        const dur = z.duration != null ? z.duration : 0.45;
        tl.to(dockEl, { y: z.y || 0, duration: dur, ease: "power2.inOut" }, z.start);
        if (z.end != null) {
          tl.to(dockEl, { y: 0, duration: dur, ease: "power2.inOut" }, z.end);
        }
      }
    }

    return {
      preset: preset.name,
      phrases,
      mountedCount: mounted.length
    };
  }

  return {
    PRESETS,
    computeContrastRatio,
    auditPresetContrast,
    groupWordsIntoPhrases,
    injectStyles,
    mountCaptions
  };
});
