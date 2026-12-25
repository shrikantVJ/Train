#!/usr/bin/env bash
# Full build after veg_trees_tex.py: impostor tiles, meshes, packed LODs. Run: tools/slot.sh bash blender/assets/veg_trees_build.sh
cd /home/user/work/khidki; [ "$1" = imp ] && python3 blender/assets/veg_trees_soft.py imp all
python3 blender/assets/veg_trees.py 2>&1 | grep -v "Deprec\|use_nodes\|^$" && node blender/assets/veg_trees_pack.mjs
