#!/usr/bin/env python3
"""Check a routed board for vias under (or touching) pads.

  python3 -I check_via_in_pad.py board.dsn board.ses [--touch] [--ses-only]

Reads the pads from the DSN (positions, shapes, sides), the vias the router wrote to the SES and the vias already in
the DSN wiring (KiCad's own, fixed; skip them with --ses-only), and reports:
  IN-PAD   via centre inside a pad outline (any layer: a via goes through all layers)
  HOLE     the drill hole overlaps a pad
  TOUCH    (with --touch) via copper overlaps a pad without the centre being inside it
Exit code 1 if any IN-PAD or HOLE (or TOUCH with --touch) is found. Same-net and other-net pads are both reported.
Needs dsnlib.py next to this file. Coordinates in mm. A quick geometric check, not a DRC: run KiCad's DRC as well.
"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsnlib import Board, parse, sub, f, inside, pdist, circ

def main(argv):
    args = [a for a in argv[1:] if not a.startswith('--')]
    touch = '--touch' in argv
    if len(args) != 2: sys.exit(__doc__)
    B = Board(args[0]); S = parse(args[1])
    routes = sub(S, 'routes')[0]
    res = f(sub(routes, 'resolution')[0][2])      # units per um (SES), e.g. 10
    pads = B.pads
    vias = []
    if '--ses-only' not in argv:
        for w in sub(B.D, 'wiring'):
            for v in sub(w, 'via'):
                m = re.search(r'_(\d+):(\d+)_um', v[1])
                dia, drill = (float(m.group(1)), float(m.group(2))) if m else (600.0, 300.0)
                nm = [x[1] for x in sub(v, 'net')]
                vias.append(dict(net=nm[0] if nm else '?', x=f(v[2]), y=f(v[3]), dia=dia, drill=drill, name=v[1], src='DSN'))
    for net in sub(sub(routes, 'network_out')[0], 'net'):
        for v in sub(net, 'via'):
            m = re.search(r'_(\d+):(\d+)_um', v[1])
            dia, drill = (float(m.group(1)), float(m.group(2))) if m else (600.0, 300.0)
            vias.append(dict(net=net[1], x=f(v[2]) / res, y=f(v[3]) / res, dia=dia, drill=drill, name=v[1], src='SES'))
    bad = []
    for v in vias:
        c = (v['x'], v['y'])
        for p in pads:
            q = p['poly'][0]
            if abs(q[0] - c[0]) > 6000 or abs(q[1] - c[1]) > 6000: continue
            kind = None
            if inside(c, p['poly']): kind = 'IN-PAD'
            elif pdist(c, p['poly']) < v['drill'] / 2: kind = 'HOLE'
            elif touch and pdist(c, p['poly']) < v['dia'] / 2 - 5: kind = 'TOUCH'   # 5 um tolerance: rounding
            if kind:
                bad.append((kind, v, p)); break
    print(f"{len(vias)} vias checked against {len(pads)} pads")
    for kind, v, p in bad:
        same = 'same net' if p['net'] == v['net'] else 'OTHER NET'
        print(f"  {kind:6s} [{v['src']}] via {v['name']} net {v['net']} at ({v['x']/1000:.3f}, {v['y']/1000:.3f}) mm  in {p['ref']}-{p['pin']} ({p['net']}, {p['layer']}) [{same}]")
    n = {k: sum(1 for b in bad if b[0] == k) for k in ('IN-PAD', 'HOLE', 'TOUCH')}
    print('IN-PAD %d  HOLE %d  TOUCH %d' % (n['IN-PAD'], n['HOLE'], n['TOUCH']))
    print('OK: no vias under pads' if not bad else 'FAIL: vias under pads found')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
