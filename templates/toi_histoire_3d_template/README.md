# TOI-Histoire 3D Animated Video + Hybrid Voiceover Template

This folder preserves the reusable `@TOI-Histoire`-style 3D animation template (`unlocked-door-crime`) paired with the `ewu_project_ep2` Kokoro-ONNX (`am_michael` / `af_heart` / `bm_george`) + dark C-minor true-crime underscore audio pipeline.

## Files
- `film_template.py` — Complete 15-shot 3D `toi-histoire` episode script (`sadak`, `kamra`, `ghar` sets, 4 `Toon` characters, camera lerps, props, and expressions).
- `apply_ewu_audio.py` — Standalone script that generates `kokoro_onnx` voiceover lines timed to shot slots, builds the dark C-minor ambient drone + sub-bass hits, normalizes to `-16.0 LUFS`, and muxes onto the rendered MP4.

## Quick Reuse
1. Copy `film_template.py` into a new project folder as `film.py` and customize `LINES`, `cuts`, `people()`, and shots `s1..sN`.
2. Preview with `kahani.py cast <dir>` and `kahani.py pura <dir>`.
3. Render frames with `kahani.py render <dir> --size 1280x720 --workers 4 --budget 540`.
4. Update `SLOTS` and `VIDEO_IN` / `VIDEO_OUT` in `apply_ewu_audio.py` and run `python3 apply_ewu_audio.py`.
