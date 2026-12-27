#!/bin/zsh
# 生成男女两个人体。zsh pipeline/people.sh <Xbot.glb> <MPFB 素材目录>
# Xbot.glb 从 three.js 仓库拿（examples/models/gltf/Xbot.glb）；素材目录见 README「Bodies and motion」。输出 people/。MPFB 装在另一个 Blender 里时设 MPFB_BLENDER
set -e; [[ -f $1 && -d $2 ]] || { echo "用法：people.sh <Xbot.glb> <MPFB 素材目录>"; exit 1; }
X=${1:a}; A=${2:a}; S=${0:a:h}; R=${S:h}; H=$R/work/people; mkdir -p $H $R/people; source $S/env.sh
OUT_DIR=$H MPFB_ASSETS=$A ${MPFB_BLENDER:-$B} -b --python $S/build_human.py > $H/build.log 2>&1 || true
[[ -f $H/h_f.blend && -f $H/h_m.blend ]] || { echo "人体没建成："; grep -vE "^$|^Blender|^Info" $H/build.log | tail -5; exit 1; }
for k in f=1.80 m=1.85; do $B -b $H/h_${k%%=*}.blend --python $S/make_human.py -- $X $H/${k%%=*} ${k##*=} > $H/${k%%=*}.log 2>&1 & done; wait
for f in f_sim f_show m_sim m_show; do [[ -f $H/$f.glb ]] || { echo "$f 没生成，看 $H/${f%%_*}.log"; exit 1; }; done
$PY -I $S/fixmat.py $H/f_show.glb $H/m_show.glb > $H/fix.log; cp $H/{f,m}_{sim,show}.glb $R/people/; echo "人体好了：people/"
