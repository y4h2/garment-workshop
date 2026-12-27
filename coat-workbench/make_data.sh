#!/bin/bash
# 从编辑器里做好的版本出网页数据：make_data.sh <版本目录>    要 Blender（BLENDER=…）、node、uv
# 版本目录里每件一个文件夹：coat.glb + info.json。下面写的是网页上四件各用哪个版本
set -e; V="$1"; H="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"; trap 'rm -rf "$W"' EXIT
L="fitted:1226-203735:coat flared:1226-224404:coat straight:1226-222327:coat suit:1226-223655:suit"
for i in $L; do IFS=: read -r n v _ <<<"$i"; uv run -q --no-project --with numpy --with pillow python -I "$H/bake.py" "$V/$v/coat.glb" "$V/$v/info.json" "$W/$n" & done; wait
mkdir -p "$H/data"; for i in coat:fitted suit:suit; do k=${i%%:*}; s=${i##*:}; "$B" -b --python-exit-code 1 --python "$H/sdf.py" -- "$W/$s/base.glb" "$W/$s" | grep SDF; cp "$W/$s/base.glb" "$H/data/$k.glb"; cp "$W/$s/sdf.bin" "$H/data/$k-sdf.bin"; cp "$W/$s/sdf.json" "$H/data/$k-sdf.json"; done
for i in $L; do IFS=: read -r n _ b <<<"$i"; s=fitted; [ $b = suit ] && s=suit; rm -rf "$H/data/$n"; node "$H/pack.mjs" "$W/$n" "$W/$s" "$H/data/$n" & done; wait; du -sh "$H/data"
