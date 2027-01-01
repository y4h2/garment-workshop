#!/bin/bash
# 从编辑器里做好的版本出网页数据：make_data.sh <版本目录> [只做哪几件…]    要 Blender（BLENDER=…）、node、uv
# 版本目录里每件一个文件夹：coat.glb + info.json。下面写的是网页上每件用哪个版本；_d 双排、_p 戗驳、_dp 双排戗驳，除了扣子和领子，参数和原来那件一样
# 不写第二个参数就全部重做；写了就只做那几件，人和碰撞用 data/ 里现成的
set -e; V="$1"; shift; H="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"; trap 'rm -rf "$W"' EXIT
ALL="fitted:1226-203735 flared:1226-224404 straight:1226-222327 suit:1226-223655 suit_d:suit_d suit_p:suit_p suit_dp:suit_dp fitted_d:fitted_d fitted_p:fitted_p fitted_dp:fitted_dp"; L=""
for i in $ALL; do n=${i%%:*}; if [ $# = 0 ] || [[ " $* " == *" $n "* ]]; then L="$L $i"; fi; done; [ -n "$L" ] || { echo "没有这几件：$*"; exit 1; }
wait_all(){ for p in $P; do wait $p; done; P=""; }; P=""
for i in $L; do n=${i%%:*}; v=${i##*:}; uv run -q --no-project --with numpy --with pillow python -I "$H/bake.py" "$V/$v/coat.glb" "$V/$v/info.json" "$W/$n" & P="$P $!"; done; wait_all
mkdir -p "$H/data"; if [ $# = 0 ]; then for i in coat:fitted suit:suit; do k=${i%%:*}; s=${i##*:}; "$B" -b --python-exit-code 1 --python "$H/sdf.py" -- "$W/$s/base.glb" "$W/$s" | grep SDF; cp "$W/$s/base.glb" "$H/data/$k.glb"; cp "$W/$s/sdf.bin" "$H/data/$k-sdf.bin"; cp "$W/$s/sdf.json" "$H/data/$k-sdf.json"; done; fi
for k in coat suit; do mkdir -p "$W/sdf-$k"; cp "$H/data/$k-sdf.bin" "$W/sdf-$k/sdf.bin"; cp "$H/data/$k-sdf.json" "$W/sdf-$k/sdf.json"; done
for i in $L; do n=${i%%:*}; k=coat; [[ $n == suit* ]] && k=suit; rm -rf "$H/data/$n"; node "$H/pack.mjs" "$W/$n" "$W/sdf-$k" "$H/data/$n" & P="$P $!"; done; wait_all; du -sh "$H/data"
