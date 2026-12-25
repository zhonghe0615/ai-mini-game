#!/bin/sh
# 部署用：首页是新街区，原版在 quest.html
set -e
python3 tools/highstreet.py
mkdir -p dist
cp game/street.html dist/index.html
cp game/index.html dist/quest.html
cp game/street.js game/chars.js dist/
