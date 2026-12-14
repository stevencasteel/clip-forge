/**
 * motion-library/diegetic-svg.js
 * ============================================================================
 * Proven `getPointAtLength()` hand-tracked SVG stroke drawer extracted from
 * clip-forge Episodes #01 (Alan Moore), #02 (Carl Jung), and #03 (Manly Hall).
 *
 * Key Guarantees:
 * - Zero dependencies (works directly via <script> in HyperFrames or Node CJS).
 * - Unstarted strokes are kept `visibility: "hidden"` so `stroke-linecap="round"`
 *   NEVER leaves stray round-cap dots before a stroke begins.
 * - Authentic SVG filter presets for fibrous Chinagraph wax pencil, bold crayon,
 *   dry-brush India ink, iron-gall dip-pen, and non-photo blue drafting pencil.
 * - Full A-Z, 0-9, and punctuation single-stroke hand-lettering glyph generator
 *   returning length-parameterized stroke groups with exact tip & tangent tracking.
 * - Tactile 6-12 fps stepped stop-motion hand/pen tip-locking with sleeve-edge
 *   clamping so wrists never float disconnected inside the frame.
 * - Dip-pen / ink-brush clip-path reveals (`immediateRender: false` safe).
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.DiegeticSVG = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function clamp01(v) {
    return v < 0 ? 0 : v > 1 ? 1 : v;
  }

  function smoothstep(edge0, edge1, x) {
    if (edge1 === edge0) return x >= edge1 ? 1 : 0;
    const t = clamp01((x - edge0) / (edge1 - edge0));
    return t * t * (3 - 2 * t);
  }

  // ==========================================================================
  // 1. TACTILE SVG MEDIUM FILTER PRESETS
  // ==========================================================================
  const MEDIUM_PRESETS = {
    "wax-pencil": {
      filterId: "ml-filter-wax-pencil",
      baseFrequency: "0.14 0.22",
      numOctaves: 3,
      seed: 11,
      scale: 3.4,
      defaultColor: "#c81d11",
      defaultWidth: 10,
      linecap: "round",
      linejoin: "round"
    },
    "wax-bold": {
      filterId: "ml-filter-wax-bold",
      baseFrequency: "0.19 0.26",
      numOctaves: 3,
      seed: 19,
      scale: 4.2,
      defaultColor: "#c81d11",
      defaultWidth: 15,
      linecap: "round",
      linejoin: "round"
    },
    "brush-ink": {
      filterId: "ml-filter-brush-ink",
      baseFrequency: "0.06 0.18",
      numOctaves: 4,
      seed: 27,
      scale: 5.0,
      defaultColor: "#111214",
      defaultWidth: 12,
      linecap: "round",
      linejoin: "round"
    },
    "dip-pen": {
      filterId: "ml-filter-dip-pen",
      baseFrequency: "0.28 0.28",
      numOctaves: 2,
      seed: 7,
      scale: 1.6,
      defaultColor: "#261a11",
      defaultWidth: 4.5,
      linecap: "round",
      linejoin: "round"
    },
    "blue-pencil": {
      filterId: "ml-filter-blue-pencil",
      baseFrequency: "0.22 0.22",
      numOctaves: 2,
      seed: 13,
      scale: 1.4,
      defaultColor: "#4dc0ff",
      defaultWidth: 5.5,
      linecap: "round",
      linejoin: "round"
    }
  };

  /**
   * Idempotently injects SVG <filter> definitions into an <svg>'s <defs>.
   * @param {SVGSVGElement} svgEl
   * @param {string[]} [presetNames] - defaults to all built-in presets
   * @returns {Object.<string, string>} map of presetName -> filterId
   */
  function injectFilterDefs(svgEl, presetNames) {
    if (!svgEl) return {};
    const doc = svgEl.ownerDocument;
    let defs = svgEl.querySelector("defs");
    if (!defs) {
      defs = doc.createElementNS(SVG_NS, "defs");
      svgEl.insertBefore(defs, svgEl.firstChild);
    }

    const names = Array.isArray(presetNames) && presetNames.length
      ? presetNames
      : Object.keys(MEDIUM_PRESETS);

    const ids = {};
    for (let i = 0; i < names.length; i++) {
      const name = names[i];
      const spec = MEDIUM_PRESETS[name];
      if (!spec) continue;
      ids[name] = spec.filterId;
      if (defs.querySelector("#" + spec.filterId)) continue;

      const filter = doc.createElementNS(SVG_NS, "filter");
      filter.setAttribute("id", spec.filterId);
      filter.setAttribute("x", "-10%");
      filter.setAttribute("y", "-10%");
      filter.setAttribute("width", "120%");
      filter.setAttribute("height", "120%");

      const turb = doc.createElementNS(SVG_NS, "feTurbulence");
      turb.setAttribute("type", "fractalNoise");
      turb.setAttribute("baseFrequency", spec.baseFrequency);
      turb.setAttribute("numOctaves", String(spec.numOctaves));
      turb.setAttribute("seed", String(spec.seed));
      turb.setAttribute("result", "noise");

      const disp = doc.createElementNS(SVG_NS, "feDisplacementMap");
      disp.setAttribute("in", "SourceGraphic");
      disp.setAttribute("in2", "noise");
      disp.setAttribute("scale", String(spec.scale));
      disp.setAttribute("xChannelSelector", "R");
      disp.setAttribute("yChannelSelector", "G");

      filter.appendChild(turb);
      filter.appendChild(disp);
      defs.appendChild(filter);
    }
    return ids;
  }

  // ==========================================================================
  // 2. SINGLE-STROKE HAND-LETTERING GLYPH LIBRARY (A-Z, 0-9, PUNCTUATION)
  //    Each glyph is normalized to x in [0..w], y in [0..100] (top -> bottom).
  // ==========================================================================
  const GLYPHS = {
    "A": { w: 68, strokes: [
      [[8, 94], [22, 48], [34, 6]],
      [[34, 6], [47, 50], [60, 94]],
      [[17, 62], [35, 61], [52, 60]]
    ]},
    "B": { w: 64, strokes: [
      [[10, 7], [9, 50], [9, 94]],
      [[10, 8], [40, 7], [52, 20], [48, 40], [32, 48], [10, 49]],
      [[12, 49], [44, 50], [56, 66], [52, 86], [32, 94], [9, 94]]
    ]},
    "C": { w: 64, strokes: [
      [[56, 20], [40, 7], [18, 16], [8, 48], [14, 82], [36, 94], [56, 84]]
    ]},
    "D": { w: 66, strokes: [
      [[10, 6], [8, 52], [9, 94]],
      [[8, 8], [38, 6], [56, 26], [58, 52], [48, 82], [28, 93], [8, 94]]
    ]},
    "E": { w: 58, strokes: [
      [[12, 7], [10, 52], [11, 94]],
      [[11, 8], [34, 6], [52, 7]],
      [[11, 49], [32, 48], [46, 48]],
      [[10, 94], [34, 93], [54, 92]]
    ]},
    "F": { w: 56, strokes: [
      [[12, 7], [10, 52], [10, 94]],
      [[11, 8], [34, 6], [52, 7]],
      [[11, 49], [32, 48], [45, 48]]
    ]},
    "G": { w: 68, strokes: [
      [[58, 22], [42, 7], [18, 16], [8, 48], [15, 83], [38, 94], [58, 82], [59, 56]],
      [[38, 56], [50, 55], [61, 55]]
    ]},
    "H": { w: 66, strokes: [
      [[11, 7], [10, 50], [9, 94]],
      [[56, 7], [55, 50], [54, 94]],
      [[10, 50], [33, 49], [55, 48]]
    ]},
    "I": { w: 46, strokes: [
      [[8, 6], [24, 5], [40, 6]],
      [[24, 6], [22, 50], [20, 94]],
      [[6, 95], [22, 94], [38, 93]]
    ]},
    "J": { w: 58, strokes: [
      [[16, 8], [34, 7], [52, 7]],
      [[42, 8], [41, 60], [36, 86], [22, 94], [9, 82]]
    ]},
    "K": { w: 68, strokes: [
      [[11, 6], [10, 52], [9, 95]],
      [[57, 7], [34, 34], [12, 54]],
      [[22, 46], [42, 70], [60, 94]]
    ]},
    "L": { w: 54, strokes: [
      [[12, 7], [10, 52], [10, 94]],
      [[10, 94], [32, 93], [50, 92]]
    ]},
    "M": { w: 82, strokes: [
      [[9, 94], [11, 46], [13, 8]],
      [[13, 8], [28, 38], [41, 62]],
      [[41, 62], [55, 36], [69, 8]],
      [[69, 8], [71, 50], [72, 94]]
    ]},
    "N": { w: 68, strokes: [
      [[10, 94], [11, 46], [12, 7]],
      [[13, 9], [36, 52], [56, 92]],
      [[56, 92], [57, 48], [58, 7]]
    ]},
    "O": { w: 72, strokes: [
      [[38, 6], [16, 14], [7, 46], [12, 82], [36, 95], [60, 84], [66, 48], [58, 15], [37, 6]]
    ]},
    "P": { w: 62, strokes: [
      [[11, 7], [10, 52], [10, 94]],
      [[11, 8], [40, 7], [54, 22], [52, 42], [34, 53], [10, 53]]
    ]},
    "Q": { w: 74, strokes: [
      [[38, 6], [16, 14], [7, 46], [12, 82], [36, 95], [60, 84], [66, 48], [58, 15], [37, 6]],
      [[44, 70], [56, 83], [68, 96]]
    ]},
    "R": { w: 66, strokes: [
      [[11, 7], [10, 52], [10, 94]],
      [[11, 8], [40, 7], [54, 22], [51, 42], [32, 52], [10, 52]],
      [[30, 52], [45, 73], [59, 94]]
    ]},
    "S": { w: 62, strokes: [
      [[54, 18], [38, 6], [16, 14], [11, 32], [26, 46], [48, 56], [55, 74], [42, 92], [18, 94], [8, 82]]
    ]},
    "T": { w: 64, strokes: [
      [[4, 9], [33, 6], [60, 7]],
      [[32, 8], [30, 52], [29, 95]]
    ]},
    "U": { w: 66, strokes: [
      [[10, 8], [10, 62], [18, 88], [34, 94], [50, 86], [56, 60], [57, 8]]
    ]},
    "V": { w: 64, strokes: [
      [[6, 8], [20, 54], [31, 94]],
      [[31, 94], [46, 50], [58, 7]]
    ]},
    "W": { w: 94, strokes: [
      [[6, 8], [16, 56], [24, 94]],
      [[24, 94], [38, 52], [48, 22]],
      [[48, 22], [58, 58], [67, 94]],
      [[67, 94], [79, 50], [88, 8]]
    ]},
    "X": { w: 64, strokes: [
      [[9, 8], [32, 50], [55, 94]],
      [[55, 8], [32, 50], [9, 94]]
    ]},
    "Y": { w: 64, strokes: [
      [[8, 8], [20, 32], [32, 52]],
      [[56, 8], [44, 32], [32, 52]],
      [[32, 52], [31, 74], [30, 95]]
    ]},
    "Z": { w: 62, strokes: [
      [[9, 9], [33, 8], [55, 8]],
      [[54, 10], [31, 52], [8, 93]],
      [[8, 93], [32, 93], [56, 92]]
    ]},
    "0": { w: 64, strokes: [
      [[33, 7], [14, 18], [8, 50], [15, 84], [33, 94], [51, 83], [56, 50], [50, 17], [33, 7]],
      [[48, 22], [32, 50], [16, 78]]
    ]},
    "1": { w: 46, strokes: [
      [[14, 24], [24, 13], [27, 7]],
      [[27, 7], [26, 50], [25, 94]],
      [[10, 94], [25, 94], [40, 93]]
    ]},
    "2": { w: 60, strokes: [
      [[10, 24], [24, 8], [46, 12], [52, 30], [36, 56], [10, 93]],
      [[10, 93], [33, 93], [54, 92]]
    ]},
    "3": { w: 60, strokes: [
      [[11, 14], [34, 7], [51, 20], [45, 42], [24, 49]],
      [[24, 49], [48, 54], [54, 74], [42, 92], [18, 94], [9, 85]]
    ]},
    "4": { w: 64, strokes: [
      [[44, 8], [26, 36], [8, 62]],
      [[8, 62], [34, 61], [58, 60]],
      [[44, 8], [43, 52], [42, 95]]
    ]},
    "5": { w: 60, strokes: [
      [[52, 8], [30, 8], [13, 9]],
      [[13, 9], [11, 30], [11, 47]],
      [[11, 47], [36, 44], [52, 58], [50, 82], [32, 94], [12, 90]]
    ]},
    "6": { w: 62, strokes: [
      [[50, 14], [32, 7], [15, 24], [9, 58], [16, 86], [36, 94], [53, 82], [52, 60], [34, 50], [12, 58]]
    ]},
    "7": { w: 60, strokes: [
      [[8, 9], [34, 8], [54, 8]],
      [[53, 9], [36, 50], [20, 94]]
    ]},
    "8": { w: 62, strokes: [
      [[32, 48], [14, 38], [14, 18], [32, 7], [50, 18], [49, 38], [32, 48], [12, 60], [11, 82], [32, 94], [53, 82], [52, 60], [32, 48]]
    ]},
    "9": { w: 62, strokes: [
      [[51, 42], [34, 52], [14, 44], [11, 22], [28, 7], [48, 15], [53, 42], [46, 74], [30, 92], [15, 93]]
    ]},
    "'": { w: 22, strokes: [[[12, 6], [9, 22], [6, 33]]] },
    "\"": { w: 34, strokes: [[[9, 6], [7, 25]], [[23, 6], [21, 25]]] },
    ".": { w: 22, strokes: [[[9, 86], [13, 86], [13, 92], [9, 92], [9, 86]]] },
    ",": { w: 24, strokes: [[[13, 80], [11, 92], [6, 102]]] },
    "!": { w: 28, strokes: [[[14, 6], [13, 42], [12, 68]], [[11, 85], [15, 85], [15, 91], [11, 91], [11, 85]]] },
    "?": { w: 54, strokes: [
      [[10, 22], [24, 7], [44, 13], [46, 32], [28, 48], [26, 66]],
      [[24, 85], [28, 85], [28, 91], [24, 91], [24, 85]]
    ]},
    "-": { w: 42, strokes: [[[8, 52], [21, 51], [34, 50]]] },
    ":": { w: 24, strokes: [
      [[10, 34], [14, 34], [14, 40], [10, 40], [10, 34]],
      [[10, 76], [14, 76], [14, 82], [10, 82], [10, 76]]
    ]},
    "/": { w: 44, strokes: [[[38, 8], [22, 50], [6, 94]]] },
    "=": { w: 52, strokes: [[[8, 38], [26, 37], [44, 36]], [[8, 62], [26, 61], [44, 60]]] },
    "+": { w: 54, strokes: [[[27, 24], [27, 50], [27, 76]], [[8, 50], [27, 50], [46, 50]]] },
    "#": { w: 62, strokes: [
      [[24, 10], [20, 50], [16, 90]],
      [[46, 10], [42, 50], [38, 90]],
      [[8, 35], [32, 34], [55, 33]],
      [[6, 65], [30, 64], [53, 63]]
    ]},
    "&": { w: 68, strokes: [
      [[58, 88], [32, 56], [16, 30], [22, 10], [38, 12], [38, 32], [14, 58], [12, 82], [30, 94], [50, 80], [60, 54]]
    ]},
    " ": { w: 32, strokes: [] }
  };

  /**
   * Converts an array of [x, y] points to a smooth quadratic midpoint SVG path.
   * @param {Array.<[number, number]>} pts
   * @returns {string}
   */
  function pointsToSmoothPath(pts) {
    if (!pts || pts.length < 2) return "";
    if (pts.length === 2) {
      return `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)} L ${pts[1][0].toFixed(1)} ${pts[1][1].toFixed(1)}`;
    }
    let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const mx = (pts[i][0] + pts[i + 1][0]) * 0.5;
      const my = (pts[i][1] + pts[i + 1][1]) * 0.5;
      d += ` Q ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)} ${mx.toFixed(1)} ${my.toFixed(1)}`;
    }
    const last = pts[pts.length - 1];
    d += ` L ${last[0].toFixed(1)} ${last[1].toFixed(1)}`;
    return d;
  }

  /**
   * Prepares any array/NodeList of SVG <path> elements as a zero-artifact StrokeGroup.
   * Sets strokeDasharray/strokeDashoffset and `visibility: "hidden"` so round-cap
   * paths never render stray dots before progress > 0.
   * @param {SVGPathElement[]|NodeList|string} pathsOrSelector
   * @param {ParentNode} [scope=document]
   * @returns {{ strokes: Array.<{el: SVGPathElement, len: number}>, totalLen: number }}
   */
  function prepareStrokeGroup(pathsOrSelector, scope) {
    let list;
    if (typeof pathsOrSelector === "string") {
      const root = scope || (typeof document !== "undefined" ? document : null);
      list = root ? Array.from(root.querySelectorAll(pathsOrSelector)) : [];
    } else {
      list = Array.from(pathsOrSelector || []);
    }

    const strokes = [];
    let totalLen = 0;
    for (let i = 0; i < list.length; i++) {
      const el = list[i];
      if (!el || typeof el.getTotalLength !== "function") continue;
      const len = Math.max(0.01, el.getTotalLength());
      el.style.strokeDasharray = len.toFixed(2);
      el.style.strokeDashoffset = len.toFixed(2);
      el.style.visibility = "hidden";
      strokes.push({ el, len });
      totalLen += len;
    }
    return { strokes, totalLen };
  }

  /**
   * Builds hand-scrawled vector strokes for `text` inside an SVG <g>, applying
   * optional tactile medium filter presets, rotation, and human baseline jitter.
   * @param {SVGGElement} groupEl
   * @param {string} text
   * @param {Object} [opts]
   */
  function buildWordStrokes(groupEl, text, opts) {
    const o = Object.assign({
      cx: 540,
      cy: 960,
      scaleX: 1.0,
      scaleY: 1.0,
      tiltDeg: 0,
      letterGap: 10,
      jitterAmp: 2.2,
      medium: null,
      strokeColor: null,
      strokeWidth: null,
      align: "center" // "center" | "left" | "right"
    }, opts);

    const doc = groupEl.ownerDocument;
    const svgEl = groupEl.ownerSVGElement || groupEl.closest("svg");
    if (o.medium && MEDIUM_PRESETS[o.medium]) {
      const spec = MEDIUM_PRESETS[o.medium];
      if (svgEl) injectFilterDefs(svgEl, [o.medium]);
      groupEl.setAttribute("filter", `url(#${spec.filterId})`);
      groupEl.setAttribute("fill", "none");
      groupEl.setAttribute("stroke", o.strokeColor || spec.defaultColor);
      groupEl.setAttribute("stroke-width", String(o.strokeWidth != null ? o.strokeWidth : spec.defaultWidth));
      groupEl.setAttribute("stroke-linecap", spec.linecap);
      groupEl.setAttribute("stroke-linejoin", spec.linejoin);
    } else {
      if (o.strokeColor) groupEl.setAttribute("stroke", o.strokeColor);
      if (o.strokeWidth != null) groupEl.setAttribute("stroke-width", String(o.strokeWidth));
    }

    const upper = String(text || "").toUpperCase();
    const rad = (o.tiltDeg * Math.PI) / 180;
    const cos = Math.cos(rad);
    const sin = Math.sin(rad);

    let totalW = 0;
    for (let i = 0; i < upper.length; i++) {
      const g = GLYPHS[upper[i]] || GLYPHS[" "];
      totalW += g.w * o.scaleX + (i < upper.length - 1 ? o.letterGap : 0);
    }

    let cursorX = o.align === "left" ? 0 : o.align === "right" ? -totalW : -totalW * 0.5;
    const pathEls = [];

    for (let i = 0; i < upper.length; i++) {
      const ch = upper[i];
      const g = GLYPHS[ch] || GLYPHS[" "];
      const jitterY = Math.sin(i * 2.3 + 0.7) * o.jitterAmp;

      for (let sIdx = 0; sIdx < g.strokes.length; sIdx++) {
        const rawStroke = g.strokes[sIdx];
        const mapped = rawStroke.map(([px, py]) => {
          const lx = cursorX + px * o.scaleX;
          const ly = (py - 50) * o.scaleY + jitterY;
          return [o.cx + lx * cos - ly * sin, o.cy + lx * sin + ly * cos];
        });
        const pathEl = doc.createElementNS(SVG_NS, "path");
        pathEl.setAttribute("d", pointsToSmoothPath(mapped));
        groupEl.appendChild(pathEl);
        pathEls.push(pathEl);
      }
      cursorX += g.w * o.scaleX + o.letterGap;
    }

    const group = prepareStrokeGroup(pathEls);
    group.groupEl = groupEl;
    return group;
  }

  /**
   * Appends a raw SVG path `d` string (e.g., wavy underline or circle) into a StrokeGroup.
   */
  function appendPathToGroup(group, d, attrs) {
    if (!group || !group.groupEl) return group;
    const doc = group.groupEl.ownerDocument;
    const p = doc.createElementNS(SVG_NS, "path");
    p.setAttribute("d", d);
    if (attrs) {
      Object.keys(attrs).forEach((k) => p.setAttribute(k, String(attrs[k])));
    }
    group.groupEl.appendChild(p);
    const len = Math.max(0.01, p.getTotalLength());
    p.style.strokeDasharray = len.toFixed(2);
    p.style.strokeDashoffset = len.toFixed(2);
    p.style.visibility = "hidden";
    group.strokes.push({ el: p, len });
    group.totalLen += len;
    return group;
  }

  // ==========================================================================
  // 3. ZERO-ARTIFACT `getPointAtLength()` PROGRESS DRIVER
  // ==========================================================================
  /**
   * Advances a StrokeGroup to normalized progress in [0, 1].
   * Hides unstarted strokes cleanly to prevent round-cap dots, and returns
   * the exact SVG tip coordinates + tangent angle for hand/nib tracking.
   * @param {{ strokes: Array.<{el: SVGPathElement, len: number}>, totalLen: number }} group
   * @param {number} progress
   * @returns {{ x: number, y: number, angleDeg: number, activeIndex: number, done: boolean }}
   */
  function setStrokeGroupProgress(group, progress) {
    if (!group || !group.strokes || !group.strokes.length) {
      return { x: 0, y: 0, angleDeg: 0, activeIndex: -1, done: true };
    }
    const p = clamp01(progress);
    let rem = p * group.totalLen;
    let tip = null;
    let angleDeg = 0;
    let activeIndex = -1;

    for (let i = 0; i < group.strokes.length; i++) {
      const s = group.strokes[i];
      if (rem >= s.len) {
        s.el.style.visibility = "visible";
        s.el.style.strokeDashoffset = "0";
        rem -= s.len;
        if (i === group.strokes.length - 1) {
          tip = s.el.getPointAtLength(s.len);
          const prev = s.el.getPointAtLength(Math.max(0, s.len - 2));
          angleDeg = Math.atan2(tip.y - prev.y, tip.x - prev.x) * (180 / Math.PI);
          activeIndex = i;
        }
      } else if (rem > 0.5) {
        s.el.style.visibility = "visible";
        s.el.style.strokeDashoffset = (s.len - rem).toFixed(2);
        tip = s.el.getPointAtLength(rem);
        const p0 = s.el.getPointAtLength(Math.max(0, rem - 1.5));
        const p1 = s.el.getPointAtLength(Math.min(s.len, rem + 1.5));
        angleDeg = Math.atan2(p1.y - p0.y, p1.x - p0.x) * (180 / Math.PI);
        activeIndex = i;
        rem = 0;
      } else {
        s.el.style.visibility = "hidden";
        s.el.style.strokeDashoffset = s.len.toFixed(2);
      }
    }

    if (!tip) {
      const first = group.strokes[0];
      tip = first.el.getPointAtLength(0);
      const p1 = first.el.getPointAtLength(Math.min(first.len, 2));
      angleDeg = Math.atan2(p1.y - tip.y, p1.x - tip.x) * (180 / Math.PI);
    }

    return {
      x: tip.x,
      y: tip.y,
      angleDeg,
      activeIndex,
      done: p >= 1
    };
  }

  // ==========================================================================
  // 4. TACTILE STOP-MOTION HAND / NIB TRACKER
  // ==========================================================================
  /**
   * Creates a tip-locked hand/pencil/brush tracker using stepped 6-12 fps
   * stop-motion cadence and optional sleeve-edge clamping.
   * @param {HTMLElement|string} handTarget
   * @param {Object} [opts]
   */
  function createHandTracker(handTarget, opts) {
    const o = Object.assign({
      tipX: 0,
      tipY: 0,
      fps: 10,
      rotJitterDeg: 2.2,
      posJitterPx: 1.8,
      baseRotDeg: 0,
      minX: -Infinity,
      maxX: Infinity,
      minY: -Infinity,
      maxY: Infinity
    }, opts);

    function getEl() {
      if (typeof handTarget === "string") {
        return typeof document !== "undefined" ? document.querySelector(handTarget) : null;
      }
      return handTarget;
    }

    function place(tx, ty, opacity, timeSec, extraRotDeg) {
      const el = getEl();
      if (!el) return;
      if (opacity <= 0.01) {
        el.style.opacity = "0";
        return;
      }
      const clampedX = Math.max(o.minX, Math.min(o.maxX, tx));
      const clampedY = Math.max(o.minY, Math.min(o.maxY, ty));
      const step = Math.floor((timeSec || 0) * o.fps);
      const rot = o.baseRotDeg + (extraRotDeg || 0) + Math.sin(step * 1.9) * o.rotJitterDeg;
      const jx = Math.cos(step * 2.7) * o.posJitterPx;
      const jy = Math.sin(step * 2.1) * (o.posJitterPx * 0.9);
      el.style.opacity = clamp01(opacity).toFixed(3);
      el.style.transform =
        `translate3d(${(clampedX - o.tipX + jx).toFixed(1)}px, ${(clampedY - o.tipY + jy).toFixed(1)}px, 0) rotate(${rot.toFixed(2)}deg)`;
    }

    function hide() {
      const el = getEl();
      if (el) el.style.opacity = "0";
    }

    return { place, hide, config: o };
  }

  /**
   * Binds a StrokeGroup reveal (and optional tip-locked hand tracker) cleanly
   * onto a GSAP timeline so HyperFrames seeking/snapshots are 100% deterministic.
   * @param {Object} tl - GSAP timeline
   * @param {Object} group - StrokeGroup from buildWordStrokes or prepareStrokeGroup
   * @param {Object} opts
   */
  function bindStrokeToTimeline(tl, group, opts) {
    const o = Object.assign({
      start: 0,
      duration: 1.0,
      ease: "none",
      handTracker: null,
      enterLeadSec: 0.14,
      exitTailSec: 0.36,
      exitDx: 260,
      exitDy: 100,
      extraRotDeg: -5,
      followTangent: false,
      fadeOutAt: null,
      fadeOutDur: 0.25
    }, opts);

    const drawStart = o.start;
    const drawEnd = o.start + o.duration;
    const trackStart = o.handTracker ? Math.max(0, drawStart - o.enterLeadSec) : drawStart;
    const trackEnd = o.handTracker ? drawEnd + o.exitTailSec : drawEnd;

    const proxy = { t: trackStart };

    // Ensure initial hidden state at t=0
    if (group.groupEl) {
      tl.set(group.groupEl, { opacity: 1 }, drawStart);
    }

    tl.fromTo(
      proxy,
      { t: trackStart },
      {
        t: trackEnd,
        duration: Math.max(0.01, trackEnd - trackStart),
        ease: o.ease,
        immediateRender: false,
        onUpdate: function () {
          const t = proxy.t;
          const p = clamp01((t - drawStart) / Math.max(0.001, o.duration));
          const tip = setStrokeGroupProgress(group, p);
          if (o.handTracker) {
            const enterP = smoothstep(trackStart, drawStart, t);
            const exitP = smoothstep(drawEnd, trackEnd, t);
            const alpha = enterP * (1 - exitP);
            const rot = (o.followTangent ? tip.angleDeg * 0.25 : 0) + o.extraRotDeg;
            o.handTracker.place(
              tip.x + exitP * o.exitDx,
              tip.y + exitP * o.exitDy,
              alpha,
              t,
              rot
            );
          }
        }
      },
      trackStart
    );

    if (o.fadeOutAt != null && group.groupEl) {
      tl.to(group.groupEl, { opacity: 0, duration: o.fadeOutDur, ease: "power2.in" }, o.fadeOutAt);
    }
  }

  // ==========================================================================
  // 5. DIP-PEN / INK-BRUSH CLIP-PATH REVEAL (EP #03 PROVEN PATTERN)
  // ==========================================================================
  /**
   * Synchronizes an SVG <clipPath><rect> or CSS clip-path inset reveal with a
   * moving dip-pen / brush cutout (`immediateRender: false` safe!).
   */
  function scheduleDipPenReveal(tl, opts) {
    const o = Object.assign({
      clipRectSelector: null,
      clipTargetWidth: 680,
      cssClipSelector: null,
      penSelector: null,
      penEnterFrom: { x: 160, y: -100, opacity: 0, rotation: 10 },
      penStartPose: { x: -240, y: 140, opacity: 1, rotation: -3 },
      penEndPose: { x: 60, y: 120, rotation: 4 },
      penExitTo: { x: 200, y: -80, opacity: 0 },
      start: 0,
      duration: 1.2,
      enterDur: 0.4,
      exitDelay: 0.2,
      exitDur: 0.3,
      ease: "none"
    }, opts);

    if (o.penSelector) {
      tl.fromTo(
        o.penSelector,
        o.penEnterFrom,
        Object.assign({}, o.penStartPose, {
          duration: o.enterDur,
          ease: "power2.out",
          immediateRender: false
        }),
        Math.max(0, o.start - o.enterDur)
      );
      tl.to(
        o.penSelector,
        Object.assign({}, o.penEndPose, { duration: o.duration, ease: o.ease }),
        o.start
      );
      tl.to(
        o.penSelector,
        Object.assign({}, o.penExitTo, { duration: o.exitDur, ease: "power2.in" }),
        o.start + o.duration + o.exitDelay
      );
    }

    if (o.clipRectSelector) {
      tl.fromTo(
        o.clipRectSelector,
        { attr: { width: 0 } },
        { attr: { width: o.clipTargetWidth }, duration: o.duration, ease: o.ease, immediateRender: false },
        o.start
      );
    }

    if (o.cssClipSelector) {
      tl.fromTo(
        o.cssClipSelector,
        { clipPath: "inset(0% 100% 0% 0%)" },
        { clipPath: "inset(0% 0% 0% 0%)", duration: o.duration, ease: o.ease, immediateRender: false },
        o.start
      );
    }
  }

  return {
    SVG_NS,
    MEDIUM_PRESETS,
    GLYPHS,
    injectFilterDefs,
    pointsToSmoothPath,
    prepareStrokeGroup,
    buildWordStrokes,
    appendPathToGroup,
    setStrokeGroupProgress,
    createHandTracker,
    bindStrokeToTimeline,
    scheduleDipPenReveal
  };
});
