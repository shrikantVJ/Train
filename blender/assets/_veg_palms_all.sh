# Rebuild, pack and screenshot veg_palms in one slot: tools/slot.sh bash blender/assets/_veg_palms_all.sh
cd /home/user/work/khidki
python3 blender/assets/_veg_palms_try.py - 0 2>&1 | grep "LOD\|Error\|line\|EXPORT\|tris"
S() { node tools/shot.mjs "/dev/viewer.html?id=veg_palms&env=day&$1" shots/veg_palms-$2.png --w ${3:-900} --h ${4:-680} --wait 200; }
for l in 0 1 2; do S "lod=$l&eye=2,3,44&at=0,7.5,0&sh=36&fov=42" row$l 1200 620; done
S "part=coconut_a&eye=6,9.5,6&at=1.5,11.5,-0.8&fov=55" coco
S "part=palmyra_a&eye=4,10,4.6&at=0.2,11.3,-0.2&fov=50" palmyra
S "part=banana_clump&eye=3.6,1.6,4&at=0,1.8,0&fov=50" banana
S "part=coconut_c&eye=1.1,1.3,2&at=0,0.8,0&fov=45" base
