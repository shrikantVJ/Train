"""Rail geometry graph: merges raw line features into one routable network. Input GeoJSON is untrusted data; only numbers are read."""
import json, math, heapq
from collections import defaultdict
K = 111195.0
def hv(a, b):
    """metres between (lon, lat) pairs, equirectangular"""
    return K * math.hypot(a[1] - b[1], (a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)))

class RailNet:
    def __init__(self, path, link_m=90.0):
        self.xy, self.adj, key = [], [], {}
        def node(p):
            k = (round(p[0] * 2e4), round(p[1] * 2e4))  # about 5 m
            i = key.get(k)
            if i is None: i = key[k] = len(self.xy); self.xy.append((p[0], p[1])); self.adj.append([])
            return i
        ends = []
        for f in json.load(open(path))['features']:
            g = f.get('geometry')
            if not g: continue
            for l in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
                pts = [l[0][:2]]
                for q in l[1:]:  # long straights get extra vertices so stations and junctions can attach
                    d = hv(pts[-1], q); n = int(d // 250); a = pts[-1]
                    pts += [(a[0] + (q[0] - a[0]) * i / (n + 1), a[1] + (q[1] - a[1]) * i / (n + 1)) for i in range(1, n + 1)] + [q[:2]]
                ids = [node(p) for p in pts]
                for a, b in zip(ids, ids[1:]):
                    if a != b: d = hv(self.xy[a], self.xy[b]); self.adj[a].append((b, d)); self.adj[b].append((a, d))
                ends += [ids[0], ids[-1]]
        self.cell = 0.01; self.grid = defaultdict(list)
        for i, p in enumerate(self.xy): self.grid[(int(p[0] / self.cell), int(p[1] / self.cell))].append(i)
        # join dead ends to whatever track lies within link_m (or further, at a price, for gaps in the survey)
        self.links = 0
        for e in set(ends):
            if len(self.adj[e]) > 1: continue
            nb = {b for b, _ in self.adj[e]}
            for d, i in self.near(self.xy[e], 700)[:60]:
                if i == e or i in nb: continue
                if d > link_m and self._hop(e, i, d * 4 + 200): break
                w = d * (1.2 if d <= link_m else 3); self.adj[e].append((i, w)); self.adj[i].append((e, w)); self.links += 1
                break
        self._comp()
    def _hop(self, a, b, lim): return self.route([(a, 0)], {b: 0}, lim) is not None
    def _comp(self):
        self.comp = [-1] * len(self.xy); self.size = []
        for s in range(len(self.xy)):
            if self.comp[s] >= 0: continue
            c = len(self.size); st = [s]; self.comp[s] = c; n = 0
            while st:
                u = st.pop(); n += 1
                for v, _ in self.adj[u]:
                    if self.comp[v] < 0: self.comp[v] = c; st.append(v)
            self.size.append(n)
    def near(self, p, r):
        cx, cy, k = int(p[0] / self.cell), int(p[1] / self.cell), int(r / (self.cell * K * 0.85)) + 1; o = []
        for x in range(cx - k, cx + k + 1):
            for y in range(cy - k, cy + k + 1):
                for i in self.grid.get((x, y), ()):
                    d = hv(p, self.xy[i])
                    if d <= r: o.append((d, i))
        o.sort(); return o
    def route(self, src, dst, limit, goal=None):
        """src [(node, cost)], dst {node: cost}; A* when goal (lon, lat) given. Returns (cost, nodes)"""
        h = (lambda i: max(0.0, hv(self.xy[i], goal) - 2500)) if goal else (lambda i: 0.0)
        best, prev, q = {}, {}, []
        for n, c in src:
            if c < best.get(n, 1e18): best[n] = c; prev[n] = -1; heapq.heappush(q, (c + h(n), c, n))
        fin = None
        while q:
            f, c, u = heapq.heappop(q)
            if fin and f >= fin[0]: break
            if f > limit: break
            if c > best[u]: continue
            if u in dst and (fin is None or c + dst[u] < fin[0]): fin = (c + dst[u], u)
            for v, w in self.adj[u]:
                nc = c + w
                if nc < best.get(v, 1e18): best[v] = nc; prev[v] = u; heapq.heappush(q, (nc + h(v), nc, v))
        if not fin: return None
        o = []; u = fin[1]
        while u != -1: o.append(u); u = prev[u]
        return fin[0], o[::-1]
if __name__ == '__main__':
    import time; t = time.time(); n = RailNet('/tmp/dl/rw/dr.geojson'); print('nodes', len(n.xy), 'km', sum(w for a in n.adj for _, w in a) / 2000, 'links', n.links, 'comps', sorted(n.size)[-12:], len(n.size), time.time() - t)
    for nm, p in dict(MDU=(78.1105, 9.9197), DG=(77.982, 10.359), TPJ=(78.685, 10.795), ALU=(79.079, 11.14), VRI=(79.33, 11.505), VM=(79.499, 11.942), CGL=(79.98, 12.693), CJ=(79.71, 12.83), TRT=(79.61, 13.178), RU=(79.514, 13.65), HX=(78.83, 14.46), GTL=(77.37, 15.17), RC=(77.35, 16.2), WADI=(76.99, 17.06), SUR=(75.894, 17.664), DD=(74.58, 18.464), PUNE=(73.874, 18.528), LNL=(73.408, 18.75), KJT=(73.32, 18.91), KYN=(73.13, 19.235), LTT=(72.89, 19.07)).items(): r = n.near(p, 3000); print(nm, r[0][0] if r else None, n.comp[r[0][1]] if r else None)
