#!/usr/bin/env bash
# Full rebuild of lm_tamil: textures, three authored and baked levels, packed LODs. Run: tools/slot.sh bash blender/assets/lm_tamil_build.sh   (about 15 to 20 min)
set -e; cd /home/user/work/khidki; python3 blender/assets/lm_tamil_tex.py; python3 blender/assets/lm_tamil.py --level all "$@"; bash blender/assets/lm_tamil_pack.sh
