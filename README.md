# garment-workshop

Clothes for 3D characters, made the way real clothes are made: draw flat pattern pieces, sew the edges together, let the cloth hang on a body. The result is a GLB with idle, walk and run that plays in three.js.

**Try it in your browser** (nothing to install): [the dress](https://dress.thought2x.com) or [the coats and suit jacket](https://dress.thought2x.com/coat/)

![Dress example: standing, walking, running](examples/dress/preview.jpg)

![Coat example: standing, walking, running](examples/coat/preview.jpg)

Both are in [`examples/`](examples/), with moving pictures and the commands to rebuild them.

## What you can do

| Feature | Where | What happens | Time |
| --- | --- | --- | --- |
| Design a dress live | dress page | Drag a slider or a point on a pattern piece. The cloth on the body follows while you drag. | instant |
| Choose or upload a print | dress page | The print is laid on the flat pieces, so it breaks at the seams as on real cloth. | instant |
| Make the dress move | dress page, "做成能动的" | Blender sews the pieces and simulates idle, walk and run. You get a GLB and a clipping check. | about 80 s |
| Design a coat, suit jacket, top or trousers | coat page | Sliders, style buttons and a live pattern view. "站姿试穿" sews one piece on a standing body as a draft (build an outfit once first). | not timed |
| Make the outfit move | coat page, "做成能动的" | Same as the dress, for all layers together. Every result is kept as a version you can go back to. | about 5 min |
| Skirts and trouser outfits | command line | Two skirts and three trouser cuts with fixed parameters. | about 2 min for the pleated skirt |
| Check any finished garment for clipping | command line | Counts places where the body or inner layers cut through the cloth. | under 1 min |

Times are from an Apple M5 Max.

Code comments and log messages are in Chinese, and so are both pages by default when you run them locally. The dress page also comes in English and Japanese (menu in the top bar). So does the coat page.

## What to install

You only need the rows for the features you want.

| | Dress: design live | Dress: make it move | Coats and trousers | Skirts (command line) |
| --- | --- | --- | --- | --- |
| A desktop browser with WebGL | yes | yes | yes | no |
| Blender 5.2 | yes, see below | yes | yes | yes |
| Two bodies with motion ([how](#bodies-and-motion)) | no | yes | yes | yes |
| macOS | see below | see below | yes | see below |

- **[Blender 5.2](https://www.blender.org/download/)** does the sewing and the cloth simulation. Its bundled Python also runs both local servers, so there are no Python packages to install. If Blender isn't in `/Applications`, set `BLENDER=/path/to/Blender`.
- **No Blender yet?** The live dress page needs nothing from it. Any Python 3.9 or later can serve the page: `python3 dress-workbench/server.py`.
- **macOS**: everything was tested on macOS (Apple Silicon) only. Coats call `sips`, which only exists there. The rest has no known macOS dependency but hasn't been tried elsewhere. The `.sh` scripts need `zsh`.
- **Already included**: three.js, the fabric prints, and a still body for the dress page. There is no `npm install`.

Only for extras:

| Tool | For |
| --- | --- |
| `ffmpeg` | putting your own artwork on a finished coat (`pipeline/art.py`, `glb.py`) and the video scripts |
| Node 22 or later | the solver tests |
| `ego-browser`, Codex CLI | the author's screenshot and image-generation scripts; you don't need them to make clothes |

## Quick start

```bash
git clone https://github.com/y4h2/garment-workshop.git
```

```bash
cd garment-workshop && zsh serve.sh dress
```

Open http://127.0.0.1:18787/ and drag something. Press "例子" to load the dress in the picture above. Everything except "做成能动的" works at this point.

## Bodies and motion

To make anything that walks, you need two bodies with motion. They aren't in the repository, because the skeleton and motion come from Mixamo and shouldn't be passed on as raw files (see [THIRD_PARTY.md](THIRD_PARTY.md)). You build them once on your own machine:

1. Install the MPFB extension in Blender (Preferences → Get Extensions). I used MPFB 2.0.17 in Blender 4.5; if yours lives in a different Blender from the one that does the sewing, set `MPFB_BLENDER=/path/to/that/Blender`. MPFB inside Blender 5.2 is untested.
2. Download and unzip the [MakeHuman system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html).
3. Download [Xbot.glb](https://github.com/mrdoob/three.js/blob/dev/examples/models/gltf/Xbot.glb) from the three.js examples.

```bash
zsh pipeline/people.sh <Xbot.glb> <unzipped assets folder>
```

This writes four files into `people/`. Git ignores them. Please keep it that way.

## How it works

```
pattern pieces → sewn onto the body → cloth simulated for idle, walk, run
              → motion compressed to bones → GLB → clipping check
```

| Folder | Role |
| --- | --- |
| [`dress-workbench/`](dress-workbench/) | The dress page and its server. Live cloth runs in the browser; the server is only used for "make it move". |
| [`coat-workbench/`](coat-workbench/) | The coat page: three coats and a suit jacket, reshaped live in the browser. The fitted coat and the suit also come double-breasted and with peak lapels. Starts from coats already finished in the coat editor. |
| [`coat-editor/`](coat-editor/) | The coat page and its server. |
| [`pipeline/`](pipeline/) | The Blender and Python scripts both servers call. |
| [`examples/`](examples/) | One dress and one coat you can rebuild. |

**There is no AI in this process.** Everything runs on your computer, with no network calls and no API key. AI was used to write the code (Claude) and to draw the fabric prints (Codex). An AI agent can still operate the coat editor for you: it accepts the same parameters over a local HTTP call, shown below.

## Run

**Dress workbench**: `zsh serve.sh dress [port]`, default port 18787.

**Both pages as a static site**: `python3 dress-workbench/build_site.py` (needs Pillow) writes `_site/`, which any static host can serve: the dress at the root, the coats under `coat/`, with one top bar for all five garments (`nav.js`, `nav.css`). Look at it locally with `python3 dress-workbench/serve_site.py _site 8000`. "Fit map" colors the garment by how far the cloth is pulled sideways and how far it hangs from the body; pointing at a pattern piece lights it up on the body, and the other way round (`fit.js`, `fitui.js`). It has everything except "make it move". The live page is deployed with `wrangler deploy` from `dress-workbench/`; change the name and domain in `wrangler.jsonc` to use your own.

**Coat page data**: `coat-workbench/make_data.sh <versions folder>` rebuilds its data from finished coats (needs Blender, Node and uv); add names such as `suit_d suit_p` to do only those (`_d` double-breasted, `_p` peak lapels, `_dp` both). Collar, pockets and buttons follow the cloth; they are not redrafted, and the figure only stands.

**Coat editor**: `zsh serve.sh coat [port]`, default port 18788. A fresh clone has no versions, so the page starts empty. Press "做成能动的" once, or do the same from the command line:

```bash
curl -s localhost:18788/fit -H 'content-type: application/json' -d '{"mode":"full","name":"my coat","p":{"coat":{"hem":100}}}'
```

```bash
curl -s localhost:18788/state
```

`state` reports progress, errors, and the clipping check of every version. Parameter names, ranges and defaults are in `coat-editor/params.json`; edit `gen_params.py` and run it to change them.

**Skirts and trousers** (command line only). For example, the pleated school skirt:

```bash
for s in sew sim pipe; do zsh pipeline/outfits.sh $s nB; done
```

The result is `web/nB.glb`. The other outfit names are listed at the top of `pipeline/outfits.sh`.

**Clipping check** on any finished GLB:

```bash
MODE=coat NF=80 /Applications/Blender.app/Contents/MacOS/Blender -b --python pipeline/poke_h.py -- path/to/coat.glb
```

`[cross]` lines count trouser, shoe and skin faces that intersect the coat. `[poke]` lines count points of the inner layers showing through it. Use `MODE=body` for the body against the clothes.

Both servers listen on 127.0.0.1 only and have no login. Don't expose them to the internet.

## Known issues

- The motion is baked in. A new animation needs a new simulation; clothes in the finished GLB don't react to anything.
- The coat editor only has the male body, and the dress only the female one.
- Running still has a few clipping frames: the coat's front edge swings between the knees, and a hand can brush the coat.
- The suit jacket is newer and rougher than the coat: the top of the back vent bulges a little, the chest pocket sits too far out, and the second button doesn't show.
- The dress has no zip and no lining. A V-neck stops at 15 cm because the body has a dark underlayer below that.
- `pipeline/tailor/ruler.py` measures three specific concept drawings that aren't included. It's kept to show where `concept_measurements.json` came from.

## Tests

The dress solver can be checked without a browser (Node 22 or later):

```bash
node dress-workbench/tests/sim_check.mjs
node dress-workbench/tests/fit_check.mjs      # fit map: red when too tight, green when not
node coat-workbench/tests/sim_check.mjs fitted   # or flared, straight, suit, and suit_dp etc.
```

`range_check.mjs <i> <n>` runs every slider at both ends, split into `n` parts; lines marked ✗ are failures.

## License

The code, pattern parameters and textile artwork are under the [MIT License](LICENSE). The artwork was made with an AI image generator, so some countries may not recognize copyright in it at all; whatever rights exist are licensed under MIT.

Third-party files and the CC0 body data keep their own licenses, listed in [THIRD_PARTY.md](THIRD_PARTY.md).

## Credits

- [TY (@dycwjb5992363)](https://x.com/dycwjb5992363), whose cloth posts started this.
- [FormFabric](https://github.com/nodemode-dev/formfabric) (Apache-2.0): matching points on both sides of a seam, and the fabric table behind the stiffness targets. No code was copied.
- [GarmentCode](https://github.com/maria-korosteleva/GarmentCode) (MIT): `pipeline/lib/gc_pattern.py` reads its JSON pattern files. None are included.
- [MPFB / MakeHuman](https://static.makehumancommunity.org/mpfb.html) for the bodies and [three.js](https://github.com/mrdoob/three.js) for display.
