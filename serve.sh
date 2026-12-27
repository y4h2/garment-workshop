#!/bin/zsh
# 起服务（只监听 127.0.0.1）。zsh serve.sh <coat|dress> [端口]      coat 默认 18788，dress 默认 18787
R=${0:a:h}; source $R/pipeline/env.sh
case $1 in coat) exec $PY -I $R/coat-editor/server.py ${2:-18788};; dress) exec $PY -I $R/dress-workbench/server.py ${2:-18787};; *) echo "用法：zsh serve.sh <coat|dress> [端口]"; exit 1;; esac
