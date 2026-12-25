#!/usr/bin/env python3
"""Cuts a strip of real ground height and land cover along a route and packs it for src/world/terrain/realLand.ts.

Sources (both 15 arc seconds, about 450 m; download the zips yourself, they are 70 and 90 MB):
  height      https://raw.githubusercontent.com/globalmaps/gm_el_v2_east/master/gm_el_v2_02_09.zip   (made from GMTED2010)
              credit "Global Map - Global version - Version 2", Geospatial Information Authority of Japan
  land cover  https://raw.githubusercontent.com/globalmaps/gm_lc_v3/master/gm_lc_v3_1_2.zip
              credit "GLCNMO Version 3 (c) Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations"
Usage: python3 -I tools/terrain/pack_corridor.py <folder with both zips> public/data/route_22102.json.gz public/terrain/corridor_22102.bin.gz
"""
import gzip, io, json, struct, sys, zipfile
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
RES, BLOCK, REACH_KM = 240, 12, 31  # cells per degree, cells per block, half width of the strip


def crop(path, n, s, w, e):
    z = zipfile.ZipFile(path); im = Image.open(io.BytesIO(z.read(z.namelist()[0]))); t = im.tag_v2[33922]
    x, y = round((w - t[3]) * RES), round((t[4] - n) * RES)
    return np.asarray(im.crop((x, y, x + round((e - w) * RES), y + round((n - s) * RES))))


def main(src, route, out):
    p = np.array(json.load(gzip.open(route))['points']).reshape(-1, 3); step = BLOCK / RES
    n = np.ceil((p[:, 0].max() + 0.35) / step) * step; w = np.floor((p[:, 1].min() - 0.35) / step) * step
    br, bc = int(np.ceil((n - p[:, 0].min() + 0.35) / step)), int(np.ceil((p[:, 1].max() + 0.35 - w) / step)); s, e = n - br * step, w + bc * step
    el = crop(f'{src}/gm_el_v2_02_09.zip', n, s, w, e).astype(np.int32); lc = crop(f'{src}/gm_lc_v3_1_2.zip', n, s, w, e).astype(np.uint8)
    # blocks whose centre is within reach of the line
    la = n - (np.arange(br) + 0.5) * step; lo = w + (np.arange(bc) + 0.5) * step; keep = np.zeros((br, bc), bool)
    for a, b, _ in p[::20]:
        keep |= np.hypot((la[:, None] - a) * 111.2, (lo[None] - b) * 111.2 * np.cos(np.radians(a))) < REACH_KM
    el[el < -500] = 0  # open water: sea level here, inland lakes are filled below
    inland = (lc == 20) & (el == 0)
    for _ in range(40):
        if not inland.any(): break
        q = np.pad(el, 1, 'edge'); nb = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]); m = nb.max(0); fill = inland & (m > 0); el[fill] = m[fill]; inland &= ~fill
    m = np.repeat(np.repeat(keep, BLOCK, 0), BLOCK, 1); g = np.where(m, el, 0)
    up = np.vstack([np.zeros((1, g.shape[1]), int), g[:-1]]); left = np.hstack([np.zeros((g.shape[0], 1), int), g[:, :-1]]); ul = np.vstack([np.zeros((1, g.shape[1]), int), left[:-1]])
    r = (g - (left + up - ul))[m]; z = np.where(r >= 0, r * 2, -r * 2 - 1).astype(np.uint16)
    head = json.dumps(dict(north=float(n), west=float(w), res=RES, block=BLOCK, rows=br, cols=bc, cells=int(m.sum()))).encode(); head += b' ' * (-len(head) % 4)
    raw = struct.pack('<I', len(head)) + head + np.packbits(keep, bitorder='little').tobytes() + (z & 255).astype(np.uint8).tobytes() + (z >> 8).astype(np.uint8).tobytes() + lc[m].tobytes()
    with open(out, 'wb') as f: f.write(gzip.compress(raw, 9, mtime=0))
    print(head.decode(), 'blocks', int(keep.sum()), 'bytes', len(gzip.compress(raw, 9)), 'height', g.min(), g.max())


main(*sys.argv[1:])
