#!/usr/bin/env bash
# Trees, full build: twigs -> sprays -> meshes -> packed levels -> far pictures. Run each step through tools/slot.sh; the last needs the dev server.
cd /home/user/work/khidki
[ "$1" = all ] && python3 blender/assets/veg_trees_tex.py && python3 blender/assets/veg_spray.py
python3 blender/assets/veg_trees.py 2>&1 | grep -v "Deprec\|use_nodes\|^$" && node blender/assets/veg_trees_pack.mjs && node blender/assets/veg_far_bake.mjs && node blender/assets/veg_trees_pack.mjs
