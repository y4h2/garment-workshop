# Blender 在哪。别处装的话：export BLENDER=/path/to/Blender；自带的 Python 找不到时再设 BLENDER_PYTHON
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PY=${BLENDER_PYTHON:-$(print -l ${B:h:h}/Resources/*/python/bin/python3.<->(N) | head -1)}
[[ -x $B && -x $PY ]] || { echo "找不到 Blender 5.2（$B）或它自带的 Python（$PY），设 BLENDER / BLENDER_PYTHON"; exit 1; }
