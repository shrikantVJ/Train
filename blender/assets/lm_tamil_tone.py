"""Balances the baked light stored in an lm_tamil GLB in place: python3 lm_tamil_tone.py <in.glb> <out.glb>.
Floodlit towers are brighter at the foot than COLOR_0 can hold, so lamp light is rolled off, evened out with height and given one warm tint per building."""
import json, struct, sys, numpy as np
b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); base = 28 + n
K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); CT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8}
def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = K[a['type']]; t = CT[a['componentType']]; assert not v.get('byteStride') or v['byteStride'] == k * np.dtype(t).itemsize; return np.frombuffer(b, t, a['count'] * k, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
TINT = dict(rajagopuram_srirangam=(1.12, .86, .55), meenakshi_gopuram=(1.10, .90, .64), gopuram_small=(1.12, .86, .54)); GAIN = dict(rockfort_trichy=3.2, temple_village=2.2, church_village=2.0, mosque_small=2.4)
done = set()
for m in J['meshes']:
    name = m['name'].replace('_mesh', '')
    for p in m['primitives']:
        a = p['attributes']; i = a['COLOR_0']
        if i in done: continue
        done.add(i); c = acc(i); t = c.dtype; mx = 1. if t == np.float32 else float(np.iinfo(t).max); x = c.astype(np.float64) / mx; z = acc(a['POSITION'])[:, 1]; E = x[:, :3] ** 2 * 4; L = E.mean(1)
        if name in TINT: H = dict(rajagopuram_srirangam=72, meenakshi_gopuram=52, gopuram_small=26)[name]; L2 = L * (1 + 2.2 * np.clip(z / H, 0, 1)); L2 = 1.75 * L2 / (L2 + 1.1); E = L2[:, None] * np.array(TINT[name])
        else: g = L * GAIN.get(name, 1); s = np.where(L > 1e-6, 1.9 * g / (g + 1.2) / np.maximum(L, 1e-6), 0); E = E * s[:, None]
        x[:, :3] = np.sqrt(np.clip(E / 4, 0, 1)); x[:, 3] = np.clip(x[:, 3], 0, 1) ** .75; c[:] = (x * mx).astype(t) if mx > 1 else x.astype(t)
# Drop faces that no light ever reaches (buried ends of ornaments, wall insides) and round UVs so they compress well.
cut = tot = 0
for m in J['meshes']:
    for p in m['primitives']:
        a = p['attributes']; x = acc(a['COLOR_0']); dead = (x.astype(np.float64).max(1) / (1. if x.dtype == np.float32 else np.iinfo(x.dtype).max)) < 2e-3; I = J['accessors'][p['indices']]; v = J['bufferViews'][I['bufferView']]; t = {5125: np.uint32, 5123: np.uint16}[I['componentType']]
        ix = np.frombuffer(b, t, I['count'], base + v.get('byteOffset', 0) + I.get('byteOffset', 0)); F = ix.reshape(-1, 3); k = ~dead[F].all(1); G = F[k].copy(); tot += len(F); cut += len(F) - len(G); ix[:G.size] = G.ravel(); I['count'] = int(G.size); I.pop('min', None); I.pop('max', None)
        u = acc(a['TEXCOORD_0']); q = 4096. if J['materials'][p['material']]['name'].startswith('lmt_') else 128.; u[:] = np.round(u * q) / q
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (n - len(js)); assert len(js) == n; b[20:20 + n] = js; print(f'dropped {cut} unlit of {tot} tris')
open(sys.argv[2], 'wb').write(b); print('toned', len(done), 'primitives')
