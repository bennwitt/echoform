<div align="center">

# ECHOFORM

### Motion leaves a trace. Time becomes material. Sound becomes motion.

**A local visual instrument for temporal sculpture, motion diffusion, and the exploration of audiovisual memory.**

![Prototype](https://img.shields.io/badge/status-native_prototype-61dafb?style=flat-square)
![TouchDesigner](https://img.shields.io/badge/TouchDesigner-2025.33550-ffae42?style=flat-square)
![Python](https://img.shields.io/badge/Python-bootstrap-3776AB?style=flat-square)
![GLSL](https://img.shields.io/badge/GLSL-GPU_rendering-5586a4?style=flat-square)
![Local first](https://img.shields.io/badge/local_first-no_cloud_required-74c69d?style=flat-square)

[**Watch the motion showcase**](#watch-over-the-lens) · [**Phase 02: Time Volume**](#phase-02--photographic-time-volume) · [**See the effects**](#two-ways-to-see-time) · [**Scene composites**](#in-the-original-scene) · [**Get started**](#get-running) · [**Inside the engine**](#architecture) · [**Sound as a material**](#sound-as-a-material) · [**Roadmap**](#the-road-ahead)

</div>

![Native ECHOFORM sculpture: mountain bike and rider stretched into layered temporal silhouettes](previews/bike_sculpture.png)

*Over the Lens — native TouchDesigner output. Benn Witt jumps over a fixed camera on his mountain bike. The bright form is the current moment; the rainbow silhouettes are earlier moments, not AI-generated duplicates.*

---

## Watch Over the Lens

![Looping original versus photographic sculpture: Benn jumps over the fixed camera, with a psychedelic space-time history trailing behind the actual rider](showcase/before-after.gif)

**Left:** the original camera frame. **Right:** the scene-integrated psychedelic sculpture. Notice how the history stretches through the jump and dissolves at the camera-frame boundary after Benn exits. The two halves share the exact same sampled source moment.

| Motion study | Play / download |
| --- | --- |
| Original footage (video-only source) | [Original MP4](samples/overhead-bike.mp4) |
| Before / after, synchronized | [Comparison MP4](showcase/before-after.mp4) |
| Temporal diffusion | [Isolated fading trail MP4](showcase/temporal-diffusion.mp4) |
| Space-time sculpture | [Isolated layered sculpture MP4](showcase/space-time-sculpture.mp4) |
| Photographic trail | [Scene-integrated diffusion MP4](showcase/photographic-trail.mp4) |
| Photographic sculpture | [Scene-integrated layered spectrum MP4](showcase/photographic-sculpture.mp4) |
| Photographic time volume | [Perspective time-slice MP4](showcase/time-volume.mp4) · [original comparison](showcase/time-volume-comparison.mp4) |

These are actual **native TouchDesigner frame renders**, not generated or approximated still-image animations. All five published effect clips are 540×960 H.264, 30 fps, 163 frames (5.43 seconds), silent and metadata-stripped. Both comparisons are 1080×960. The source was decoded and resampled to 540×960 lossless PNGs at 60 Hz for the render; every other native cook was exported, preserving the default four-frame sampling interval and synchronizing all outputs. Each of the 163 original-frame exports matched its corresponding normalized source frame pixel-for-pixel. The published original remains the unmodified video-only sample.

---

## Phase 02 / Photographic Time Volume

![Synchronized original and photographic time volume of the overhead bike jump](showcase/time-volume.gif)

**A scene becomes a stack of moments.** In contrast to the earlier eight-echo branches, the fifth output projects as many as 24 real historical image planes and the present into a single fixed-view spatial composition. The photograph's original color, shaded surfaces and silhouette detail remain visible. A subtle luminous contour, translucent scene context, perspective recession and time-plane wire guides make the stack readable; they can be removed for a clean isolated sculpture.

| Cinematic glass stack | Isolated photographic sculpture |
| --- | --- |
| ![Real bike slices in a perspective frame grid](previews/time_volume.png) | ![Same moment with context and time grid disabled](previews/time_volume_isolated.png) |
| Context and grid provide spatial cues. | Set Camera Context and Time-plane Wireframe to zero. |

[Watch the native Time Volume clip](showcase/time-volume.mp4) · [Watch the synchronized original/effect comparison](showcase/time-volume-comparison.mp4).

This is **2.5D temporal projection**, not depth sensing, 3D reconstruction, generative video, or a movable camera. Each plane is an actual source-time sample projected using an invertible planar perspective transform. The fourth-dimension effect comes from treating elapsed time as spatial depth; the wireframe is a visual guide, not a measurement of physical space. The demo uses inverse-luma subject extraction. For human movement with a complex background, supply a good RGBA matte to preserve fine clothing, hands and hair.

### Time Volume controls

| Parameter | Default | Purpose |
| --- | ---: | --- |
| Photographic history slices | 24 | Dense ordered source photographs; 1–24 |
| Time step | 2 | 1–4 cache frames, spans 0.8 s at 60 Hz by default |
| Depth axis X / Y | 0.38 / 0.22 | Direction and length of the projected time axis |
| Plane size | 0.70 | Size of the newest plane |
| Perspective recession | 0.30 | Older planes become smaller |
| Plane perspective tilt | 0.23 | Projective skew of the image planes |
| Historical exposure | 0.54 | Weight of past frames |
| Camera context / glass planes | 0.04 | Translucent background detail; set zero for isolation |
| Time-plane wireframe | 0.60 | Projected rails and sparse highlighted plane outlines |
| Photographic contour light | 0.24 | Subtle edge illumination derived from the matte |
| Source color exposure | 1.55 | Lift the existing photographed colors |
| Shadow lift | 0.18 | Reveal dark shapes without changing their source hues |
| Oldest slice taper | 0.55 | Fade the tail gracefully |
| Source edge feather | 35 px | Suppress cutoffs when the camera cannot supply pixels |

Try a longer Time Step, lower Historical Exposure, and increase Depth Axis X to expose a sustained motion path. Use Freeze History for a still composition and set the grid and context to zero for a clean chronophotograph.

### Engine: dense photographic time planes

```mermaid
flowchart LR
    M["Movie File In / aspect-safe limit"] --> R["Original-color matte"]
    R --> C["Separate 97-frame cache"]
    C --> T["24 ordered samples + present"]
    T --> P1["Pass 1: oldest 6"]
    T --> P2["Pass 2: next 6"]
    T --> P3["Pass 3: next 6"]
    T --> P4["Pass 4: newest 6 + present"]
    P1 --> P2 --> P3 --> P4 --> O["OUT_TIME_VOLUME"]
```

The GPU passes sample at most eight textures per pass (previous composite or current-size reference plus six/final seven time planes). Each historic image is inverse-projected into its own source coordinates, feathered at source edges, weighted, and alpha-composited oldest to newest. This avoids assuming unlimited simultaneous GPU samplers and leaves the four prior outputs intact. The two caches contain 97 frames each: roughly 682 MiB for 720×1280 RGBA8 snapshots before other textures/driver allocations, and up to ~1.18 GiB of raw storage for two full 1280-square caches. These are sizing estimates; real-time performance depends on source and GPU.

Native macOS validation: all five outputs cooked at 720×1280 with the embedded portrait, at 1280×720 with a synthetic 4K landscape clip, and at 640×480 unchanged with a smaller clip. The exported Time Volume clip is real native GPU output from 163 ordered source-time samples at 30 fps, a 60 Hz normalized timeline, no added audio. The isolated still used the same native history with grid and context disabled.

## The idea

A normal video tells us what happens **now**. What if we could see what *just happened* while the present is still happening? What if we could stretch that history, hold it, paint it, move it, or eventually let a sound sculpt it?

ECHOFORM is a creative research project for making **the visible history of movement**. It draws on chronophotography, motion sculpture, slit-scan photography, long exposure, spectral color, and procedural graphics. It treats the frames of a video as temporal samples that can be composited and transformed in real time.

The aim is not to produce a literal four-dimensional reconstruction. It is to make time visible from one viewpoint: a **2D / 2.5D artistic representation of space and time**, with optional sound-driven parameters as the experiment evolves.

### Creative principles

- **Preserve the present.** The subject stays readable while the past acquires its own texture.
- **Design the memory.** The duration, density, spacing, color and softness of earlier moments should be intentional, not accidental blur.
- **Listen as well as look.** Rhythm, timbre, dynamics, silence and motion belong in the same creative system.
- **Keep the artist in control.** A visible, inspectable node graph and editable parameters are more useful than an opaque preset.
- **Make it local and reproducible.** The instrument should work on the machine in front of us, without dependence on a hosted inference service.

## Two ways to see time

| **01 / Temporal diffusion** | **02 / Space-time sculpture** |
| :--- | :--- |
| ![Native temporal diffusion: the bike and rider followed by fading traces](previews/bike_trail.png) | ![Native space-time sculpture: time slices spread vertically behind the rider](previews/bike_sculpture.png) |
| **The present with a memory.** Soft, fading historical echoes follow movement while the newest figure remains crisp. | **The shape of a movement.** Sampled silhouettes accumulate across a fixed spatial axis, turning a sequence of moments into a still or moving composition. |
| Output: `OUT_TRAIL` | Output: `OUT_SCULPTURE` |

Both examples were rendered natively on an Apple Silicon Mac with TouchDesigner 2025.33550 on December 30, 2026.

### In the original scene

| **03 / Photographic trail** | **04 / Photographic sculpture** |
| --- | --- |
| ![Original rider and clouds with fading echoes](previews/scene_trail.png) | ![Original rider and clouds with layered blue and amber time slices](previews/scene_sculpture.png) |
| `OUT_SCENE_TRAIL` | `OUT_SCENE_SCULPTURE` |

The original video becomes the full-resolution canvas at the preview size. Eight past moments are composited into that same camera frame, then the current subject is restored from the original un-tinted pixels using the current matte. The result retains the clouds and the real rider rather than replacing the scene with a black backdrop. **Scene → Historical echo intensity** controls how far into the effect you go; zero with background brightness 1 reproduces the original frame. Background brightness provides optional contrast. The first two silhouette-only outputs remain available. Those four share a single history cache; Time Volume uses its own untinted photographic cache.

### Over the Lens / The first real-media study

![Source still of Benn jumping his mountain bike above a fixed camera](previews/sample_overhead.png)

[Download the sample video](samples/overhead-bike.mp4). Benn Witt is the rider, jumping over a stationary, upward-facing camera on his mountain bike. The bright sky isolates the darker rider and bicycle, making their movement a natural fit for inverse-luma keying and a vertical time axis. The original is preserved privately; the published sample is a video-only, metadata-stripped H.264 MP4 (1080×1920, variable frame rate, nominal 59.94 fps / mean 44.64 fps, 5.42 seconds). The native project and component each embed this same clip, so no external input is needed to start. No music or audio track is supplied.

### What can I make with this?

| Exploration | Creative direction |
| --- | --- |
| Human movement & dance | Visualize cadence, posture, gesture and the spaces between moments. Let history dissolve as the subject moves forward. |
| Skateboarding, cycling & motorcycles | Study a sequence of motion or turn a pass through a fixed camera into a colorful, stretched composition. |
| Machinery & moving objects | Make repeated mechanical states legible as spatial ribbons and layered silhouettes. |
| Plants, water & natural motion | Experiment with slow rhythm, subtle shifts and accumulated organic forms. |
| Music-driven visual performances *(planned)* | Make low frequencies, transients and sustained notes influence visual history, rather than simply moving a spectrum analyzer on screen. |

## Get running

**No cloud account or API credential is required by ECHOFORM.** TouchDesigner itself requires its usual installation and license activation.

### Option A / Open the project

1. Install [TouchDesigner](https://derivative.ca/download) for macOS or Windows. Tested: macOS build **2025.33550** on Apple Silicon. The free personal/noncommercial edition supports a maximum of 1280×1280; ECHOFORM automatically limits the input to that bounding box without enlarging smaller clips.
2. Download [`ECHOFORM.toe`](projects/ECHOFORM.toe) and open it.
3. Enter the `ECHOFORM` component in `/project1`. The embedded bike clip is selected automatically when **Video File** is blank.
4. Play the timeline and allow at least 97 cook frames to warm the cache. Inspect `OUT_TRAIL`, `OUT_SCULPTURE`, `OUT_SCENE_TRAIL`, `OUT_SCENE_SCULPTURE` and `OUT_TIME_VOLUME`.
5. Save a copy before experimenting with your own footage.

### Option B / Use ECHOFORM as a component

[`ECHOFORM.tox`](projects/ECHOFORM.tox) is a reusable native component. Drop it into a TouchDesigner network and explore its **Echoform**, **Trail**, **Sculpture**, **Scene**, **Palette** and **Time Volume** custom parameter pages. Component import was tested natively; standalone saved-project reopen is still pending.

### Option C / Build the graph from source

```bash
git clone https://github.com/bennwitt/echoform.git
cd echoform
```

In a fresh TouchDesigner project, open **Dialogs → Textport and DATs**. Run the following Python command after replacing the placeholder with the absolute path to your clone:

```python
p = '/path/to/echoform/touchdesigner/bootstrap.py'; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), dict(globals(), __file__=p, __name__='__main__'))
```

It creates a new editable Base COMP without overwriting a pre-existing ECHOFORM component. Keep the repository sample in place when bootstrapping; the bytes are embedded into the component’s virtual filesystem. The shader source is embedded in Text DATs and the defaults come from [`echoform.json`](touchdesigner/echoform.json).

For setup, warm-up, matte details, export and troubleshooting, use the [full starter guide](docs/STARTER.md).

## The artist's controls

The four original renderers share a single rolling history; Time Volume has its own photographic history and controls. A small set of controls produces a surprisingly broad visual vocabulary.

| Parameter | Default | Creative intent |
| --- | ---: | --- |
| Video File | Blank | Embedded bike sample; choose a local clip to replace it |
| Play Movie | On | Start or pause the input |
| Matte | 4 | Dark-subject key (bike against bright sky); 0/1 alpha, 2 bright key, 3 full frame |
| Luma threshold / softness | 0.18 / 0.12 | Select and feather the subject |
| Silhouette tint / RGB | 0.93 / 0.85, 0.94, 1.0 | Blend the subject to a pale cool tint; set strength to 0 for source color |
| Temporal axis | 1 | 0 horizontal, 1 vertical |
| Layers | 8 | Number of historical echoes, plus the current image |
| Stride | 4 | Frames between sampled moments in the cache |
| Freeze History | Off | Pause both history capture and the original movie for a coherent still |
| Trail Fade | 0.77 | Exponential opacity falloff by age |
| Trail Blur | 16 px | Maximum diffusion radius of the oldest echo |
| Trail Drift | 0 | Spatial drift separate from the subject's actual motion |
| Sculpture Opacity | 0.93 | Longer-lived layered exposures |
| Sculpture Spacing | 0.025 | Displacement per layer as a fraction of the selected image axis |
| Sculpture Softness | 2 px | Subtle softening of the oldest layers |
| Historical echo intensity | 0.88 | Scene composites only; 0 removes all echoes |
| Original background brightness | 1.0 | Scene composites only; decrease for contrast |
| Palette mode | 0 | 0 adaptive psychedelic, 1 manual spectrum, 2 complementary, 3 monochrome |
| Base hue / rotation | 0.82 | Rotate the color wheel (0–1 turn) |
| Spectrum hue travel | 0.90 | Hue distance between newest and oldest visible echo, up to two turns |
| Color saturation | 0.94 | From grayscale to vivid pigments |
| Contrast against canvas | 0.62 | Adjust value relative to underlying canvas luminance |
| Spectrum color mix | 0.94 | Blend the calculated colors with the underlying historical subject color |
| Source frame edge feather | 60 px | Fade boundary pixels in their original coordinates before displacement |
| Oldest echo taper | 0.48 | Additional gradual opacity falloff near the end of the history |

These are the current configuration defaults, not presets derived from any particular commercial visual or musical work.

### Palette / chromatic time

The default adaptive spectrum samples four broad color regions of the original video, converts their average to HSV, and uses the complementary hue when the sampled saturation exceeds 0.15. Near-neutral footage falls back to the artist's base hue rather than following arbitrary hue noise. Rotate that base, distribute historical age over an adjustable hue travel, choose saturation, and tune value against the canvas luminance. Manual spectrum uses only the chosen base hue; complementary alternates opposite hues; monochrome keeps one hue. The calculation is intentionally lightweight, not a global color-clustering or grading algorithm.

### Edge-aware temporal memory

| Hard source crop (feather = 0) | Dissolving boundary (feather = 60 px) |
| --- | --- |
| ![Displaced straight cutoffs in history after subject leaves frame](previews/edge_hard.png) | ![Same frozen moment with smoothly feathered history](previews/edge_feathered.png) |

These two native renders use the **same frozen history and frame**. Temporal displacement moves historical edges into the image, so a hard crop becomes an obviously rectangular slice. ECHOFORM now multiplies historical premultiplied RGB and alpha by a smooth distance-to-source-border taper *before* blur and displacement. The current photographic foreground stays untouched. Choose a larger feather if the cutoff is still visible or reduce it for sharply defined geometry. Increase Stride, Trail Fade or Sculpture Opacity, or reduce Oldest Echo Taper, to extend apparent persistence within the cache. It cannot recover parts of a rider that were never recorded outside the camera frame.

### Three starting studies

Try these as **creative experiments**, not frozen production presets:

| Study | What to try |
| --- | --- |
| **Afterimage** | Low drift, medium fade, deeper blur. Let movement itself establish the trail. |
| **Chrono ribbon** | Increase stride and sculpture spacing; lower historical opacity for distinct, readable time slices. |
| **Memory held still** | Let the cache fill, freeze history, then vary spacing and softness against the frozen scene. Save a frame when the composition resolves. |

## Architecture

### Current: the visual renderer

```mermaid
flowchart LR
    subgraph SOURCE["Local sources"]
      V["Embedded bike clip or local clip / alpha sequence"]
    end
    V --> M["Matte and premultiply"]
    M --> H["Cache TOP / 97 GPU textures"]
    H --> T["Present plus 8 ordered history taps"]
    T --> F["GLSL diffusion: decay, blur, tint, drift"]
    T --> G["GLSL sculpture: spacing, opacity, softness"]
    F --> O1["OUT_TRAIL"]
    G --> O2["OUT_SCULPTURE"]
    T --> P["Scene trail GLSL"]
    T --> Q["Scene sculpture GLSL"]
    V --> P
    V --> Q
    V --> F
    V --> G
    P --> O3["OUT_SCENE_TRAIL"]
    Q --> O4["OUT_SCENE_SCULPTURE"]
```

| Layer | Responsibility | Implementation |
| --- | --- | --- |
| Source | Embedded sample or local image/video frames | Movie File In TOP + virtual filesystem |
| Subject matte | Preserve transparent edges and isolate the intended subject where a matte exists | GLSL, straight/premultiplied alpha or luma heuristic |
| Time | Store recent frames and sample known ages | Cache TOP, Cache Select TOP |
| Composition | Blend history oldest to newest with different spatial/opacity transforms | Four GLSL Multi TOPs |
| Output | Stable endpoints for preview or downstream operators | Null TOPs |
| Artist controls | Expose a reproducible, editable parameter surface | Python bootstrap, custom COMP parameters, JSON |

**Shared history, separate render intent.** All four branches consume the same age-ordered taps and original movie texture, so the temporal relationship is explicit. The oldest layers are drawn first, followed by the newest subject, which is composited last. The unmodified Movie File In texture is the tenth input in every renderer, providing the adaptive palette reference. For the scene branches it also provides the photographic canvas, and the foreground mask restores the original current subject on top. Working with premultiplied RGB and alpha reduces dark-edge artifacts during diffusion.

### Sampling time

For a timeline cooking at 60 Hz:

```text
age(k)          = k × stride cache frames
sample age (s) ≈ age(k) / timeline cook rate
oldest age      = layers × stride / cook rate
trail weight(k) = fade ^ k
```

With eight historical layers and stride four, the nominal history visible in the render spans approximately **0.53 seconds**. A 97-frame cache supports up to a 96-frame delay. Source frame rate and actual cook rate can differ, so duplicate or skipped source frames are possible. Reproducible offline source-time indexing is a separate engineering goal.

At the published showcase resolution of 540×960, a 97-texture RGBA8 cache is roughly 192 MiB of raw pixel storage before additional GPU resources. At the new default portrait resolution of 720×1280, it is roughly 341 MiB; a full 1280×1280 square is roughly 606 MiB. This is a sizing estimate, **not benchmarked memory usage**.

### Native project graph vs source control

The `.toe` and `.tox` are serialized TouchDesigner snapshots. The Python bootstrap, GLSL strings and JSON configuration remain the inspectable source of the generated ECHOFORM network. Git tracks those assets side by side; it does not pretend binary file diffs describe shader changes.

## Sound as a material

**Planned / not yet wired into the current project.**

Sound should be an independent signal that shapes the *meaning of motion*. A bass hit might push the memory outward, a sustained note might let it linger, and the silence between sounds can let the image settle. The desired result is an audiovisual instrument, not a generic frequency bar graph.

### Proposed audio-to-visual architecture

```mermaid
flowchart LR
    subgraph INPUT["Local audio inputs"]
       A["Audio file"]
       B["Audio track of clip"]
       C["Optional live audio input"]
    end
    A --> I["Audio File In CHOP"]
    B --> J["Audio Movie CHOP"]
    C --> K["Audio Device In CHOP"]
    I --> F["Feature extraction"]
    J --> F
    K --> F
    F --> S["Spectrum bands / energy / envelopes / onsets"]
    S --> N["Normalization, attack, release and clamps"]
    N --> R["Artist routing and modulation depth"]
    V["Base visual parameters"] --> R
    R --> P["Effective visual controls"]
    P --> E["ECHOFORM visual engine"]
    E --> O["Preview / coordinated A/V export"]
```

The local audio path can use TouchDesigner's [Audio File In](https://docs.derivative.ca/Audio_File_In_CHOP), [Audio Movie](https://docs.derivative.ca/Audio_Movie_CHOP), [Audio Device In](https://docs.derivative.ca/Audio_Device_In_CHOP), [Audio Spectrum](https://docs.derivative.ca/Audio_Spectrum_CHOP), [Analyze](https://docs.derivative.ca/Analyze_CHOP) and [Lag](https://docs.derivative.ca/Lag_CHOP) operators. These are proposed building blocks, not dependencies currently instantiated in the native project.

### Initial control mappings

| Audio feature | Possible visual effect | Design intent |
| --- | --- | --- |
| Low-frequency energy | Sculpture spacing or trail drift | Let weight and rhythm push a shape through space. |
| Midrange energy | Historical opacity | Keep musical texture visible without erasing the current subject. |
| High-frequency energy | Diffusion radius or future spectral tint | Make delicate textures respond to brightness and detail in the sound. |
| Transient/onset | A short pulse in a bounded effect parameter | Accentuate a moment without constantly flickering. |
| Sustained energy / RMS | Fade or historical persistence | Let the image breathe with the dynamics. |
| Silence | Return toward artist-set base values | A quiet signal should not cause a visual failure or frozen default. |

An audio mapping should produce **bounded modulation around an artist's base value**:

```text
effective(t) = clamp(base + depth × smooth(normalized_feature(t)), min, max)
```

Each source gets an explicit route, depth, attack/release and bypass. Continuous values are smoothed; discrete layer/stride or reset changes require intentional event handling and should not jitter every frame. A prerecorded clip should eventually use source-time-indexed features for repeatable renders. Live audio is optional, permission-controlled, inherently variable and never required for the no-audio demo.

### Care for the audio, care for the video

| Concern | Intended behavior |
| --- | --- |
| Source integrity | Preserve originals; analyze user-selected audio/video non-destructively. |
| Sync | Keep video time, audio sample time and render time distinct. Align features to the visual timeline; measure latency rather than assuming zero. |
| Creative controls | Base values remain visible. Mapping can be bypassed, scaled and tuned; silence restores a useful baseline. |
| Reproducibility | Save feature configuration, parameters, input references and output settings. Offline processing should be deterministic where practical. |
| Export | Explore [Movie File Out TOP](https://docs.derivative.ca/Movie_File_Out_TOP) and [audio/video recording](https://docs.derivative.ca/Recording_Movies_with_Audio) with explicit timestamps and frame rate. Verify sync and duplicate-frame behavior. |
| Privacy | Local-by-default process; only the explicitly authorized, sanitized bike sample is bundled; no passwords, API keys or third-party music. Other user-selected materials stay outside the repository. |

## Bring your own footage

1. Choose a local clip in the component's **Video File (blank = sample)** parameter. Clear it to return to the embedded sample. The Movie File In TOP uses Limit Resolution with a 1280×1280 bounding box, preserving aspect ratio and never enlarging smaller clips. A 16:9 4K source becomes 1280×720; 9:16 becomes 720×1280. The original source is unchanged. The published showcase files remain at their original 540×960 render resolution.
2. Choose an appropriate matte:
   - **0:** straight-alpha RGBA.
   - **1:** premultiplied RGBA.
   - **2:** luma key for a bright subject against a truly dark background.
   - **3:** full frame for source inspection (opaque newest frames can hide the historical overlays).
   - **4:** dark subject against bright background (default for Over the Lens).
3. Set **Tint** to 0 to preserve the source colors, or tune its RGB and strength. Select **Axis** (0 horizontal, 1 vertical), depending on the direction of travel. Turn **Freeze History** off, pulse Reset on both `history` and `volume_history` Cache TOPs, and allow the cache to warm.
4. Adjust the two looks while the clip plays. For a still, freeze the cache and save the sculpture output.

The first version does **not** perform automatic person segmentation or camera stabilization. Complex backgrounds will still need a separate matte; the sample uses a simple contrast heuristic, not subject segmentation. An aligned, numbered RGBA PNG sequence from a local segmentation or matte workflow is a reliable interchange direction, regardless of which model created it.

### Where local ML fits

ECHOFORM's native artist-facing renderer is a distinct application from a future CUDA-enabled offline worker. A local worker could decode footage, track a selected subject, produce aligned alpha frames and preserve exact source timestamps, leaving TouchDesigner to render and compose. This is particularly interesting for a Linux NVIDIA GPU host and an Apple Silicon visual workstation.

```mermaid
flowchart LR
    F["Original local footage"] --> X["Proposed local CUDA worker: decode / segment / track"]
    X --> A["RGBA sequence + timestamp manifest"]
    A --> T["TouchDesigner ECHOFORM"]
    T --> R["Artist-controlled temporal composition"]
```

This proposed boundary keeps the native project usable without any model installation. No CUDA service, AI model, Docker deployment, or cross-host transport is included in this repository today.

## Verification and boundaries

### What is proven now?

| Check | Result |
| --- | --- |
| Python bootstrap entry point | Passed native execution in TouchDesigner 2025.33550 on Apple Silicon macOS |
| Graph integrity | Four original renderers have nine ordered temporal inputs plus source; Time Volume has 24 historical taps across four bounded-sampler passes; no reported native node errors |
| Native render | Four real-media modes visually inspected and exported at 540×960; no node errors reported |
| Scene bypass | Zero historical echo intensity and brightness 1 produced a pixel-identical original frame in the first scene edition |
| Edge feather | Native same-frame comparison at 0 and 60 pixels, visibly dissolving crop edges |
| Serialization | `.toe` and `.tox` successfully saved |
| Regression smoke test | Passed with an API double outside TouchDesigner |
| Portable reopen/import | Native component import passed with embedded portrait and 4K/small fixtures; project shell round-tripped, standalone .toe reopen pending |
| Native motion showcase | Five native 163-frame, 30 fps MP4s and two synchronized comparison clips; visual checks passed |
| History reset, clip cuts, real-footage alpha, interactive Movie File Out export | Separate acceptance tests pending |
| Audio features/modulation/sync | Planned; not yet implemented |

Run the graph-structure smoke test:

```bash
cd touchdesigner
python3 test_graph.py
```

It validates all five branches, chronological sampling, bounded cache and sampler indices, and non-destructive repeated bootstrap behavior. It does **not** execute GLSL or the native TouchDesigner engine.

The README's four effect renders are **actual native output**; the source still shows the original camera viewpoint.

### Repository layout

```text
echoform/
├── README.md
├── docs/
│   └── STARTER.md
├── touchdesigner/
│   ├── bootstrap.py       # creates the graph and embeds GLSL
│   ├── echoform.json      # editable initial configuration
│   └── test_graph.py      # graph-level API-double smoke test
├── projects/
│   ├── ECHOFORM.toe      # native project snapshot
│   └── ECHOFORM.tox      # reusable component snapshot
├── showcase/              # five native MP4 effects + synchronized comparisons and GIFs
├── samples/
│   └── overhead-bike.mp4  # embedded default, replaceable via Video File
└── previews/
    ├── bike_trail.png
    ├── bike_sculpture.png
    ├── scene_trail.png
    ├── scene_sculpture.png
    ├── edge_hard.png
    ├── edge_feathered.png
    └── sample_overhead.png
```

## The road ahead

The goal is a studio-quality creative workflow built incrementally, with visible results at each checkpoint.

| Stage | Direction | Evidence of success |
| --- | --- | --- |
| **01 / Temporal core** | Shared cache, four modes, real bike sample, native exports | **Working prototype**, native PNGs and serialized components |
| **02 / Photographic Time Volume** | Perspective time-plane stack, raw photographic cache, cinematic and isolated looks | **Native verified**, clip, comparison and stills |
| **03 / Real media** | Extend real-media ingest: alpha masks, scene-cut reset, correct premultiplication | Golden alpha test clips, no stale ghosts at cuts, consistent preview |
| **04 / Sound layer** | Local audio inputs, band analysis, envelope smoothing, mapping UI | Synthetic tones/transients and silence select bounded expected controls; bypass works |
| **05 / Creative instrument** | Saved looks, spectral palettes, editable transfer curves, crop/layout, artist-controlled time mapping | A set of reproducible studies with clear parameter presets |
| **06 / Export** | Still, image sequence, synchronized video/audio; repeatable offline rendering | Frame counts, timestamps, sync, replay and output verification |
| **07 / Optional ML** | Local subject tracking and alpha extraction on a separate GPU worker | Evidence-grounded source timestamps, aligned video/mattes; Mac project remains independent |

Potential future explorations include **clip-wide chronophotography**, **temporal offset surfaces**, **motion-aware masks**, **spectral chromatic trails**, and **rhythmic visual compositions**. The fixed-view experiment remains the anchor; camera orbit and true 4D reconstruction are out of scope unless intentionally added later.

## References

- [TouchDesigner overview](https://docs.derivative.ca/TouchDesigner)
- [Cache TOP](https://docs.derivative.ca/Cache_TOP) and [Cache Select TOP](https://docs.derivative.ca/Cache_Select_TOP)
- [GLSL Multi TOP](https://docs.derivative.ca/GLSL_Multi_TOP) and [Writing a GLSL TOP](https://docs.derivative.ca/Write_a_GLSL_TOP)
- [Audio with CHOPs](https://docs.derivative.ca/Creating_Audio_with_CHOPs) and [Recording movies with audio](https://docs.derivative.ca/Recording_Movies_with_Audio)
- [Native project and component formats](https://docs.derivative.ca/File_Types)

This project is published as an evolving technical and artistic experiment. TouchDesigner licensing applies to the host application; no separate project license has been selected yet.

<div align="center">

**ECHOFORM / A study of the present, the traces it leaves, and the sounds that move it.**

</div>
