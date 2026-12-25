#!/usr/bin/env bash
# full build in one slot: bake + export 3 LODs, assemble, a few real-time shots
cd /home/user/work/khidki; V='http://127.0.0.1:5173'
python3 blender/assets/props_urban.py "$@" 2>&1 | grep --line-buffered -vE "^(Fra|Info|  )|INFO|^$" && node blender/assets/props_urban_src/finish.mjs -v
