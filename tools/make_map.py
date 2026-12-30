#!/usr/bin/env python3
"""Cut a guide's offline base map out of Natural Earth (public domain). Standard library only.

  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/nvkelso/natural-earth-vector ne
  git -C ne checkout HEAD -- geojson/ne_10m_{land,minor_islands,lakes,rivers_lake_centerlines,roads,admin_1_states_provinces_lines}.geojson
  python3 tools/make_map.py ne/geojson WEST SOUTH EAST NORTH maps/PLACE.base.json
"""
import json, os, sys

LAYERS = [('land', 'land'), ('minor_islands', 'land'), ('lakes', 'water'),
          ('rivers_lake_centerlines', 'river'), ('admin_1_states_provinces_lines', 'border'), ('roads', 'road')]

def cross(a, b, axis, v):
    t = (v - a[axis]) / (b[axis] - a[axis])
    return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]

def clip_ring(ring, box):
    pts = [p[:2] for p in ring[:-1]]
    for axis, v, keep in ((0, box[0], 1), (0, box[2], -1), (1, box[1], 1), (1, box[3], -1)):
        out = []
        for i, b in enumerate(pts):
            a = pts[i - 1]
            ina, inb = (a[axis] - v) * keep >= 0, (b[axis] - v) * keep >= 0
            if ina != inb: out.append(cross(a, b, axis, v))
            if inb: out.append(b)
        pts = out
        if not pts: return None
    return pts + [pts[0]] if len(pts) > 2 else None

def clip_line(line, box):
    parts, cur = [], []
    for a, b in zip(line, line[1:]):
        a, b, t0, t1 = a[:2], b[:2], 0.0, 1.0
        for axis, lo, hi in ((0, box[0], box[2]), (1, box[1], box[3])):
            d = b[axis] - a[axis]
            if d == 0:
                if not lo <= a[axis] <= hi: t0, t1 = 1, 0
                continue
            u, w = sorted(((lo - a[axis]) / d, (hi - a[axis]) / d))
            t0, t1 = max(t0, u), min(t1, w)
        if t0 >= t1:
            if cur: parts.append(cur); cur = []
            continue
        at = lambda t: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
        if not cur: cur = [at(t0)]
        cur.append(at(t1))
        if t1 < 1: parts.append(cur); cur = []
    if cur: parts.append(cur)
    return parts

def main(src, w, s, e, n, dst):
    box, feats = [float(x) for x in (w, s, e, n)], []
    rnd = lambda pts: [[round(x, 4), round(y, 4)] for x, y in pts]
    for name, kind in LAYERS:
        with open(os.path.join(src, f'ne_10m_{name}.geojson')) as f: data = json.load(f)
        for ft in data['features']:
            g = ft['geometry']
            if not g: continue
            c = g['coordinates']
            if 'Polygon' in g['type']:
                for poly in ([c] if g['type'] == 'Polygon' else c):
                    rings = [clip_ring(r, box) for r in poly]
                    if rings[0]:
                        feats.append({'type': 'Feature', 'properties': {'k': kind},
                                      'geometry': {'type': 'Polygon', 'coordinates': [rnd(r) for r in rings if r]}})
            else:
                for line in ([c] if g['type'] == 'LineString' else c):
                    for part in clip_line(line, box):
                        feats.append({'type': 'Feature', 'properties': {'k': kind},
                                      'geometry': {'type': 'LineString', 'coordinates': rnd(part)}})
    with open(dst, 'w') as f:
        json.dump({'type': 'FeatureCollection', 'bbox': box, 'source': 'Natural Earth 1:10m', 'features': feats}, f, separators=(',', ':'))
    print(len(feats), 'features,', os.path.getsize(dst) // 1024, 'KB')

if __name__ == '__main__':
    if len(sys.argv) != 7: sys.exit(__doc__)
    main(*sys.argv[1:])
