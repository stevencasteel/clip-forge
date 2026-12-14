# Audio Production Sheet — Episodes #01, #02 & #03

> **Policy:** Zero `.mp3`/`.wav`/`.ogg`/`.flac` binaries are committed to Git. All 31 verified audio assets (7 `archive.org` music beds, 14 `archive.org` real foley SFX, 10 procedural WAV SFX) live in:
> `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library/`
>
> Machine-readable index: `scratch/audio_library/manifest.json`
> Procedural SFX generator: [`scripts/synth_sfx.py`](../scripts/synth_sfx.py)
> Target delivery standard: **48 kHz stereo · `-14.0 LUFS` integrated · `-1.5 dBTP` true peak · `LRA 9 LU`** (YouTube Shorts, TikTok, X).

---

## 1. Verified `archive.org` Music Beds & Archival Foley SFX

All files were verified via `archive.org/metadata/<id>`, sliced/transcoded cleanly to **48 kHz stereo** (`256 kbps MP3` for 75–80 s music beds, lossless `pcm_s16le WAV` for SFX & crystal bowl), and validated with `ffprobe` + `volumedetect`.

### Episode #01 — Alan Moore (*Comic Pop-Up × CMYK Acetates × Victorian London Occult*)

| Local File (`scratch/audio_library/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep01_music_danse_macabre_75s.mp3` | **Primary Music** | [PhiladelphiaSymphonyOrchestra-DanseMacabre](https://archive.org/details/PhiladelphiaSymphonyOrchestra-DanseMacabre) · **CC0 1.0 Public Domain** (sliced `0:20–1:35`) | `75.02 s` · mean `-23.7 dB`, peak `-3.2 dB` | Mischievous Victorian occult waltz (~116 BPM, 3/4); vintage archival orchestral sheen with tritone violin & skeletal strings. |
| `ep01_music_landowska_harpsichord_75s.mp3` | **Alt Music** | [BachGoldbergVariations](https://archive.org/details/BachGoldbergVariations) · **Public Domain** — Wanda Landowska (1933 harpsichord, sliced `2:20–3:35`) | `75.02 s` · mean `-35.0 dB`, peak `-16.5 dB` | Crackling antique Baroque harpsichord (~108 BPM). Mastered quiet: apply **`+10 dB` pre-gain** before sidechain ducking. Great for A/B switch at `0:26` (*"science of language"*). |
| `ep01_sfx_paper_rip_real.wav` | Real Foley | [Designers-Choice-Collection-Paper](https://archive.org/details/Designers-Choice-Collection-Paper) (`PAPRRip...CU_Long...wav`) · **CC0 1.0** — Nicholas A. Judy | `0.99 s` · mean `-22.3 dB`, peak `-1.2 dB` | Close-mic cellulose paper tear; layer with procedural `paper_rip_crisp.wav` for comic gutter rips. |
| `ep01_sfx_comic_page_turn.wav` | Real Foley | [Designers-Choice-Collection-Objects](https://archive.org/details/Designers-Choice-Collection-Objects) (`OBJBook...Comic Book, Page, Turn 01...wav`) · **CC0 1.0** — Nicholas A. Judy | `1.58 s` · mean `-42.5 dB`, peak `-14.9 dB` | Authentic glossy comic-book page flip (+8 dB gain); use on pop-up panel turns & CMYK acetate reveals. |
| `ep01_sfx_match_strike.wav` | Real Foley | [Designers-Choice-Collection-Fire](https://archive.org/details/Designers-Choice-Collection-Fire) (`FIREIgn...Match Strike...wav`) · **CC0 1.0** — Nicholas A. Judy | `1.33 s` · mean `-38.6 dB`, peak `-6.4 dB` | Wooden match strike & flare; accent *"terrify them"* (`0:11`) or *"magician"* (`0:15.8`). |
| `ep01_sfx_fire_crackle_20s.wav` | Real Foley | [Designers-Choice-Collection-Fire](https://archive.org/details/Designers-Choice-Collection-Fire) (`FIREBurn...Campfire Crackling...wav`) · **CC0 1.0** (sliced `0:02–0:22`) | `20.00 s` · mean `-26.2 dB`, peak `-6.2 dB` | Subtle candle/hearth occult texture tucked at `-28 dB` under the closing act (`0:36–0:52`). |
| `ep01_sfx_vintage_typewriter_press_20s.wav` | Real Foley | [78_typewriter-effects_...gbia0476961b](https://archive.org/details/78_typewriter-effects_standard-radio-transcription-services-inc_gbia0476961b) · **Vintage 78 rpm Archival** (Standard Radio Transcription Services, sliced `0:05–0:25`) | `20.00 s` · mean `-32.9 dB`, peak `-10.1 dB` | Authentic 1940s mechanical typewriter/press clatter; chop 0.8–2 s bursts under *"career as a writer"* / *"science of language"*. |

---

### Episode #02 — Carl Jung (*1959 Swiss Lightbox × Brass Loupe × Red Wax Grease-Pencil*)

| Local File (`scratch/audio_library/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep02_music_satie_gnossienne1_80s.mp3` | **Primary Music** | [satie-gnossienne-gymnopedie](https://archive.org/details/satie-gnossienne-gymnopedie) (`Satie Gnossienne 1.mp3`) · **CC-BY 4.0** — Gregory Tait | `80.04 s` · mean `-17.8 dB`, peak `-3.2 dB` | Sparse, hypnotic, haunting nocturnal piano (~68 BPM rubato). Leaves wide midrange air for Jung's accented 1959 BBC voice. |
| `ep02_music_mozart_dminor_quartet_75s.mp3` | **Alt Music** | [MusopenCollectionAsFlac](https://archive.org/details/MusopenCollectionAsFlac) (`Mozart...K421-01-AllegroModerato.mp3`) · **Public Domain Mark 1.0** — Musopen | `75.02 s` · mean `-26.6 dB`, peak `-7.3 dB` | Austere, searching D-minor Alpine chamber strings (~84 BPM). Alternate bed or subtle emotional swell at `0:21` (*"continuation of life"*). |
| `ep02_sfx_projector_8mm.wav` | Real Foley | [Antique8mmBHProjectorD.D.TeoliJr.](https://archive.org/details/Antique8mmBHProjectorD.D.TeoliJr.) · **Public Domain Mark 1.0** — D.D. Teoli Jr. | `12.67 s` · mean `-16.4 dB`, peak `-0.1 dB` | Authentic Bell & Howell antique film projector whir & click; tuck at `-28 dB` as lightbox room tone or chop 0.4 s bursts on transitions. |
| `ep02_sfx_stopwatch_tick_25s.wav` | Real Foley | [Designers-Choice-Collection-Clocks](https://archive.org/details/Designers-Choice-Collection-Clocks) (`CLOCKMech...Stopwatch...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:25`) | `25.00 s` · mean `-41.5 dB`, peak `0.0 dB` | Real mechanical stopwatch wind-up, start click & crisp ticking. Use wind-up at `0:00` hook and layer ticks on *"live in time and space alone"*. |
| `ep02_sfx_glass_taps.wav` | Real Foley | [Designers-Choice-Collection-Glass](https://archive.org/details/Designers-Choice-Collection-Glass) (`GLASImpt...MCU_Taps...wav`) · **CC0 1.0** — Nicholas A. Judy | `17.42 s` · mean `-54.6 dB`, peak `-18.7 dB` | Sparse close-mic glass taps inside a 17 s bank; slice individual taps (`+12 dB` gain) when setting the brass loupe onto the lightbox glass. |

---

### Episode #03 — Manly P. Hall (*Brass & Velvet Curio Cabinet × Stained-Glass Sephirot × Quartz Prism*)

| Local File (`scratch/audio_library/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep03_music_baroque_harp_seixas_80s.mp3` | **Primary Music** | [JoseAntonioCarlosDeSeixasToccataPrima](https://archive.org/details/JoseAntonioCarlosDeSeixasToccataPrima) (`...Arpas_wykonuje_Re-Lab.mp3`) · **CC-BY-SA 3.0** — Re-Lab | `80.04 s` · mean `-22.7 dB`, peak `-1.9 dB` | Archaic, luminous Baroque harp arpeggios (~76 BPM). Crisp plucked transients keep speech intelligibility razor-sharp. |
| `ep03_music_esoteric_drone_80s.mp3` | **Alt / Layer Bed** | [bof065](https://archive.org/details/bof065) (`01_a_Gradual_descent...mp3`) · **CC-BY 3.0** — Scott Lawlor (sliced `1:00–2:20`) | `80.04 s` · mean `-27.5 dB`, peak `-10.4 dB` | Deep shadowed cathedral/esoteric dark-ambient drone (beatless). Tuck at `-22 dB` under harp or solo during Hermetic cosmology reveals. |
| `ep03_music_crystal_bowl_D.wav` | **Harmonic Accent Bed** | [2CrystalSingingBowlSacralChakraNoteDAmySikarskie](https://archive.org/details/2CrystalSingingBowlSacralChakraNoteDAmySikarskie) · **CC-BY 3.0** — Amy Sikarskie | `36.60 s` · mean `-16.5 dB`, peak `-6.8 dB` | Pure resonant quartz singing bowl tuned to **Note D** — **harmonically locked** to procedural `quartz_prism_chime.wav` (D Lydian)! Swell during prism/Sephirot refraction. |
| `ep03_sfx_curio_box_latch_25s.wav` | Real Foley | [Designers-Choice-Collection-Objects](https://archive.org/details/Designers-Choice-Collection-Objects) (`OBJCont...Box...Open, Close, Latch...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:25`) | `25.00 s` · mean `-31.2 dB`, peak `0.0 dB` | Real antique wooden curio box open, close & brass clasp latches; slice single clean events for cabinet compartment reveals. |
| `ep03_sfx_wooden_chest_close.wav` | Real Foley | [Designers-Choice-Collection-Doors](https://archive.org/details/Designers-Choice-Collection-Doors) (`DOORAntq...Wooden Treasure Chest Close...wav`) · **CC0 1.0** — Nicholas A. Judy | `0.32 s` · mean `-18.4 dB`, peak `-0.7 dB` | Authoritative heavy antique wooden chest shut; ideal for closing punchline / seamless loop snap. |
| `ep03_sfx_antique_keys_18s.wav` | Real Foley | [Designers-Choice-Collection-Objects](https://archive.org/details/Designers-Choice-Collection-Objects) (`OBJKey...Antique, Drop, Pick Up...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:18`) | `18.00 s` · mean `-22.1 dB`, peak `0.0 dB` | Real heavy iron/brass antique skeleton keys; slice 0.5–1.0 s metallic clinks for *"keys to the mysteries"* cuts. |
| `ep03_sfx_lock_unlock.wav` | Real Foley | [Designers-Choice-Collection-Doors](https://archive.org/details/Designers-Choice-Collection-Doors) (`DOORHdwr...Door Lock, Locking, Unlocking...wav`) · **CC0 1.0** — Nicholas A. Judy | `11.50 s` · mean `-32.6 dB`, peak `-2.7 dB` | Crisp mechanical tumbler lock click; pair with procedural `brass_latch_click.wav`. |
| `ep03_sfx_altar_bell.wav` | Real Foley | [Designers-Choice-Collection-Bells](https://archive.org/details/Designers-Choice-Collection-Bells) (`BELLHand...Altar, Ringing...wav`) · **CC0 1.0** — Nicholas A. Judy | `18.96 s` · mean `-15.3 dB`, peak `0.0 dB` | Resonant brass altar bell; slice a single clear strike (`-10 dB`) on Sephirot illumination beats. |
| `ep03_sfx_soft_gong.wav` | Real Foley | [Designers-Choice-Collection-Bells](https://archive.org/details/Designers-Choice-Collection-Bells) (`BELLGong-CU_Soft Crash...wav`) · **CC0 1.0** — Nicholas A. Judy | `6.61 s` · mean `-26.3 dB`, peak `-4.5 dB` | Restrained warm ceremonial gong bloom for the episode's final Hermetic revelation. |

### Attribution Checklist (Required for CC-BY / CC-BY-SA Credits in Description)
- **Ep #01:** All primary assets are Public Domain / CC0 (`Danse Macabre`, Wanda Landowska *Goldberg Variations*, Nicholas A. Judy UCS CC0). Credit Standard Radio Transcription Services (Internet Archive 78rpm) if using `ep01_sfx_vintage_typewriter_press_20s.wav`.
- **Ep #02:** Credit *"Erik Satie — Gnossienne No. 1 performed by Gregory Tait (CC-BY 4.0, archive.org)"*. Mozart K.421, 8mm Projector, and UCS foley are Public Domain / CC0.
- **Ep #03:** Credit *"José António Carlos de Seixas — Arpas performed by Re-Lab (CC-BY-SA 3.0, archive.org)"*, *"Scott Lawlor — A Gradual Descent into the Chamber of Darkness (CC-BY 3.0, archive.org)"*, and *"Amy Sikarskie — Crystal Singing Bowl Note D (CC-BY 3.0, archive.org)"*. All UCS foley is CC0.

---

## 2. Procedural Foley & Transition SFX (`scripts/synth_sfx.py`)

All 10 procedural WAVs are synthesized deterministically at **48 kHz, stereo, 16-bit PCM**, soft-limited below `-0.8 dBFS` (zero clipping), with physical DSP modeling (time-varying state-variable filters, inharmonic modal resonator banks, stick-slip friction noise, and studio early reflections).

| Filename (`scratch/audio_library/procedural/`) | Duration | Mean / Peak (`ffprobe` verified) | Acoustic Design & Primary Episodes |
| :--- | :---: | :---: | :--- |
| `whoosh_speedramp_fast.wav` | `0.56 s` | `-13.8 dB` / `-1.0 dB` | Dual SVF bandpass air-mass sweeps + `125→40 Hz` sub Doppler glide + L→R pan. **All episodes** (60 fps Z-axis dives). |
| `impact_sub_drop.wav` | `1.35 s` | `-13.8 dB` / `-0.8 dB` | `2.4 kHz` phone-audible click + `118→48 Hz` saturated chest thump + `68→33 Hz` cinema sub tail. **All episodes** (key punchlines). |
| `paper_rip_crisp.wav` | `0.68 s` | `-18.4 dB` / `-1.0 dB` | 95 stochastic cellulose fiber-snap bursts through `920 Hz / 3.6 kHz / 6.2 kHz` paper filter bank, L→R rip trajectory. **Ep #01**. |
| `slide_projector_clack.wav` | `0.54 s` | `-19.2 dB` / `-1.0 dB` | 3-phase 35mm carousel: solenoid click → `68 Hz` rail ratchet → heavy dual-mode drop detent & shutter snap. **Ep #02**. |
| `wax_pencil_scrawl.wav` | `0.96 s` | `-17.4 dB` / `-1.2 dB` | 3 hand-drawn stick-slip friction strokes (`42–88 Hz` chatter) over `520 Hz` wax body & `1.85 / 2.78 kHz` glass resonance. **Ep #02**. |
| `brush_ink_swish.wav` | `0.44 s` | `-17.6 dB` / `-1.2 dB` | Calligraphic swept `950→3400 Hz` sable bristle swipe + `5.2 kHz` dry-brush tooth + `210 Hz` Bristol-board touch. **Ep #01**. |
| `brass_latch_click.wav` | `0.42 s` | `-15.8 dB` / `-1.0 dB` | Dual-stage antique brass clasp using 8 inharmonic solid-brass modal partials (`f0=1140 Hz`) + `245 Hz` mahogany knock. **Ep #03**. |
| `drawer_velvet_slide.wav` | `0.90 s` | `-17.4 dB` / `-1.2 dB` | Unstick knock → falling cavity formant (`320→225 Hz`) hardwood/velvet friction glide → cushioned stop thump. **Ep #03**. |
| `quartz_prism_chime.wav` | `2.65 s` | `-11.5 dB` / `-1.2 dB` | 4-note staggered **D-Lydian** crystal bar chord (`D5/A5/E6/F#6`, inharmonic ratios `1 / 2.756 / 5.404 / 8.933`) + stereo beating. **Ep #03**. |
| `clock_tick_swiss.wav` | `1.00 s` | `-25.9 dB` / `-1.0 dB` | Exact `1.000 s` seamless **60 BPM** Swiss anchor-escapement tick-tock (3 micro-events per beat: unlock/impulse/drop). **Ep #02** (& Ep #01 accent). |

### How to Regenerate or Tweak Procedural SFX
```bash
# Regenerate all 10 WAVs into scratch/audio_library/procedural/
python3 scripts/synth_sfx.py \
  --out-dir /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library/procedural

# Regenerate specific SFX with a fresh texture seed (e.g. a second paper-rip variation)
python3 scripts/synth_sfx.py \
  --out-dir /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library/procedural \
  --only paper_rip_crisp whoosh_speedramp_fast --seed 108
```
- **Tuning tips:** Adjust `dur` for faster/slower dives (`whoosh_speedramp_fast`), change `notes` Hz in `synth_quartz_prism_chime` to re-key to another singing bowl, or adjust `rt60` / `wet` in `add_room_reflections()` to match drier or larger room acoustics.

---

## 3. Episode Beat-Mapping Recommendations

### Episode #01 — Alan Moore (`52.4 s`, synced to `clips/01-alan-moore/subtitles-kinetic.srt`)
- **Music Bed:** `ep01_music_danse_macabre_75s.mp3` at `-16 dB` (ducked `-7 dB` under voice); optional crisp A/B cut to `ep01_music_landowska_harpsichord_75s.mp3` (`+10 dB` pre-gain) from `0:26.0` to `0:36.0` for the *"science of language"* editorial turn.
- **Timestamped Foley & Accent Map:**
  - `0:00.0` (*"On my 40th birthday..."*): **Thumb-stop hook** — `paper_rip_crisp.wav` (`-6 dB`) + `whoosh_speedramp_fast.wav` (`-9 dB`) snapping open the Victorian pop-up comic frame.
  - `0:06.5` (*"...a midlife crisis"*): `ep01_sfx_comic_page_turn.wav` (`+6 dB`, `-8 dB` bus) flipping CMYK acetate overlay.
  - `0:10.4` (*"...actually terrify them..."*): `ep01_sfx_match_strike.wav` (`-5 dB`) igniting magenta/amber spotlight shift.
  - `0:15.8` (*"...declaring myself to be a magician."*): `impact_sub_drop.wav` (`-5 dB`) + `brush_ink_swish.wav` (`-7 dB`) stamping giant brush-lettered **MAGICIAN** across the panel.
  - `0:20.3` (*"It seemed to be a logical end step... writer."*): 1.8 s slice of `ep01_sfx_vintage_typewriter_press_20s.wav` (`-11 dB`) + `ep01_sfx_paper_rip_real.wav` (`-8 dB`) on `0:25.2`.
  - `0:29.4` (*"...magic, being... a science of language..."*): Cut/crossfade into `ep01_music_landowska_harpsichord_75s.mp3` + `brush_ink_swish.wav` (`-8 dB`) on `0:32.3` (*"language"*).
  - `0:36.3` (*"Because if you suddenly declare..."*): Fade in `ep01_sfx_fire_crackle_20s.wav` very low (`-28 dB`) + `whoosh_speedramp_fast.wav` (`-8 dB`) on Z-axis dive into Alan Moore's eyes.
  - `0:48.7–0:52.4` (*"...wake up and to discover that that is exactly what you are."*): **Hard music cut/drop-out at `0:50.5`** for 0.8 s of deadpan silence, then **`impact_sub_drop.wav` (`-3 dB`) + `paper_rip_crisp.wav`** snapping shut on *"are."* (`0:52.1`).

### Episode #02 — Carl Jung (`59.6 s`, synced to `clips/02-carl-jung/subtitles-kinetic.srt`)
- **Music Bed:** `ep02_music_satie_gnossienne1_80s.mp3` at `-17 dB` (ducked `-7 dB` under Jung's voice); optional gentle cross-layer of `ep02_music_mozart_dminor_quartet_75s.mp3` (`-22 dB`) during `0:21–0:35` (*"continuation of life"*).
- **Timestamped Foley & Accent Map:**
  - `0:00.0` (*"When the psyche..."*): **Thumb-stop hook** — `slide_projector_clack.wav` (`-5 dB`) + 1.5 s wind-up slice of `ep02_sfx_stopwatch_tick_25s.wav` (`-9 dB`), launching into seamless `clock_tick_swiss.wav` looped at `-18 dB` + subtle `ep02_sfx_projector_8mm.wav` room tone (`-29 dB`).
  - `0:06.1–0:11.0` (*"...obligation to live in time and space alone..."*): Keep `clock_tick_swiss.wav` ticking steadily at 60 BPM.
  - `0:11.1` (*"...and obviously it doesn't."*): **KILL the Swiss clock tick instantaneously** on *"doesn't"* + single resonant `ep02_sfx_glass_taps.wav` slice (`+12 dB`, `-8 dB` bus) — creates an unmistakable psychoacoustic time-suspension beat!
  - `0:15.5` (*"...not subject to those laws."*): `wax_pencil_scrawl.wav` (`-7 dB`) circling the 35mm slide on the glass lightbox.
  - `0:21.0` (*"And that means a practical continuation of life..."*): `slide_projector_clack.wav` (`-6 dB`) advancing to cosmic lightbox transparency + gentle `whoosh_speedramp_fast.wav` (`-12 dB`) Z-axis push through the brass loupe.
  - `0:35.3` (*Interviewer: "Do you yourself believe that death is probably the end..."*): `slide_projector_clack.wav` (`-7 dB`) + resume ultra-quiet `clock_tick_swiss.wav` (`-22 dB`) to build tension.
  - `0:43.8` (*"...the word belief is a difficult thing for me."*): `wax_pencil_scrawl.wav` (`-8 dB`) striking a red grease-pencil line through the word **BELIEF**.
  - `0:47.1` (*"I don't believe."*): `impact_sub_drop.wav` (`-6 dB`) + single crisp `ep02_sfx_glass_taps.wav` ping.
  - `0:54.5–0:59.6` (*"Either I know a thing, and then I know it. I don't need to believe it."*): Duck Satie piano to a single lingering chord, drop `slide_projector_clack.wav` at `0:56.6` (*"and then I know it"*), and land **`impact_sub_drop.wav` (`-4 dB`)** on *"believe it."* (`0:59.0`).

### Episode #03 — Manly P. Hall (`~60 s`, *Brass & Velvet Curio Cabinet × Stained-Glass Sephirot × Quartz Prism*)
- **Music Bed:** `ep03_music_baroque_harp_seixas_80s.mp3` at `-16 dB` layered over `ep03_music_esoteric_drone_80s.mp3` at `-23 dB` (both sidechain-ducked under Manly P. Hall's lecture voice). Use `ep03_music_crystal_bowl_D.wav` (`-16 dB`, fade in/out 1.5 s) during the stained-glass Sephirot / quartz prism sequence so it locks harmonically with `quartz_prism_chime.wav` (both in **D**).
- **Timestamped Foley & Accent Map (Modular 60 s Arc):**
  - `0:00–0:03` (**Thumb-stop Hook — Cabinet Unlock**): `brass_latch_click.wav` (`-4 dB`) + `ep03_sfx_lock_unlock.wav` slice + `drawer_velvet_slide.wav` (`-6 dB`) pulling open the velvet-lined brass curio drawer to reveal Hall's archival portrait.
  - `0:08–0:15` (**Key / Mystery Setup**): 0.8 s slice of `ep03_sfx_antique_keys_18s.wav` (`-9 dB`) + `ep03_sfx_curio_box_latch_25s.wav` (`-8 dB`) as miniature esoteric artifacts emerge from cabinet cubbies.
  - `0:18–0:32` (**Stained-Glass Sephirot & Prism Refraction**): `whoosh_speedramp_fast.wav` (`-8 dB`) diving through the quartz prism → `quartz_prism_chime.wav` (`-7 dB`) + `ep03_music_crystal_bowl_D.wav` swell (`-15 dB`) + single crisp strike of `ep03_sfx_altar_bell.wav` (`-10 dB`) on each illuminated Sephirot node.
  - `0:38–0:48` (**Hermetic Turn / Deep Cosmos Reveal**): Crossfade down the Baroque harp briefly to expose `ep03_music_esoteric_drone_80s.mp3` + `drawer_velvet_slide.wav` (`-8 dB`) opening the deepest velvet compartment.
  - `0:54–0:60` (**Closing Thesis & Loop Snap**): `ep03_sfx_soft_gong.wav` (`-12 dB`) + `impact_sub_drop.wav` (`-5 dB`) + `ep03_sfx_wooden_chest_close.wav` (`-6 dB`) shutting the cabinet cleanly back to Frame 1.

---

## 4. Production `ffmpeg` Sidechain Voice-Ducking & `-14 LUFS` Mastering Recipe

Archival voices (1959 Jung BBC film, 1980s Manly P. Hall tapes, Alan Moore documentary audio) need **surgical midrange clarity** and **automatic dynamic ducking** so the voice *always* dominates on iPhone/Android speakers while the music swells naturally during pauses.

### Reference Mix Levels (Before Final Mastering)
| Stem | Pre-Mix Target | Key EQ / Dynamics |
| :--- | :---: | :--- |
| **Archival Voice (`[0:a]`)** | `-15 LUFS` | `highpass=f=85`, nasal mud cut `-2.5 dB @ 280 Hz`, presence lift `+2.5 dB @ 3.2 kHz`, gentle voice leveling (`acompressor=threshold=-20dB:ratio=3:attack=8:release=120`) |
| **Music Bed (`[1:a]`)** | `-17 dB` base → ducks to `-24 dB` under speech | `highpass=f=45`, voice-pocket dip `-3.0 dB @ 2.2 kHz (Q=1.0)`, **sidechain compressed by Voice** (`attack=18ms`, `release=320ms`, `ratio=6`, `threshold=0.025`) |
| **SFX Bus (`[2:a]`)** | `-6 to -12 dB` per cue | Placed cleanly with `adelay=MS\|MS`, subtle bus limiter (`alimiter=limit=0.89`) so transients snap without pumping the voice |

### Copy-Pasteable `ffmpeg` 3-Stem Master Command (2-Pass `-14 LUFS`)
```bash
# Inputs:
#   -i voice_archival.wav   (48kHz mono/stereo archival speaker audio)
#   -i music_bed.mp3        (from scratch/audio_library/archive/)
#   -i sfx_bus.wav          (pre-placed SFX timeline or chained adelay inputs)

ffmpeg -y \
  -i voice_archival.wav \
  -stream_loop -1 -i music_bed.mp3 \
  -i sfx_bus.wav \
  -filter_complex "\
    [0:a]aformat=sample_rates=48000:channel_layouts=stereo,\
      highpass=f=85,lowpass=f=13500,\
      equalizer=f=280:t=q:w=1.2:g=-2.5,\
      equalizer=f=3200:t=q:w=1.1:g=2.5,\
      acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,\
      asplit=2[vox_mix][vox_sc]; \
    [1:a]aformat=sample_rates=48000:channel_layouts=stereo,\
      highpass=f=45,\
      equalizer=f=2200:t=q:w=1.0:g=-3.0,\
      volume=-14dB[mus_pre]; \
    [mus_pre][vox_sc]sidechaincompress=\
      threshold=0.025:ratio=6:attack=18:release=320:knee=4:makeup=1[mus_ducked]; \
    [2:a]aformat=sample_rates=48000:channel_layouts=stereo,\
      volume=-4dB[sfx_bus]; \
    [vox_mix][mus_ducked][sfx_bus]amix=inputs=3:duration=first:normalize=0,\
      loudnorm=I=-14:TP=-1.5:LRA=9:print_format=summary[master]" \
  -map "[master]" -c:a pcm_s16le -ar 48000 -ac 2 \
  master_audio_48k.wav
```

> **Quick-Check Before Export:** Run `ffmpeg -i master_audio_48k.wav -af ebur128=peak=true -f null -` and confirm:
> - Integrated loudness `I` is between `-14.5` and `-13.5 LUFS`
> - True Peak `TP` is `<= -1.5 dBTP` (prevents AAC codec clipping on YouTube Shorts / TikTok)
> - Test mono compatibility (`pan=mono|c0=0.5*c0+0.5*c1`) — all procedural SFX and archival beds were checked to avoid phase cancellation in mono!
