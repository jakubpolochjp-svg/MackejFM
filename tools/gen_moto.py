#!/usr/bin/env python3
"""moto_simple_1.obj -> fm-data/moto.js  (FM_MOTO: kompaktní geometrie po dílech, barvy podle dílů).
Souřadnice hry: model míří do -Z, Y nahoru, 1 jednotka = 1 m. Měřítko S a počátek jsou odvozené z OBJ."""
import sys, json, base64, struct, collections, math

SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/moto/moto_simple_1.obj'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/proj/Frydek-Mistek-v6-portable/fm-data/moto.js'
S = .29                       # OBJ jednotky -> metry (kolo ø 2.3 -> .67 m, délka 7.9 -> 2.3 m)
X0, Y0 = .9, 2.2              # střed rozvoru, výška terénu (spodek kol)
FWD = (-1.55, 3.35)           # střed předního kola (x,y v OBJ)
REAR = (3.35, 3.35)
HEAD = (-.35, 5.0)            # osa řízení (x,y v OBJ)

def hexrgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
CH, DK, BL = '#c9ced2', '#2b2d31', '#141517'
COL = {  # (objekt, materiál) -> barva ; objekt = prefix před "_Cylinder/_Cube"
    'Exhaust_left': CH, 'Exhaust_right': CH,
    'Engine_1': '#585c61', 'Engine_2': '#585c61', 'Engine_3': '#6a6e73', 'Engine_4': '#585c61', 'Engine_5': '#6a6e73', 'Engine_6': '#74787d',
    'Main_shaft': '#4b4e53', 'Gas_Tank': '#b3201f', 'Seat': '#17171a',
    'Steering': '#1b1c1f', 'Brake': '#b8bdc2', 'Gauges': '#1d1f22', 'Headlight': '#cfd4d8',
    'Front_lights': '#cfd4d8', 'Front_bumper_left': '#b2b7bc', 'Front_bumper_right': '#b2b7bc',
    'Rear_bumper_left': '#3a3d41', 'rea_bumper_right': '#3a3d41', 'Front_water': '#3f4247', 'Rear_water': '#2d2f33',
    'Licence_plate': '#efece0', 'Rear_light': '#3a3a3d',
    'Front_wheel': BL, 'Rear_wheel': BL, 'Front_wheel_inside': '#8b9196', 'Rear_wheel_inside': '#8b9196',
}
MATCOL = {('Front_wheel', 'engine'): '#aab0b5', ('Rear_wheel', 'engine'): '#aab0b5',   # obruč
          ('Steering', 'seat'): '#0f0f10', ('Gauges', 'gauge'): '#8fc3dc'}
HEADM = {('Headlight', 'front_light'), ('Front_lights', 'flash')}
TAILM = {('Rear_light', 'rear_light')}

pos, nor = [], []
objs = collections.OrderedDict()
cur = mat = None
for l in open(SRC):
    t = l.split()
    if not t: continue
    if t[0] == 'v': pos.append(tuple(map(float, t[1:4])))
    elif t[0] == 'vn': nor.append(tuple(map(float, t[1:4])))
    elif t[0] == 'o':
        cur = t[1]; mat = None
    elif t[0] == 'usemtl': mat = t[1]
    elif t[0] == 'f':
        name = cur.split('_Cylinder')[0].split('_Cube')[0]
        if name == 'Plane': continue
        objs.setdefault(name, []).append((mat, [tuple(int(a) if a else 0 for a in (x.split('/') + ['', ''])[:3:2]) for x in t[1:]]))
# každý face: (mat, [(vi, ni)...])

def role(name):
    if name in ('Front_wheel', 'Front_wheel_inside'): return 'fwheel'
    if name in ('Rear_wheel', 'Rear_wheel_inside'): return 'rwheel'
    if name in ('Front_bumper_left', 'Front_bumper_right', 'Front_water', 'Headlight', 'Front_lights', 'Steering', 'Brake', 'Gauges'): return 'fork'
    return 'body'

groups = {k: {'v': {}, 'p': [], 'n': [], 'c': [], 'i': []} for k in ('body', 'fork', 'fwheel', 'rwheel', 'head', 'tail')}
origin = {'body': (0, 0, 0), 'fork': (HEAD[0], HEAD[1]), 'fwheel': FWD, 'rwheel': REAR, 'head': (HEAD[0], HEAD[1]), 'tail': (0, 0)}

def local(p, key):
    o = origin[key]
    x, y, z = p
    if key == 'body' or key == 'tail':
        return (z * S, (y - Y0) * S, (x - X0) * S)
    ox, oy = o
    # fork/head: souřadnice relativně k ose řízení, ta leží v (HEAD[0]-X0, HEAD[1]-Y0) vůči tělu ; wheel relativně ke středu kola
    return (z * S, (y - oy) * S, (x - ox) * S)

for name, faces in objs.items():
    base = role(name)
    for m, f in faces:
        key = base
        if (name, m) in HEADM: key = 'head'
        elif (name, m) in TAILM: key = 'tail'
        col = hexrgb(MATCOL.get((name, m), COL.get(name, '#888888')))
        g = groups[key]
        idx = []
        for vi, ni in f:
            k = (vi, ni, col)
            if k not in g['v']:
                g['v'][k] = len(g['p']) // 3
                lp = local(pos[vi - 1], key)
                nx, ny, nz = nor[ni - 1] if ni else (0, 1, 0)
                ln = (nz, ny, nx)   # stejná permutace jako u pozic
                g['p'] += [round(lp[0] * 1000), round(lp[1] * 1000), round(lp[2] * 1000)]
                g['n'] += [round(c * 127) for c in ln]
                g['c'] += list(col)
            idx.append(g['v'][k])
        for a in range(1, len(idx) - 1):
            g['i'] += [idx[0], idx[a], idx[a + 1]]

def b64(fmt, arr): return base64.b64encode(struct.pack('<%d%s' % (len(arr), fmt), *arr)).decode()
out = {}
for k, g in groups.items():
    if not g['i']: continue
    nv = len(g['p']) // 3
    out[k] = {'p': b64('h', g['p']), 'n': b64('b', g['n']), 'c': b64('B', g['c']), 'i': b64('H' if nv < 65536 else 'I', g['i']), 'i32': nv >= 65536, 'nv': nv, 'nt': len(g['i']) // 3}
# poloha pivotů vůči tělu (m): [x, y, z]
def piv(o): return [0, round((o[1] - Y0) * S, 4), round((o[0] - X0) * S, 4)]
meta = {'S': S, 'fork': piv(HEAD), 'fwheel': piv(FWD), 'rwheel': piv(REAR), 'tire': round(1.15 * S, 4), 'wb': round((REAR[0] - FWD[0]) * S, 3)}
open(OUT, 'w').write('window.FM_MOTO=' + json.dumps({'meta': meta, 'g': out}, separators=(',', ':')) + ';\n')
print({k: (v['nv'], v['nt']) for k, v in out.items()}, meta, 'bytes', len(open(OUT).read()))
