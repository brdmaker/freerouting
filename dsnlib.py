import math, re
def parse(path):
    s = open(path).read(); i = 0; n = len(s); stack = [[]]
    while i < n:
        c = s[i]
        if c == '(': stack.append([]); i += 1
        elif c == ')': t = stack.pop(); stack[-1].append(t); i += 1
        elif c == '"': j = s.index('"', i+1); stack[-1].append(s[i+1:j]); i = j+1
        elif c.isspace(): i += 1
        else:
            j = i
            while j < n and not s[j].isspace() and s[j] not in '()': j += 1
            stack[-1].append(s[i:j]); i = j
    return stack[0][0]
def sub(t, k): return [x for x in t if isinstance(x, list) and x and x[0] == k]
def f(x): return float(x)
def circ(cx, cy, d, n=32): return [(cx+d/2*math.cos(2*math.pi*t/n), cy+d/2*math.sin(2*math.pi*t/n)) for t in range(n)]
def shape_polys(sh):
    kind, layer, a = sh[0], sh[1], sh[2:]
    if kind == 'circle':
        d = f(a[0]); cx = f(a[1]) if len(a) > 1 else 0; cy = f(a[2]) if len(a) > 2 else 0
        return layer, [circ(cx, cy, d)]
    if kind == 'rect':
        x1, y1, x2, y2 = map(f, a[:4]); return layer, [[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]]
    if kind == 'polygon':
        v = list(map(f, a[1:])); return layer, [list(zip(v[0::2], v[1::2]))]
    if kind == 'path':
        w = f(a[0]); v = list(map(f, a[1:])); p = list(zip(v[0::2], v[1::2])); polys = []
        segs = list(zip(p, p[1:])) if len(p) > 1 else [(p[0], p[0])]
        for (x1,y1),(x2,y2) in segs:
            polys += [circ(x1,y1,w), circ(x2,y2,w)]
            L = math.hypot(x2-x1, y2-y1)
            if L > 0:
                nx, ny = -(y2-y1)/L*w/2, (x2-x1)/L*w/2
                polys.append([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)])
        return layer, polys
    return layer, []
def rot(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)
class Board:
    def __init__(self, path):
        D = parse(path); self.D = D
        st = sub(D, 'structure')[0]
        self.layers = [l[1] for l in sub(st, 'layer')]
        lib = sub(D, 'library')[0]
        pst = {p[1]: p for p in sub(lib, 'padstack')}; imgs = {im[1]: im for im in sub(lib, 'image')}
        self.net_of = {}
        for net in sub(sub(D, 'network')[0], 'net'):
            for pins in sub(net, 'pins'):
                for p in pins[1:]: self.net_of[p] = net[1]
        self.pads = []   # dict(ref,pin,net,layer,poly,center)
        self.place = {}
        for comp in sub(sub(D, 'placement')[0], 'component'):
            for pl in sub(comp, 'place'):
                ref, x, y, side, ang = pl[1], f(pl[2]), f(pl[3]), pl[4], f(pl[5]); self.place[ref] = (comp[1], x, y, side, ang)
                im = imgs.get(comp[1])
                if not im: continue
                for pin in sub(im, 'pin'):
                    ps = pst[pin[1]]; rest = pin[2:]; prot = 0
                    if isinstance(rest[0], list): prot = f(rest[0][1]); rest = rest[1:]
                    pid = rest[0]; lx, ly = f(rest[1]), f(rest[2])
                    for shp in ps[2:]:
                        if not (isinstance(shp, list) and shp[0] == 'shape'): continue
                        layer, polys = shape_polys(shp[1])
                        for poly in polys:
                            q = [rot(p, prot) for p in poly]; q = [(a+lx, b+ly) for a, b in q]
                            if side == 'back':
                                q = [(-a, b) for a, b in q]
                                L = self.layers[-1] if layer == self.layers[0] else self.layers[0] if layer == self.layers[-1] else layer
                            else: L = layer
                            q = [rot(p, ang) for p in q]; q = [(a+x, b+y) for a, b in q]
                            self.pads.append(dict(ref=ref, pin=pid, net=self.net_of.get(f'{ref}-{pid}'), layer=L, poly=q,
                                                  center=(x + rot(((-lx if side == 'back' else lx), ly), ang)[0], y + rot(((-lx if side == 'back' else lx), ly), ang)[1])))
        self.keepouts = []
        for comp in sub(sub(D, 'placement')[0], 'component'):
            pass
def pdist(p, poly):
    best = 1e18
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
        t = 0 if L == 0 else max(0, min(1, ((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
        best = min(best, math.hypot(p[0]-ax-t*dx, p[1]-ay-t*dy))
    return best
def inside(p, poly):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1]+1e-30)+a[0]: c = not c
    return c
def polygap(A, B):
    d = min(min(pdist(p, B) for p in A), min(pdist(p, A) for p in B))
    if any(inside(p, B) for p in A) or any(inside(p, A) for p in B): return 0.0
    return d
