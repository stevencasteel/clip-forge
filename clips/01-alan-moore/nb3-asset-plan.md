# Nano Banana 3 Asset & Puppetry Shopping List — Episode #01 (`01-alan-moore`)

- **Hero Reference Anchor:** `leg2_01_alan_moore.jpg` (pass as `ImagePaths` reference when generating matching textures, ink weight, and color calibration once `gemini-nano-banana-3` quota resets!)
- **Total Queue:** **10 Asset Slots (`AM-01` – `AM-10`) → 16 Discrete PNG Masters** (tightly scoped, high-reuse, zero waste).
- **Mandatory Aesthetic Guardrails (Every Single Prompt):**
  - **ZERO neon, ZERO cyberpunk glow, ZERO laser beams, ZERO 1960s hippie bubble fonts.**
  - **Studio overhead copy-stand daylight / crisp gallery lighting only.**
  - **Consistent Physical Materiality:** 300gsm textured off-white Bristol board (`#F4F1EA`), matte charcoal drafting surface (`#1C1E21`), offset CMYK lithograph printing inks, translucent printing-film acetates with black crosshair registration marks (`⊕`), dry-brush India ink (`#111214`), Process Vermilion (`#E23D28`), Halftone Rose-Magenta (`#D9468F`), Litho Process Cyan (`#1FA3D4`), Offset Warm Gold (`#E8B931`), Glycon Emerald (`#2B9E5A`), and Victorian Crosshatch Violet (`#5B4B8A`).
- **Alpha Transparency Rule:** All cutout props & puppet frames (`AM-02` through `AM-10`) MUST be generated as **isolated elements on a 100% transparent RGBA background** (or clean chroma-neutral alpha-extracted PNGs at 2K–4K) so Remotion/Three.js can layer them seamlessly over `clip_raw.mp4` at 60 fps!

---

## Priority Tier Summary

| ID | Asset Name | Files | Format / Size | Cadence | Reused In Beats | Priority |
| :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **`AM-01`** | Empty-Gutter 9-Panel Bristol Master Plate | 1 | `9:16` (`2160×3840`) PNG w/ transparent center rip | Static / 60 fps 3D camera | B01–B07, B12–B14, B20–B22 | **P0** |
| **`AM-02`** | CMYK Misaligned Printing-Film Acetate Pack | 1 | `9:16` RGBA transparent PNG | 60 fps Z-parallax slide | B02, B06, B11, B13, B17, B19 | **P0** |
| **`AM-03`** | Moore's Silver-Ringed Hand Puppet Sequence | 3 (`a/b/c`) | `1024×1024` / 2K RGBA transparent PNGs | 6–8 fps stop-motion | B04, B07, B10, B13, B14, B20 | **P1** |
| **`AM-04`** | Coiled Emerald Glycon Serpent Strike Sequence | 3 (`a/b/c`) | `1024×1536` / 2K RGBA transparent PNGs | 8–10 fps stop-motion | B05, B12, B13, B20, B21 | **P1** |
| **`AM-05`** | Flaming Antique Tarot Cards Ignition Sequence | 3 (`a/b/c`) | `1024×1536` / 2K RGBA transparent PNGs | 8–10 fps stop-motion | B01, B07, B13, B16, B20, B21 | **P1** |
| **`AM-06`** | Crosshatched Violet Victorian London Spires Strip | 1 | `16:9` / `2048×1024` RGBA transparent PNG | 60 fps horizontal parallax | B02, B08, B13, B17, B20 | **P1** |
| **`AM-07`** | Halftone Comic Starburst & Blast Shards Pack | 1 | `1024×1024` / 2K RGBA transparent PNG | 12 fps pop-on accents | B03, B05, B13 | **P2** |
| **`AM-08`** | Die-Cut 3D Comic Banner: `MAGIC IS LANGUAGE` | 1 | `16:9` / 2K RGBA transparent PNG | 60 fps spring slam + hold | B13, B20, B21 | **P0** |
| **`AM-09`** | Printmaker's Ink Splatter, Crowquill & Loupe Pack | 1 | `1024×1024` / 2K RGBA transparent PNG | 12 fps tactile props | B06, B09, B10, B16, B20 | **P2** |
| **`AM-10`** | Shattered Torn Bristol Debris & Paper Vignette Ring | 1 | `9:16` (`2160×3840`) RGBA transparent PNG | 60 fps Z-axis fly-through | B15, B22 | **P2** |

---

## P0 — Hero Structural Foundation (Generate First!)

### `AM-01` — Empty-Gutter 9-Panel Bristol Comic Master Plate
- **Purpose:** Clean, production-compositable version of `leg2_01_alan_moore.jpg`'s 3×3 Watchmen grid **WITHOUT Alan Moore inside the center panel** — leaving a jagged, physically torn white Bristol-paper hole opening straight to transparent alpha (or pure chroma matte black `#000000`) so real `clip_raw.mp4` plays cleanly *behind* the ripped 3D paper flaps!
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Exact NB3 Prompt:**
  > Overhead studio copy-stand photograph, vertical 9:16 composition matching the exact tilted 3x3 nine-panel Watchmen comic grid layout and matte charcoal-black drafting board surface of the reference image. Nine thick 300gsm off-white textured Bristol cardstock comic panels arranged in a 3x3 grid tilted 6 degrees counterclockwise with crisp white borders and realistic soft overhead studio drop shadows onto the dark matte charcoal board. CRITICAL DIFFERENCE: Remove the bearded man, remove the serpent, remove the tarot cards, remove the flaming effects, and remove the bottom title banner completely. Keep ONLY the physical nine blank/lightly-halftoned off-white Bristol comic panels with crisp black ink panel borders, the small coral-vermilion printed comic header strip at top-left reading 'ISSUE #01 · IDEASPACE', and in the exact center panel (Panel 5) a dramatic jagged hand-torn hole ripped outward through the white Bristol cardstock with curled, fibrous 3D torn paper edges opening into a completely empty solid pure chroma-green (#00FF00) void inside the ripped center hole for clean video compositing. Crisp gallery overhead daylight, tactile cotton paper grain, real physical shadow depth, zero neon, zero glow, zero cyberpunk.

---

### `AM-02` — CMYK Misaligned Printing-Film Acetate Sheet Pack
- **Purpose:** Authentic translucent Cyan, Rose-Magenta, and Process Yellow lithographic film acetates with crisp black crosshair registration targets (`⊕`) and edge CMYK color calibration bars that slide independently at 60 fps over the 9-panel page.
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Exact NB3 Prompt:**
  > Isolated graphic-design studio asset on a 100% transparent RGBA background, vertical 9:16 framing. Three slightly overlapping, misaligned translucent CMYK lithographic printing-film acetate sheets (one process cyan #1FA3D4, one halftone rose-magenta #D9468F, one offset warm yellow #E8B931) angled subtly as if laid by hand on an offset printmaker's registration table. Each transparent plastic film sheet features razor-sharp black printer's crosshair registration targets (circle-plus marks), hairline crop marks, subtle Ben-Day halftone gradient patches along the edges, and a tiny crisp CMYK color calibration swatch bar printed along the bottom edge, with delicate natural overhead studio softbox specular sheen across the smooth acetate plastic. Completely empty clear center area so underlying footage remains unobscured. Crisp tactile print-studio daylight realism, zero neon glow, zero lasers, zero dark background.

---

### `AM-08` — Die-Cut 3D Comic Title Banner: `MAGIC IS LANGUAGE`
- **Purpose:** Exact physical match to the hero keyframe's foreground die-cut comic banner so it can physically slam onto the 9-panel board on Beat 13 (`"a science of language,"` at `32.280s`) and hold during Beat 20–21.
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Exact NB3 Prompt:**
  > Isolated physical die-cut comic book title banner photographed flat under crisp studio daylight on a 100% transparent RGBA background, horizontal 16:9 framing. Heavy hand-inked 1980s British graphic-novel block comic lettering reading exactly 'MAGIC IS' on the top line and 'LANGUAGE' on the bottom line, tilted slightly 5 degrees upward to the right. Letters filled in bold solid process vermilion red (#E23D28) with crisp thick hand-inked India-ink black outlines and subtle offset halftone paper tooth, mounted on a hand-cut white 300gsm textured Bristol board die-cut backing border with a crisp thick offset kelly-emerald green (#2B9E5A) halftone shadow block behind the white cut edge. Real tactile printed cardstock texture, razor-sharp ink edges, exact match to the typography of the reference image, zero neon glow, zero 3D metallic chrome, zero hippie psychedelic curves, zero background.

---

## P1 — Tactile Stop-Motion Puppet Sequences (6–10 fps NB3 Multi-Turn!)

### `AM-03` (`AM-03a`, `AM-03b`, `AM-03c`) — Moore's Silver-Ringed Hand Puppet Sequence (3 Frames)
- **Purpose:** Gives Episode #01 unmistakable tactile stop-motion life! Plays as a 3-frame physical puppet emerging *over* the jagged bottom paper lip of Panel 5 (seamlessly bridging `clip_raw.mp4` into the 3D Bristol world!). Generate sequentially in one NB3 multi-turn session for 100% ring/cuff/skin consistency!
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Prompt `AM-03a` (Grip / Tear Paper Lip — Keyframe 1):**
  > Isolated photorealistic cutout on a 100% transparent RGBA background, square 1:1 framing, crisp overhead studio daylight. Close-up of a weathered 55-year-old British man's right forearm and hand matching the exact gold brocade damask jacket cuff and four heavy chunky ornate occult silver skull-and-serpent rings on the fingers from the reference image. Pose: hand reaching forward and firmly gripping downward over an invisible horizontal torn paper ledge, fingers curled with realistic skin pores, knuckles, and tactile silver metal reflections. Razor-sharp edges for clean alpha compositing, zero background, zero paper included, zero neon lighting.
- **Prompt `AM-03b` (Hold Crowquill Dip-Pen — Keyframe 2, multi-turn from `AM-03a`):**
  > Same exact right forearm, gold damask brocade jacket cuff, weathered skin, and four chunky ornate occult silver rings on a 100% transparent RGBA background under identical studio daylight. Pose shift: fingers now poised dynamically gripping a vintage wooden comic-artist Hunt-102 crowquill dip pen tipped with glistening wet black India ink, ready to letter a comic panel. Crisp photorealistic detail, identical lighting and scale to Frame 1, zero background, zero neon.
- **Prompt `AM-03c` (Pointing Warning Finger — Keyframe 3, multi-turn from `AM-03a`):**
  > Same exact right forearm, gold damask brocade jacket cuff, weathered skin, and four chunky ornate occult silver rings on a 100% transparent RGBA background under identical studio daylight. Pose shift: hand turned slightly toward the viewer with the index finger raised in a calm, unmistakable dramatic magician's warning gesture ("be very careful what you say"), other fingers curled with chunky silver rings catching crisp studio softbox highlights. Identical lighting and scale to Frame 1, zero background, zero neon.

---

### `AM-04` (`AM-04a`, `AM-04b`, `AM-04c`) — Coiled Emerald Glycon Serpent Strike Sequence (3 Frames)
- **Purpose:** Alan Moore's personal patron snake-god Glycon, rendered in crisp hand-inked emerald comic halftone style breaking across Panels 3 & 6 at 8–10 fps stop-motion cadence!
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Prompt `AM-04a` (Coiled & Poised — Keyframe 1):**
  > Isolated 1980s hand-inked comic-book illustration cutout on a 100% transparent RGBA background, vertical 2:3 framing. The emerald green serpent (Glycon) matching the exact ink linework, scales, crosshatching, and Ben-Day halftone shading of the green snake in the reference image. Pose: tightly coiled in a vertical S-curve, head tucked back poised and watchful with mouth closed, piercing yellow-green slit eye, crisp India-ink black contour outlines and emerald-to-chartreuse offset litho print coloration. Flat crisp printmaker's lighting, zero neon glow, zero background.
- **Prompt `AM-04b` (Rearing Hiss, Fangs Bared — Keyframe 2, multi-turn from `AM-04a`):**
  > Same exact hand-inked emerald green comic-book serpent with identical India-ink line weight, scale texture, and halftone dot shading on a 100% transparent RGBA background. Pose shift: neck reared high and arched left, jaws snapped wide open revealing sharp white fangs and forked crimson tongue mid-hiss, matching the fierce dynamic S-curve silhouette of the reference image. Crisp offset comic print aesthetic, zero neon glow, zero background.
- **Prompt `AM-04c` (Forward Panel-Breaking Lunge — Keyframe 3, multi-turn from `AM-04b`):**
  > Same exact hand-inked emerald green comic-book serpent on a 100% transparent RGBA background. Pose shift: dramatic foreshortened lunge forward and downward to the left as if striking across a comic panel gutter, jaws wide open with crisp graphic black India-ink motion ticks and tiny white ink-splash lines around the fangs, body uncoiling dynamically behind. Identical comic litho ink palette (#2B9E5A emerald, #E8B931 yellow highlights, #111214 India ink), zero neon, zero background.

---

### `AM-05` (`AM-05a`, `AM-05b`, `AM-05c`) — Flaming Antique Tarot Cards Ignition Sequence (3 Frames)
- **Purpose:** Bridges Beat 01's archival *The Magus* card directly into Panels 4 & 7's flaming tarot cascade (`leg2_01_alan_moore.jpg`), igniting across 3 crisp stop-motion frames!
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Prompt `AM-05a` (Unlit Woodcut Tarot Card — Keyframe 1):**
  > Isolated physical tactile cutout on a 100% transparent RGBA background, vertical 2:3 framing. Single antique occult woodcut-printed tarot card inspired by 'I · THE MAGUS' in rich crimson-vermilion (#E23D28), warm ochre gold (#E8B931), and crisp India-ink black (#111214) engravings showing hermetic geometric star and alchemical symbols, printed on slightly deckled heavy archival card stock with rounded vintage corners. Overhead crisp studio daylight, zero fire yet, zero neon glow, zero background.
- **Prompt `AM-05b` (Corners Catching Graphic Comic Flames — Keyframe 2, multi-turn from `AM-05a`):**
  > Isolated physical cutout on a 100% transparent RGBA background, vertical 2:3 framing. Two cascading antique crimson-and-gold woodcut tarot cards matching Keyframe 1, now tilting dynamically with graphic hand-inked vermilion, tangerine, and offset yellow lithograph comic-book flames curling up from the upper card edges with crisp black ink contour lines and Ben-Day halftone shading (matching the fiery tarot style on the left side of the reference image). Tactile printed comic aesthetic, zero photorealistic CGI glow, zero neon, zero background.
- **Prompt `AM-05c` (Full 4-Card Flaming Cascade — Keyframe 3, multi-turn from `AM-05b`):**
  > Isolated physical cutout on a 100% transparent RGBA background, vertical 2:3 framing. Dynamic vertical cascade of four tumbling antique crimson, gold, and black woodcut tarot cards (featuring hexagram, sun/wheel, and robed figure occult woodcuts) engulfed in vibrant overlapping hand-inked orange, gold, vermilion, and rose-magenta comic-book flames sweeping upward across the cards, matching the exact ink craft and fiery energy on the left panels of the reference image. Crisp studio cut-paper/litho aesthetic, zero neon glow, zero background.

---

### `AM-06` — Crosshatched Violet Victorian London Spires Parallax Strip
- **Purpose:** Sweeping *From Hell* / Northampton-Gothic architectural comic-ink horizon strip that smoothly parallaxes horizontally across Panels 8 & 9 (and fills the lower half of Beat 08's architectural breather!).
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Exact NB3 Prompt:**
  > Wide horizontal panoramic comic-book ink illustration cutout on a 100% transparent RGBA background, 16:9 aspect ratio, cleanly silhouette-cut along the top roofline skyline. Detailed Victorian Gothic London and Northampton cathedral spires, steep slate rooftops, brick chimneys, dormer windows, and a perched stone gargoyle drawn in razor-sharp fine black India-ink crosshatching and muted lavender-violet (#5B4B8A) halftone litho ink wash, matching the exact architectural ink style in the bottom-right panels of the reference image. Crisp vintage British graphic-novel print craft, clean flat straight bottom edge, zero sky behind the spires (100% transparent sky), zero neon, zero glow.

---

## P2 — Impact Accents, Tactile Desk Props & Z-Axis Debris

### `AM-07` — Halftone Comic Starburst & Blast Shards Pack
- **Purpose:** Modular pop-art lithograph burst layers for top Panels 1 & 2 and whip-cut impact frames (Beats 03, 05, 13).
- **Reference Image:** Pass `leg2_01_alan_moore.jpg`.
- **Exact NB3 Prompt:**
  > Isolated graphic-design printmaker's cutout on a 100% transparent RGBA background, square 1:1 framing. Explosive jagged 1980s comic-book impact starburst with crisp black India-ink radiating speed-lines, Ben-Day halftone dot gradients in rose-magenta (#D9468F), process cyan (#1FA3D4), and kelly-emerald green (#2B9E5A), plus three tiny hand-inked offset yellow (#E8B931) five-pointed comic stars bursting outward, matching the exact top-panel graphic bursts of the reference image. Sharp die-cut screenprint/offset ink edges, zero neon glow, zero dark background.

---

### `AM-09` — Printmaker's Ink Splatter, Crowquill & Brass Loupe Pack
- **Purpose:** Tactile editorial craft props layered cleanly on Beats 06, 09, 10, 16, and 20 (writer's nib, wet India-ink splash, brass linen-tester loupe, and physical red rubber-stamp ink texture).
- **Exact NB3 Prompt:**
  > Overhead studio copy-stand flat-lay asset sheet of 4 cleanly separated physical comic-artist & printmaker objects on a 100% transparent RGBA background, square 1:1 framing, generous clear padding between each object so each can be cropped cleanly: (top-left) a vintage wooden Hunt-102 steel crowquill dip-pen nib loaded with glossy black India ink; (top-right) a dramatic crisp organic wet black India-ink splatter burst with fine flicked droplets; (bottom-left) a small antique brass folding printer's loupe magnifier seen from directly above with clean clear glass center; (bottom-right) a weathered distressed crimson-vermilion (#E23D28) ink-pad rectangular rubber-stamp border frame (blank center for text compositing). Crisp studio daylight, zero neon, zero drop shadows onto background.

---

### `AM-10` — Shattered Torn Bristol Debris & Paper Vignette Ring
- **Purpose:** Foreground 3D Z-axis ripped cardstock frame & flying paper chunks used for Beat 15's violent `"suddenly declare"` page tear and Beat 22's `53.50–54.00s` seamless Z-dive loop snap back into `00.00s`!
- **Exact NB3 Prompt:**
  > Vertical 9:16 foreground framing cutout on a 100% transparent RGBA background, crisp overhead studio daylight. A dramatic perimeter frame ring of jagged, hand-torn 300gsm off-white Bristol comic-board paper edges curling sharply inward around a completely empty, 100% transparent central opening (occupying 75% of the frame), accented by 6 small floating torn cardstock corner scraps with fragments of black comic panel ink borders and faint cyan/magenta halftone dots suspended in foreground perspective depth as if bursting past a wide-angle camera lens. Tactile fibrous torn paper edges, realistic studio lighting, zero neon, zero glow, completely clear center alpha.

---

## Generation Order Once NB3 Quota Resets (~50 min)

1. **Wave 1 (Core Layout & Hero Title — 3 calls):** `AM-01`, `AM-02`, `AM-08` (all referencing `leg2_01_alan_moore.jpg`). Unlocks full 9-panel Remotion assembly immediately!
2. **Wave 2 (Multi-Turn Puppetry — 9 calls across 3 consistent chains):** `AM-03a→b→c` (Moore's ringed hand), `AM-04a→b→c` (Glycon emerald serpent), `AM-05a→b→c` (flaming tarot cascade).
3. **Wave 3 (Parallax & Impact Polish — 4 calls):** `AM-06` (Victorian spires), `AM-07` (halftone starbursts), `AM-09` (printmaker's desk props), `AM-10` (torn Bristol Z-dive ring).
