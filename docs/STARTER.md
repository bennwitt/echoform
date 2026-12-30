# ECHOFORM — TouchDesigner starter / v0.1

**固定視点 / Fixed-view temporal sculpture.** An editable GPU node network for two creative 4-D (space + time) effects. Not 3-D reconstruction, orbiting, or camera-motion compensation.

## Get running
1. Install TouchDesigner 2025.33550 or later for macOS from https://derivative.ca/download. Free noncommercial is sufficient for this 960×540 default (limited to 1280×1280). Activate your free key.
2. Unzip this package to a local folder. Keep `bootstrap.py` and `echoform.json` together. Open TouchDesigner and start a new empty/default project.
3. Open Dialogs > Textport and DATs > Textport. Paste the following one-line Python command, replacing the folder path with the actual location of the extracted script:

   ```python
   p='/path/to/echoform/touchdesigner/bootstrap.py'; exec(compile(open(p, encoding='utf-8').read(),p,'exec'),dict(globals(),__file__=p,__name__='__main__'))
   ```

   Use a plain path without a trailing backslash. This builds an `ECHOFORM` Base COMP under `/project1` (or the root if absent); repeat runs create a new component, not overwrite old edits. Enter it to see the editable node graph.
4. Verify the synthetic moving walker is visible in both OUT nodes. Allow at least 97 TouchDesigner frames to populate the full cache; viewer(s) must be cooking. Play timeline. Save As... `Echoform.toe`. Use right-click Base COMP > Save Component for a reusable `.tox` if desired. A native .toe/.tox must be serialized by TouchDesigner; this starter includes the bootstrap source instead.

## Two modes
- **OUT_TRAIL**: crisp current subject, previous positions progressively fade and soften into tinted temporal residue.
- **OUT_SCULPTURE**: history is geometrically offset left or right in the fixed frame, sampled silhouettes rendered in sequence. Freeze History to capture a still; right-click output viewer and save image or use the project export options. This is a bounded temporal-window composition, not a whole-clip 3D volume.

## Using your footage
Select the ECHOFORM component and edit custom pages **Echoform**, **Trail**, **Sculpture**, including Video File (local MP4/MOV or a numbered sequence supported by Movie File In TOP), Source=1 and Matte mode:
- 0: existing straight-alpha RGBA (local foreground segmentation/transparent video).
- 1: existing premultiplied RGBA.
- 2: luma matte for a bright subject on a genuinely dark background. Key and Feather adjust threshold/softness. This is a heuristic, not AI person segmentation.
- 3: pass-through full frame (opaque newest frame hides echoes; useful to check source).

For normal backgrounds, prepare aligned RGBA frames with the original local ECHOFORM segmentation pipeline on Tawagoto (e.g., SAM-based tracked matte) and feed the result into the Mac. No model installation or cloud calls in this package; verify whether your particular codec retains alpha. A numbered PNG sequence is a reliable cross-host interchange format. **No AI subject detection is bundled.** Inputs are intentionally limited to 960×540 baseline while preserving aspect. Update `echoform.json` before bootstrapping to change preview caps (keep ≤1280 in free edition); change output resolution on source nodes later if desired.

After changing video/matte/source, set Freeze off, pulse Reset on the history Cache TOP, play enough frames to fill sample offsets. Pause movie or enable Freeze History to hold an image; the cache does not preserve previous frames through .toe reopen. Reopening needs playback and warm-up. A loop or scene cut can retain history across the cut; reset history manually. For a point in a clip, scrub/seek before the desired window, play forward, freeze at endpoint. Stride is **TouchDesigner cache frames**, not guaranteed source frames. At 60Hz stride=6 means ~0.1 seconds between echoes (~0.8s through all 8); stride=12 gives ~1.6s if real-time and capture kept pace. Slower playback provides denser samples; if the source is 30fps at 60Hz, repeated frames are expected.

## Knobs
- Layers: 1–8 historical echoes plus current; Stride: 1–12 cache frames.
- Trail Fade: exponential decay per age; Blur: increased sampling radius for older echoes; Drift: deliberate horizontal offset separate from actual subject motion.
- Sculpture Opacity: slower age falloff; Spacing: stronger horizontal displacement; Softness: modest oldest-layer blur for a ribbed/exposure effect.
- Negative Spacing/Drift reverses direction. Large displacement clips subjects at frame edges by design. Keep camera fixed for clean silhouettes.

## Dataflow
```
demo_walk ------                 choose_source -> history [97 GPU textures] -> age_00..08
movie_input -> movie_matte / matte + premultiplication             |    |
                                                    diffusion_trail    time_sculpture
                                                           |             |
                                                     OUT_TRAIL     OUT_SCULPTURE
```
There is one shared GPU cache, two GLSL Multi TOPs and explicit ordered taps. Oldest samples composite first, newest subject last. Transparent-edge blur is premultiplied. Approximate raw cache at 960×540 RGBA8: 192 MiB, plus input/output textures and renderer overhead. Reduce source cap or cache size only if also maintaining the capture span (largest delay = 8 × Stride).

## VERIFY on your Mac (TouchDesigner runtime required)
This package was syntax-checked as Python and the synthetic reference composition was checked separately; the TD-specific API and shaders are grounded in the official documentation, but **The mock test did not run TouchDesigner; a separate native smoke test now passed on macOS (see root README).**. First-run acceptance:
1. The bootstrap must build without an exception, and `diffusion_trail.inputs` and `time_sculpture.inputs` must each be exactly nine taps, age zero through eight.
2. Inspect GLSL TOP middle-click info or Info DAT for shader compilation messages. If red: verify Pixel Shader points to *_pixel DAT, Vector 0 Name is `uLook` (or `uKey` / `uTime`), and all parameters exist; do not assume a checkerboard is a render.
3. Moving demo must show a solid current figure and faded past images. Increase/decrease Fade/Blur/Spacing; confirm output changes. Freeze History stops capture, and changing sculpture spacing should still alter the frozen composition.
4. Feed a real, transparent clip and verify alpha against the matte TOP (straight/premult as appropriate). Test a clip cut, reset, warm up, confirm no stale ghosts from the previous clip. Test actual export with the TouchDesigner Movie File Out TOP or Export Movie dialog; check saved files visually. The free tier limits output.
5. Save as a new .toe; reopen; replay/warm up, repeat. No automatic media export, no automatic install or contact with external systems.

## Primary references
- https://derivative.ca/UserGuide/Cache_TOP
- https://derivative.ca/UserGuide/Cache_Select_TOP
- https://derivative.ca/UserGuide/GLSL_Multi_TOP
- https://docs.derivative.ca/Write_a_GLSL_TOP
- https://derivative.ca/UserGuide/Connector_Class
- https://docs.derivative.ca/Movie_File_In_TOP
- https://docs.derivative.ca/Export_Movie_Dialog

## Current boundaries
Prototype, not feature-complete product. Rolling cache is local to TD; macOS-native renderer does not need CUDA. Later: optional separate Linux Docker segmentation service, more samples/longer capture, clip-wide offline sculpture, per-channel color/rim/glow, reproducible source-time indexing and export presets. Original task requires fixed-view, not 3D orbit. The reference PNGs are separate CPU illustrative outputs, not screenshots or claims of TouchDesigner rendering.
