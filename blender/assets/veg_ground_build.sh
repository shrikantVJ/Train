cd /home/user/work/khidki
set +e
date; node blender/assets/veg_ground_pack.mjs --raw; date; U=/blender/assets/veg_ground_view.html; node tools/shot.mjs "$U?lod=0" shots/veg_ground-raw0.png --w 1600 --h 900 --wait 200 || true
[ "$1" = nob ] || python3 blender/assets/veg_ground.py 2>&1 | grep -v "^Fra\|Saved\|^$\|Time:\|^[0-9][0-9]:" | tail -90
date; node blender/assets/veg_ground_pack.mjs; date
U=/blender/assets/veg_ground_view.html
node tools/shot.mjs "$U?lod=0" shots/veg_ground-sheet0.png --w 1600 --h 900 --wait 200 || true
node tools/shot.mjs "$U?lod=1" shots/veg_ground-sheet1.png --w 1600 --h 900 --wait 200 || true
node tools/shot.mjs "$U?lod=2" shots/veg_ground-sheet2.png --w 1600 --h 900 --wait 200 || true
node tools/shot.mjs "$U?field=paddy&n=40&w=24&lod=auto&eye=-2,2.6,4&at=2,.6,-10&sh=30&sun=-30,30,20" shots/veg_ground-f1.png --w 1280 --h 720 --wait 200 || true
date
