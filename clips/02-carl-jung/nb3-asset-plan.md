# Episode #02 — Carl Jung: Nano Banana 3 Asset & Puppetry Shopping List
**Target Engine:** `gemini-nano-banana-3` (1K–4K / 8K master export when quota resets)
**Visual World:** 1959 Zürich Backlit 35mm Kodachrome Photographer's Lightbox (matching approved Hero Keyframe `leg2_02_carl_jung.jpg`)
**Strict Aesthetic Guardrails:** **ZERO neon, ZERO dark cyberpunk, ZERO 1960s hippie fonts, ZERO muddy brown PBS parchment.** Every asset is shot in crisp overhead Swiss archival studio daylight / blinding ice-white backlit illumination (`5600K`) with razor-sharp photographic materiality (frosted acrylic, matte silver-gray slide cardboard, knurled solid brass, real optical filter glass, iridescent beetle carapace, stained-glass transparency, wax Chinagraph pencil, cotton rag paper).

---

## Asset Queue Overview (12 Prioritized Assets)

| Asset ID | Name | Format / Aspect | Transparency | Priority | Used in Beats |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`NB3-01`** | Clean Empty Backlit Lightbox Master Plate | `9:16` (`2160×3840`) | Opaque Master | **P0 (Blocker)** | Beats 01–17 (entire 60s) |
| **`NB3-02`** | Empty-Aperture 35mm Hero Slide Mount (`CARL JUNG / ZÜRICH · 1959`) | `1:1` (`2048×2048`) | **RGBA Transparent** (cutout window + outer alpha) | **P0 (Blocker)** | Beats 01–17 (frames `clip_raw.mp4`) |
| **`NB3-03`** | Heavy Knurled Brass Jeweler's Loupe (`10×`) | `1:1` (`2048×2048`) | **RGBA Transparent** (clear glass center + outer alpha) | **P0 (Blocker)** | Beats 02, 08, 13, 15–17 |
| **`NB3-04A`** | Archivist Hand Puppet — State A (Placing 35mm Slide) | `1:1` (`2048×2048`) | **RGBA Transparent** | **P1 (Hero Puppet)** | Beats 01, 09 |
| **`NB3-04B`** | Archivist Hand Puppet — State B (Sliding Brass Loupe / Glass Filter) | `1:1` (`2048×2048`) | **RGBA Transparent** | **P1 (Hero Puppet)** | Beats 02, 11, 13 |
| **`NB3-04C`** | Archivist Hand Puppet — State C (Gripping Red Chinagraph Wax Pencil) | `1:1` (`2048×2048`) | **RGBA Transparent** | **P1 (Hero Puppet)** | Beats 05, 14, 16 |
| **`NB3-04D`** | Archivist Hand Puppet — State D (Resting/Releasing Loupe Corner) | `1:1` (`2048×2048`) | **RGBA Transparent** | **P1 (Hero Puppet)** | Beat 15 |
| **`NB3-05`** | Framed Ruby Optical Glass Filter (`#C81D11`) | `1:1` (`2048×2048`) | **RGBA Translucent Glass** | **P0 (Blocker)** | Beats 04, 10–13, 15–17 |
| **`NB3-06`** | Framed Cobalt Optical Glass Filter (`#0052B4`) | `1:1` (`2048×2048`) | **RGBA Translucent Glass** | **P0 (Blocker)** | Beats 04, 10, 12–13, 15–17 |
| **`NB3-07`** | Companion 35mm Slide — Iridescent Emerald-Gold Scarab Beetle | `1:1` (`2048×2048`) | **RGBA Transparent** (outer alpha) | **P1 (Hero Prop)** | Beats 03, 09, 15–17 |
| **`NB3-08`** | Companion 35mm Slide — *Red Book* / Stained-Glass Mandala | `1:1` (`2048×2048`) | **RGBA Transparent** (outer alpha) | **P1 (Hero Prop)** | Beats 06, 09, 15–17 |
| **`NB3-09`** | Companion 35mm Slide — Macro Swiss Mechanical Watch Movement | `1:1` (`2048×2048`) | **RGBA Transparent** (outer alpha) | **P1 (Hero Prop)** | Beats 03, 09, 15–17 |
| **`NB3-10`** | Companion 35mm Slide — Bollingen Swiss Alps & Solar Horizon | `1:1` (`2048×2048`) | **RGBA Transparent** (outer alpha) | **P2 (Mosaic)** | Beats 09, 15–17 |
| **`NB3-11`** | Translucent 35mm Amber-Brown Perforated Celluloid Negative Strip | `2:3` (`1600×2400`) | **RGBA Translucent Film** | **P2 (Turn Prop)** | Beats 07, 15–17 |
| **`NB3-12`** | Zürich Psychiatric Archive Vellum Case-Note Slip (`1959`) | `4:3` (`2048×1536`) | **RGBA Translucent Paper** | **P2 (Diegetic UI)** | Beats 06, 15 |

*(Note: `NB3-04A–D` are generated in a single multi-turn NB3 character-consistency session as 1 puppet pack of 4 keyframes — **12 logical asset slots / 15 total image renders**.)*

---

## Ready-to-Paste Nano Banana 3 Prompts (Zero-Neon, Swiss Studio Daylight)

### `NB3-01` — Clean Empty Backlit 35mm Lightbox Master Plate (`9:16`)
> **Use:** Base `Z = -400` canvas for the entire 60-second composition; matches `leg2_02_carl_jung.jpg` background with all movable props removed so we can animate them freely at 60 fps.
```text
Strict top-down flat-lay studio photograph of an empty blinding ice-white backlit 35mm photographer's lightbox surface (9:16 vertical aspect ratio). Crisp 5600K diffused frosted acrylic glass glowing evenly in pure cool ice-white (#F0F8FC) with ultra-fine subtle cyan-gray (#A4C2D1) Swiss millimeter ruler graduation tick-marks printed cleanly along all four inner perimeter borders, tiny precision corner crosshairs, microscopic authentic frosted glass surface grain. Completely empty center with zero slides, zero text, zero objects, zero dust clutter, zero vignette, zero neon or dark shadows. Shot on Phase One XF IQ4 150MP medium-format camera, clinical Swiss graphic-design archival lighting, hyper-crisp macro realism.
```

---

### `NB3-02` — Empty-Aperture Hero 35mm Slide Mount (`CARL JUNG` / `ZÜRICH · 1959`) (`1:1`, RGBA PNG)
> **Use:** Physical `Z = 0` bezel framing the live `clip_raw.mp4` archival video (`crop=360:360:140:0`). Center square aperture MUST be cleanly cut out to pure alpha transparency!
```text
Strict top-down macro product photograph of a single empty vintage 1959 European square silver-gray plastic-and-cardboard 35mm Kodachrome photographic slide mount isolated on pure transparent RGBA alpha background. Clean rounded-corner outer frame with subtle molded silver-gray matte bevels (#D6D4CE), tiny metallic corner retention clips, and crisp debossed dark-charcoal Swiss sans-serif uppercase typography stamped directly onto the frame: "CARL JUNG" centered cleanly on the top border and "ZÜRICH · 1959" centered cleanly on the bottom border. The large square inner image window is completely EMPTY and cut out to 100% transparent alpha (no photo inside, clean razor-sharp recessed inner bevel edge). Crisp 5600K overhead daylight studio lighting, subtle realistic surface micro-texture, zero neon, zero drop shadow baked in.
```

---

### `NB3-03` — Heavy Knurled Brass Jeweler's Loupe (`10×`) (`1:1`, RGBA PNG)
> **Use:** `Z = +220` gliding optical magnifier (composite procedural `1.85×` barrel-distorted `clip_raw.mp4` cleanly behind the circular transparent glass center!).
```text
Strict top-down macro product photograph of a heavy vintage Swiss solid-brass photographer's magnifying loupe (10x optical glass) isolated on pure transparent RGBA alpha background. Thick cylindrical machined brass barrel (#A6833E) with intricate diamond-knurled grip ridges around the outer circumference, subtle warm patina and crisp daylight specular highlights on the brushed brass chamfered lip. The large circular central optical lens is crystal-clear transparent glass (clean alpha transparency in the center with only faint delicate curved glass rim specular glints along the inner edge so live footage shows cleanly underneath). Shot under crisp 5600K studio daylight, zero neon, zero baked background.
```

---

### `NB3-04` (Multi-Turn Puppet Pack: `04A`, `04B`, `04C`, `04D`) — Archivist's Hand Stop-Motion Puppet (`1:1`, RGBA PNGs)
> **Production Note:** Generate `NB3-04A` first, then run 3 multi-turn consistency edits (`04B`, `04C`, `04D`) preserving the **exact same 60-year-old Swiss museum archivist's weathered right hand and tailored charcoal tweed jacket cuff + crisp white shirt cuff**! Play at tactile 6–12 fps stop-motion cadence.

#### `NB3-04A` (Turn 1 — Base Hand Placing/Releasing 35mm Slide):
```text
Strict top-down overhead studio photograph of a 60-year-old Swiss museum archivist's weathered right hand entering from the top-right edge, fingertips delicately gripping the corner of an invisible thin flat photographic slide, wearing a crisp white dress-shirt cuff and subtle gray houndstooth wool jacket sleeve edge. Natural daylight skin texture, subtle fine hand lines, clean trimmed fingernails, zero rings. Isolated completely on a pure transparent RGBA alpha background, crisp 5600K overhead lightbox studio illumination from below and above, ultra-sharp editorial macro photography, zero neon, zero baked background.
```

#### `NB3-04B` (Turn 2 — Same Hand Pushing/Sliding Loupe or Optical Glass Filter):
```text
Using the exact same 60-year-old Swiss museum archivist's right hand, skin tone, white shirt cuff, and gray houndstooth jacket sleeve from NB3-04A: reposition the hand in a strict top-down overhead view with thumb and index finger curved cleanly in a pincer grip pushing the outer edge of a flat square optical filter frame across glass. Isolated completely on pure transparent RGBA alpha background, matching crisp 5600K overhead daylight, zero props inside the grip, zero neon.
```

#### `NB3-04C` (Turn 3 — Same Hand Gripping Red Chinagraph Wax Grease-Pencil):
```text
Using the exact same 60-year-old Swiss museum archivist's right hand, skin tone, white shirt cuff, and gray houndstooth jacket sleeve from NB3-04A: show the hand in strict top-down overhead view firmly holding a classic paper-wrapped crimson red Chinagraph wax grease-pencil (#C92A2A) with a white peel-string spiral seam and sharpened waxy red tip angled down to write on glass. Isolated completely on pure transparent RGBA alpha background, crisp 5600K overhead daylight, razor-sharp wax tip texture, zero neon.
```

#### `NB3-04D` (Turn 4 — Same Hand Gently Releasing / Open Resting Pose):
```text
Using the exact same 60-year-old Swiss museum archivist's right hand, skin tone, white shirt cuff, and gray houndstooth jacket sleeve from NB3-04A: show the fingers gently opening and lifting upward off a round brass object in strict top-down overhead view, mid-release stop-motion pose. Isolated completely on pure transparent RGBA alpha background, matching 5600K overhead daylight, zero neon.
```

---

### `NB3-05` — Framed Ruby Optical Glass Filter (`#C81D11`) (`1:1`, RGBA Translucent PNG)
> **Use:** `Z = +140` sliding chromatic gel/glass filter (used with multiplicative blend over `clip_raw.mp4` during Beats 04, 10–13, and resting in upper-right hero corner matching `leg2_02_carl_jung.jpg`).
```text
Strict top-down macro product photograph of a single square vintage optical darkroom ruby-red glass color filter mounted in a thin matte black anodized aluminum square frame, isolated on pure transparent RGBA alpha background. The square glass pane is translucent deep ruby optical red (#C81D11, ~65% clear optical transmission so imagery beneath reads vividly in rich red monochrome) with crisp razor-thin polished beveled glass edges and a faint clean studio daylight reflection diagonally across the glass surface. Zero neon glow, zero dust clutter, clinical Swiss photographic equipment craft.
```

---

### `NB3-06` — Framed Cobalt Optical Glass Filter (`#0052B4`) (`1:1`, RGBA Translucent PNG)
> **Use:** `Z = +140` companion filter overlapping `NB3-05` to produce the authentic deep plum/burgundy optical overlap in Beats 04, 10, 12, and the final hero lock.
```text
Strict top-down macro product photograph of a single square vintage optical darkroom cobalt-blue glass color filter mounted in a thin matte black anodized aluminum square frame (exact same scale and frame thickness as NB3-05), isolated on pure transparent RGBA alpha background. The square glass pane is translucent vivid cobalt optical blue (#0052B4, ~65% clear optical transmission) with crisp beveled edges and subtle studio daylight specular sheen. Zero neon glow, crisp Swiss industrial photography.
```

---

### `NB3-07` — Companion 35mm Slide: Iridescent Emerald-Gold Scarab Beetle (`1:1`, RGBA PNG)
> **Use:** Top-left companion transparency on the lightbox (Jung's iconic synchronicity scarab — `Cetonia aurata` — matching `leg2_02_carl_jung.jpg`).
```text
Strict top-down macro product photograph of a single vintage 1959 off-white matte cardboard 35mm Kodachrome slide mount isolated on pure transparent RGBA alpha background. Inside the square backlit film aperture is a razor-sharp backlit macro specimen transparency of an iridescent emerald-green and burnished-gold rose-chafer scarab beetle (Cetonia aurata) centered on clean illuminated white lightbox background, showing crisp metallic wing-case ridges and fine legs. Warm tactile cardboard fiber texture on the slide mount, rounded corners, faint embossed frame border, crisp 5600K backlit daylight illumination, zero neon.
```

---

### `NB3-08` — Companion 35mm Slide: *Red Book* / Stained-Glass Mandala (`1:1`, RGBA PNG)
> **Use:** Top-center companion transparency (Jung's *Liber Novus* archetype of the Self — matching `leg2_02_carl_jung.jpg`).
```text
Strict top-down macro product photograph of a single vintage 1959 off-white matte cardboard 35mm Kodachrome slide mount isolated on pure transparent RGBA alpha background. Inside the square backlit Kodachrome film aperture glows a richly detailed backlit circular mandala transparency inspired by medieval Swiss cathedral stained glass and Carl Jung's Red Book illuminations — intricate geometric concentric petals in deep cobalt blue, vermilion red, ochre gold, and turquoise lead-lined glass glowing warmly from behind as if lit on a light table. Crisp cardboard mount edge, subtle film emulsion grain, 5600K archival studio daylight, zero neon.
```

---

### `NB3-09` — Companion 35mm Slide: Macro Swiss Mechanical Watch Movement (`1:1`, RGBA PNG)
> **Use:** Right-edge companion transparency (representing mechanical clock-time vs. psychical time in Beats 03, 09, 15–17 — matching `leg2_02_carl_jung.jpg`).
```text
Strict top-down macro product photograph of a single vintage 1959 off-white matte cardboard 35mm Kodachrome slide mount isolated on pure transparent RGBA alpha background. Inside the square backlit film aperture is an ultra-crisp horological macro transparency of an exposed 1950s Swiss mechanical watch movement: interlocking brushed-steel and brass gears, ruby jewel bearings, balance wheel, and Geneva stripes rendered with surgical precision. Tactile matte off-white cardboard mount with crisp inner window bevel, 5600K studio lightbox illumination, zero neon.
```

---

### `NB3-10` — Companion 35mm Slide: Bollingen Swiss Alps & Snow-Capped Peak (`1:1`, RGBA PNG)
> **Use:** Top-right companion transparency (Jung's Küsnacht / Bollingen Swiss horizon — matching `leg2_02_carl_jung.jpg`).
```text
Strict top-down macro product photograph of a single vintage 1959 off-white matte cardboard 35mm Kodachrome slide mount isolated on pure transparent RGBA alpha background. Inside the square backlit film aperture is a crisp 1959 Kodachrome 64 mountain landscape transparency of rugged snow-capped Swiss Alps peaks under a deep cobalt-cerulean alpine sky with sharp sunlit glacial ridges and subtle authentic Kodachrome film grain. Matte off-white cardboard slide frame, 5600K studio daylight, zero neon.
```

---

### `NB3-11` — Translucent 35mm Amber-Brown Perforated Celluloid Negative Strip (`2:3`, RGBA Translucent PNG)
> **Use:** Left-edge optical negative strip (whips across frame during Beat 07 *"not subject to those laws"* and rests at left edge in final Hero Keyframe lock).
```text
Strict top-down macro studio photograph of a short curled strip of 3 vintage translucent amber-brown 35mm developed photographic celluloid negative film (vertical strip with crisp rectangular Kodak-style sprocket perforations along both left and right edges, tiny faint orange edge frame numbers "19A 20A", and moody backlit monochrome landscape negative density inside the frames). Isolated completely on pure transparent RGBA alpha background with genuine semi-transparent amber celluloid transmittance (#7B3F22) so light passes cleanly through the film base. Crisp 5600K backlit studio photography, zero neon.
```

---

### `NB3-12` — Zürich Psychiatric Archive Vellum Case-Note Slip (`1959`) (`4:3`, RGBA Translucent PNG)
> **Use:** Translucent psychiatric marginalia card sliding in during Beats 06 & 15 to host procedural iron-gall fountain-pen notes (`Fall Nr. 59`, `REASON → HYPOTHESIS`, `VERIFIED · 1959`).
```text
Strict top-down macro studio photograph of a small blank rectangular 1959 Swiss psychiatric archive index slip made of crisp semi-translucent warm ivory tracing vellum / onionskin library paper (#F6F2E7) with a single delicate pre-printed vermilion-red horizontal header rule near the top edge, tiny faint Swiss archival grid dots, and clean slightly deckled paper edges. Completely blank writing area (no handwriting baked in so animated fountain-pen ink can write cleanly onto it in post). Isolated on pure transparent RGBA alpha background, 5600K backlit lightbox illumination, zero brown-parchment grunge, zero neon.
```

---

## Execution Order When NB3 Quota Resets
1. **Batch 1 — Core Structural Stage (P0, 5 renders):** `NB3-01` (Lightbox Plate), `NB3-02` (Empty Hero Slide Mount), `NB3-03` (Brass Loupe), `NB3-05` (Ruby Filter), `NB3-06` (Cobalt Filter). *Once these 5 exist, the entire 60-second Remotion/FFmpeg master timeline can already render end-to-end!*
2. **Batch 2 — Multi-Turn Archivist Hand Puppet (P1, 4 sequential turns):** `NB3-04A` → `04B` → `04C` → `04D`.
3. **Batch 3 — Companion 35mm Slides & Archive Props (P1/P2, 6 renders):** `NB3-07` (Scarab), `NB3-08` (Mandala), `NB3-09` (Watchwork), `NB3-10` (Swiss Alps), `NB3-11` (35mm Negative Strip), `NB3-12` (Vellum Case Slip).
