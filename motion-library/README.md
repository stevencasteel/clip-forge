# clip-forge Motion Library (`motion-library/`)

Zero-dependency, battle-tested HyperFrames + FFmpeg production modules extracted from Episodes `#01` (Alan Moore), `#02` (Carl Jung), and `#03` (Manly P. Hall). Drop these straight into Episodes `#07–#36` to eliminate recurring animation/border/audio bugs and ship consistent cinema-grade 9:16 verticals.

---

## Modules at a Glance

| Module | Global / Import | What It Solves |
| :--- | :--- | :--- |
| [`diegetic-svg.js`](./diegetic-svg.js) | `window.DiegeticSVG` | `getPointAtLength()` hand-tracked SVG stroke drawing, full A–Z/0–9 hand-lettering strokes, fibrous wax/ink/pen SVG filters, zero round-cap dots on unstarted strokes, dip-pen reveals. |
| [`puppet-player.js`](./puppet-player.js) | `window.PuppetPlayer` | Tactile 6–12 fps NB3 stop-motion frame-swapper driven by GSAP timelines or Whisper `words.json` (natural pause blinks, vowel/consonant mouth cycling, trigger-word gestures). |
| [`camera-rig.js`](./camera-rig.js) | `window.CameraRig` | Pan-clamped 2.5D/3D camera rig (`\|x\| ≤ 540(s-1)`, `\|y\| ≤ 960(s-1)` + rotation corner containment), deterministic damped impact trauma shakes, and `immediateRender: false` prop slams/swaps. |
| [`caption-engine.js`](./caption-engine.js) | `window.CaptionEngine` | Whisper `words.json`-driven WCAG-AA kinetic caption scheduler with 5 diegetic presets (`comic-card`, `swiss-lightbox`, `museum-footnote`, `dymo-strip`, `theater-marquee`). |
| [`ffmpeg_post.py`](./ffmpeg_post.py) | CLI (`python3`) | One-command **Tip 5 Optics + Spatial Audio** finishing pass (35mm grain + highlight bloom + vignette + L/R panned SFX + room-tone bed + early reflections + 2-pass `-14.0 LUFS` + `< 40 MB` CRF-22 `1080×1920` delivery). |

---

## 1. Episode Scaffold Boilerplate (`#07–#36`)

Copy into `clips/<nn>-<slug>/hyperframes_index.html` (or adjust relative paths when rendering inside a scratch HyperFrames workspace):

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=1080, height=1920" />
  <title>EP #07 — Episode Title</title>
  <script src="./assets/gsap.min.js"></script>
  <script src="../../motion-library/diegetic-svg.js"></script>
  <script src="../../motion-library/puppet-player.js"></script>
  <script src="../../motion-library/camera-rig.js"></script>
  <script src="../../motion-library/caption-engine.js"></script>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    html, body, #root { width: 1080px; height: 1920px; overflow: hidden; }
    #root { position: relative; perspective: 1600px; }
    #camera-rig {
      position: absolute; inset: 0; width: 1080px; height: 1920px;
      transform-origin: 540px 960px; will-change: transform;
    }
    #diegetic-svg {
      position: absolute; inset: 0; width: 1080px; height: 1920px;
      z-index: 45; pointer-events: none; overflow: visible;
    }
  </style>
</head>
<body>
  <div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-start="0" data-duration="60">
    <div id="camera-rig">
      <!-- Layer 1: Bespoke Physical World Plate + Live Archival Footage -->
      <!-- Layer 2: Multi-frame NB3 Puppets (#portrait-1..6, hands, props) -->
      <svg id="diegetic-svg" viewBox="0 0 1080 1920">
        <g id="wax-hero"></g>
      </svg>
    </div>
    <div id="caption-dock"></div>
  </div>

  <script>
    const WORDS = [/* paste clips/<nn>-<slug>/words.json */];
    const tl = gsap.timeline({ paused: true });
    tl.to({}, { duration: 60.0 }, 0);

    // 1. Safe Pan-Clamped 2.5D/3D Camera Rig
    const cam = CameraRig.createCameraRig(tl, "#camera-rig", { safetyPx: 2 });
    cam.crashZoom({ scale: 1.24, rotation: -1.5 }, { scale: 1.0, x: 0, y: 0, rotation: 0 }, 0.0);
    cam.whipPan({ scale: 1.48, x: -245, y: 380 }, 16.7, { duration: 0.44 });
    cam.shake(44.22, { intensityPx: 12, rotDeg: 0.9, duration: 0.32 });

    // 2. Whisper-Driven 8 fps NB3 Portrait Puppet
    PuppetPlayer.attachSpeechPuppet(tl, { prefix: "#portrait-", count: 6 }, WORDS, {
      fps: 8,
      idleState: 1,
      blinkState: 2,
      talkStates: [3, 4],
      gestureMap: [{ match: ["magic", "reason", "know"], state: 6, holdSec: 1.1 }],
      duration: 60.0
    });

    // 3. Hand-Tracked Diegetic SVG Writing (Zero Stray Round-Cap Dots!)
    const waxGroup = DiegeticSVG.buildWordStrokes(
      document.getElementById("wax-hero"),
      "I KNOW.",
      { cx: 540, cy: 1580, scaleX: 1.2, scaleY: 1.15, tiltDeg: -4.5, medium: "wax-bold" }
    );
    const hand = DiegeticSVG.createHandTracker("#hand-pencil", { tipX: 3, tipY: 788, fps: 10, minX: 365 });
    DiegeticSVG.bindStrokeToTimeline(tl, waxGroup, { start: 54.6, duration: 1.05, handTracker: hand });

    // 4. WCAG-AA Whisper-Synced Kinetic Captions
    CaptionEngine.mountCaptions(tl, "#caption-dock", WORDS, {
      preset: "dymo-strip", // comic-card | swiss-lightbox | museum-footnote | dymo-strip | theater-marquee
      hotWords: ["magic", "mind", "know"],
      meta: "ARCHIVE REEL 07",
      duration: 60.0
    });

    window.__timelines = { root: tl };
    tl.seek(0);
  </script>
</body>
</html>
```

---

## 2. Quick API Recipes

### A. `DiegeticSVG` — Hand-Tracked SVG Strokes & Mediums
- **Built-in SVG filter mediums:** `"wax-pencil"`, `"wax-bold"`, `"brush-ink"`, `"dip-pen"`, `"blue-pencil"`.
- **Wrap existing `<path>` artwork** (crop brackets, arrows, X-slashes):
  ```js
  const slash = DiegeticSVG.prepareStrokeGroup("#wax-slash path");
  DiegeticSVG.bindStrokeToTimeline(tl, slash, { start: 11.75, duration: 0.58, handTracker: hand });
  ```
- **Dip-pen clip reveal** (Ep #03 pattern, `immediateRender: false` safe):
  ```js
  DiegeticSVG.scheduleDipPenReveal(tl, {
    clipRectSelector: "#define-clip-rect",
    clipTargetWidth: 680,
    penSelector: "#dip-pen-img",
    start: 31.96,
    duration: 1.38
  });
  ```

### B. `PuppetPlayer` — 6–12 fps Tactile Stop-Motion
- **Discrete prop sequences** (wax seals, roses, prisms, lunging serpents):
  ```js
  const sealRig = PuppetPlayer.createRig(["#wax-1", "#wax-2", "#wax-3", "#wax-4"]);
  sealRig.scheduleSequence(tl, 22.24, { fps: 6, holdLast: true });
  ```
- **Stepped cutout movement** (hands gripping paper, candle flicker):
  ```js
  PuppetPlayer.scheduleSteppedMotion(tl, "#hand-rig", [
    { x: -120, y: 80, rotateZ: -10 },
    { x: -55, y: 34, rotateZ: -4 },
    { x: 0, y: 0, rotateZ: 0 }
  ], 8.05, { fps: 8 });
  ```

### C. `CameraRig` — Border-Safe Pans, Shakes & Prop Slams
- **Pure math check:** `CameraRig.clampPan(x, y, scale)` guarantees `|x| <= 540*(s-1)` and `|y| <= 960*(s-1)` (and automatically accounts for rotated corners when `rotation !== 0`).
- **Safe spring-damped prop slam** (forces `immediateRender: false` so future props NEVER leak onto Frame 0):
  ```js
  CameraRig.propSlam(tl, "#banner-rig",
    { opacity: 0, scale: 1.65, y: 75 },
    { opacity: 1, scale: 1.0, y: 0 },
    32.22,
    { duration: 0.24, ease: "back.out(2.1)", rig: cam, shakeIntensity: 7 }
  );
  ```
- **Crisp mechanical plaque/card swap:**
  ```js
  CameraRig.propSwap(tl, "#plaque-1", "#plaque-2", 2.30, { glintTarget: "#plaque-glint" });
  ```

### D. `CaptionEngine` — 5 Diegetic WCAG-AA Presets
- `comic-card` — Warm Bristol card, India-ink frame, vermilion active word.
- `swiss-lightbox` — Frosted backlit glass strip + monospace header + `darkWindows` inversion.
- `museum-footnote` — Midnight velvet & brass hairline plaque, Georgia serif, gilded highlight.
- `dymo-strip` — Satin-obsidian embossed 1960s–70s plastic tape, saffron-yellow active word.
- `theater-marquee` — Backlit ivory cinema/lecture marquee board with brass inner rail.
- Verify contrast ratios in Node anytime: `CaptionEngine.auditPresetContrast()`.

### E. `ffmpeg_post.py` — One-Command Tip 5 Optics + Spatial Audio Post-Pass
```bash
python3 motion-library/ffmpeg_post.py \
  --video scratch/ep07/raw_hyperframes.mp4 \
  --voice scratch/ep07/clip_raw.mp4 \
  --music scratch/audio_library/archive/music_bed.mp3 \
  --sfx scratch/ep07/sfx_cues.json \
  --synth-room-tone studio \
  --room-reverb studio \
  --optics-preset editorial \
  --out renders/07-episode.mp4
```
`sfx_cues.json` supports L/R spatial panning either by explicit `pan` (`-1.0..+1.0`) or directly by screen pixel `x_px` (`0..1080`):
```json
[
  { "path": "scratch/audio_library/procedural/brass_latch_click.wav", "time_sec": 0.08, "gain_db": -5, "x_px": 840, "reverb": true },
  { "path": "scratch/audio_library/procedural/impact_sub_drop.wav",   "time_sec": 44.22, "gain_db": -4, "pan": 0.0,  "reverb": false }
]
```

---

## 3. The 5 Pro QA, Optics & Spatial-Audio Rules (Mandatory)

1. **Never Code 3D or Motion Blind (Self-Watching QA Loop):** Always render multi-timestamp snapshots (`hyperframes snapshot` across hook, mid-beats, climax, and end frame) and inspect every contact frame via `view_file` before final master render. Check for stray round-cap dots, clipped words, floating sleeves, or un-clamped pan seams.
2. **Bake 3D Lighting Offline Instead of Fighting WebGL:** On CPU-only VMs, never ship flat real-time WebGL bounce lighting. Bake directional lightmaps + contact AO offline in Blender Cycles CPU (Intel Embree) or Python and composite them into HyperFrames/Three.js.
3. **Procedural Geometry Works; Procedural Textures Don't:** Pair clean procedural meshes/SVGs with photo-scanned CC0 PBR maps (Poly Haven / AmbientCG) and bespoke NB3 physical prop cutouts/atlases — never bare plastic shaders or neon cyberpunk defaults.
4. **Wide Shots Lie — Walk Corners Like a QA Tester:** Inspect tight seams and borders at 100%. Use `CameraRig` pan clamping (`|x| <= 540(s-1)`, `|y| <= 960(s-1)`) so whip-pans NEVER show black outer edges, and ALWAYS set `immediateRender: false` on every GSAP `fromTo` prop reveal.
5. **The Last 15% of Realism Is Optics + Spatial Sound:** Finish every episode through `motion-library/ffmpeg_post.py` so mixed-media layers share one physical camera lens (**35mm optical film grain + soft highlight bloom + gentle vignette**) and one acoustic room (**quiet continuous room-tone bed + L/R stereo-panned SFX matched to screen X + short early-reflection reverb + 2-pass `-14.0 LUFS` loudnorm + `< 40 MB` CRF-22 `1080×1920` delivery**).
