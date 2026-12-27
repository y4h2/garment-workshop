# Third-party files

Checked on 2026-12-26.

## In this repository

| Files | Source | License | How it was checked |
| --- | --- | --- | --- |
| `vendor/three/*.js` | three.js r170 (npm `three` 0.170.0). In `GLTFLoader.js` one import path was changed from `../utils/` to `./`. | MIT, text in `vendor/three/LICENSE` | Compared with the npm package: the other files are identical |
| `dress-workbench/data/body.glb` | A body generated with MPFB 2.0.17 from MakeHuman system assets: `young_asian_female` skin, `ponytail01`, `eyebrow001`, `eyelashes01`, `low-poly` eyes, `shoes01` | CC0 1.0 | Each asset's own file header or the asset pack's index says CC0. MPFB's license makes no claim on its output. |
| `dress-workbench/data/sdf.bin`, `sdf.json` | Distance field computed from the same body | CC0 1.0 | Derived from the row above |
| `coat-editor/data/pants_measure.npz` | Measurements and surface points of the male body, built from the same asset pack | CC0 1.0 | Derived |

`body.glb` is a static mesh. `bake_body.py` bakes the pose and removes the skeleton, so no Mixamo rig or motion is left in it. The pose itself was matched to the X Bot rest pose.

## Made for this project

- `pipeline/art/*.png` and `dress-workbench/art/*.jpg`: textile artwork generated with Codex image generation. The original PNGs carry OpenAI's C2PA marker for AI-generated images; the JPEGs are scaled copies. Released under this repository's MIT License.
- All other textures are computed by `pipeline/tex_*.py`.
- `pipeline/tailor/concept_measurements.json`: proportions measured from concept drawings made the same way (same C2PA marker).
- `examples/*/preview.*`: renders of finished garments. The characters are the MPFB bodies above, posed with Mixamo motion. No model or animation data is included.

No font files are included. The pages use fonts already on the reader's system.

## Not included: you supply these

| What | Why it isn't here |
| --- | --- |
| `Xbot.glb` (character, skeleton, idle/walk/run) | It comes from Mixamo. [Adobe's FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) allows royalty-free use in personal and commercial projects such as films, games and illustrations, and doesn't mention passing on the files themselves. A longer FAQ on the [Adobe community forum](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775) says the raw character and animation files may not be distributed, so they are left out here. |
| `people/*.glb` | Built locally by `pipeline/people.sh`. The `_sim` files carry Mixamo motion, and all four carry the X Bot skeleton. |
| Finished GLBs (`versions/`, `out/`, `web/`) | They carry the same skeleton and motion. Using them inside a game or film is one thing, publishing them as asset files is another. |
| GarmentCode pattern samples | Not needed. Set `GARMENTCODE_DIR` if you want to sew them. |
| MPFB (GPLv3) and Blender (GPL) | Installed separately. |
