#!/bin/zsh
# rebuilds the player models. needs Blender, python with numpy, scipy, scikit-image, and the CC0 bundle "Human Base Meshes 1.4.1" from blender.org
# usage: ROOFTOP_WORK=dir make.sh   (dir holds dl/x/... = the unpacked bundle, and old/ = index.html and model-*.json of commit 69a007d, whose afro and twist hair is refitted)
set -e; H=${0:A:h}; PUB=$H/../../public; BL=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; PY=${PYTHON:-python3}; mkdir -p $ROOFTOP_WORK/out
b(){ $BL -b --factory-startup --disable-autoexec -P "$@" }
[ -f $ROOFTOP_WORK/base.npz ] || b $H/dump.py
[ -f $ROOFTOP_WORK/w1.npy ] || b $H/weights.py
cd $H; $PY -B fit.py; $PY -B cloth.py
b $H/build.py -- $ROOFTOP_WORK/out; b $H/pack.py -- $ROOFTOP_WORK/out/res.pkl $ROOFTOP_WORK/old $PUB; b $H/../hair.py
