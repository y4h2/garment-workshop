# Examples

Two finished garments you can rebuild from this repository. Each folder holds the parameters (`example.json`) and pictures of the result.

The finished GLBs aren't here, because they carry the Mixamo skeleton and motion (see [THIRD_PARTY.md](../THIRD_PARTY.md)). To rebuild them, first make the bodies as described under "Bodies and motion" in the [main README](../README.md).

## Dress

![Front shorter than back, magnolia print, walking and running](dress/preview.gif)

A princess-line dress with a magnolia print, 60 cm skirt in front and 96 cm at the back.

```bash
zsh serve.sh dress
```

Open http://127.0.0.1:18787/?example, or press the "例子" (example) button on the page. You can edit the pattern from there without the bodies. "做成能动的" (make it move) builds the animated GLB into `dress-workbench/out/`; it took about 80 seconds on an Apple M5 Max.

## Coat

![Straight coat over a sweater and jeans, walking and running](coat/preview.gif)

A straight long coat with two buttons done up, over a sweater and jeans. While running, 4 of 80 checked frames still have the front edge cutting into the trousers.

```bash
zsh serve.sh coat
```

In a second terminal:

```bash
curl -s localhost:18788/fit -H 'content-type: application/json' -d @examples/coat/example.json
```

Open http://127.0.0.1:18788/ to watch the progress and see the coat. The GLB ends up in `coat-editor/versions/`. The first build took about 5 minutes on the same machine; later ones reuse the sweater and jeans.
