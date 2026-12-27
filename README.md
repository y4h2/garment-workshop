# garment-workshop

Clothes for 3D characters, made the way real clothes are made: draw flat pattern pieces, sew the edges together, let the cloth hang on a body. The result is a GLB with idle, walk and run that plays in three.js.

![Dress example: standing, walking, running](examples/dress/preview.jpg)

![Coat example: standing, walking, running](examples/coat/preview.jpg)

Both are in [`examples/`](examples/), with moving pictures and the commands to rebuild them.

There are three parts:

| Folder | What it does | Needs |
| --- | --- | --- |
| [`dress-workbench/`](dress-workbench/) | A princess-line dress in the browser. Drag a slider or a point on a pattern piece and the cloth follows live. | A browser. Blender only for "make it move". |
| [`coat-editor/`](coat-editor/) | A coat or suit jacket, a top, and jeans or suit trousers on a male body: sliders, live pattern view, version history, automatic clipping check. | Blender and the bodies below |
| [`pipeline/`](pipeline/) | The scripts both of them call: pattern → sewing → cloth simulation → skeletal animation → GLB. Also makes two skirts and three trouser cuts from the command line. | Blender and the bodies below |

The interfaces, code comments and log messages are in Chinese. The coat editor also has an English interface: add `?lang=en` to its address.

## Install

Tested on macOS (Apple Silicon) with Blender 5.2 only. The texture scripts call `sips`, which only exists on macOS.

1. Install [Blender 5.2](https://www.blender.org/download/). If it isn't in `/Applications`, set `BLENDER=/path/to/Blender`.
2. Install `ffmpeg` if you want to repaint the coat or record videos.
3. Clone this repository.

You can try the dress right away:

```bash
zsh serve.sh dress
```

Open http://127.0.0.1:18787/. Everything except the "做成能动的" (make it move) button works at this point.

## Bodies and motion

To make anything that walks, you need two bodies with motion. They aren't in the repository, because the motion comes from Mixamo and its raw files may not be redistributed (see [THIRD_PARTY.md](THIRD_PARTY.md)). You build them once on your own machine:

1. Install the MPFB extension in Blender (Preferences → Get Extensions). I used MPFB 2.0.17 in Blender 4.5; if yours lives in a different Blender from the one that does the sewing, set `MPFB_BLENDER=/path/to/that/Blender`.
2. Download and unzip the [MakeHuman system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html).
3. Download [Xbot.glb](https://github.com/mrdoob/three.js/blob/dev/examples/models/gltf/Xbot.glb) from the three.js examples.

```bash
zsh pipeline/people.sh <Xbot.glb> <unzipped assets folder>
```

This writes four files into `people/`. Git ignores them. Please keep it that way.

## Run

**Dress workbench**: `zsh serve.sh dress [port]`, default port 18787.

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
- `pipeline/qa/*.sh`, `dress-workbench/shot.sh` and `anim.sh` drive a browser through the `ego-browser` command, which you probably don't have. `pipeline/art_codex.sh` needs the Codex CLI. Making clothes needs neither.
- `pipeline/tailor/ruler.py` measures three specific concept drawings that aren't included. It's kept to show where `concept_measurements.json` came from.

## Tests

The dress solver can be checked without a browser (Node 22 or later):

```bash
node dress-workbench/tests/sim_check.mjs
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
