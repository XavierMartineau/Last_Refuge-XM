"""Minimal GLB writer + procedural geometry (numpy only)."""
import numpy as np, json, struct, io, math
from PIL import Image

# ---------------------------------------------------------------- matrices
def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1.0])
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def C(*ms):
    r = np.eye(4)
    for m in ms: r = r @ m
    return r
def frame(origin, u, v, n):
    m = np.eye(4); m[:3, 0] = u; m[:3, 1] = v; m[:3, 2] = n; m[:3, 3] = origin; return m
def align_y(d):
    """rotation matrix taking +Y to unit vector d"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    y = np.array([0, 1.0, 0]); v = np.cross(y, d); c = float(np.dot(y, d))
    m = np.eye(4)
    if np.linalg.norm(v) < 1e-9:
        if c < 0: m[1, 1] = -1; m[0, 0] = -1
        return m
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    m[:3, :3] = np.eye(3) + vx + vx @ vx * (1 / (1 + c))
    return m
def quat_from_m3(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2; w = .25 * s; x = (m[2, 1] - m[1, 2]) / s; y = (m[0, 2] - m[2, 0]) / s; z = (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; w = (m[2, 1] - m[1, 2]) / s; x = .25 * s; y = (m[0, 1] + m[1, 0]) / s; z = (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; w = (m[0, 2] - m[2, 0]) / s; x = (m[0, 1] + m[1, 0]) / s; y = .25 * s; z = (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; w = (m[1, 0] - m[0, 1]) / s; x = (m[0, 2] + m[2, 0]) / s; y = (m[1, 2] + m[2, 1]) / s; z = .25 * s
    return [float(x), float(y), float(z), float(w)]
def look_quat(eye, target, up=(0, 1, 0)):
    """quaternion orienting -Z toward target (cameras/spots)"""
    f = np.asarray(target, float) - np.asarray(eye, float); f /= np.linalg.norm(f)
    up = np.asarray(up, float)
    if abs(np.dot(f, up)) > .999: up = np.array([0, 0, -1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    return quat_from_m3(np.stack([r, u, -f], 1))

# ---------------------------------------------------------------- geometry
class Geom:
    def __init__(s, p, n, uv, idx):
        s.p = np.asarray(p, np.float32); s.n = np.asarray(n, np.float32)
        s.uv = np.asarray(uv, np.float32); s.idx = np.asarray(idx, np.uint32).reshape(-1, 3)

def box_geom(sx, sy, sz, tile=1.0):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    P, N, U, I = [], [], [], []
    faces = [  # normal, u-axis, v-axis
        ((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
        ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
        ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
    h = np.array([hx, hy, hz])
    for n, u, v in faces:
        n, u, v = map(np.array, (n, u, v))
        c = n * h; du = u * h; dv = v * h
        lu = 2 * np.abs(du).sum(); lv = 2 * np.abs(dv).sum()
        b = len(P)
        for a, bb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            P.append(c + a * du + bb * dv); N.append(n)
            U.append(((a + 1) / 2 * lu / tile, (1 - (bb + 1) / 2) * lv / tile))
        I += [b, b + 1, b + 2, b, b + 2, b + 3]
    return Geom(P, N, U, I)

def plane_geom(w, h, rect=(0, 0, 1, 1)):
    u0, v0, u1, v1 = rect
    P = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    U = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
    return Geom(P, [(0, 0, 1)] * 4, U, [0, 1, 2, 0, 2, 3])

def cyl_geom(r0, r1, h, seg=16, caps=True, tile=1.0, inside=False):
    P, N, U, I = [], [], [], []
    slope = (r0 - r1) / h
    circ = 2 * math.pi * max(r0, r1)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg; ca, sa = math.cos(a), math.sin(a)
        n = np.array([ca, slope, sa]); n /= np.linalg.norm(n)
        if inside: n = -n
        for y, r in ((-h / 2, r0), (h / 2, r1)):
            P.append((ca * r, y, sa * r)); N.append(n); U.append((i / seg * circ / tile, (h / 2 - y) / tile))
    for i in range(seg):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3
        I += ([a, d, b, a, c, d] if inside else [a, b, d, a, d, c])
    if caps:
        for y, r, s in ((-h / 2, r0, -1), (h / 2, r1, 1)):
            if r <= 0: continue
            c0 = len(P); P.append((0, y, 0)); N.append((0, s, 0)); U.append((.5, .5))
            for i in range(seg + 1):
                a = 2 * math.pi * i / seg
                P.append((math.cos(a) * r, y, math.sin(a) * r)); N.append((0, s, 0)); U.append((.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)))
            for i in range(seg):
                if s > 0: I += [c0, c0 + 2 + i, c0 + 1 + i]
                else: I += [c0, c0 + 1 + i, c0 + 2 + i]
    return Geom(P, N, U, I)

def torus_geom(R, r, su=32, sv=10, arc=2 * math.pi):
    P, N, U, I = [], [], [], []
    for i in range(su + 1):
        a = arc * i / su; ca, sa = math.cos(a), math.sin(a)
        for j in range(sv + 1):
            b = 2 * math.pi * j / sv; cb, sb = math.cos(b), math.sin(b)
            P.append(((R + r * cb) * ca, (R + r * cb) * sa, r * sb)); N.append((cb * ca, cb * sa, sb)); U.append((i / su * 4, j / sv))
    for i in range(su):
        for j in range(sv):
            a = i * (sv + 1) + j; b = a + sv + 1
            I += [a, b, a + 1, b, b + 1, a + 1]
    return Geom(P, N, U, I)

def annulus_geom(r0, r1, seg=64, reps=12):
    P, N, U, I = [], [], [], []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg; ca, sa = math.cos(a), math.sin(a)
        for k, r in enumerate((r0, r1)):
            P.append((ca * r, sa * r, 0)); N.append((0, 0, 1)); U.append((i / seg * reps, k))
    for i in range(seg):
        a = 2 * i; I += [a, a + 3, a + 2, a, a + 1, a + 3]
    return Geom(P, N, U, I)

def sphere_geom(r, su=16, sv=10):
    P, N, U, I = [], [], [], []
    for j in range(sv + 1):
        t = math.pi * j / sv
        for i in range(su + 1):
            p = 2 * math.pi * i / su
            n = (math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p))
            P.append(tuple(r * c for c in n)); N.append(n); U.append((i / su, j / sv))
    for j in range(sv):
        for i in range(su):
            a = j * (su + 1) + i; b = a + su + 1
            I += [a, a + 1, b, a + 1, b + 1, b]
    return Geom(P, N, U, I)

def octa_geom(r):
    """tiny low-poly rivet (octahedron, 8 faces, flat normals)"""
    v = [np.array(p, float) * r for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    faces = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]
    P, N, U, I = [], [], [], []
    for a, b, c in faces:
        n = np.cross(v[b] - v[a], v[c] - v[a]); n /= np.linalg.norm(n); k = len(P)
        P += [tuple(v[a]), tuple(v[b]), tuple(v[c])]; N += [tuple(n)] * 3; U += [(0, 0), (1, 0), (.5, 1)]; I += [k, k + 1, k + 2]
    return Geom(P, N, U, I)

def extrude_geom(poly, depth, tile=1.0):
    """extrude convex/simple 2D polygon (x,y) along z (front +z). Fan-triangulated caps (convex only)."""
    poly = np.asarray(poly, float); n = len(poly)
    P, N, U, I = [], [], [], []
    for z, s in ((depth / 2, 1), (-depth / 2, -1)):
        b = len(P)
        for x, y in poly: P.append((x, y, z)); N.append((0, 0, s)); U.append((x / tile, -y / tile))
        for i in range(1, n - 1): I += ([b, b + i, b + i + 1] if s > 0 else [b, b + i + 1, b + i])
    for i in range(n):
        a, c = poly[i], poly[(i + 1) % n]; e = c - a; L = np.linalg.norm(e)
        nn = np.array([e[1], -e[0], 0]) / L
        b = len(P)
        for (x, y), z in ((a, depth / 2), (c, depth / 2), (c, -depth / 2), (a, -depth / 2)):
            P.append((x, y, z)); N.append(nn)
        U += [(0, 0), (L / tile, 0), (L / tile, depth / tile), (0, depth / tile)]
        I += [b, b + 2, b + 1, b, b + 3, b + 2]
    return Geom(P, N, U, I)

def transform(g, M, uv_world=None):
    p = g.p @ M[:3, :3].T + M[:3, 3]
    nm = np.linalg.inv(M[:3, :3]).T
    n = g.n @ nm.T; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    idx = g.idx
    if np.linalg.det(M[:3, :3]) < 0: idx = idx[:, ::-1]
    uv = g.uv
    if uv_world:
        a = np.abs(n); ax = a.argmax(1); uv = np.zeros((len(p), 2), np.float32)
        m = ax == 0; uv[m] = np.stack([p[m, 2] * -np.sign(n[m, 0]), -p[m, 1]], 1)
        m = ax == 1; uv[m] = np.stack([p[m, 0], p[m, 2]], 1)
        m = ax == 2; uv[m] = np.stack([p[m, 0] * np.sign(n[m, 2]), -p[m, 1]], 1)
        uv = uv / uv_world
    return Geom(p, n, uv, idx)

# ---------------------------------------------------------------- scene
class Scene:
    def __init__(s):
        s.images = []; s.img_index = {}; s.mats = {}; s.groups = {}; s.lights = []; s.cams = []; s.tri = 0
    def image(s, name, im, fmt=None):
        if name in s.img_index: return s.img_index[name]
        fmt = fmt or ('PNG' if im.mode == 'RGBA' else 'JPEG')
        lim = getattr(s, 'TEX_BIG', {}).get(name, getattr(s, 'TEX_MAX', 99999))
        if name.endswith(('_n', '_mr')): lim = min(lim, 512)          # cartes de relief / rugosité : peu visibles -> 512 px
        if max(im.size) > lim:
            k = lim / max(im.size); im = im.resize((max(4, int(im.size[0] * k)), max(4, int(im.size[1] * k))), 1)
        b = io.BytesIO()
        if fmt == 'JPEG': im.convert('RGB').save(b, 'JPEG', quality=84)
        else: im.save(b, 'PNG', optimize=True)
        s.images.append((name, b.getvalue(), 'image/jpeg' if fmt == 'JPEG' else 'image/png'))
        s.img_index[name] = len(s.images) - 1
        return s.img_index[name]
    def material(s, name, color=(1, 1, 1, 1), tex=None, mr=None, normal=None, nscale=1.0, metal=0.0, rough=0.8,
                 emis=None, emis_tex=None, emis_strength=1.0, alpha=None, cutoff=0.5, double=False):
        s.mats[name] = dict(color=list(color) + ([1] if len(color) == 3 else []), tex=tex, mr=mr, normal=normal, nscale=nscale,
                            metal=metal, rough=rough, emis=emis, emis_tex=emis_tex, es=emis_strength, alpha=alpha, cutoff=cutoff, double=double)
    # ---------------- layout mapping (plan x2 for architecture, real-size props)
    K = 1.0
    UNIFORM = False     # True: whole model scaled uniformly by K (objects + heights + plan)
    def _ctx(s):
        if not hasattr(s, 'ctxs'): s.ctxs = [('stretch', None)]
        return s.ctxs[-1]
    def mapM(s, M):
        mode, a = s._ctx(); K = s.K
        if s.UNIFORM: return S(K) @ M
        if mode == 'raw' or K == 1.0: return M
        if mode == 'stretch': return np.diag([K, 1, K, 1.0]) @ M
        if mode == 'move': return T((K - 1) * a[0], 0, (K - 1) * a[2]) @ M
        if mode == 'grow': return T(K * a[0], a[1], K * a[2]) @ S(K) @ T(-a[0], -a[1], -a[2]) @ M
    def mapP(s, p):
        p = np.asarray(p, float)
        return (s.mapM(T(*p)))[:3, 3]
    def stretchP(s, p):
        p = np.asarray(p, float)
        if s.UNIFORM: return p * s.K
        return np.array([p[0] * s.K, p[1], p[2] * s.K])
    class _Ctx:
        def __init__(c, sc, mode, a): c.sc, c.mode, c.a = sc, mode, a
        def __enter__(c):
            cur = c.sc._ctx()[0]
            c.pushed = cur == 'stretch' or c.mode == 'raw'      # keep outer prop anchor if already moving
            if c.pushed: c.sc.ctxs.append((c.mode, None if c.a is None else np.asarray(c.a, float)))
            return c
        def __exit__(c, *e):
            if c.pushed: c.sc.ctxs.pop()
    def move(s, anchor): return Scene._Ctx(s, 'move', anchor)
    def grow(s, anchor): return Scene._Ctx(s, 'grow', anchor)
    def raw(s): return Scene._Ctx(s, 'raw', None)
    def mode(s): return 'uniform' if s.UNIFORM else s._ctx()[0]

    def group(s, name, origin=(0, 0, 0), parent=None):
        if name not in s.groups:
            s.groups[name] = dict(origin=s.mapP(origin), parent=parent, prims={}, extras={})
        return name
    def add(s, grp, mat, g, M=None, world=None):
        if M is None: M = np.eye(4)
        G = s.groups[grp]
        tg = transform(g, s.mapM(M), world * s.K if (world and s.UNIFORM) else world)
        tg.p = tg.p - G['origin']
        G['prims'].setdefault(mat, []).append(tg)
        s.tri += len(tg.idx)
    def light(s, name, kind, pos, color, intensity, rng=None, target=None, inner=0.3, outer=0.7, parent=None):
        pos = s.mapP(pos); target = None if target is None else s.stretchP(target)
        if s.UNIFORM:
            intensity = intensity * s.K * s.K
            if rng: rng = rng * s.K
        s.lights.append(dict(name=name, kind=kind, pos=pos, color=color, intensity=intensity, range=rng, target=target, inner=inner, outer=outer, parent=parent))
    def camera(s, name, eye, target, yfov=0.95):
        s.cams.append(dict(name=name, eye=s.mapP(eye), target=s.stretchP(target), yfov=yfov))

    def _optimise(s):
        """merge every purely decorative group into its nearest kept ancestor (fewer nodes / draw calls)"""
        keep = getattr(s, 'KEEP', set())
        def static(n):
            G = s.groups[n]; return n not in keep and all(k == 'zone' for k in G['extras'])
        def target(n):
            t = n
            while static(t) and s.groups[t]['parent'] is not None: t = s.groups[t]['parent']
            return t
        gone = set()
        for n in list(s.groups):
            t = target(n)
            if t == n: continue
            G, Tg = s.groups[n], s.groups[t]; d = G['origin'] - Tg['origin']
            for mat, gs in G['prims'].items():
                for gg in gs: gg.p = gg.p + d
                Tg['prims'].setdefault(mat, []).extend(gs)
            G['prims'] = {}; gone.add(n)
        def alive(p):
            while p is not None and p in gone: p = s.groups[p]['parent']
            return p
        for n, G in s.groups.items():
            if n not in gone: G['parent'] = alive(G['parent'])
        for L in s.lights:
            if L.get('parent'): L['parent'] = alive(L['parent'])
        for n in gone: del s.groups[n]
        cell = getattr(s, 'CHUNK', 0)
        if cell: s._chunk(cell)
    def _chunk(s, cell):
        """découpe les gros nœuds statiques fusionnés en blocs spatiaux -> le frustum culling de three.js peut les ignorer"""
        for n in list(s.groups):
            G = s.groups[n]
            if set(G['extras']) - {'zone'} or n.endswith('-colonly'): continue
            npieces = sum(len(v) for v in G['prims'].values())
            if npieces < 60: continue
            cells = {}
            for mat, gs in G['prims'].items():
                for g in gs:
                    c = g.p.mean(0) + G['origin']; key = (int(np.floor(c[0] / cell)), int(np.floor(c[2] / cell)))
                    cells.setdefault(key, {}).setdefault(mat, []).append(g)
            if len(cells) < 2: continue
            G['prims'] = {}
            for (i, j), pr in sorted(cells.items()):
                nm = f'{n}_Bloc_{i:+d}_{j:+d}'
                s.groups[nm] = dict(origin=G['origin'].copy(), parent=n, prims=pr, extras={})
    def write(s, path, root_name='Scene'):
        if getattr(s, 'MERGE_STATIC', False): s._optimise()
        bin_ = bytearray(); views = []; accs = []
        def view(data, target=None, stride=None):
            while len(bin_) % 4: bin_.append(0)
            off = len(bin_); bin_.extend(data)
            v = dict(buffer=0, byteOffset=off, byteLength=len(data))
            if target: v['target'] = target
            if stride: v['byteStride'] = stride
            views.append(v); return len(views) - 1
        def acc(arr, ctype, typ, target, minmax=False, stride=None, ncomp=None, normalized=False):
            vi = view(arr.tobytes(), target, stride)
            a = dict(bufferView=vi, componentType=ctype, count=int(arr.shape[0]), type=typ)
            if normalized: a['normalized'] = True
            if minmax:
                m_ = arr[:, :ncomp] if ncomp else arr
                a['min'] = m_.min(0).astype(float).tolist(); a['max'] = m_.max(0).astype(float).tolist()
            accs.append(a); return len(accs) - 1
        gl = dict(asset=dict(version='2.0', generator='Z17 procedural builder'), scene=0, scenes=[dict(nodes=[0])],
                  nodes=[dict(name=root_name, children=[])], meshes=[], materials=[], textures=[], images=[],
                  samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)],
                  extensionsUsed=['KHR_lights_punctual', 'KHR_materials_emissive_strength'],
                  extensions=dict(KHR_lights_punctual=dict(lights=[])), cameras=[])
        used_m = {m for G in s.groups.values() for m in G['prims']}            # ne garder que matériaux / images réellement utilisés
        used_i = {s.mats[m][k] for m in used_m for k in ('tex', 'mr', 'normal', 'emis_tex') if s.mats[m][k] is not None}
        remap = {}
        for i, (name, data, mime) in enumerate(s.images):
            if i not in used_i: continue
            mx = getattr(s, 'MR_MAX', 0)
            if mx and name.endswith('_mr'):     # cartes métal/rugosité : réduites (quasi invisibles)
                from PIL import Image as _I
                im_ = _I.open(io.BytesIO(data))
                if max(im_.size) > mx:
                    im_ = im_.convert('RGB').resize((mx, max(4, int(im_.size[1] * mx / im_.size[0]))), 1); b_ = io.BytesIO(); im_.save(b_, 'JPEG', quality=80)
                    data, mime = b_.getvalue(), 'image/jpeg'
            gl['images'].append(dict(name=name, bufferView=view(data), mimeType=mime))
            gl['textures'].append(dict(sampler=0, source=len(gl['images']) - 1)); remap[i] = len(gl['textures']) - 1
        mat_idx = {}
        for name, m0 in s.mats.items():
            if name not in used_m: continue
            m = dict(m0); [m.__setitem__(k, remap[m[k]]) for k in ('tex', 'mr', 'normal', 'emis_tex') if m[k] is not None]
            pbr = dict(baseColorFactor=m['color'], metallicFactor=m['metal'], roughnessFactor=m['rough'])
            if m['tex'] is not None: pbr['baseColorTexture'] = dict(index=m['tex'])
            if m['mr'] is not None: pbr['metallicRoughnessTexture'] = dict(index=m['mr'])
            md = dict(name=name, pbrMetallicRoughness=pbr)
            if m['normal'] is not None: md['normalTexture'] = dict(index=m['normal'], scale=m['nscale'])
            if m['emis'] is not None:
                md['emissiveFactor'] = list(m['emis'])
                if m['emis_tex'] is not None: md['emissiveTexture'] = dict(index=m['emis_tex'])
                if m['es'] != 1.0: md['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=m['es']))
            if m['alpha']: md['alphaMode'] = m['alpha']
            if m['alpha'] == 'MASK': md['alphaCutoff'] = m['cutoff']
            if m['double']: md['doubleSided'] = True
            gl['materials'].append(md); mat_idx[name] = len(gl['materials']) - 1
        node_of = {}
        QZ = getattr(s, 'QUANTIZE', False)
        if QZ: gl['extensionsUsed'].append('KHR_mesh_quantization'); gl['extensionsRequired'] = ['KHR_mesh_quantization']
        has_child = {G['parent'] for G in s.groups.values() if G['parent']} | {L.get('parent') for L in s.lights if L.get('parent')}
        for gname, G in s.groups.items():
            prims = []
            qz = QZ and G['prims'] and not gname.endswith('-colonly')
            qchild = qz and (gname in has_child or bool(set(G['extras']) - {'zone'}))   # pivot / enfants à préserver -> maillage dans un nœud enfant
            if qz:
                allp = np.concatenate([g.p for gs in G['prims'].values() for g in gs])
                qc = (allp.min(0) + allp.max(0)) / 2; qh = np.maximum((allp.max(0) - allp.min(0)) / 2, 1e-4) * 1.0001
            for mat, gs in G['prims'].items():
                off = 0; P = []; N = []; U = []; I = []
                for g in gs:
                    P.append(g.p); N.append(g.n); U.append(g.uv); I.append(g.idx + off); off += len(g.p)
                P = np.concatenate(P).astype(np.float32); N = np.concatenate(N).astype(np.float32)
                U = np.concatenate(U).astype(np.float32); I = np.concatenate(I).astype(np.uint32).ravel()
                if qz:   # positions int16 (échelle du nœud), normales int8 normalisées (KHR_mesh_quantization)
                    Pq = np.zeros((len(P), 4), np.int16); Pq[:, :3] = np.round((P - qc) / qh * 32767)
                    Nq = np.zeros((len(N), 4), np.int8); Nq[:, :3] = np.round(np.clip(N, -1, 1) * 127)
                    att = dict(POSITION=acc(Pq, 5122, 'VEC3', 34962, True, 8, 3), NORMAL=acc(Nq, 5120, 'VEC3', 34962, False, 4, None, True),
                               TEXCOORD_0=acc(U, 5126, 'VEC2', 34962))
                else:
                    att = dict(POSITION=acc(P, 5126, 'VEC3', 34962, True), NORMAL=acc(N, 5126, 'VEC3', 34962), TEXCOORD_0=acc(U, 5126, 'VEC2', 34962))
                prims.append(dict(attributes=att,
                                  indices=(acc(I.astype(np.uint16), 5123, 'SCALAR', 34963) if len(P) < 65535 else acc(I, 5125, 'SCALAR', 34963)), material=mat_idx[mat]))
            node = dict(name=gname)
            if prims:
                gl['meshes'].append(dict(name=gname, primitives=prims))
                if qchild:
                    gl['nodes'].append(dict(name=gname + '_geo', mesh=len(gl['meshes']) - 1, translation=qc.tolist(), scale=(qh / 32767).tolist()))
                    node['children'] = [len(gl['nodes']) - 1]
                else: node['mesh'] = len(gl['meshes']) - 1
            par = G['parent']; po = s.groups[par]['origin'] if par else np.zeros(3)
            t = (G['origin'] - po + (qc if qz and not qchild else 0)).tolist()
            if any(abs(x) > 1e-9 for x in t): node['translation'] = t
            if qz and not qchild: node['scale'] = (qh / 32767).tolist()
            if G['extras']: node['extras'] = G['extras']
            gl['nodes'].append(node); node_of[gname] = len(gl['nodes']) - 1
        for gname, G in s.groups.items():
            parent = node_of[G['parent']] if G['parent'] else 0
            gl['nodes'][parent].setdefault('children', []).append(node_of[gname])
        lg = dict(name='Lights', children=[]); gl['nodes'].append(lg); li = len(gl['nodes']) - 1; gl['nodes'][0]['children'].append(li)
        for L in s.lights:
            d = dict(name=L['name'], type=L['kind'], color=list(L['color']), intensity=L['intensity'])
            if L['range']: d['range'] = L['range']
            if L['kind'] == 'spot': d['spot'] = dict(innerConeAngle=L['inner'], outerConeAngle=L['outer'])
            gl['extensions']['KHR_lights_punctual']['lights'].append(d)
            tr = np.asarray(L['pos'], float) - (s.groups[L['parent']]['origin'] if L.get('parent') else 0)
            n = dict(name=L['name'], translation=list(map(float, tr)),
                     extensions=dict(KHR_lights_punctual=dict(light=len(gl['extensions']['KHR_lights_punctual']['lights']) - 1)))
            if L['kind'] != 'point': n['rotation'] = look_quat(L['pos'], L['target'])
            gl['nodes'].append(n)
            (gl['nodes'][node_of[L['parent']]].setdefault('children', []) if L.get('parent') else lg['children']).append(len(gl['nodes']) - 1)
        cg = dict(name='Cameras', children=[]); gl['nodes'].append(cg); ci = len(gl['nodes']) - 1; gl['nodes'][0]['children'].append(ci)
        for c in s.cams:
            gl['cameras'].append(dict(name=c['name'], type='perspective', perspective=dict(yfov=c['yfov'], znear=0.05, zfar=200, aspectRatio=16 / 9)))
            gl['nodes'].append(dict(name=c['name'], camera=len(gl['cameras']) - 1, translation=list(map(float, c['eye'])),
                                    rotation=look_quat(c['eye'], c['target'])))
            cg['children'].append(len(gl['nodes']) - 1)
        while len(bin_) % 4: bin_.append(0)
        gl['buffers'] = [dict(byteLength=len(bin_))]; gl['bufferViews'] = views; gl['accessors'] = accs
        js = json.dumps(gl, separators=(',', ':')).encode()
        while len(js) % 4: js += b' '
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
            f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
            f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)
        return gl
