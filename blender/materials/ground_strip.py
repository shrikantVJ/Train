"""Packs the ground sets the terrain shader uses into tall strips, one square per layer, so land needs three requests instead of forty.
python3 blender/materials/ground_strip.py   ->  public/textures/ground_{512,1024}_{a,n,o}.webp   a: colour; n: normal xy + height; o: roughness, cavity
Layer order must match LAYERS in src/world/terrain/material.ts."""
import json, os
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'public', 'textures')
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heights')
LAYERS = ['soil_red', 'soil_black', 'grass_dry', 'grass_green', 'paddy_mud', 'gravel', 'sand', 'asphalt', 'soil_weeds', 'rock_granite', 'rock_basalt', 'rock_sandstone']


def norm01(h): a, b = np.percentile(h, (1, 99)); return np.clip((h - a) / (b - a), 0, 1)


for S, q in ((512, (74, 66, 60)), (1024, (70, 60, 52))):
    A, NN, O = [], [], []
    for n in LAYERS:
        o = lambda p, m='RGB': np.asarray(Image.open(f'{D}/{n}_{p}.webp').convert(m).resize((S, S), Image.LANCZOS), np.float32) / 255
        a, nr, orm = o('a'), o('n'), o('orm'); g = f'{H}/{n}_h.webp'; h = np.asarray(Image.open(g).convert('L').resize((S, S), Image.LANCZOS), np.float32) / 255 if os.path.exists(g) else norm01(orm[..., 0] * .7 + a.mean(-1) * .5)
        A.append(a); NN.append(np.dstack([nr[..., 0], nr[..., 1], h])); O.append(np.dstack([orm[..., 1], orm[..., 0], orm[..., 0]]))
    for nm, x, k in (('a', A, q[0]), ('n', NN, q[1]), ('o', O, q[2])):
        f = f'{D}/ground_{S}_{nm}.webp'; Image.fromarray((np.concatenate(x) * 255 + .5).clip(0, 255).astype(np.uint8)).save(f, 'WEBP', quality=k, method=6); print(f, os.path.getsize(f) // 1024, 'KB')
