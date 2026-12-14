/**
 * motion-library/camera-rig.js
 * ============================================================================
 * Safe pan-clamped 2.5D/3D camera rig, damped impact trauma shake, and
 * `immediateRender: false`-safe spring-damped prop slams extracted from
 * clip-forge Episodes #01, #02, and #03.
 *
 * Key Guarantees:
 * - Strict viewport containment math:
 *     |x| <= 540 * (s - 1)   and   |y| <= 960 * (s - 1)   (for 1080x1920)
 *   plus exact rotated-corner containment when `rotation !== 0` — so whip-pans,
 *   camera drifts, and impact trauma shakes NEVER expose black outer borders!
 * - Zero Math.random() — damped trauma shakes use deterministic harmonic decay
 *   so HyperFrames frame-by-frame captures are 100% reproducible.
 * - Every `fromTo` helper (`propSlam`, `propSwap`, `flashOverlay`) forces
 *   `immediateRender: false` so hidden future props NEVER corrupt Frame 0!
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.CameraRig = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const DEFAULT_WIDTH = 1080;
  const DEFAULT_HEIGHT = 1920;

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  /**
   * Computes the exact minimum scale `s >= 1` required so that a stage centered
   * at (halfW, halfH) transformed by (x, y, rotationDeg) covers 100% of all four
   * viewport corners with ZERO exposed black outer borders.
   */
  function minScaleForPan(x, y, rotationDeg, opts) {
    const o = Object.assign({
      width: DEFAULT_WIDTH,
      height: DEFAULT_HEIGHT,
      safetyPx: 0
    }, opts);

    const halfW = o.width * 0.5;
    const halfH = o.height * 0.5;
    const rad = ((rotationDeg || 0) * Math.PI) / 180;
    const c = Math.cos(rad);
    const s = Math.sin(rad);
    const ac = Math.abs(c);
    const as = Math.abs(s);

    const px = Number(x) || 0;
    const py = Number(y) || 0;
    const pad = Math.max(0, Number(o.safetyPx) || 0);

    const reqW = halfW * ac + halfH * as + Math.abs(px * c + py * s) + pad;
    const reqH = halfW * as + halfH * ac + Math.abs(-px * s + py * c) + pad;
    return Math.max(1.0, reqW / halfW, reqH / halfH);
  }

  /**
   * Enforces safe pan clamping:
   *   |x| <= halfW * (scale - 1) - safetyPx
   *   |y| <= halfH * (scale - 1) - safetyPx
   * When `autoScale` is true (or `rotation !== 0` with `rotationSafe: true`),
   * guarantees zero exposed border pixels even on tilted 2.5D camera moves.
   */
  function clampPan(x, y, scale, opts) {
    const o = Object.assign({
      width: DEFAULT_WIDTH,
      height: DEFAULT_HEIGHT,
      safetyPx: 1,
      minScale: 1.0,
      rotation: 0,
      autoScale: false,
      rotationSafe: true
    }, opts);

    const halfW = o.width * 0.5;
    const halfH = o.height * 0.5;
    const pad = Math.max(0, Number(o.safetyPx) || 0);
    const reqX = Number(x) || 0;
    const reqY = Number(y) || 0;
    const rot = Number(o.rotation) || 0;
    let s = Math.max(o.minScale, Number(scale) || 1.0);

    if (o.autoScale) {
      const needed = minScaleForPan(reqX, reqY, rot, {
        width: o.width,
        height: o.height,
        safetyPx: pad
      });
      if (needed > s) s = Number((needed + 0.002).toFixed(4));
      return {
        x: reqX,
        y: reqY,
        scale: s,
        rotation: rot,
        clamped: false,
        autoScaled: s !== (Number(scale) || 1.0)
      };
    }

    // Standard axis-aligned safe pan envelope: |x| <= 540*(s-1), |y| <= 960*(s-1)
    let maxX = Math.max(0, halfW * (s - 1) - pad);
    let maxY = Math.max(0, halfH * (s - 1) - pad);

    // If rotated and rotationSafe is enabled, subtract corner swing budget
    if (o.rotationSafe && Math.abs(rot) > 0.001) {
      const rad = (rot * Math.PI) / 180;
      const ac = Math.abs(Math.cos(rad));
      const as = Math.abs(Math.sin(rad));
      const neededRotScale = Math.max(
        (halfW * ac + halfH * as + pad) / halfW,
        (halfW * as + halfH * ac + pad) / halfH
      );
      if (s < neededRotScale) {
        s = Number((neededRotScale + 0.002).toFixed(4));
      }
      maxX = Math.max(0, s * halfW - (halfW * ac + halfH * as) - pad);
      maxY = Math.max(0, s * halfH - (halfW * as + halfH * ac) - pad);
    }

    const cx = Number(clamp(reqX, -maxX, maxX).toFixed(2));
    const cy = Number(clamp(reqY, -maxY, maxY).toFixed(2));

    return {
      x: cx,
      y: cy,
      scale: s,
      rotation: rot,
      maxX: Number(maxX.toFixed(2)),
      maxY: Number(maxY.toFixed(2)),
      clamped: Math.abs(cx - reqX) > 0.01 || Math.abs(cy - reqY) > 0.01,
      autoScaled: false
    };
  }

  /**
   * Diagnostic QA check: returns whether a camera pose leaves zero exposed borders.
   */
  function isSafeFraming(pose, opts) {
    const o = Object.assign({ width: DEFAULT_WIDTH, height: DEFAULT_HEIGHT }, opts);
    const s = Number(pose.scale != null ? pose.scale : 1);
    const x = Number(pose.x || 0);
    const y = Number(pose.y || 0);
    const rot = Number(pose.rotation != null ? pose.rotation : (pose.rotateZ || 0));
    const required = minScaleForPan(x, y, rot, o);
    const halfW = o.width * 0.5;
    const halfH = o.height * 0.5;
    return {
      safe: s + 1e-6 >= required,
      requiredScale: Number(required.toFixed(4)),
      actualScale: s,
      maxAllowedX: Number(Math.max(0, halfW * (s - 1)).toFixed(2)),
      maxAllowedY: Number(Math.max(0, halfH * (s - 1)).toFixed(2))
    };
  }

  /**
   * Creates a stateful, pan-clamped 2.5D/3D camera rig bound to a GSAP timeline.
   * Tracks resting camera poses across time so impact shakes and punches always
   * return cleanly to the exact resting framing with zero border leaks.
   *
   * @param {Object} tl - GSAP timeline
   * @param {string|HTMLElement} target - e.g. "#camera-rig" or "#stage-3d"
   * @param {Object} [opts]
   */
  function createCameraRig(tl, target, opts) {
    const cfg = Object.assign({
      width: DEFAULT_WIDTH,
      height: DEFAULT_HEIGHT,
      safetyPx: 2,
      minScale: 1.0,
      autoScale: false,
      rotationSafe: true,
      initialPose: { x: 0, y: 0, scale: 1.0, rotation: 0, rotateX: 0, rotateY: 0 }
    }, opts);

    const state = Object.assign(
      { x: 0, y: 0, scale: 1.0, rotation: 0, rotateX: 0, rotateY: 0 },
      cfg.initialPose
    );
    const audit = [];

    function sanitizePose(partial, moveOpts) {
      const merged = {
        x: partial.x != null ? partial.x : state.x,
        y: partial.y != null ? partial.y : state.y,
        scale: partial.scale != null ? partial.scale : state.scale,
        rotation: partial.rotation != null
          ? partial.rotation
          : partial.rotateZ != null
            ? partial.rotateZ
            : state.rotation,
        rotateX: partial.rotateX != null ? partial.rotateX : state.rotateX,
        rotateY: partial.rotateY != null ? partial.rotateY : state.rotateY
      };

      const clamped = clampPan(merged.x, merged.y, merged.scale, {
        width: cfg.width,
        height: cfg.height,
        safetyPx: cfg.safetyPx,
        minScale: cfg.minScale,
        rotation: merged.rotation,
        autoScale: moveOpts && moveOpts.autoScale != null ? moveOpts.autoScale : cfg.autoScale,
        rotationSafe: cfg.rotationSafe
      });

      const resolved = {
        x: clamped.x,
        y: clamped.y,
        scale: clamped.scale,
        rotation: clamped.rotation,
        rotateX: merged.rotateX,
        rotateY: merged.rotateY
      };
      return { resolved, clamped };
    }

    function updateState(resolved) {
      state.x = resolved.x;
      state.y = resolved.y;
      state.scale = resolved.scale;
      state.rotation = resolved.rotation;
      state.rotateX = resolved.rotateX;
      state.rotateY = resolved.rotateY;
    }

    function toGsapVars(pose) {
      const v = {
        x: pose.x,
        y: pose.y,
        scale: pose.scale,
        rotation: pose.rotation
      };
      if (pose.rotateX !== 0 || state.rotateX !== 0) v.rotateX = pose.rotateX;
      if (pose.rotateY !== 0 || state.rotateY !== 0) v.rotateY = pose.rotateY;
      return v;
    }

    /**
     * Instant safe camera cut at `atTime`.
     */
    function set(pose, atTime, moveOpts) {
      const t = atTime != null ? atTime : 0;
      const { resolved, clamped } = sanitizePose(pose || {}, moveOpts);
      tl.set(target, toGsapVars(resolved), t);
      updateState(resolved);
      audit.push({ type: "set", atTime: t, requested: pose, resolved, clamped: clamped.clamped });
      return resolved;
    }

    /**
     * Smooth pan-clamped 2.5D/3D camera move.
     */
    function moveTo(pose, atTime, moveOpts) {
      const o = Object.assign({ duration: 0.65, ease: "power2.inOut", autoScale: cfg.autoScale }, moveOpts);
      const { resolved, clamped } = sanitizePose(pose || {}, o);
      const vars = Object.assign(toGsapVars(resolved), {
        duration: o.duration,
        ease: o.ease
      });
      tl.to(target, vars, atTime);
      updateState(resolved);
      audit.push({ type: "moveTo", atTime, duration: o.duration, requested: pose, resolved, clamped: clamped.clamped });
      return resolved;
    }

    /**
     * High-velocity whip-pan with subtle mid-whip scale safety bump so edges stay
     * 100% locked inside the viewport across the entire interpolation curve.
     */
    function whipPan(pose, atTime, whipOpts) {
      const o = Object.assign({
        duration: 0.42,
        ease: "power3.inOut",
        autoScale: true,
        overshootScale: 0.04
      }, whipOpts);

      const { resolved, clamped } = sanitizePose(pose || {}, { autoScale: o.autoScale });
      const midScale = Math.max(state.scale, resolved.scale) + o.overshootScale;

      if (o.overshootScale > 0) {
        tl.to(target, { scale: midScale, duration: o.duration * 0.45, ease: "power2.out" }, atTime);
        tl.to(target, { scale: resolved.scale, duration: o.duration * 0.55, ease: "power2.inOut" }, atTime + o.duration * 0.45);
        const xyVars = toGsapVars(resolved);
        delete xyVars.scale;
        tl.to(target, Object.assign(xyVars, { duration: o.duration, ease: o.ease }), atTime);
      } else {
        tl.to(target, Object.assign(toGsapVars(resolved), { duration: o.duration, ease: o.ease }), atTime);
      }

      updateState(resolved);
      audit.push({ type: "whipPan", atTime, duration: o.duration, requested: pose, resolved, clamped: clamped.clamped });
      return resolved;
    }

    /**
     * 0.3s thumb-stop cold-open crash zoom-out (Ep #01 / #02 pattern).
     */
    function crashZoom(fromPose, toPose, atTime, zoomOpts) {
      const o = Object.assign({ duration: 0.34, ease: "power3.out" }, zoomOpts);
      const start = sanitizePose(fromPose || { scale: 1.2 }, { autoScale: true }).resolved;
      const end = sanitizePose(toPose || { scale: 1.0, x: 0, y: 0, rotation: 0 }, { autoScale: false }).resolved;
      tl.fromTo(
        target,
        toGsapVars(start),
        Object.assign(toGsapVars(end), {
          duration: o.duration,
          ease: o.ease,
          immediateRender: atTime === 0
        }),
        atTime
      );
      updateState(end);
      audit.push({ type: "crashZoom", atTime, duration: o.duration, start, resolved: end });
      return end;
    }

    /**
     * Deterministic damped impact trauma shake (e.g. "defile", "FIRST IMPACT",
     * "TERRIFY THEM"). Automatically ensures enough overscan scale so peak shake
     * offsets NEVER reveal black outer borders, then settles cleanly to base pose.
     */
    function shake(atTime, shakeOpts) {
      const o = Object.assign({
        intensityPx: 10,
        rotDeg: 0.8,
        duration: 0.32,
        steps: 6,
        decay: 2.2,
        seed: 1,
        basePose: null,
        boostScale: true
      }, shakeOpts);

      const base = o.basePose
        ? sanitizePose(o.basePose, { autoScale: false }).resolved
        : Object.assign({}, state);

      const steps = Math.max(3, Math.floor(o.steps));
      const dt = o.duration / steps;

      // Ensure scale can absorb full shake radius without exposing black borders
      let safeScale = base.scale;
      if (o.boostScale) {
        const needed = minScaleForPan(
          Math.abs(base.x) + o.intensityPx,
          Math.abs(base.y) + o.intensityPx,
          Math.abs(base.rotation) + o.rotDeg,
          { width: cfg.width, height: cfg.height, safetyPx: cfg.safetyPx }
        );
        if (needed > safeScale) {
          safeScale = Number((needed + 0.004).toFixed(4));
        }
      }

      for (let i = 0; i < steps; i++) {
        const frac = i / (steps - 1);
        const isLast = i === steps - 1;
        const env = isLast ? 0 : Math.exp(-o.decay * frac);
        const phase = (i + 1) * 2.45 + o.seed * 1.7;
        const dx = isLast ? 0 : Math.cos(phase) * o.intensityPx * env;
        const dy = isLast ? 0 : Math.sin(phase * 1.37) * o.intensityPx * env;
        const dr = isLast ? 0 : Math.sin(phase * 0.93) * o.rotDeg * env;

        const targetScale = isLast ? base.scale : safeScale;
        const c = clampPan(base.x + dx, base.y + dy, targetScale, {
          width: cfg.width,
          height: cfg.height,
          safetyPx: cfg.safetyPx,
          minScale: cfg.minScale,
          rotation: base.rotation + dr,
          rotationSafe: cfg.rotationSafe
        });

        tl.to(
          target,
          {
            x: c.x,
            y: c.y,
            scale: c.scale,
            rotation: c.rotation,
            duration: dt,
            ease: isLast ? "power2.out" : "power1.out"
          },
          Number((atTime + i * dt).toFixed(4))
        );
      }

      updateState(base);
      audit.push({ type: "shake", atTime, duration: o.duration, intensityPx: o.intensityPx, resolved: base });
      return base;
    }

    /**
     * Quick scale punch + spring return (beat accent).
     */
    function punch(atTime, punchOpts) {
      const o = Object.assign({
        scaleDelta: 0.04,
        attackDur: 0.1,
        releaseDur: 0.24,
        easeOut: "power3.out",
        easeBack: "power2.out"
      }, punchOpts);

      const baseScale = state.scale;
      tl.to(target, { scale: baseScale + o.scaleDelta, duration: o.attackDur, ease: o.easeOut }, atTime);
      tl.to(target, { scale: baseScale, duration: o.releaseDur, ease: o.easeBack }, atTime + o.attackDur);
      return baseScale;
    }

    return {
      set,
      moveTo,
      whipPan,
      crashZoom,
      shake,
      punch,
      getState: function () { return Object.assign({}, state); },
      getAuditReport: function () { return audit.slice(); }
    };
  }

  // ==========================================================================
  // SPRING-DAMPED PROP SLAMS & SWAPS (`immediateRender: false` SAFE!)
  // ==========================================================================
  /**
   * Spring-damped prop slam onto stage. ALWAYS forces `immediateRender: false`
   * unless `atTime === 0 && opts.allowImmediateAtZero` so future props never
   * accidentally become visible on Frame 0!
   */
  function propSlam(tl, target, fromVars, toVars, atTime, opts) {
    const o = Object.assign({
      duration: 0.28,
      ease: "back.out(1.8)",
      exitAt: null,
      exitVars: null,
      exitDuration: 0.24,
      exitEase: "power2.in",
      rig: null,
      shakeIntensity: 0
    }, opts);

    const endVars = Object.assign({}, toVars, {
      duration: o.duration,
      ease: o.ease,
      immediateRender: false
    });

    tl.fromTo(target, Object.assign({}, fromVars), endVars, atTime);

    if (o.rig && o.shakeIntensity > 0) {
      o.rig.shake(atTime + o.duration * 0.65, {
        intensityPx: o.shakeIntensity,
        rotDeg: o.shakeIntensity * 0.06,
        duration: 0.22,
        steps: 5
      });
    }

    if (o.exitAt != null) {
      const outVars = Object.assign({ opacity: 0 }, o.exitVars, {
        duration: o.exitDuration,
        ease: o.exitEase
      });
      tl.to(target, outVars, o.exitAt);
    }
  }

  /**
   * Proven Ep #03 non-overlapping mechanical plaque/card swap (`immediateRender: false`).
   */
  function propSwap(tl, outTarget, inTarget, atTime, opts) {
    const o = Object.assign({
      slideDistance: 335,
      axis: "x",
      outDuration: 0.16,
      inDuration: 0.18,
      inDelay: 0.03,
      glintTarget: null,
      glintTravel: 420,
      glintDelay: 0.18,
      glintDuration: 0.48
    }, opts);

    const outVars = { opacity: 0, duration: o.outDuration, ease: "power2.in" };
    outVars[o.axis] = o.slideDistance;
    tl.to(outTarget, outVars, atTime);

    const inFrom = { opacity: 1 };
    inFrom[o.axis] = -o.slideDistance;
    const inTo = { opacity: 1, duration: o.inDuration, ease: "power3.out", immediateRender: false };
    inTo[o.axis] = 0;
    tl.fromTo(inTarget, inFrom, inTo, atTime + o.inDelay);

    if (o.glintTarget) {
      tl.fromTo(
        o.glintTarget,
        { x: 0, opacity: 0.95 },
        { x: o.glintTravel, opacity: 0, duration: o.glintDuration, ease: "power2.out", immediateRender: false },
        atTime + o.glintDelay
      );
    }
  }

  /**
   * 1-to-2 frame Leica shutter / Bristol paper flash (`immediateRender: false`).
   */
  function flashOverlay(tl, target, atTime, opts) {
    const o = Object.assign({
      peakOpacity: 0.68,
      attackDur: 0.04,
      decayDur: 0.14
    }, opts);

    tl.fromTo(
      target,
      { opacity: 0 },
      { opacity: o.peakOpacity, duration: o.attackDur, ease: "power2.out", immediateRender: false },
      atTime
    );
    tl.to(
      target,
      { opacity: 0, duration: o.decayDur, ease: "power2.out" },
      atTime + o.attackDur
    );
  }

  return {
    DEFAULT_WIDTH,
    DEFAULT_HEIGHT,
    minScaleForPan,
    clampPan,
    isSafeFraming,
    createCameraRig,
    propSlam,
    propSwap,
    flashOverlay
  };
});
