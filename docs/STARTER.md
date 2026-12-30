# ECHOFORM — TouchDesigner starter

**固定視点 / Fixed-view temporal sculpture.** An editable GPU node network for creative space-time effects. Not literal 4D reconstruction, orbiting, or camera stabilization.

## Start with Over the Lens

1. Install [TouchDesigner](https://derivative.ca/download) and activate the appropriate license. Tested on macOS Apple Silicon, build 2025.33550.
2. Open [ECHOFORM.toe](../projects/ECHOFORM.toe) or import [ECHOFORM.tox](../projects/ECHOFORM.tox) into a project.
3. Enter the ECHOFORM Base COMP and play the timeline. Allow at least 97 cook frames for the cache to fill. Inspect all five outputs: `OUT_TRAIL`, `OUT_SCULPTURE`, `OUT_SCENE_TRAIL`, `OUT_SCENE_SCULPTURE`, `OUT_TIME_VOLUME`.
4. The blank **Video File (blank = sample)** field plays the embedded [Over the Lens](../samples/overhead-bike.mp4) sample, Benn Witt jumping a fixed camera on his mountain bike. The updated project is configured to render the portrait sample at 720×1280; the published showcase remains 540×960.
5. Save a separate project copy before experimenting. The original published sample is not modified.

## Replace the sample

Select ECHOFORM and open the **Echoform** custom parameter page. In **Video File (blank = sample)** choose a local MP4/MOV or an image sequence supported by Movie File In TOP. Clear the field to return to Over the Lens. No rewiring, new source switch, cloud service or prerequisite AI model.

Choose a matte appropriate for the new footage:

| Matte | Use |
| --- | --- |
| 0 | Straight-alpha RGBA, if a foreground alpha already exists |
| 1 | Premultiplied RGBA |
| 2 | Bright subject against a dark background |
| 3 | Full-frame inspection; opaque frames hide echoes |
| 4 | Dark subject against bright sky or background (default) |

Adjust **Luma threshold**, **Luma softness**, and **Silhouette tint strength** / RGB. Set tint strength to zero to preserve source color. Select **Temporal axis** 0 horizontal or 1 vertical. Complex backgrounds require a separately prepared matte; no person segmentation is bundled. An aligned RGBA PNG sequence is a reliable interchange format for a future local segmentation worker. Verify that the codec actually retains alpha.

The input is constrained to a 1280×1280 bounding box while preserving aspect ratio. Smaller clips remain at native size; larger supported clips are scaled down, not stretched or cropped. For an already-open older project, select `movie_input`, open its Common page, set Output Resolution to Limit Resolution and both dimensions to 1280. After changing the file or matte, switch Freeze History off, pulse Reset on both `history` and `volume_history` Cache TOPs, and play forward to warm the buffer. Reset at discontinuities or loops to avoid old frames contaminating a new scene. The rolling cache is not saved through reopen.

## Five looks, two temporal histories

- **OUT_TRAIL**: historical positions fade and soften; the present remains sharp.
- **OUT_SCULPTURE**: earlier silhouettes are spatially offset along the chosen axis. Freeze History to hold a composition, adjust parameters, and save a frame.
- **OUT_SCENE_TRAIL** and **OUT_SCENE_SCULPTURE**: composite the same temporal echoes over the original photographic scene, restoring the live foreground last. Use the **Scene** page to vary echo intensity and background brightness; intensity 0 with brightness 1 restores the original. Freeze History pauses the source too, so the entire frame holds together.

- **OUT_TIME_VOLUME**: up to 24 true photographic past samples plus the live frame, projected as transparent perspective planes along a controllable time axis. Open the **Time Volume** custom page for slice count, stride, X/Y depth direction, recession, tilt, exposure, shadow lift, context, wireframe, glow and edge fade. Set grid and camera context to zero for isolated chronophotography. Freeze History also freezes the photographic cache. See the [new native showcase](../README.md#phase-02--photographic-time-volume).

The four original outputs use Layers = 1–8 past echoes plus the current frame. Stride = 1–12 cache frames. Eight echoes at stride 4 and 60 Hz span approximately 0.53 seconds. Source frame rate may differ from cook rate; this is not guaranteed source-time indexing. Trail Fade, Blur and Drift control softness, falloff and offset. Sculpture Opacity, Spacing and Softness control stronger overlapping exposures. Negative spacing/drift reverses displacement; large offsets may clip.

```
embedded sample / chosen movie
    -> movie_input -> movie_matte -> history [97 GPU textures]
        -> age_00..08 -> diffusion_trail -> OUT_TRAIL
                      -> time_sculpture  -> OUT_SCULPTURE
                      -> scene_trail + original -> OUT_SCENE_TRAIL
                      -> scene_sculpture + original -> OUT_SCENE_SCULPTURE
```

The four original renderers share nine ordered inputs plus the original movie for palette sampling and scene composites, oldest blended first, current subject last. Premultiplied edge filtering reduces dark fringes. At 720×1280, the raw RGBA8 cache estimate is ~341 MiB; square 1280×1280 is ~606 MiB. The new photographic cache is separate and doubles those raw estimates when both histories run. GPU allocations differ.

## Psychedelic spectrum and edge continuity

Open the **Palette** custom parameter page. Default mode 0 samples broad source colors to choose a complementary hue anchor or falls back to the chosen hue for a near-neutral frame. Set hue rotation, spectrum hue travel, saturation, canvas contrast and spectrum color mix. Mode 1 is a manual spectrum, 2 is alternating complementary hues, and 3 is monochrome. All modes are artist-adjustable.

**Source frame edge feather** fades historical pixels close to the actual camera-frame border before their displaced position is sampled. Default 60 px; 0 recreates the hard cutoff. **Oldest echo taper** lets the end of the visible history soften. For longer trails, raise Stride and Trail Fade or Sculpture Opacity; reduce taper. Missing off-camera pixels are not reconstructed. See the [same-frame comparison](../README.md#edge-aware-temporal-memory).

## Build from source

Clone the complete repository (including the sample). In a fresh TouchDesigner project open **Dialogs → Textport and DATs**, switch to Python and run:

```python
p='/path/to/echoform/touchdesigner/bootstrap.py'; exec(compile(open(p, encoding='utf-8').read(),p,'exec'),dict(globals(),__file__=p,__name__='__main__'))
```

Replace the placeholder path. Repeat builds create fresh components rather than overwriting an existing one. The bootstrap embeds the sample bytes and shader DATs; `echoform.json` sets defaults. To change default maximum resolution, update the JSON before rebuilding. Keep within the license limits.

## Verify / make your own study

- Native demo verified on macOS: all four real-media output frames saved across the two native builds, no reported child operator errors, native project and reusable component serialized. Time Volume rendered and the component imported with all five outputs verified at 720×1280, 1280×720, and 640×480. See the [actual previews](../README.md#two-ways-to-see-time).
- If the output is black, check the movie input and ensure it is playing during the jump; much of the opening shot is intentionally empty sky. Check the matte TOP's source and adjust the mode/threshold. If a shader reports an error, inspect its pixel DAT and uniform vector names.
- Ensure the four original GLSL Multi TOPs have nine age-ordered inputs and the original movie as input ten. The Time Volume branch separately chains four GLSL passes, each with at most eight inputs and 24 historical slices in total. Run `python3 touchdesigner/test_graph.py` from the repo root to check graph structure without TouchDesigner.
- To capture a still, freeze the cache and use the output TOP's save image command. For motion, use Movie File Out TOP / Export Movie. Verify frame rate and actual exported frames. The [native motion showcase](../README.md#watch-over-the-lens) is verified via frame-indexed exports; interactive Movie File Out and alternate alpha codecs still need separate acceptance tests.
- Audio-reactive mapping, synchronized AV export, scene-cut detection, and local ML matte extraction are future work, not bundled functionality.

See the [main README](../README.md) for architecture, creative controls, audio roadmap and known boundaries.
