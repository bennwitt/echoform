# ECHOFORM

**Fixed-view temporal sculpture & motion diffusion studio.** A local, editable TouchDesigner experiment for treating time as a visual material. The two modes use history from one video viewpoint, not a reconstructed 3D scene.

| Temporal diffusion | Space-time sculpture |
|---|---|
| ![Native fading trail](previews/native_trail.png) | ![Native temporal sculpture](previews/native_sculpture.png) |

The example frames above were rendered by TouchDesigner on Apple Silicon, using a synthetic walker. No private footage or external model services are required.

## Architecture

```mermaid
flowchart LR
    D[Procedural GLSL walker] --> S[Source switch]
    V[Local video or alpha sequence] --> M[Matte / premultiply] --> S
    S --> H[97-frame GPU cache]
    H --> T[Current + 8 ordered temporal taps]
    T --> F[GLSL diffusion / age decay]
    T --> G[GLSL sculpture / spatial offset]
    F --> O1[OUT_TRAIL]
    G --> O2[OUT_SCULPTURE]
```

- **Diffusion:** current subject stays sharp; historical shapes become progressively dimmer, softer, and more diffuse.
- **Sculpture:** sampled silhouettes are offset along a fixed spatial axis and can be frozen for stills.
- **Controls:** input, matte mode, history layers and stride, decay, blur, drift, spacing, opacity, softness, freeze, playback.
- **Local-first:** no network services or API keys. Optional segmentation is a separate local pipeline; aligned transparent PNG sequences are a practical interchange format.

## Quick start

1. Install [TouchDesigner](https://derivative.ca/download) (tested with macOS build 2025.33550). The free Non-Commercial edition is sufficient for personal experimentation at the default 960×540.
2. Open [projects/ECHOFORM.toe](projects/ECHOFORM.toe), or drag [projects/ECHOFORM.tox](projects/ECHOFORM.tox) into an existing TouchDesigner project. The component's synthetic walker is the default source.
3. Enter the ECHOFORM component and allow the timeline to play for at least 97 frames. View OUT_TRAIL and OUT_SCULPTURE.
4. To build a new editable graph from source instead, open a fresh project and the Textport, then run this Python one-liner with the absolute path to your cloned repo:

```python
p='/path/to/echoform/touchdesigner/bootstrap.py'; exec(compile(open(p, encoding='utf-8').read(),p,'exec'),dict(globals(),__file__=p,__name__='__main__'))
```

The [starter guide](docs/STARTER.md) explains the controls, source/matte selection, temporal cache, and export workflow.

## Repository layout

- `touchdesigner/`: Python bootstrap with embedded GLSL, JSON defaults, graph smoke test and optional CPU reference renderer.
- `projects/`: native TouchDesigner project and reusable component.
- `previews/`: native renders and separate illustrative CPU references.
- `docs/`: setup and validation details.

## Verification

Native smoke test, 2026-12-30, TouchDesigner 2025.33550 on Apple Silicon macOS: graph built, both branches reported nine correctly ordered inputs at 960×540, no node errors, both synthetic outputs visually rendered and exported as PNG; .toe and .tox successfully serialized. Reopening/importing the serialized files, live footage alpha handling, history reset, performance under load and video export are still unverified.

Graph structure can also be tested without TouchDesigner:

```bash
cd touchdesigner
python3 test_graph.py
```

This uses an API double; it does not compile shaders. The optional CPU reference renderer requires Pillow and is illustrative, not native TouchDesigner output.

## Next experiments

Explore real video and tracked foreground masks, longer source-time sampling, clip-wide still sculpture, history reset across cuts, export presets and integration with a separate local CUDA segmentation worker. No 3D reconstruction or cloud dependency is required for the current experiment.
