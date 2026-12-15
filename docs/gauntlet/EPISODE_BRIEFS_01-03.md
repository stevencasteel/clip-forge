# Episode Briefs #01–#03: Builder Starting Hypotheses

> **Builders only. Never hand this file to the Blind Critic.** These are hypotheses grounded in the measured Round-0 baseline (`renders/qa/gauntlet/round-00/`) and the word timestamps. They aren't orders: if the animatic judge scores your alternative higher, your alternative wins.
>
> All times are **v1 timeline seconds** from `clips/<slug>/words.json`. After you trim dead air, re-time everything.

## The Shared Pattern: Portal, Not Container

Each v1 hero frame is strong, and each already has natural **doors** in it. Use the hero frame as the **thumb-stop and a hub you leave**, not a room you live in:

| Episode | Hero world | Its doors (Z-dive straight through these into full-bleed worlds) | Unifying lens across all worlds |
|---|---|---|---|
| #01 Moore | 9-panel comic proof sheet | the comic panels, the torn-paper porthole, the tarot cards | **Print:** CMYK misregistration, Ben-Day halftone, paper tooth, ink |
| #02 Jung | Backlit lightbox + loupe | the brass loupe, the 35 mm slides (scarab, mandala, watchwork, Alps), the colored filters | **Optics:** lens flare, slide film, wax-pencil marks, projector light |
| #03 Hall | Brass and velvet curio cabinet | the compartments (astrolabe, prism, Sephirot glass, faculties drawer), the glass pane, the shutter | **Museum light:** gallery spot sweeps, brass, beveled glass, velvet black |

**Rule:** dive through a door and **don't come back** to the hub until the punchline or the loop seam (hero world ≤ 3 shots). The lens unifies the worlds, so the set doesn't have to.

---

## #01 Alan Moore: "Magic Is Language" (54 s)

**Measured R0:** dominant world 48%, longest same-world run 18 s, 7 worlds, dead air 4.8 s (gaps 0.64 s @ 7.4, **1.08 s @ 16.3**, 0.64 s @ 19.7, 0.86 s @ 25.2, 0.76 s @ 35.6, 0.78 s @ 44.0), **true peak 0.0 dBTP (clipping)**, 1.6 s of tail after the last word, captions at y≈1522 (under platform UI). Climax 40–52 s is four near-identical framed close-ups on black: the most important line plays over the stillest stretch.

**Keep from v1:** the 9-panel comic plate (it's a great thumb-stop), the flaming tarot cascade, the Glycon serpent puppets (coiled/hiss/lunge), the "MAGIC IS LANGUAGE" banner, and CMYK acetate misregistration as the lens.

**Hook:** the payoff word "magician" doesn't land until **16.00 s**, which is too late. Open on the comic plate with a title-style hook card readable by 1.0 s, e.g. a comic caption box reading **"AT 40, HE DECLARED HIMSELF A MAGICIAN."** The card is a title, so it may paraphrase. The audio stays verbatim ("On my 40th birthday…"). Frame 0 must show Moore's face crisply. v1 opens on a blurred tarot dissolve inside the porthole, so use a clean frame of him from elsewhere in the same footage if needed.

**Clause → world candidates** (each is one 1.8–2.5 s shot; rotate world types):
| Word @ time | World idea |
|---|---|
| 40th @ 0.52 | birthday cake with 40 candles in comic ink; candles blown out = panel dive |
| bore @ 2.96 | yawning party guests (Gilliam cut-outs), slow-motion yawn |
| mundane / midlife @ 5.82 / 6.60 | midlife-crisis clichés (red sports car, comb-over) stamped REJECTED in vermilion |
| terrify @ 10.98 | full-frame Saul Bass color-flip slam: **TERRIFY** |
| mad @ 13.74 | spiral / Ben-Day vortex, camera corkscrew |
| magician @ 16.00 | tarot + Glycon eruption, the hero's flaming cascade, full bleed |
| writer @ 24.82 | typewriter → quill → wand match-cut |
| magic / language @ 29.38 / 32.28 | letters behaving like spells: Enochian letter grid assembling, words with weight |
| careful @ 34.32 | words escaping a mouth as serpents; a hand clamps the jaw (AM-03 hands) |
| suddenly @ 37.60 | snap-zoom slam |
| knowledge @ 42.44 | a closed grimoire, chained |
| wake @ 48.16 | an eye snaps open (macro), alarm-bell impact frame |
| discover / exactly / are @ 49.50 / 50.68 / 52.12 | mirror reveal: Moore's reflection is the magician → hard return to the comic plate = loop seam |

**Climax (44–52 s):** escalate here. Make it the densest, biggest section, not a framed close-up. Moore's footage is 640×360, so don't blow it up clean. Treat it as print (halftone, risograph grain, misregistration) and keep it ≤ ~45% of frame width, except for one designed punch-in on "exactly what you are."

**Audio:** fix the master's true peak (≤ −1 dBTP) and trim the 1.08 s gap at 16.3 s. That gap is the "magician" payoff, so it's better spent as a 0.25 s beat into the eruption.

**Rights note:** *The Mindscape of Alan Moore* (2005) is a copyrighted documentary. Record it in `clip.json` and keep the treatment heavily transformative.

---

## #02 Carl Jung: "I Don't Believe. I Know." (60 s)

**Measured R0:** dominant world 63%, longest same-world run 30 s, 4 worlds, **dead air 9.3 s** (0.94 @ 10.2, 0.96 @ 12.3, **2.22 @ 18.9**, 0.80 @ 28.7, 0.82 @ 34.5, 0.92 @ 42.2, 0.54 @ 48.2, 0.96 @ 53.6, 1.12 @ 55.5), 2.8 s of freezes. The opening line ("When the psyche is not under that obligation…") is abstract. Captions sit at y≈1388–1628 with unspoken words at 42% opacity: grey on white, and under the UI.

**Keep from v1:** the lightbox + loupe + wax-pencil crop marks (a forensic, evidence-table look that suits "I know"), the ruby/cobalt filters as TIME / SPACE, and the wax-pencil circling and striking of "BELIEF".

**Hook, decided by A/B animatic on the hook score:**
- **A, question cold open (whole-sentence reorder):** open on the interviewer's question (John Freeman, **35.30 s**: "Do you yourself believe that death is probably the end, or do you believe that…") → Jung's full answer (~41–59.6 s) → the psyche-beyond-time passage (0–34.1 s) as the closing "why". It ends on "…existence beyond time and space.", which loops straight back into "Do you yourself believe that death is probably the end?", a natural loop seam. Log the reorder in `edit-decisions.md`.
- **B, natural order + hook card:** keep the source order, trim it, and put a title card on screen by 1.0 s: **"Jung was asked: is death the end?"**

Never splice "I don't believe" onto "I know" as if they were one sentence. On-screen quote cards must be verbatim: "I DON'T BELIEVE." (48.08) … "I KNOW IT." (57.14) … "I DON'T NEED TO BELIEVE IT." (58.84). The episode title can stay as a title.

**Clause → world candidates:**
| Word @ time | World idea |
|---|---|
| psyche @ 0.52 / 16.40 | ψυχή = butterfly/soul: a pinned specimen that tears free of its pin and flies |
| obligation @ 4.20 | clockwork and ruler cage closing around a silhouette |
| time / space @ 8.88 / 9.34 | ruby TIME + cobalt SPACE filters, full bleed, color-polarity flips |
| laws @ 18.52 | clock hands spin free; gravity fails (objects lift) |
| continuation / life @ 23.22 / 28.28 | film reel that keeps running past its end leader |
| beyond time and space @ 31.74–34.14 | dive through the loupe into the Alps / cosmos slide, full bleed |
| death / end @ 37.48 / 38.92 | memento mori still life, macro, candle snuffed |
| belief @ 44.12 | wax pencil circles and strikes BELIEF (v1, keep) |
| reason / hypothesis @ 49.52 / 52.82 | scientist's notebook / scale weighing evidence |
| know @ 54.90 / 57.14 | **punchline:** back on the lightbox, the hero world earns its return here; one-word slam "KNOW" |

**Dead air:** the 2.22 s gap at 18.9 s is the biggest single defect, so trim it. The pauses at 53.6 s and 55.5 s are Jung's own dramatic beats before "I know it". They're candidate **exceptions** only if each lands on a full-screen reveal.

**Footage:** BBC *Face to Face* (1959), 640×360. It's not public domain, so record it and transform it heavily. Keep it small and slide-mounted, or grade it as projected film. Don't stretch it full-bleed.

---

## #03 Manly P. Hall: "Not the Mind" (60.7 s)

**Measured R0:** dominant world 84%, longest same-world run 42 s, 3 worlds, dead air 6.7 s (**1.14 @ 3.1, directly after the hook line**, 1.06 @ 13.1, 0.98 @ 17.7, 1.20 @ 23.1, 0.90 @ 29.1, 0.82 @ 39.2, 0.56 @ 48.9), 4.5 s of freezes. Captions are 35 px serif at 82% opacity at y≈1650, illegible at phone scale and under the UI: **the single biggest fix**. The portrait is cropped at the frame edge around 18 s.

**Keep from v1:** the cabinet as the thumb-stop, the **DEFINE → DEFILE** dip-pen card (excellent), the Sephirot stained glass lighting up, and the TERRIFIES slam.

**Structure gift:** the anaphora *"what we call X is not the X"* repeats four times: thinker (15.62 / 17.24), Reason (19.76 / 21.12), God concept (25.60 / 28.16), plus the opening "mind / Mind" (0.22 / 2.78). **Rhyme the camera move and composition on each repetition, and change everything else** (world, palette, medium). It's a built-in 2-second metronome.

**Clause → world candidates:**
| Word @ time | World idea |
|---|---|
| mind / Mind @ 0.22 / 2.78 | cabinet hero (thumb-stop) → the 1.14 s pause becomes a 0.25 s dive into the first compartment |
| source @ 6.36 | a spring / well: source of a river, macro water |
| aggregate / faculties @ 9.50 / 10.90 | the faculties drawer (v1 asset) as a full-bleed anatomical cabinet of parts |
| thinker / Thinker @ 15.62 / 17.24 | bronze seated thinker, rim-lit; then the capitalized version towering |
| reason / Reason @ 19.76 / 21.12 | letterpress lower-case r → a giant capital **R** lead block slam |
| God concept @ 25.60 / 28.16 | stained glass / Sephirot (v1 asset) igniting, full bleed |
| define / defile @ 31.96 / 34.44 | v1 dip-pen card, keep |
| beyond us @ 38.24 | scale jump: the cabinet shrinks to a speck in the cosmos (astrolabe → orrery) |
| terrifies @ 44.88 | TERRIFIES slam (v1), harder |
| knees @ 48.30 | kneeling figures silhouetted against a light flood |
| conceal / radiance @ 51.72 / 53.24 | shutters (v1 asset) closing against blinding light |
| endure @ 60.06 | whiteout → the cabinet doors swing shut = loop seam into frame 0 |

**Climax (43–60 s):** the radiance must **physically overpower the frame** (bloom, light rays, whiteout). Demote v1's dragon folio, a static 8 s illustration, to at most a 2 s insert.

**The speaker:** this source is audio over static slides, so there's no usable footage. v1's portrait sheet (`NB3-03-02`) is **AI-generated but styled as a genuine archival photograph**. Replace it with real archival photographs of Hall (record provenance and license), or restyle the generated likeness unmistakably (engraving, collage, paint) and never label it "archival".

**Captions:** move them into the safe zone (y 220–1440) and render them large (≥ 64 px) with high contrast. The museum-plaque style can stay; the size and position can't.
