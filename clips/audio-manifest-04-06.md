# Audio Production Sheet — Episodes #04, #05 & #06

> **Policy:** Zero `.mp3`/`.wav`/`.ogg`/`.flac` binaries are committed to Git. All **29 verified audio assets** (7 `archive.org` music beds, 11 `archive.org` real foley SFX, 11 physical-DSP procedural WAV SFX) live in:
> `/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library_04_06/`
>
> Machine-readable index: `scratch/audio_library_04_06/manifest.json`
> Procedural SFX generator: [`scripts/synth_sfx_04_06.py`](../scripts/synth_sfx_04_06.py) (also pairs with shared risers/impacts from [`scripts/synth_sfx.py`](../scripts/synth_sfx.py): `whoosh_speedramp_fast.wav`, `impact_sub_drop.wav`)
> Target delivery standard: **48 kHz stereo · `-14.0 LUFS` integrated · `-1.5 dBTP` true peak · `LRA 9 LU`** (YouTube Shorts, TikTok, X).

---

## 1. Verified `archive.org` Music Beds & Archival Foley SFX

All 18 archival assets were verified via `archive.org/metadata/<id>` (strictly commercial-safe **CC0 1.0**, **Public Domain**, **CC-BY**, or **CC-BY-SA** — zero NC/ND licenses), cleanly sliced and transcoded to **48 kHz stereo** (`256 kbps MP3` with smooth fade-in/out for 75–80 s music beds; lossless `pcm_s16le WAV` for all real foley SFX), and validated with `ffprobe` + `volumedetect`.

### Episode #04 — Alan Watts (*Sunlit Shoji Doors × Liquid Turquoise Water Caustics × Woodblock Waves × Wet Sumi Ink*)

| Local File (`scratch/audio_library_04_06/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep04_music_koto_improv_75s.mp3` | **Primary Music** | [KotoScaleImprov](https://archive.org/details/KotoScaleImprov) (`kotoscaleimprov.mp3`) · **CC-BY 3.0** — David Hollowell (sliced `0:15–1:30`) | `75.02 s` · mean `-23.8 dB`, peak `-6.2 dB` | Meditative plucked pentatonic Japanese koto (~66 BPM rubato). Spacious midrange leaves Watts's crisp 1959 KQED voice completely clear. |
| `ep04_music_debussy_arabesque_80s.mp3` | **Alt Music** | [ArabesquesNos.12](https://archive.org/details/ArabesquesNos.12) (`DebussyArabesque12.mp3`) · **Public Domain** — Debussy, restoration by Bob Varney (sliced `0:05–1:25`) | `80.04 s` · mean `-33.0 dB`, peak `-12.6 dB` | Shimmering liquid Impressionist piano arpeggios (~76 BPM rubato). Mastered quiet: apply **`+8 dB` pre-gain** before ducking. Ideal for water-caustic / woodblock-wave turns. |
| `ep04_sfx_rain_windchimes_25s.wav` | Real Foley | [Designers-Choice-Collection-Ambiences](https://archive.org/details/Designers-Choice-Collection-Ambiences) (`AMBDsgn...Rain, Wind Chimes...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:05–0:30`) | `25.00 s` · mean `-22.2 dB`, peak `-0.9 dB` | Soft rain patter + delicate sunlit wind chimes; tuck at `-26 to -30 dB` as shoji courtyard air. |
| `ep04_sfx_water_stream_25s.wav` | Real Foley | [Designers-Choice-Collection-Water](https://archive.org/details/Designers-Choice-Collection-Water) (`WATRFlow...River, Small Falls, Looped...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:05–0:30`) | `25.00 s` · mean `-30.3 dB`, peak `-13.0 dB` | Continuous liquid brook current; layer gently (`-26 dB`) under turquoise water caustics & Hokusai-style wave parallax. |
| `ep04_sfx_sliding_door_real.wav` | Real Foley | [Designers-Choice-Collection-Doors](https://archive.org/details/Designers-Choice-Collection-Doors) (`DOORSlid...Patio Door, Open, Close 01...wav`) · **CC0 1.0** — Nicholas A. Judy | `4.90 s` · mean `-28.4 dB`, peak `-0.6 dB` | Real track sliding door open/close; layer a `0.8 s` slice underneath procedural `shoji_door_slide.wav` for tactile weight. |
| `ep04_sfx_zen_chimes_18s.wav` | Real Foley | [Designers-Choice-Collection-Bells](https://archive.org/details/Designers-Choice-Collection-Bells) (`BELLHand...Chinese Health Balls, Ringing...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:18`) | `18.00 s` · mean `-41.9 dB`, peak `-7.0 dB` | Delicate Eastern meditative metallic chime resonance (`+6 dB` on isolated `1.0 s` slices); accent brushed gold enso reveals. |

---

### Episode #05 — Joseph Campbell (*Miniature 3D Theater Proscenium × Gel Spotlights × Balinese Barong Flats × Fly-Wires*)

| Local File (`scratch/audio_library_04_06/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep05_music_scheherazade_myth_80s.mp3` | **Primary Music** | [Sheherazade](https://archive.org/details/Sheherazade) (`01_theSeaAndSinbadsShip.mp3`) · **Public Domain** — Nikolai Rimsky-Korsakov (sliced `0:20–1:40`) | `80.04 s` · mean `-30.6 dB`, peak `-11.6 dB` | Iconic mythic storyteller solo violin, harp arpeggios & warm orchestral sweep (~72 BPM, 6/4). Apply **`+7 dB` pre-gain** before ducking. |
| `ep05_music_gamelan_jawa_75s.mp3` | **Alt / Wing-Flat Bed** | [KijingMiringGendingJawa](https://archive.org/details/KijingMiringGendingJawa) (`AngklungKompangDanLain2Muzik.mp3`) · **CC0 1.0 Public Domain** — Omwidy (sliced `0:10–1:25`) | `75.02 s` · mean `-13.2 dB`, peak `0.0 dB` | Shimmering Indonesian gamelan & bamboo/bronze percussion (~104 BPM). Mastered hot: apply **`-6 dB` pre-attenuation**. Electric A/B switch when Balinese Barong wing flats slide in! |
| `ep05_music_firebird_suite_75s.mp3` | **Alt / Shadow Bed** | [StravinskyFirebirdSuite](https://archive.org/details/StravinskyFirebirdSuite) (`01_firebirdIntroDance.mp3`) · **CC0 1.0 Public Domain** — Igor Stravinsky (sliced `0:10–1:25`) | `75.02 s` · mean `-38.1 dB`, peak `-18.5 dB` | Shadowy fairy-tale orchestral strings & woodwind glints (~68 BPM). Mastered quiet: apply **`+12 dB` pre-gain**. Ideal for darker Hero's Journey abyss beats. |
| `ep05_sfx_curtain_cloth_swoosh_16s.wav` | Real Foley | [Designers-Choice-Collection-Swooshes](https://archive.org/details/Designers-Choice-Collection-Swooshes) (`SWSH...Cloth, Swoosh...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:16`) | `16.00 s` · mean `-44.4 dB`, peak `-16.0 dB` | Multi-take heavy cloth fabric swoosh bank; slice individual `0.8–1.2 s` swooshes (`+10 dB`) to layer with procedural `theater_curtain_whoosh.wav`. |
| `ep05_sfx_wooden_rigging_creak_18s.wav` | Real Foley | [Designers-Choice-Collection-Wood](https://archive.org/details/Designers-Choice-Collection-Wood) (`WOODFric...Ship, Creaking, Sound Design...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:18`) | `18.00 s` · mean `-20.8 dB`, peak `-3.7 dB` | Rich wooden rigging & beam creak bank; pair `0.8–1.5 s` slices with procedural `fly_rig_rope_creak.wav` as hanging myth cutouts drop on fly-wires. |
| `ep05_sfx_theater_applause_18s.wav` | Real Foley | [aporee_11501_13548](https://archive.org/details/aporee_11501_13548) (`Applause.mp3`) · **CC-BY-SA 3.0** — Martin Hogg / radio aporee (sliced `0:00–0:18`) | `18.00 s` · mean `-27.0 dB`, peak `-0.1 dB` | Warm cultured hall applause with wooden acoustics; use a brief `1.5–2.5 s` faded swell at curtain-call open or closing bow. |
| `ep05_sfx_stage_bell_ding.wav` | Real Foley | [Designers-Choice-Collection-Bells](https://archive.org/details/Designers-Choice-Collection-Bells) (`BELLHand...CU_Ding...wav`) · **CC0 1.0** — Nicholas A. Judy | `0.86 s` · mean `-28.4 dB`, peak `-0.5 dB` | Crisp single theatrical cue bell chime; punctuate stage act-changes & spotlight snaps. |

---

### Episode #06 — Ram Dass (*Backlit 16mm Kodak Celluloid Strips × Refractive Glass Pebbles × Dymo Tape*)

| Local File (`scratch/audio_library_04_06/archive/`) | Role | Archive.org Source & License | Dur / Loudness | Mood / BPM / Production Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ep06_music_sitar_raga_summer_80s.mp3` | **Primary Music** | [LastDayOfSummerMovement1Transcoded](https://archive.org/details/LastDayOfSummerMovement1Transcoded) (`lastdayofsummer.mp3`) · **CC-BY-SA 3.0 US** — Salim Nair (sliced `0:30–1:50`) | `80.04 s` · mean `-23.0 dB`, peak `-5.8 dB` | Soulful, warm acoustic Indian sitar & tanpura-infused raga alap (~62 BPM free). Spacious acoustic strings complement Ram Dass's gentle cadence. |
| `ep06_music_calm_pill_drone_80s.mp3` | **Alt / Drone Bed** | [CalmPills](https://archive.org/details/CalmPills) (`Uplifting_Pills_-_Calm_Pill_1_-_Still_Habitat.mp3`) · **CC0 1.0 Public Domain** — Alaeddin Hallak (sliced `2:00–3:20`) | `80.04 s` · mean `-15.5 dB`, peak `-0.9 dB` | Expansive, beatless warm contemplative ambient bed (`-3 dB` pre-trim). Blends seamlessly with procedural `tanpura_harmonic_swell.wav` (key of D). |
| `ep06_sfx_film_projector_real_25s.wav` | Real Foley | [aporee_3409_4684](https://archive.org/details/aporee_3409_4684) (`filmpaletteProjektor240309c.mp3`) · **CC-BY-SA 3.0** — Udo Noll / radio aporee (sliced `0:05–0:30`) | `25.00 s` · mean `-24.9 dB`, peak `-7.4 dB` | Authentic cinema mechanical film projector & spool clatter; tuck at `-26 dB` or chop `0.5 s` scroll bursts alongside seamless `film_16mm_sprocket_loop.wav`. |
| `ep06_sfx_mechanical_clicker_18s.wav` | Real Foley | [Designers-Choice-Collection-Mechanical](https://archive.org/details/Designers-Choice-Collection-Mechanical) (`MECHClik...Plastic, Clicking, Flashlight...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:18`) | `18.00 s` · mean `-48.5 dB`, peak `-15.3 dB` | Real close-mic plastic clicker bank (`+10 dB` on sliced clicks); layer with procedural `dymo_label_click.wav` on embossed Dymo tape reveals. |
| `ep06_sfx_glass_clinks_20s.wav` | Real Foley | [Designers-Choice-Collection-Glass](https://archive.org/details/Designers-Choice-Collection-Glass) (`GLASImpt...CU_Vase, Dings...wav`) · **CC0 1.0** — Nicholas A. Judy (sliced `0:00–0:20`) | `20.00 s` · mean `-29.4 dB`, peak `-0.7 dB` | Bright real resonant glass dings & clinks bank; slice single translucent pings to pair with procedural `glass_cabochon_clink.wav`. |

### Attribution Checklist (Required for CC-BY / CC-BY-SA Credits in Description)
- **Ep #04:** Credit *"David Hollowell — Koto Scale Improv (CC-BY 3.0, archive.org)"* if using `ep04_music_koto_improv_75s.mp3`. Debussy *Arabesque No. 1* and all UCS foley are **Public Domain / CC0**.
- **Ep #05:** Credit *"Martin Hogg — Edinburgh, Church of St Mary, Applause (CC-BY-SA 3.0, radio aporee / archive.org)"* if using `ep05_sfx_theater_applause_18s.wav`. Rimsky-Korsakov *Scheherazade*, Omwidy *Gending Jawa*, Stravinsky *Firebird Suite*, and all UCS foley are **Public Domain / CC0**.
- **Ep #06:** Credit *"Salim Nair — Last Day of Summer, Movement I (CC-BY-SA 3.0 US, archive.org)"* if using `ep06_music_sitar_raga_summer_80s.mp3`, and *"Udo Noll — Köln, Filmpalette: Film Projector and Spool (CC-BY-SA 3.0, radio aporee / archive.org)"* if using `ep06_sfx_film_projector_real_25s.wav`. *Calm Pill 1* and all UCS foley are **CC0 1.0**.

---

## 2. Procedural Physical-DSP Foley & Transition SFX (`scripts/synth_sfx_04_06.py`)

All **11** procedural WAVs are deterministically synthesized via NumPy DSP at **48 kHz, stereo, 16-bit PCM**, soft-limited to exact **`-1.0 dBFS` peak** (zero clipping), with physical modeling (Minnaert bubble-collapse chirps, Helmholtz stick-slip creaks, 18-partial jawari-bridge tanpura formants, circular-wrapped 24 fps loop math, and studio early reflections).

| Filename (`scratch/audio_library_04_06/procedural/`) | Ep | Duration | Mean / Peak (`ffprobe` verified) | Physical-DSP Acoustic Design |
| :--- | :---: | :---: | :---: | :--- |
| `shoji_door_slide.wav` | **#04** | `0.88 s` | `-19.1 dB` / `-1.0 dB` | Cypress unstick tap → cedar sill-track SVF glide (`285→400 Hz` + `42 Hz` grain mod, L→R pan) → soft jamb stop & washi resonance. |
| `water_caustic_drip.wav` | **#04** | `1.28 s` | `-18.4 dB` / `-1.0 dB` | 3 staggered physical Minnaert upward-chirp bubble drops (`580→1540`, `940→2180`, `1280→2650 Hz`) + turquoise caustic shimmer tail. |
| `sumi_brush_stroke.wav` | **#04** | `0.62 s` | `-17.0 dB` / `-1.0 dB` | Wet capillary low-mid ink sweep (`420→1100 Hz`) + silky bamboo fude bristle drag (`1.15→2.9 kHz`) + washi grain (L→R pan). |
| `hanko_seal_thump.wav` | **#04** | `0.42 s` | `-17.5 dB` / `-1.0 dB` | Carved soapstone seal stamp (`124→88 Hz` calligraphy-table thud + tight `1.58/2.89 kHz` stone modes) + tacky cinnabar ink lift-off at `0.155 s`. |
| `theater_curtain_whoosh.wav` | **#05** | `1.15 s` | `-14.1 dB` / `-1.0 dB` | Heavy plush velvet parting air-mass sweep (`175→715 Hz`) + 26 cascading brass curtain rings sliding outward to L/R proscenium wings. |
| `spotlight_relay_clunk.wav` | **#05** | `0.74 s` | `-19.7 dB` / `-1.0 dB` | Spring toggle pre-click → Bakelite/steel relay slam (`145/318/1940/3720 Hz`) + `6.4 kHz` micro arc-spark + warm `120/240 Hz` Fresnel filament hum. |
| `fly_rig_rope_creak.wav` | **#05** | `0.95 s` | `-14.3 dB` / `-1.0 dB` | Helmholtz stick-slip pulse train (`15→46→14 Hz`) exciting wooden stage sheave resonators (`335/685/1240/2160 Hz`) + taut hemp rope rasp. |
| `dymo_label_click.wav` | **#06** | `0.86 s` | `-23.8 dB` / `-1.0 dB` | 3-character embossing cadence (`0.085 / 0.345 / 0.605 s`): ABS wheel detent ticks → vinyl-tape emboss squeeze punch → spring handle return. |
| `film_16mm_sprocket_loop.wav` | **#06** | `2.00 s` | `-9.5 dB` / `-1.0 dB` | **Exact `2.000 s` seamless circular-wrapped 24 fps** claw/shutter pulse (48 frames) + phase-locked `120 Hz` motor hum + celluloid gate whisper. |
| `glass_cabochon_clink.wav` | **#06** | `0.64 s` | `-14.0 dB` / `-1.0 dB` | 3-contact translucent borosilicate glass pebble clink (`2.86–3.72 kHz` solid-glass inharmonic modes + `1.6 ms` silica contact click). |
| `tanpura_harmonic_swell.wav` | **#06** | `4.50 s` | `-13.3 dB` / `-1.0 dB` | 4-string resonant **D-drone** (`A2/D3/D3+/D2`) with 18 partials sweeping through a vocal-formant jawari bridge (`480→2230 Hz`) & gourd warmth. |

### How to Regenerate or Create Seed Variations
```bash
# Regenerate all 11 procedural WAVs
python3 scripts/synth_sfx_04_06.py \
  --out-dir /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library_04_06/procedural

# Regenerate specific cues with a fresh texture seed (e.g., 2nd shoji slide or extra Dymo click)
python3 scripts/synth_sfx_04_06.py \
  --out-dir /home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c51dc017-b776-4a51-90aa-ea0aadbe2534/scratch/audio_library_04_06/procedural \
  --only shoji_door_slide dymo_label_click --seed 216
```

---

## 3. Episode Mixing & Modular Beat-Mapping Blueprints

### Episode #04 — Alan Watts (`04-alan-watts` · 1959 KQED *Time*)
- **Music Bed:** `ep04_music_koto_improv_75s.mp3` at `-16 dB` (ducked `-7 dB` under Watts's voice); optional serene switch/blend to `ep04_music_debussy_arabesque_80s.mp3` (`+8 dB` pre-gain) during the mid-clip water-caustic / woodblock-wave swell.
- **Room Atmosphere:** Tuck `ep04_sfx_rain_windchimes_25s.wav` at `-29 dB` or `ep04_sfx_water_stream_25s.wav` at `-28 dB` (high-passed at `220 Hz` so it never muddies Watts's warm baritone).
- **Signature Cue Palette:**
  - **0:00 Hook (Shoji Opening):** `shoji_door_slide.wav` (`-5 dB`) layered with `0.8 s` slice of `ep04_sfx_sliding_door_real.wav` (`-10 dB`) sliding open the sunlit cedar screen onto Watts.
  - **Water-Caustic & Wave Beats:** `water_caustic_drip.wav` (`-6 dB`) on poetic pauses & rippling turquoise caustic transitions.
  - **Calligraphy / Gold Enso Reveals:** `sumi_brush_stroke.wav` (`-6 dB`) + `1.0 s` chime slice from `ep04_sfx_zen_chimes_18s.wav` (`+6 dB`, `-9 dB` bus) as the gold enso sweeps into place.
  - **Closing Thesis & Loop Lock:** Brief `0.4 s` music pocket, then **`hanko_seal_thump.wav` (`-3 dB`)** stamping the red hanko chop + `shoji_door_slide.wav` sliding cleanly back to Frame 1.

### Episode #05 — Joseph Campbell (`05-joseph-campbell` · *The Power of Myth*)
- **Music Bed:** `ep05_music_scheherazade_myth_80s.mp3` (`+7 dB` pre-gain, sitting at `-16 dB` ducked under Campbell's warm storytelling voice). Cut cleanly to `ep05_music_gamelan_jawa_75s.mp3` (`-6 dB` pre-trim) for 8–12 s when the Balinese Barong wing flats enter, or crossfade to `ep05_music_firebird_suite_75s.mp3` (`+12 dB` pre-gain) for darker abyss / mask beats.
- **Signature Cue Palette:**
  - **0:00 Hook (Proscenium Curtain Up):** `spotlight_relay_clunk.wav` (`-4 dB`) snapping on the crisscrossed gel spots → `theater_curtain_whoosh.wav` (`-5 dB`) layered with a `1.1 s` slice of `ep05_sfx_curtain_cloth_swoosh_16s.wav` (`+10 dB`, `-10 dB` bus).
  - **Fly-Wire Cutouts & Wing Flats:** `fly_rig_rope_creak.wav` (`-7 dB`) + `1.0 s` slice of `ep05_sfx_wooden_rigging_creak_18s.wav` (`-10 dB`) whenever myth puppets or Balinese flats drop on wires.
  - **Act Changes / Lighting Shifts:** `spotlight_relay_clunk.wav` (`-6 dB`) or `ep05_sfx_stage_bell_ding.wav` (`-9 dB`) on gel-color swaps.
  - **Closing Curtain Call:** Brief `2.0 s` faded swell of `ep05_sfx_theater_applause_18s.wav` (`-15 dB`) + `theater_curtain_whoosh.wav` drawing the velvet proscenium shut.

### Episode #06 — Ram Dass (`06-ram-dass` · 1992 Conversation with Terence McKenna)
- **Music Bed:** `ep06_music_sitar_raga_summer_80s.mp3` at `-16 dB` (ducked `-7 dB` under voice); alternate or cross-layer `ep06_music_calm_pill_drone_80s.mp3` (`-3 dB` pre-trim) during spacious contemplative reflections.
- **Celluloid Projector Bed:** Loop `film_16mm_sprocket_loop.wav` (`-stream_loop -1`) seamlessly at **`-25 to -28 dB`** (band-limited `140–5500 Hz` so it feels warm & vintage), punctuated on major reel scrolls with `0.6 s` bursts of `ep06_sfx_film_projector_real_25s.wav` (`-11 dB`).
- **Signature Cue Palette:**
  - **0:00 Hook (16mm Frame Lock + Dymo Title):** `ep06_sfx_film_projector_real_25s.wav` (`0.8 s` burst, `-8 dB`) + `dymo_label_click.wav` (`-5 dB`) punching the embossed Dymo title strip across the frame.
  - **Refractive Glass Cabochon Slides:** `glass_cabochon_clink.wav` (`-6 dB`) layered with single crisp pings sliced from `ep06_sfx_glass_clinks_20s.wav` (`-9 dB`).
  - **Dymo Kinetic Key-Words:** Slice single punches from `dymo_label_click.wav` (at `0.085 s`, `0.345 s`, `0.605 s`) or clicks from `ep06_sfx_mechanical_clicker_18s.wav` (`+10 dB`, `-10 dB` bus) synced to Dymo label stamps.
  - **Spiritual Turn / Closing Bloom:** Swell **`tanpura_harmonic_swell.wav` (`-10 dB`)** smoothly underneath Ram Dass's closing realization (locks in **D** with sitar/ambient drone), ending with a clean projector click back to Frame 1.

---

## 4. Production `ffmpeg` Sidechain Ducking & `-14 LUFS` Master Template

```bash
# Drop-in 3-stem master (48 kHz stereo, -14 LUFS integrated, -1.5 dBTP true peak)
# Adjust PRE_GAIN on music per table above (e.g. +8dB Debussy, +7dB Scheherazade, -6dB Gamelan, 0dB Koto/Sitar)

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
