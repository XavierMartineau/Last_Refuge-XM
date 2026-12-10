"""LOBBY « GATE 4 » — hub extérieur avant le complexe Z-17 (map indépendante).
python3 lobby_build.py lobby_gate4.glb  ->  lobby_gate4.glb + lobby_gate4_meta.json
Même échelle que la base (x2 uniforme : unité « plan » = 1 m, joueur ~1,7 m -> 3,4 unités dans le .glb).
Zones : porte-coffre dans la falaise + rampe, poste de contrôle Gate 4, dépôt de chars, parc de véhicules,
épaves de l'aérodrome, hangar de maintenance, antennes sur la falaise, trappe de secours."""
import sys, json, math, os
_src = open('build.py').read()
exec(_src[:_src.index('# ================================================================= HALL SHELL')])     # Scene x2, matériaux & helpers de base
import arena_tex as AT, comms_tex as CT
from PIL import Image as _PI
out = sys.argv[1] if len(sys.argv) > 1 else 'lobby_gate4.glb'
S_.K = 1.0                                                   # échelle réelle : 1 unité = 1 m (personnage : yeux à 1,60 m)
rng_l = np.random.default_rng(404); _pr = rng_l
_mapM0, _stP0 = S_.mapM, S_.stretchP
def zone_scale(P0, vs, off=(0, 0, 0)):
    """construit une zone à l'échelle vs autour de P0, puis la décale de off (imbricable)"""
    prev = (S_.mapM, S_.stretchP); m0, s0 = prev
    SV = T(*off) @ T(*P0) @ S(vs) @ T(*(-np.asarray(P0, float)))
    S_.mapM = lambda M: m0(SV @ M)
    S_.stretchP = lambda p: s0((SV @ np.r_[np.asarray(p, float), 1.0])[:3])
    return (vs, len(S_.lights), prev)
def zone_end(st):
    vs, n0, prev = st; S_.mapM, S_.stretchP = prev
    for L in S_.lights[n0:]:
        L['intensity'] *= vs * vs
        if L['range']: L['range'] *= vs
def _import_defs(*names):
    """récupère des fonctions définies plus loin dans build.py (sans leur décorateur)"""
    L = _src.split('\n')
    for nm in names:
        i = next(k for k, l in enumerate(L) if l.startswith(f'def {nm}('))
        j = i + 1
        while j < len(L) and (L[j].startswith((' ', '\t')) or not L[j].strip()): j += 1
        exec('\n'.join(L[i:j]), globals())
_import_defs('beacon', 'sandbags', 'jersey', 'cone', 'tool_cart', 'spool')
_sg_ = sphere_geom
def _sandbags_lp(*a, **k):                                    # sacs de sable allégés (sphère 8x5 au lieu de 12x8)
    global sphere_geom
    sphere_geom = lambda r, su=16, sv=10: _sg_(r, 8, 5)
    try: return _sandbags_hp(*a, **k)
    finally: sphere_geom = _sg_
_sandbags_hp = sandbags; sandbags = _sandbags_lp

# ================================================================================================ matériaux
print('lobby textures...')
_c, _m, _n = CT.rock_tex(); S_.material('Roche', tex=tex('roche', _c), mr=tex('roche_mr', _m), normal=tex('roche_n', _n), metal=1, rough=1)
_c, _m, _n = CT.ash_ground(); S_.material('Sol_Cendres', tex=tex('sol_cendres', _c), mr=tex('sol_cendres_mr', _m), normal=tex('sol_cendres_n', _n), metal=1, rough=1)
_c, _m, _n = AT.asphalt(); S_.material('Asphalte', tex=tex('asphalte', _c), mr=tex('asphalte_mr', _m), normal=tex('asphalte_n', _n), metal=1, rough=1)
S_.material('Ciel_Orage', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('ciel_orage', CT.sky_storm()), emis_strength=1.0, rough=1, double=True)
S_.material('Beton_Gate', color=(1.25, 1.22, 1.15, 1), tex=t_floor, normal=t_floor_n, rough=.88)
S_.material('Grillage', tex=tex('grillage', AT.chainlink(), 'PNG'), rough=.6, metal=.5, alpha='MASK', cutoff=.4, double=True)
S_.material('Barbele', tex=tex('barbele', AT.barbed(), 'PNG'), rough=.5, metal=.6, alpha='MASK', cutoff=.4, double=True)
S_.material('Vitre_Poste', color=(.35, .45, .5, .28), rough=.05, metal=.3, alpha='BLEND', double=True)
S_.material('Fenetre_Sombre', color=(.02, .025, .03), rough=.3, metal=.3)
S_.material('Pneu', color=(.035, .035, .035), rough=.85)
S_.material('Sac_Sable', tex=tex('sandbag', TX.cloth(256, 81, (140, 124, 90))), rough=.95)
S_.material('Bois_Palette', tex=tex('planches', AT.planks()), rough=.85)
S_.material('Carton', color=(.55, .42, .28), rough=.9)
S_.material('Plastique_Orange', color=(.85, .32, .06), rough=.6)
S_.material('Trace_Brulure', color=(.02, .02, .02, .75), rough=1, alpha='BLEND')
S_.material('Feu', color=(0, 0, 0), emis=(1, .42, .08), emis_strength=6, rough=1)
S_.material('Mot_Gate4', tex=tex('mot_gate4', TX.stencil_text('GATE 4', 1024, 256, (226, 214, 180))), rough=.85, alpha='BLEND')
S_.material('Mot_Secours', tex=tex('mot_secours', TX.stencil_text('SORTIE DE SECOURS', 1024, 160, (226, 214, 180))), rough=.85, alpha='BLEND')
S_.material('Mot_Peinture_Sol', tex=tex('mot_sol_g4', TX.stencil_text('GATE 4  ·  Z-17', 1024, 200, (220, 190, 40))), rough=.9, alpha='BLEND')
S_.material('Panneau_Danger_G4', tex=tex('panneau_g4', AT.warning_sign(512, ('ZONE', 'MILITAIRE'))), rough=.6)
S_.material('Panneau_Stop', tex=tex('panneau_stop', AT.warning_sign(512, ('STOP', 'CONTROLE'))), rough=.6)
S_.material('Antenne_Parabole', color=(.72, .72, .7), rough=.45, metal=.5, double=True)
S_.material('Lampe_Balise', color=(0, 0, 0), emis=(1, .75, .3), emis_strength=4, rough=.5)
def _stripes(n=256, a=(200, 30, 26), b=(235, 232, 225)):
    yy, xx = np.mgrid[0:n, 0:n]; m = ((xx // (n // 4)) % 2).astype(bool)
    im = np.where(m[..., None], np.array(b), np.array(a)).astype(np.uint8); return _PI.fromarray(im)
S_.material('Barriere_Rayee', tex=tex('barriere_rayee', _stripes()), rough=.55)
def _track(n=256):
    im = np.zeros((n, n, 3), np.uint8) + 34; im[:, ::16] = 60; im[:, 1::16] = 55; im[::64, :] = 20
    return _PI.fromarray(im)
S_.material('Chenille', tex=tex('chenille', _track()), rough=.75, metal=.5)
pm('Char_Sable', seed=411, paint=(154, 132, 96), under=(90, 70, 50), chip=.68)
pm('Humvee_Sable', seed=412, paint=(146, 128, 94), under=(80, 64, 46), chip=.72)
pm('Avion_Gris', seed=413, paint=(104, 110, 116), under=(70, 66, 60), chip=.62)
pm('Tole_Hangar', seed=414, paint=(92, 96, 92), under=(96, 62, 40), chip=.55)
pm('Cabane_Gris', seed=415, paint=(70, 74, 78), under=(60, 50, 40), chip=.7)
pm('Fut_Bleu', seed=416, paint=(40, 66, 92), under=(70, 50, 36), chip=.7)
pm('Fut_Rouge', seed=417, paint=(120, 38, 28), under=(70, 40, 30), chip=.7)
S_.material('Brule', color=(.05, .045, .04), rough=.95)
S_.material('Beton_Barriere', color=(1.5, 1.48, 1.4, 1), tex=t_floor, normal=t_floor_n, rough=.85)
S_.material('Huile_Sol', color=(.01, .01, .012, .7), rough=.15, metal=.2, alpha='BLEND')

COLS = []
def col(name, c, s, yaw=0.0, parent=None):
    g_ = grp(name + '-colonly', parent=parent, collider=True)
    box(g_, 'Collider', I4, c, s, Ry(yaw)); COLS.append((name, c, s, yaw))
def at(x, y, z, yaw=0.0): return C(T(x, y, z), Ry(yaw))
ROOT = grp('Lobby_Gate4', zone=20)
HP = ROOT

# ================================================================================================ terrain, falaise, ciel
print('terrain...')
_nz = TX.pnoise(256, 2.2, 431)
def nzs(a, b, s=1 / 90.0):
    u = (a * s) % 1 * 255; v = (b * s) % 1 * 255; i, j = int(u), int(v); fu, fv = u - i, v - j; i1, j1 = (i + 1) % 256, (j + 1) % 256
    return (_nz[j, i] * (1 - fu) + _nz[j, i1] * fu) * (1 - fv) + (_nz[j1, i] * (1 - fu) + _nz[j1, i1] * fu) * fv
def grid_geom(nu, nv, fn, skip=None):
    P, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            p, uv = fn(i / nu, j / nv); P.append(p); U.append(uv)
    P = np.array(P, float); idx = []
    for j in range(nv):
        for i in range(nu):
            if skip and skip(i, j): continue
            a = j * (nu + 1) + i; b = a + nu + 1; idx += [a, b, a + 1, a + 1, b, b + 1]
    tri = np.array(idx).reshape(-1, 3); Nn = np.zeros_like(P)
    fnrm = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3): np.add.at(Nn, tri[:, k], fnrm)
    Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9
    return Geom([tuple(p) for p in P], [tuple(n) for n in Nn], U, idx)
CZ = -18.0 
HXC = 26.0                                                   # x de la trappe de secours
                                                  # pied de la falaise (porte-coffre)
CH = 12.0                                                    # hauteur de la falaise
def ground_h(x, z):
    if z < CZ - 2.5:                                         # plateau au-dessus de la falaise
        h = CH + .1 + .7 * nzs(x, z, 1 / 30.0)
        db = max(-38.0 - z, abs(x) - 44.0)                   # bord arrière / côtés du plateau : remonte vite
        return h + (7.0 * (1 - math.exp(-db / 4.0)) * (.7 + .6 * nzs(x + 90, z, 1 / 20.0)) if db > 0 else 0.0)
    if z < CZ: return CH * (CZ - z) / 2.5
    d = max(abs(x) - 43.0, z - 53.0)                         # murs de terrain juste après la clôture (côtés) et l'aérodrome (avant)
    base = .18 * (nzs(x, z, 1 / 7.0) - .5)
    if d <= 0: return base
    return base + (11.0 * (1 - math.exp(-d / 3.5)) + 5.0 * (1 - math.exp(-d / 9.0))) * (.75 + .5 * nzs(x + 300, z, 1 / 25.0))
TG = grp('Terrain_Gate4', parent=ROOT)
GX0, NXg, GZ0, NZg = -57.0, 38, -70 - 2.8125 * 4, 53               # terrain : x -57..57, z -50.3..65 (carte resserrée)
def terr_skip(i, j):                                          # trous dans le terrain : tunnel du coffre + bureau de la trappe (dans la roche)
    x = GX0 + 3.0 * (i + .5); z = GZ0 + 2.8125 * (j + .5)
    return (abs(x) < 6.0 and CZ - 10.5 < z < CZ + 1.0) or (HXC - 5.5 < x < HXC + 5.5 and CZ - 8.0 < z < CZ + 1.0)
S_.add(TG, 'Sol_Cendres', grid_geom(NXg, NZg, lambda s, t: ((GX0 + 3.0 * NXg * s, ground_h(GX0 + 3.0 * NXg * s, GZ0 + 2.8125 * NZg * t), GZ0 + 2.8125 * NZg * t), ((GX0 + 3.0 * NXg * s) / 7, (GZ0 + 2.8125 * NZg * t) / 7)), terr_skip))
col('Sol_Col', (0, -.2, 16), (100, .4, 72), parent=ROOT)
# falaise : grille verticale déformée (bruit), percée pour le coffre et la trappe de secours
VX0, VX1, VY1 = -10.4, 10.4, 17.6                             # ouverture du portail principal (avant mise à l'échelle)
HX0, HX1, HY1 = 46.6, 57.4, 10.6                              # ouverture de la trappe de secours
VS = .453                                                     # porte-coffre : Ø 5,80 m (= porte du vault du Z-17)
HS = .342                                                     # trappe de secours : Ø 2,46 m (= portes du sas à volant)
V0 = (0, 0, CZ + 2.8); H0 = (52.0, 0, CZ + 2.0)
VXs, VYs = VX1 * VS + .2, VY1 * VS + .1
HXs0, HXs1, HYs = HXC + (HX0 - 52) * HS - .2, HXC + (HX1 - 52) * HS + .2, HY1 * HS + .1
def cliff_pt(x, y):
    n = nzs(x * 1.3, y * 1.7, 1 / 14.0); n2 = nzs(x * .7 + 40, y, 1 / 5.0)
    zz = CZ - .2 - 2.6 * n - .9 * n2 - 3.5 * (y / CH) ** 2
    return (x, y, zz)
NU, NV = 95, 26
def cliff_skip(i, j):
    x = 57 - 114 * (i + .5) / NU; y = -1 + (CH + 2) * (j + .5) / NV
    return (-VXs < x < VXs and y < VYs) or (HXs0 < x < HXs1 and y < HYs) or (HXC - 4.0 < x < HXC + 4.0 and y < 3.6)
CL = grp('Falaise', parent=ROOT)
# toit au-dessus du tunnel et du bureau : même hauteur que le plateau, jusque sous le rebord de la falaise
for (X0_, X1_, Z0_) in ((-6.0, 6.0, -70 + 180 * 15 / 64), (21.0, 30.0, -70 + 180 * 16 / 64)):
    def _roof(s, t, X0_=X0_, X1_=X1_, Z0_=Z0_):
        x = X0_ + (X1_ - X0_) * s; zr = cliff_pt(x, CH + 1)[2] + .1; z = Z0_ + (zr - Z0_) * t
        return ((x, ground_h(x, min(z, CZ - 2.6)), z), (x / 7, z / 7))
    S_.add(TG, 'Sol_Cendres', grid_geom(int((X1_ - X0_) / .6), 4, _roof))
S_.add(CL, 'Roche', grid_geom(NU, NV, lambda s, t: (cliff_pt(57 - 114 * s, -1 + (CH + 2) * t), ((57 - 114 * s) / 6, (-1 + (CH + 2) * t) / 6)), cliff_skip))
col('Falaise_Col', (0, CH / 2, CZ - 2.5), (120, CH, 3.0), parent=ROOT)
# gros rochers (piliers rocheux autour des portes, éboulis)
def boulder(g, x, y, z, r, seed):
    rr = np.random.default_rng(seed); M = C(T(x, y, z), Ry(rr.uniform(0, 6)), Rx(rr.uniform(-.3, .3)), S(r * rr.uniform(.8, 1.2), r * rr.uniform(.6, 1.1), r * rr.uniform(.7, 1.1)))
    S_.add(g, 'Roche', sphere_geom(1.0, 9, 6), M)
for i, (x, y, z, r) in enumerate([(-13.5, 4, CZ + 1.2, 4.2), (-12.6, 11, CZ + .5, 3.8), (-14.5, 17, CZ - .2, 3.5), (13.6, 3.5, CZ + 1.3, 4.4), (12.8, 10, CZ + .6, 3.6),
                                  (14.2, 16.5, CZ - .3, 3.4), (-22, 1.2, CZ + 2.5, 2.4), (24, 1.0, CZ + 3, 2.0), (31, .6, CZ + 4, 1.3), (-30, .8, CZ + 4.5, 1.6),
                                  (44, 2, CZ + 1.5, 2.6), (60, 2, CZ + 1.2, 3.0), (59, 7, CZ + .4, 2.6), (44.5, 8, CZ + .4, 2.2)]):
    if abs(x) < 16: x, y, r = x * .5, y * .45, r * .5                               # piliers rocheux du portail (à l'échelle)
    elif 40 < x < 62: x, y, r = (HXC - 5.0 if x < 52 else HXC + 5.0), y * .6 + 5.2, r * .6
    else: x = x * .55     # autour de la trappe, hors du bureau
    boulder(CL, x, y, z, r, 500 + i)
for i in range(60):                                                                    # éboulis au pied
    x = rng_l.uniform(-40, 40)
    if abs(x) < 7 or HXC - 5 < x < HXC + 5: continue
    boulder(CL, x, 0, CZ + rng_l.uniform(.5, 4), rng_l.uniform(.3, 1.1), 700 + i)

# ================================================================================================ PORTE-COFFRE (Vault) + mécanisme
print('vault...')
_zv = zone_scale(V0, VS)
VG = grp('Vault_Gate4', parent=ROOT)
VC = np.array([0, 7.0, CZ + .2]); RD = 6.4                                             # anneau entier au-dessus du sol et dans l'ouverture                                             # centre / rayon de la porte
# portail béton + plaques d'acier
box(VG, 'Beton_Gate', I4, (0, VY1 - 1.05, (CZ + 2.8 + (CZ - 13.3)) / 2), (2 * VX1 + 1.0, 2.7, 16.1), world=3)
for s_ in (-1, 1): box(VG, 'Beton_Gate', I4, (s_ * (VX1 - 1.35), (VY1 - 2.4) / 2, (CZ + 2.8 + (CZ - 13.3)) / 2), (3.7, VY1 - 2.4, 16.1), world=3)
for s_ in (-1, 1):
    box(VG, 'Hazard_Stripes', I4, (s_ * (VX1 - 3.25), (VY1 - 2.4) / 2, CZ + 2.83), (.2, VY1 - 2.4, .06))
    for y_ in np.arange(1.0, VY1 - 2.5, 2.2): box(VG, 'Metal_Dark', I4, (s_ * (VX1 - 1.6), y_, CZ + 2.84), (3.0, .12, .06))
quad(VG, 'Mot_Gate4', I4, (0, VY1 - 1.2, CZ + 2.82), 6.4, 1.6)
# anneau du chambranle
S_.add(VG, 'Metal_Dark', torus_geom(RD + .3, .25, 72, 10), C(T(*VC), T(0, 0, -.7)))
S_.add(VG, 'Hazard_Stripes', annulus_geom(RD + .1, RD + .65, 72, 18), C(T(*VC), T(0, 0, -.88)))
for k in range(40):
    a = k * 2 * pi / 40; sph(VG, 'Metal_Steel', I4, tuple(VC + [math.cos(a) * (RD + .5), math.sin(a) * (RD + .5), -.8]), .08, 6, 4)
# cloison du chambranle : remplit l'ouverture carrée autour du cercle (on ne voit plus le tunnel par les coins)
def plate_hole(cx, cy, r, x0, x1, y0, y1, zf, zb, n=96):
    angs = sorted(set([k * 2 * pi / n for k in range(n)] + [math.atan2(yy - cy, xx - cx) % (2 * pi) for xx in (x0, x1) for yy in (y0, y1)]))
    def rect_pt(t):
        dx, dy = math.cos(t), math.sin(t); ts = []
        if dx > 1e-9: ts.append((x1 - cx) / dx)
        if dx < -1e-9: ts.append((x0 - cx) / dx)
        if dy > 1e-9: ts.append((y1 - cy) / dy)
        if dy < -1e-9: ts.append((y0 - cy) / dy)
        k = min(ts); return (cx + dx * k, cy + dy * k)
    P, N, U, I = [], [], [], []
    def quad(q, nrm):
        b = len(P); P.extend(q); N.extend([nrm] * 4); U.extend([(v[0] / 3, v[1] / 3) for v in q]); I.extend([b, b + 1, b + 2, b, b + 2, b + 3])
    for i in range(len(angs)):
        t0, t1 = angs[i], angs[(i + 1) % len(angs)]
        c0 = (cx + r * math.cos(t0), cy + r * math.sin(t0)); c1 = (cx + r * math.cos(t1), cy + r * math.sin(t1)); e0, e1 = rect_pt(t0), rect_pt(t1)
        quad([(c0[0], c0[1], zf), (e0[0], e0[1], zf), (e1[0], e1[1], zf), (c1[0], c1[1], zf)], (0, 0, 1))
        quad([(c1[0], c1[1], zb), (e1[0], e1[1], zb), (e0[0], e0[1], zb), (c0[0], c0[1], zb)], (0, 0, -1))
        tm = (t0 + t1) / 2
        quad([(c0[0], c0[1], zb), (c0[0], c0[1], zf), (c1[0], c1[1], zf), (c1[0], c1[1], zb)], (-math.cos(tm), -math.sin(tm), 0))   # doublure circulaire
    g_ = Geom(P, N, U, I); idx = g_.idx.copy()
    for j, tri in enumerate(idx):
        fn = np.cross(g_.p[tri[1]] - g_.p[tri[0]], g_.p[tri[2]] - g_.p[tri[0]])
        if np.dot(fn, g_.n[tri[0]]) < 0: idx[j] = tri[::-1]
    g_.idx = idx; return g_
PZF, PZB = VC[2] - 1.6, VC[2] - 4.0
S_.add(VG, 'Beton_Gate', plate_hole(VC[0], VC[1], RD + .12, -(VX1 - 3.2) - .05, (VX1 - 3.2) + .05, 0.0, VY1 - 2.4 + .05, PZF, PZB))
S_.add(VG, 'Metal_Dark', torus_geom(RD + .14, .12, 72, 8), C(T(*VC), T(0, 0, PZF - VC[2] + .02)))                 # jonc du cercle sur la cloison
S_.add(VG, 'Hazard_Stripes', annulus_geom(RD + .12, RD + .4, 72, 18), C(T(*VC), T(0, 0, PZB - VC[2] - .01), Ry(pi)))   # côté tunnel
for k in range(24):
    a_ = k * 2 * pi / 24; sph(VG, 'Metal_Steel', I4, tuple(VC + [math.cos(a_) * (RD + 1.1), math.sin(a_) * (RD + 1.1), PZF - VC[2] + .04]), .1, 6, 4)
# porte (pivote autour de la charnière, côté gauche) — interactive
HINGE = VC + np.array([-RD - .55, 0, .9])
door = grp('Vault_Gate4_Porte', tuple(HINGE), VG, interactive='vault_door', locked=True, swing=-1.75, wheel='Vault_Gate4_Volant')
Dz = VC + np.array([0, 0, .05])
S_.add(door, 'Metal_Steel', cyl_geom(RD, RD, 2.3, 72, True, 1), C(T(*(Dz + [0, 0, -.4])), Rx(pi / 2)))
S_.add(door, 'Metal_Dark', cyl_geom(RD * .995, RD * .995, .1, 72, True), C(T(*(Dz + [0, 0, .78])), Rx(pi / 2)))
for R_, r_ in ((RD - .45, .2), (RD * .66, .16), (RD * .4, .14)): S_.add(door, 'Metal_Dark', torus_geom(R_, r_, 64, 8), C(T(*(Dz + [0, 0, .85]))))
for k in range(36):
    a = k * 2 * pi / 36; S_.add(door, 'Chrome', cyl_geom(.1, .1, .12, 8), C(T(*(Dz + [math.cos(a) * (RD - .9), math.sin(a) * (RD - .9), .86])), Rx(pi / 2)))
for k in range(8):                                                                    # barres de verrouillage radiales
    a = k * pi / 4
    box(door, 'Metal_Dark', C(T(*Dz), Rz(a)), (RD * .55, 0, .92), (RD * .55, .5, .18))
    box(door, 'Metal_Steel', C(T(*Dz), Rz(a)), (RD - .25, 0, .4), (.7, .42, .5))
S_.add(door, 'Metal_Dark', cyl_geom(1.2, 1.2, .35, 32), C(T(*(Dz + [0, 0, 1.0])), Rx(pi / 2)))
box(door, 'Hazard_Stripes', C(T(*Dz)), (0, -RD * .82, .82), (2.4, .4, .06))
wheel = grp('Vault_Gate4_Volant', tuple(Dz + [0, 0, 1.35]), door, interactive='vault_wheel', animated='rotate')
S_.add(wheel, 'Brass', torus_geom(1.6, .09, 48, 10), C(T(*(Dz + [0, 0, 1.4]))))
for k in range(6):
    a = k * pi / 3; cyl(wheel, 'Brass', I4, tuple(Dz + [0, 0, 1.4]), tuple(Dz + [math.cos(a) * 1.6, math.sin(a) * 1.6, 1.4]), .05, 8)
    sph(wheel, 'Brass', I4, tuple(Dz + [math.cos(a) * 1.85, math.sin(a) * 1.85, 1.4]), .1, 8, 6)
    cyl(wheel, 'Brass', I4, tuple(Dz + [math.cos(a) * 1.6, math.sin(a) * 1.6, 1.4]), tuple(Dz + [math.cos(a) * 1.85, math.sin(a) * 1.85, 1.4]), .04, 6)
S_.add(wheel, 'Brass', cyl_geom(.3, .3, .5, 16), C(T(*(Dz + [0, 0, 1.25])), Rx(pi / 2)))
# bras de charnière (sur la porte) + axe (sur le portail)
for y_ in (2.6, -2.6):
    box(door, 'Metal_Dark', I4, tuple(HINGE + [1.2, y_, -.05]), (2.6, .9, .55))
    for t_ in (.2, 1.0, 1.8): cyl(door, 'Chrome', I4, tuple(HINGE + [t_, y_ + .3, .2]), tuple(HINGE + [t_, y_ + .3, .32]), .08, 8)
cyl(VG, 'Metal_Steel', I4, tuple(HINGE + [0, -4.2, 0]), tuple(HINGE + [0, 4.2, 0]), .42, 20)
for y_ in (-4.2, -1.4, 1.4, 4.2): S_.add(VG, 'Metal_Dark', cyl_geom(.6, .6, .4, 20), T(*(HINGE + [0, y_, 0])))
# mécanisme d'ouverture visible (engrenages + vérins) sur le pilier gauche
MG = grp('Vault_Gate4_Mecanisme', parent=VG, interactive='vault_mechanism', animated='gears')
def gear(g, c, R, t, teeth, mat='Rust', normal=(0, 0, 1), name=None):
    gg = grp(name, tuple(c), g, animated='gear', teeth=teeth) if name else g
    Mn = C(T(*c), align_y(np.asarray(normal, float)))
    S_.add(gg, mat, cyl_geom(R * .86, R * .86, t, 40), Mn)
    S_.add(gg, 'Metal_Dark', cyl_geom(R * .3, R * .3, t + .12, 20), Mn)
    for k in range(teeth):
        a = k * 2 * pi / teeth; box(gg, mat, C(Mn, Ry(-a)), (R * .93, 0, 0), (R * .16, t * .96, R * .14))
    for k in range(5):
        a = k * 2 * pi / 5; box(gg, 'Metal_Dark', C(Mn, Ry(-a)), (R * .58, 0, 0), (R * .5, t + .02, R * .12))
    return gg
PX = -VX1 + 1.75; FZ = CZ + 2.8                                                       # face avant du pilier gauche
box(MG, 'Metal_Dark', I4, (PX, 8.6, FZ + .08), (3.1, 12.4, .16))                          # platine de montage
for y_ in np.arange(2.8, 14.6, 1.45):
    for x_ in (PX - 1.4, PX + 1.4): sph(MG, 'Chrome', I4, (x_, y_, FZ + .18), .09, 6, 4)
# moteur électrique + réducteur
cyl(MG, 'Olive_Drab', I4, (PX - .2, 13.9, FZ + .2), (PX - .2, 13.9, FZ + 1.5), .7, 20)
for k in range(9): cyl(MG, 'Metal_Dark', I4, (PX - .2, 13.9, FZ + .35 + k * .13), (PX - .2, 13.9, FZ + .4 + k * .13), .78, 20)
box(MG, 'Metal_Dark', I4, (PX + .9, 14.4, FZ + .55), (.7, .6, .6)); box(MG, 'Light_Red', I4, (PX + .9, 14.4, FZ + .86), (.18, .18, .02))
cyl(MG, 'Pipe_Black', I4, (PX + .9, 14.7, FZ + .55), (PX + .9, 15.3, FZ + .55), .1, 8)
# train d'engrenages (tournent pendant l'ouverture)
gear(MG, (PX - .2, 12.0, FZ + .45), 1.15, .3, 22, name='Engrenage_A')
gear(MG, (PX + .65, 10.15, FZ + .45), .85, .3, 16, name='Engrenage_B')
gear(MG, (PX - .55, 9.05, FZ + .45), .62, .28, 12, 'Brass', name='Engrenage_C')
gear(MG, (PX + .3, 7.55, FZ + .45), 1.0, .3, 19, name='Engrenage_D')
for (x_, y_) in ((PX - .2, 12.0), (PX + .65, 10.15), (PX - .55, 9.05), (PX + .3, 7.55)):        # axes + paliers
    cyl(MG, 'Metal_Steel', I4, (x_, y_, FZ + .1), (x_, y_, FZ + .75), .12, 10)
# crémaillère verticale entraînée par D, qui tire les verrous
box(MG, 'Metal_Steel', I4, (PX + 1.45, 4.6, FZ + .45), (.3, 6.6, .25))
for k in range(22): box(MG, 'Metal_Dark', I4, (PX + 1.28, 1.5 + k * .3, FZ + .45), (.1, .14, .22))
# 2 vérins hydrauliques vers les bras de charnière (corps + tige chromée + chapes + flexibles)
for (y0_, b_) in ((3.0, HINGE + [1.6, -2.6, .3]), (5.6, HINGE + [1.6, 2.6, .3])):
    a_ = np.array([PX - .9, y0_, FZ + .55]); b_ = np.array(b_); m_ = a_ + (b_ - a_) * .55
    box(MG, 'Metal_Dark', I4, tuple(a_ - [0, 0, .25]), (.5, .5, .4))
    cyl(MG, 'Olive_Drab', I4, tuple(a_), tuple(m_), .26, 14)
    cyl(MG, 'Metal_Dark', I4, tuple(a_ + (m_ - a_) * .02), tuple(a_ + (m_ - a_) * .1), .3, 14)
    cyl(MG, 'Metal_Dark', I4, tuple(m_ - (m_ - a_) * .08), tuple(m_), .3, 14)
    cyl(MG, 'Chrome', I4, tuple(m_), tuple(b_), .12, 10)
    pts_ = [a_ + [.2, .25, .1], a_ + [.6, 1.0, .3], a_ + [.9, 1.9, .2], np.array([PX + .5, 6.8, FZ + .5])]
    for p0_, p1_ in zip(pts_[:-1], pts_[1:]): cyl(MG, 'Pipe_Black', I4, tuple(p0_), tuple(p1_), .06, 6)
# manomètres + vanne
for k, y_ in enumerate((1.6, 2.4)):
    cyl(MG, 'Metal_Dark', I4, (PX + .4, y_, FZ + .2), (PX + .4, y_, FZ + .4), .26, 16); S_.add(MG, 'Paper', cyl_geom(.22, .22, .01, 16), C(T(PX + .4, y_, FZ + .41), Rx(pi / 2)))
    cyl(MG, 'Metal_Dark', I4, (PX + .4, y_, FZ + .42), (PX + .4 + .16 * math.cos(1 + k), y_ + .16 * math.sin(1 + k), FZ + .42), .015, 4)
S_.add(MG, 'Pipe_Red', torus_geom(.28, .05, 16, 6), T(PX - .5, 1.9, FZ + .55)); cyl(MG, 'Metal_Steel', I4, (PX - .5, 1.9, FZ + .15), (PX - .5, 1.9, FZ + .55), .06, 6)
# verrous radiaux : pênes d'acier qui sortent de la porte dans le chambranle, rentrent avant l'ouverture
for k in range(12):
    a = (k + .5) * 2 * pi / 12; dv = np.array([math.cos(a), math.sin(a), 0.0])
    bp = Dz + dv * (RD + .05) + [0, 0, .1]
    bg = grp(f'Verrou_Coffre_{k + 1:02d}', tuple(bp), door, animated='bolt', dir=[float(dv[0]), float(dv[1]), 0.0], course=round(.62 * VS, 3))
    cyl(bg, 'Chrome', I4, tuple(bp - dv * .25), tuple(bp + dv * .45), .2, 10)
    box(bg, 'Metal_Dark', C(T(*(bp - dv * .3)), Rz(a)), (0, 0, 0), (.3, .5, .5))
# panneau de commande (pilier droit) + feux
pc = grp('Vault_Gate4_Panneau', parent=VG, interactive='keypad', door='Vault_Gate4_Porte')
box(pc, 'Metal_Dark', I4, (VX1 - 1.6, 1.6, CZ + 3.0), (1.0, 1.4, .35)); quad(pc, 'Vault_Panel', I4, (VX1 - 1.6, 1.6, CZ + 3.18), .85, 1.2)
quad(VG, 'Panneau_Danger_G4', I4, (VX1 - 1.6, 5.2, CZ + 2.86), 1.6, 1.6)
for x_ in (-6.5, 0, 6.5):                                                              # lampes à grille sur le linteau
    box(VG, 'Metal_Dark', I4, (x_, VY1 - 2.65, CZ + 3.0), (.9, .3, .6)); S_.add(VG, 'Light_Warm', cyl_geom(.3, .3, .05, 12), T(x_, VY1 - 2.8, CZ + 3.05))
    S_.light(f'Spot_Vault_{"GCD"[int((x_ + 6.5) / 6.5)]}', 'spot', (x_, VY1 - 2.95, CZ + 3.2), (1, .86, .6), 260, 26, (x_ * .6, 0, CZ + 9), .25, .75)
for s_ in (-1, 1):
    beacon(f'Gyrophare_Vault_{"G" if s_ < 0 else "D"}', VG, (s_ * (VX1 - .4), VY1 + .1, CZ + 2.2))
col('Vault_Porte_Col', tuple(VC + [0, -1.2, .4]), (2 * RD, 2 * RD - 2.4, 1.6), parent=ROOT)
for s_ in (-1, 1): col(f'Vault_Pilier_Col_{s_}', (s_ * (VX1 - 1.6), VY1 / 2, CZ + .6), (3.2, VY1, 4.4), parent=ROOT)
zone_end(_zv)
# ---- tunnel derrière le porte-coffre (mène au complexe)
TU = grp('Tunnel_Coffre', parent=ROOT, zone=20)
TX_, TZ0_, TZ1_, TH_ = 3.5, CZ - 9.5, CZ + .85, 6.6      # plus large/haut que la porte Ø5,80, s'arrête derrière elle
box(TU, 'Floor_Concrete', I4, (0, -.05, (TZ0_ + CZ + 2.8) / 2), (2 * TX_ + .4, .1, CZ + 2.8 - TZ0_), world=3)      # jusqu'au bord avant du portail
for (xa_, xb_, za_, zb_) in ((-6.3, -3.6, CZ - 4.0, CZ + 2.9), (3.6, 6.3, CZ - 4.0, CZ + 2.9), (HXC - 5.3, HXC + 4.3, CZ + .9, CZ + 2.2), (HXC - 5.3, HXC - 3.6, CZ - 4.0, CZ + 1.0), (HXC + 3.6, HXC + 5.3, CZ - 4.0, CZ + 1.0)):
    box(TG, 'Sol_Cendres', I4, ((xa_ + xb_) / 2, -.06, (za_ + zb_) / 2), (xb_ - xa_, .1, zb_ - za_), world=7)      # bouche les trous du terrain au pied de la falaise
box(TU, 'Wall_Dark', I4, (0, TH_ + .1, (TZ0_ + TZ1_) / 2), (2 * TX_ + .4, .2, TZ1_ - TZ0_), world=3)
for s_ in (-1, 1): box(TU, 'Wall_Plates', I4, (s_ * (TX_ + .1), TH_ / 2, (TZ0_ + TZ1_) / 2), (.2, TH_, TZ1_ - TZ0_), world=3)
# porte automatique vers le bunker (2 battants 2,25 x 4,26 x 0,50) : s'ouvre à 2,5 m, se referme 0,5 m après le passage
PB = grp('Porte_Auto_Bunker', (0, 2.13, TZ0_ + .3), ROOT, interactive='auto_door', open_dist=2.5, close_dist=0.5, normal=[0, 0, 1], width=4.48, height=4.26)
for s_, suf in ((-1, 'G'), (1, 'D')):
    lb_ = grp(f'Porte_Auto_Bunker_Battant_{suf}', (s_ * 1.13, 2.13, TZ0_ + .3), PB, leaf=True, slide=[s_ * 2.2, 0, 0])
    box(lb_, 'Door_Blast', I4, (s_ * 1.13, 2.13, TZ0_ + .3), (2.24, 4.26, .5))
    box(lb_, 'Hazard_Stripes', I4, (s_ * 1.13, .35, TZ0_ + .56), (2.1, .2, .02))
    box(lb_, 'LED_Green', I4, (s_ * .2, 2.4, TZ0_ + .57), (.04, .06, .02))
for s_ in (-1, 1): box(TU, 'Wall_Plates', I4, (s_ * (TX_ + 2.3) / 2, TH_ / 2, TZ0_ - .05), (TX_ - 2.3, TH_, .1), world=3)   # mur du fond percé (passage 4,6 x 4,3)
box(TU, 'Wall_Plates', I4, (0, (4.3 + TH_) / 2, TZ0_ - .05), (4.6, TH_ - 4.3, .1), world=3)
box(TU, 'Hazard_Stripes', I4, (0, 4.42, TZ0_ + .12), (4.8, .3, .05)); quad(TU, 'Sign_Exit', I4, (0, 5.05, TZ0_ + .16), 1.4, .5)
for k in range(3):
    z_ = TZ0_ + 1.5 + k * 3.2; S_.add(TU, 'Light_Cool', box_geom(1.2, .05, .2), T(0, TH_ - .05, z_))
S_.light('Point_Tunnel_Coffre', 'point', (0, TH_ - .5, (TZ0_ + TZ1_) / 2), (.75, .85, 1.0), 25, 12)
for s_ in (-1, 1): col(f'Tunnel_Mur_{s_}', (s_ * (TX_ + .1), TH_ / 2, (TZ0_ + TZ1_) / 2), (.2, TH_, TZ1_ - TZ0_), parent=ROOT)
grp('Declencheur_Bunker', (0, 2.0, TZ0_ - 1.6), ROOT, trigger='bunker', half_extents=[2.3, 2.0, 1.2],
    note='derrière la porte automatique du fond du tunnel : entrée du bunker Z-17 (Spawn_Depuis_Lobby). Dans le monde réuni (z17_monde.glb), le bunker est déjà raccordé ici : pas de chargement.')
grp('Spawn_Retour_Complexe', (0, 0, CZ + 8.5), ROOT, spawn=True, yaw=pi, note='retour depuis le complexe : devant le coffre, dos à la porte')
grp('Spawn_Retour_Bunker', (0, 0, TZ0_ + 3.0), ROOT, spawn=True, yaw=pi, note='retour depuis le bunker : dans le tunnel, devant la porte automatique, regard vers la sortie (+Z)')

# ================================================================================================ rampe + bornes
print('ramp...')
RG = grp('Rampe_Vault', parent=ROOT)
box(RG, 'Beton_Gate', I4, (0, .03, (CZ + 2.8 + CZ + 16) / 2), (14.0, .06, 13.2), world=3)
for s_ in (-1, 1):
    quad(RG, 'Yellow_Paint', I4, (s_ * 6.0, .065, (CZ + 2.8 + CZ + 16) / 2), .2, 13.2, R=Rx(-pi / 2))
quad(RG, 'Hazard_Stripes', I4, (0, .066, CZ + 3.6), 11.2, 1.6, R=Rx(-pi / 2))
quad(RG, 'Mot_Peinture_Sol', I4, (0, .067, CZ + 10.0), 10.0, 2.0, R=Rx(-pi / 2))
for k in range(5):
    z_ = CZ + 5.5 + k * 2.6
    for s_ in (-1, 1):
        bg = grp(f'Borne_{"G" if s_ < 0 else "D"}{k + 1:02d}', (s_ * 7.2, 0, z_), RG)
        S_.add(bg, 'Pipe_Black', cyl_geom(.16, .17, 1.0, 12), T(s_ * 7.2, .5, z_))
        S_.add(bg, 'Yellow_Paint', cyl_geom(.17, .17, .14, 12, False), T(s_ * 7.2, .8, z_))
        S_.add(bg, 'Lampe_Balise', cyl_geom(.11, .12, .06, 10), T(s_ * 7.2, 1.03, z_))
    col(f'Bornes_Col_{k}', (0, .55, z_), (16.3, 1.1, .55), parent=ROOT) if False else None
for s_ in (-1, 1): col(f'Bornes_Col_{s_}', (s_ * 7.2, .5, (CZ + 5.5 + CZ + 5.5 + 4 * 2.6) / 2), (.4, 1.0, 4 * 2.6 + .6), parent=ROOT)
# route d'accès (asphalte) jusqu'au portail de la clôture
box(RG, 'Asphalte', I4, (0, .02, (CZ + 16 + FY) / 2 if 'FY' in globals() else 12.0), (14.0, .04, 28.0), world=6)
for k in range(5): quad(RG, 'Plastic_Beige', I4, (0, .045, 1 + k * 5.0), .25, 2.4, R=Rx(-pi / 2))

# ================================================================================================ poste de contrôle GATE 4 (cabanes)
print('checkpoint...')
_zk = zone_scale((0, 0, 0), 1.0, (0, 0, 5.0))
def shack(name, x0, x1, z0, z1, h=3.1, door_side='S', interior=True):
    g_ = grp(name, ((x0 + x1) / 2, 0, (z0 + z1) / 2), ROOT, zone=21)
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(g_, 'Floor_Concrete', I4, (cx, .1, cz), (w + .4, .2, d + .4), world=2)
    for (ax, az) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)): box(g_, 'Cabane_Gris', I4, (ax, h / 2 + .1, az), (.16, h, .16))
    # murs bas + vitrages + bandeau
    for side, (p0, p1) in {'N': ((x0, z0), (x1, z0)), 'S': ((x0, z1), (x1, z1)), 'O': ((x0, z0), (x0, z1)), 'E': ((x1, z0), (x1, z1))}.items():
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); mx, mz = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        hor = side in 'NS'; sz = (L, None, .1) if hor else (.1, None, L)
        def b_(y0, y1, mat, x_off=0.0, ln=None):
            ln = ln or L
            box(g_, mat, I4, (mx + (x_off if hor else 0), (y0 + y1) / 2 + .1, mz + (0 if hor else x_off)), (ln if hor else .1, y1 - y0, .1 if hor else ln))
        if side == door_side:                                                             # porte
            dw = 1.21; seg = (L - dw) / 2                                        # porte standard du Z-17 : 1,21 x 2,16
            b_(0, h, 'Cabane_Gris', -(dw + seg) / 2, seg); b_(1.1, h, 'Cabane_Gris', (dw + seg) / 2 * 0 + (L / 2 - seg / 2), seg) if False else None
            b_(0, 1.05, 'Cabane_Gris', (L / 2 - seg / 2), seg); b_(1.05, 2.35, 'Vitre_Poste', (L / 2 - seg / 2), seg); b_(2.35, h, 'Cabane_Gris', (L / 2 - seg / 2), seg)
            b_(2.26, h, 'Cabane_Gris', -(L / 2) + seg + dw / 2, dw)
            hx = mx - L / 2 + seg if hor else mx; hz = mz if hor else mz - L / 2 + seg
            dg = grp(name + '_Porte', (hx, 0, hz), g_, interactive='door', swing=-1.4)
            box(dg, 'Door_Grey', I4, (hx + (dw / 2 if hor else 0), 1.18, hz + (0 if hor else dw / 2)), (dw - .02 if hor else .08, 2.16, .08 if hor else dw - .02))
            box(dg, 'Chrome', I4, (hx + (dw - .12 if hor else .05), 1.1, hz + (.05 if hor else dw - .12)), (.04, .2, .04))
        else:
            b_(0, 1.05, 'Cabane_Gris'); b_(1.05, 2.35, 'Vitre_Poste'); b_(2.35, h, 'Cabane_Gris')
    box(g_, 'Cabane_Gris', I4, (cx, h + .2, cz), (w + .7, .14, d + .7))
    box(g_, 'Metal_Dark', I4, (cx - w * .2, h + .55, cz), (1.0, .55, .8))                   # climatiseur
    cyl(g_, 'Metal_Dark', I4, (x1 - .2, h + .25, z0 + .2), (x1 - .2, h + 3.2, z0 + .2), .03, 6)   # antenne
    if interior:
        Bd = C(T(cx, 0, z0 + .45))
        box(g_, 'Plastic_Dark', Bd, (0, .86, 0), (w - .5, .06, .7)); box(g_, 'Metal_Dark', Bd, (0, .45, -.05), (w - .5, .8, .55))
        for i_ in range(int((w - .6) / .7)):
            crt(g_, C(Bd, T(-w / 2 + .65 + i_ * .7, .89, -.05), Ry(0)), i_ % 8, flat=(i_ % 2 == 1))
        box(g_, 'Panel_Buttons', Bd, (0, 1.25, -.25), (w - .6, .32, .05))
        desk_lamp(g_, C(Bd, T(w / 2 - .5, .89, .15)))
        chair(g_, C(T(cx - .3, 0, z0 + 1.35), Ry(pi)))
        S_.light(name + '_Lumiere', 'point', (cx, h - .2, cz), (1, .82, .55), 18, 8)
        S_.add(g_, 'Light_Warm', cyl_geom(.25, .25, .04, 12), T(cx, h + .05, cz))
    col(name + '_Col', (cx, h / 2, cz), (w + .2, h, d + .2), parent=ROOT)
    return g_
shack('Poste_Gate4_A', -15.5, -9.5, -9.0, -3.5, door_side='S')
shack('Poste_Gate4_B', 9.5, 13.5, -7.5, -3.5, h=2.9, door_side='S')
# barrière levante
BB = grp('Barriere_Gate4', (-7.6, 1.05, -1.0), ROOT, interactive='boom_barrier', axis=[0, 0, 1], open_angle=1.35)
box(ROOT, 'Yellow_Paint', I4, (-7.6, .6, -1.0), (.5, 1.2, .5)); box(ROOT, 'Metal_Dark', I4, (-7.6, 1.05, -1.0), (.3, .3, .6))
box(BB, 'Barriere_Rayee', I4, (-.6, 1.05, -1.0), (13.4, .14, .12))
box(BB, 'Metal_Dark', I4, (-8.4, 1.05, -1.0), (1.2, .3, .3))
box(ROOT, 'Yellow_Paint', I4, (6.3, .5, -1.0), (.25, 1.0, .25))
quad(ROOT, 'Panneau_Stop', I4, (-9.0, 2.0, -.45), 1.2, 1.2, R=Ry(.0)); cyl(ROOT, 'Metal_Dark', I4, (-9.0, 0, -.5), (-9.0, 2.6, -.5), .04, 6)
# sacs de sable, caisses, fûts
sandbags('Sacs_Sable_Poste_A', (-17.5, -2.0), (-12.0, -1.2), rows=4)
sandbags('Sacs_Sable_Poste_A2', (-17.8, -2.4), (-17.8, -8.5), rows=4)
sandbags('Sacs_Sable_Poste_B', (15.0, -2.2), (15.0, -7.8), rows=4)
col('Sacs_Col_A', (-14.8, .4, -1.6), (5.6, .8, .7), parent=ROOT); col('Sacs_Col_B', (15.0, .4, -5.0), (.7, .8, 5.6), parent=ROOT)
def crates(x, z, yaw, n=3):
    for k in range(n):
        crate(ROOT, at(x + (k % 2) * 1.05, (k // 2) * .56, z, yaw + rng_l.normal(0, .06)), (1.0, .55, .6))
    col(f'Caisses_Col_{int(x * 10)}_{int(z * 10)}', (x + .5, .4, z), (2.2, .8, .8), yaw, parent=ROOT)
for (x, z, yw, n) in ((-18.5, -10.0, .2, 4), (-12.0, -11.0, 0, 3), (16.5, -9.5, -.3, 3), (-6.5, -7.0, .5, 2), (11.0, -10.0, .1, 4)):
    crates(x, z, yw, n)
def drum(x, z, mat='Fut_Bleu', lying=False):
    S_.add(ROOT, mat, cyl_geom(.3, .3, .9, 12), C(T(x, .3 if lying else .45, z), Rx(pi / 2) if lying else I4))
for (x, z, m_, ly) in ((-19.0, -6.0, 'Fut_Bleu', 0), (-19.6, -5.4, 'Fut_Rouge', 0), (-18.6, -5.2, 'Fut_Bleu', 1), (16.8, -1.0, 'Fut_Rouge', 0), (17.4, -1.4, 'Fut_Bleu', 0),
                       (22.0, 10.0, 'Fut_Rouge', 0), (-19.0, -9.5, 'Fut_Bleu', 1)):
    drum(x, z, m_, ly)
for i, (x, z, yw) in enumerate(((-6.8, 6.0, 0), (6.8, 9.5, 0), (-6.8, 13.0, 0), (6.8, 16.5, 0))):
    jersey(f'Chicane_{i + 1:02d}', x, z, yw, 3.0); col(f'Chicane_Col_{i}', (x, .4, z), (.7, .8, 3.0), parent=ROOT)
for i, (x, z) in enumerate(((-3.0, 2.5), (3.0, 2.5), (-3.5, 17.0), (3.5, 17.0))): cone(i, x, z)     # (plus de cône devant le point de départ)
zone_end(_zk)

# ================================================================================================ clôtures
print('fences...')
FN_ = grp('Clotures', parent=ROOT)
def fence(name, p0, p1, h=2.4, gaps=(), wire=True):
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d); u = d / L; yaw = math.atan2(u[0], u[1])
    n = max(1, int(L / 3.0)); step = L / n
    for i in range(n + 1):
        t = i * step
        if any(a < t < b for a, b in gaps): continue
        p = p0 + u * t; cyl(FN_, 'Metal_Steel', I4, (p[0], 0, p[1]), (p[0], h + .5, p[1]), .05, 6)
    for i in range(n):
        t0, t1 = i * step, (i + 1) * step
        if any(not (t1 <= a or t0 >= b) for a, b in gaps): continue
        m = p0 + u * (t0 + t1) / 2
        quad(FN_, 'Grillage', C(T(m[0], h / 2, m[1]), Ry(yaw + pi / 2)), (0, 0, 0), step, h, (0, 0, step / 1.2, h / 1.2))
        if wire: quad(FN_, 'Barbele', C(T(m[0], h + .32, m[1]), Ry(yaw + pi / 2)), (0, 0, 0), step, .55, (0, 0, step / 3, 1))
    col(name + '_Col', tuple(np.r_[(p0 + p1) / 2, 0][[0, 2, 1]] * [1, 0, 1] + [0, h / 2, 0]), (L, h, .3), yaw + pi / 2, parent=ROOT)
FY = 26.0
fence('Cloture_Avant_G', (-42, FY), (-8.5, FY)); fence('Cloture_Avant_D', (8.5, FY), (42, FY))
FY2 = 52.0                                                    # clôture extérieure : enferme l'aérodrome, le terrain remonte juste derrière
fence('Cloture_Ouest', (-42, CZ + 1), (-42, FY2)); fence('Cloture_Est', (42, CZ + 1), (42, FY2)); fence('Cloture_Aerodrome', (-42, FY2), (42, FY2))
for s_ in (-1, 1):                                                                       # vantaux du portail (ouverts)
    gg = grp(f'Portail_Cloture_{"G" if s_ < 0 else "D"}', (s_ * 8.5, 0, FY), ROOT, interactive='gate_swing', swing=s_ * 1.2)
    p_ = np.array([s_ * 8.5, FY]); q_ = p_ + np.array([-s_ * 8.0 * math.cos(1.2), 8.0 * math.sin(1.2)])
    m_ = (p_ + q_) / 2; yw = math.atan2(q_[0] - p_[0], q_[1] - p_[1])
    quad(gg, 'Grillage', C(T(m_[0], 1.6, m_[1]), Ry(yw + pi / 2)), (0, 0, 0), 8.0, 3.2, (0, 0, 8 / 1.2, 3.2 / 1.2))
    for t_ in (0, 1): pp = p_ + (q_ - p_) * t_; cyl(gg, 'Metal_Steel', I4, (pp[0], 0, pp[1]), (pp[0], 3.3, pp[1]), .06, 6)
    cyl(gg, 'Metal_Steel', I4, (p_[0], 3.2, p_[1]), (q_[0], 3.2, q_[1]), .04, 6); cyl(gg, 'Metal_Steel', I4, (p_[0], .2, p_[1]), (q_[0], .2, q_[1]), .04, 6)
quad(ROOT, 'Mot_Gate4', I4, (0, 6.2, FY), 5.0, 1.25); box(ROOT, 'Metal_Dark', I4, (0, 6.2, FY - .05), (5.4, 1.4, .06))
for s_ in (-1, 1): cyl(ROOT, 'Metal_Dark', I4, (s_ * 8.5, 0, FY), (s_ * 8.5, 6.9, FY), .14, 8)
# ---- « Z-17 - Départ » : zone d'apparition marquée au sol, éclairée, face au porte-coffre
SPZ = FY - 4.5
S_.material('Mot_Depart', tex=tex('mot_depart', TX.stencil_text('Z-17 - DEPART', 1024, 200, (235, 200, 45))), rough=.9, alpha='BLEND')
S_.material('Mot_Coffre_Fleche', tex=tex('mot_coffre_fl', TX.stencil_text('VERS LE COFFRE', 1024, 200, (235, 235, 225))), rough=.9, alpha='BLEND')
DP = grp('Zone_Depart', (0, 0, SPZ), ROOT)
S_.add(DP, 'Yellow_Paint', annulus_geom(1.55, 1.72, 48, 12), C(T(0, .072, SPZ), Rx(-pi / 2)))
S_.add(DP, 'Yellow_Paint', annulus_geom(.0, .09, 12, 1), C(T(0, .073, SPZ), Rx(-pi / 2)))
quad(DP, 'Mot_Depart', I4, (0, .074, SPZ - 2.25), 3.6, .7, R=Rx(-pi / 2))
quad(DP, 'Mot_Coffre_Fleche', I4, (0, .074, SPZ - 3.4), 2.8, .55, R=Rx(-pi / 2))
for s_ in (-1, 1):                                                                                  # 2 lampadaires de chantier + balises
    x_ = s_ * 3.6
    cyl(DP, 'Metal_Dark', I4, (x_, 0, SPZ), (x_, 4.2, SPZ), .07, 8); box(DP, 'Metal_Dark', I4, (x_, .06, SPZ), (.5, .12, .5))
    cyl(DP, 'Metal_Dark', I4, (x_, 4.1, SPZ), (x_ - s_ * .7, 4.1, SPZ), .04, 6)
    box(DP, 'Metal_Dark', I4, (x_ - s_ * .75, 4.0, SPZ), (.45, .12, .3)); box(DP, 'Light_Warm', I4, (x_ - s_ * .75, 3.93, SPZ), (.4, .02, .25))
    S_.light(f'Point_Depart_{"G" if s_ < 0 else "D"}', 'point', (x_ - s_ * .75, 3.7, SPZ), (1.0, .82, .55), 22, 9)
grp('Spawn_Lobby', (0, 0, SPZ), ROOT, spawn=True, yaw=0.0, label='Z-17 - Départ', note='« Z-17 - Départ » : cercle jaune au sol entre deux lampadaires, regard vers le porte-coffre (-Z)')

# ================================================================================================ dépôt de chars (gauche)
print('tanks...')
def tank(name, x, z, yaw, turret_yaw=0.0, gun_elev=0.0):
    g_ = grp(name, (x, 0, z), ROOT, zone=22); B = at(x, 0, z, yaw)          # +X local = avant du char
    hull = [(-3.9, .55), (3.15, .55), (3.95, .95), (3.7, 1.4), (-3.75, 1.45), (-3.95, 1.05)]
    S_.add(g_, 'Char_Sable', extrude_geom(hull, 2.3, 2.0), B)
    for s_ in (-1, 1):
        trk = [(math.cos(a) * r + cx_, math.sin(a) * r + cy_) for cx_, cy_, r, a0 in ((3.35, .5, .5, -pi / 2), (-3.4, .52, .52, pi / 2)) for a in np.linspace(a0, a0 + pi, 7)]
        S_.add(g_, 'Chenille', extrude_geom(trk, .64, .5), C(B, T(0, 0, s_ * 1.5)))
        box(g_, 'Char_Sable', B, (-.1, 1.08, s_ * 1.52), (7.4, .1, .78))                          # garde-boue
        box(g_, 'Char_Sable', B, (-.3, .82, s_ * 1.86), (6.6, .5, .06))                           # jupe latérale
        for k in range(7): S_.add(g_, 'Metal_Dark', cyl_geom(.12, .12, .06, 8), C(B, T(-2.8 + k * .92, .42, s_ * 1.83), Rx(pi / 2)))
    TB = C(B, T(-.4, 1.45, 0), Ry(turret_yaw))
    tur = [(-2.4, -1.55), (1.2, -1.75), (2.35, -.95), (2.35, .95), (1.2, 1.75), (-2.4, 1.55)]
    S_.add(g_, 'Char_Sable', extrude_geom([(a, -b) for a, b in tur][::-1], .82, 2.0), C(TB, T(0, .41, 0), Rx(-pi / 2)))
    box(g_, 'Char_Sable', TB, (2.45, .45, 0), (.4, .6, 1.0))                                      # masque
    GB = C(TB, T(2.5, .48, 0), Rz(gun_elev))
    cyl(g_, 'Char_Sable', GB, (0, 0, 0), (5.2, 0, 0), .15, 12, True, .12)
    cyl(g_, 'Char_Sable', GB, (2.6, 0, 0), (3.2, 0, 0), .22, 12)
    cyl(g_, 'Metal_Dark', GB, (5.0, 0, 0), (5.3, 0, 0), .16, 12)
    cyl(g_, 'Char_Sable', TB, (-.6, .82, .7), (-.6, 1.15, .7), .38, 14); cyl(g_, 'Metal_Dark', TB, (-.6, 1.15, .7), (-.6, 1.22, .7), .34, 14)
    cyl(g_, 'Metal_Dark', TB, (-.3, 1.3, .7), (.6, 1.3, .7), .035, 6)                              # mitrailleuse
    cyl(g_, 'Char_Sable', TB, (-.6, .82, -.6), (-.6, 1.0, -.6), .3, 12)
    for s_ in (-1, 1):
        for k in range(3): cyl(g_, 'Metal_Dark', TB, (1.5, .6 + k * .12, s_ * 1.5), (1.75, .66 + k * .12, s_ * 1.62), .055, 6)
    box(g_, 'Metal_Dark', TB, (-2.45, .4, 0), (.12, .55, 2.6)); box(g_, 'Char_Sable', TB, (-2.7, .55, 0), (.5, .5, 2.4))   # panier arrière
    cyl(g_, 'Metal_Dark', TB, (-1.9, .82, -1.1), (-1.9, 3.4, -1.1), .015, 4)
    box(g_, 'Grating', B, (-3.6, 1.2, 0), (.3, .35, 1.8))
    col(name + '_Col', (x, 1.2, z), (8.2, 2.4, 3.8), yaw, parent=ROOT)
# 2 colonnes décalées, tous les chars face à l'est : les canons passent entre les chars de la colonne suivante
TD = [(-35, -13.0, 0.0, .1, 0), (-35, -6.5, .03, -.12, .05), (-35, 0.0, -.03, .08, 0), (-26, -9.75, .02, -.1, .04), (-26, -3.25, -.02, .12, 0), (-26, 3.25, 0.0, 0, .08)]
for i, (x, z, yw, ty, ge) in enumerate(TD): tank(f'Char_{i + 1:02d}', x, z, yw, ty, ge)
fence('Cloture_Depot_N', (-40.5, -16.5), (-18, -16.5)); fence('Cloture_Depot_S', (-40.5, 5.5), (-18, 5.5), gaps=((14.5, 20.5),))
fence('Cloture_Depot_O', (-40.5, -16.5), (-40.5, 5.5)); fence('Cloture_Depot_E', (-18, -16.5), (-18, 5.5), gaps=((9, 16),))
quad(ROOT, 'Panneau_Danger_G4', I4, (-17.9, 1.8, -10.0), 1.2, 1.2, R=Ry(pi / 2))
for (x, z) in ((-39, -15.7), (-31, -15.7), (-23, -15.7)): crates(x, z, rng_l.uniform(-.1, .1), 3)

# ================================================================================================ parc de véhicules (droite, au fond)
print('motor pool...')
def humvee(name, x, z, yaw, damaged=False):
    g_ = grp(name, (x, 0, z), ROOT, zone=23); B = at(x, 0, z, yaw)          # +X local = avant
    prof = [(-2.3, .55), (2.3, .55), (2.38, 1.05), (1.0, 1.25), (.42, 1.85), (-1.45, 1.85), (-2.3, 1.45)]
    S_.add(g_, 'Humvee_Sable', extrude_geom(prof, 2.1, 1.5), B)
    for s_ in (-1, 1):
        quad(g_, 'Fenetre_Sombre', C(B, T(-.4, 1.52, s_ * 1.052), Ry(0 if s_ > 0 else pi)), (0, 0, 0), 1.55, .5)
        for sx in (-1.55, 1.55):
            S_.add(g_, 'Pneu', cyl_geom(.47, .47, .38, 14), C(B, T(sx, .47, s_ * .98), Rx(pi / 2)))
            S_.add(g_, 'Metal_Dark', cyl_geom(.24, .24, .4, 10), C(B, T(sx, .47, s_ * .98), Rx(pi / 2)))
        box(g_, 'Humvee_Sable', B, (1.55, .98, s_ * 1.02), (1.1, .12, .22)); box(g_, 'Humvee_Sable', B, (-1.55, .98, s_ * 1.02), (1.1, .12, .22))
    quad(g_, 'Fenetre_Sombre', C(B, T(.73, 1.55, 0), Ry(pi / 2), Rx(-.85)), (0, 0, 0), 1.85, .7)
    box(g_, 'Metal_Dark', B, (2.4, .72, 0), (.18, .3, 2.0)); box(g_, 'Grating', B, (2.39, .95, 0), (.04, .2, .9))
    for s_ in (-1, 1): S_.add(g_, 'Light_Warm' if not damaged else 'Plastic_Dark', cyl_geom(.07, .07, .03, 8), C(B, T(2.39, 1.0, s_ * .7), Rz(pi / 2)))
    S_.add(g_, 'Pneu', cyl_geom(.42, .42, .3, 14), C(B, T(-2.45, 1.2, .3), Rz(pi / 2)))
    cyl(g_, 'Metal_Dark', B, (-2.1, 1.85, -.9), (-2.1, 4.0, -.9), .012, 4)
    if damaged: quad(g_, 'Trace_Brulure', C(B, T(0, 1.86, 0), Rx(-pi / 2)), (0, 0, 0), 2.2, 2.0)
    col(name + '_Col', (x, 1.0, z), (4.8, 2.0, 2.3), yaw, parent=ROOT)
hv = 0
for r, z in enumerate((-2.0, 5.0, 12.0)):
    for c_, x in enumerate((20.0, 26.0, 32.0, 38.0)):
        if (r, c_) in ((1, 2), (2, 0)): continue
        hv += 1; humvee(f'Humvee_{hv:02d}', x + rng_l.normal(0, .3), z + rng_l.normal(0, .3), pi + rng_l.normal(0, .06), damaged=(hv % 5 == 0))
for (x, z) in ((39, 17), (19, 17)): crates(x, z, rng_l.uniform(0, 1), 4)

# ================================================================================================ épaves de l'aérodrome (gauche, devant)
print('airfield...')
AF = grp('Aerodrome_Epaves', parent=ROOT, zone=24)
box(AF, 'Asphalte', I4, (5, .03, 39), (60, .06, 12), world=6)
for k in range(9): quad(AF, 'Plastic_Beige', I4, (-22 + k * 6.2, .07, 39), 3.0, .4, R=Rx(-pi / 2))
def jet(name, x, z, yaw, roll=0.0, broken=False):
    g_ = grp(name, (x, 0, z), AF); B = C(at(x, .9, z, yaw), Rx(roll))
    cyl(g_, 'Avion_Gris', B, (-7.0, 0, 0), (5.0, 0, 0), .95, 14, True, .9)
    S_.add(g_, 'Avion_Gris', cyl_geom(.9, .05, 3.2, 14), C(B, T(6.6, 0, 0), Rz(-pi / 2)))
    quad(g_, 'Fenetre_Sombre', C(B, T(4.0, .82, 0), Rx(-pi / 2), Rz(pi / 2)), (0, 0, 0), .9, 2.2)
    wing = [(1.5, 0), (-3.5, 0), (-4.5, 5.5 if not broken else 3.2), (-2.6, 5.5 if not broken else 3.2)]
    for s_ in (-1, 1): S_.add(g_, 'Avion_Gris', extrude_geom([(a, b * s_) for a, b in wing][:: (1 if s_ > 0 else -1)], .16, 2.0), C(B, Rx(-pi / 2)))
    fin = [(-7.0, .6), (-4.8, .6), (-6.8, 3.4), (-7.6, 3.4)]
    S_.add(g_, 'Avion_Gris', extrude_geom(fin, .12, 2.0), B)
    for s_ in (-1, 1): S_.add(g_, 'Avion_Gris', extrude_geom([(-7.2, 0), (-5.2, 0), (-6.8, 2.0 * s_), (-7.6, 2.0 * s_)][:: (1 if s_ > 0 else -1)], .1, 2.0), C(B, Rx(-pi / 2)))
    quad(AF, 'Trace_Brulure', I4, (x, .08, z), 9.0, 7.0, R=Rx(-pi / 2) @ Rz(yaw))
    col(name + '_Col', (x, 1.0, z), (12, 2.0, 3.0), yaw, parent=ROOT)
jet('Epave_Chasseur_01', -16, 36, .4, .35, broken=True); jet('Epave_Chasseur_02', 20, 41, -.9, -.2); jet('Epave_Chasseur_03', 31, 33, 2.4, .1, broken=True)
# avion cargo cassé en deux
CG = grp('Epave_Cargo', (2, 0, 40), AF)
B1 = at(5, 2.1, 41, .15); B2 = C(at(-7, 1.8, 39, .4), Rz(.12))
cyl(CG, 'Avion_Gris', B1, (-6, 0, 0), (8, 0, 0), 2.1, 18, False); S_.add(CG, 'Avion_Gris', cyl_geom(2.1, .6, 3.0, 18), C(B1, T(9.5, -.2, 0), Rz(-pi / 2)))
cyl(CG, 'Avion_Gris', B2, (-7, 0, 0), (2, 0, 0), 2.1, 18, False, 1.4)
S_.add(CG, 'Avion_Gris', extrude_geom([(-6.8, 1.4), (-4.5, 1.4), (-6.5, 5.6), (-7.6, 5.6)], .2, 2.0), B2)
S_.add(CG, 'Avion_Gris', extrude_geom([(2.0, 0), (-1.0, 0), (-1.8, 11.0), (.4, 11.0)], .3, 2.0), C(B1, T(0, 2.1, 0), Rx(-pi / 2)))
S_.add(CG, 'Avion_Gris', extrude_geom([(2.0, 0), (-1.0, 0), (-1.5, 6.0), (.8, 6.0)][::-1], .3, 2.0), C(B1, T(0, 2.1, 0), Rx(-pi / 2), Rz(.0), S(1, -1, 1)))
for k in range(4): cyl(CG, 'Metal_Dark', B1, (1.0, 2.0, 3.5 + k * 2.0), (1.0, .4, 3.5 + k * 2.0), .5, 10)          # moteurs
quad(AF, 'Trace_Brulure', I4, (0, .085, 40), 26, 12, R=Rx(-pi / 2) @ Rz(.2))
col('Epave_Cargo_Col', (1, 2.0, 40), (26, 4.0, 5.0), .2, parent=ROOT)
for k in range(10): S_.add(AF, 'Feu', cyl_geom(.35 * rng_l.uniform(.5, 1), .05, rng_l.uniform(.4, 1.0), 6, False), T(-4 + rng_l.uniform(-3, 3), .3, 39 + rng_l.uniform(-2, 2)))
S_.light('Point_Feu_Cargo', 'point', (-3, 2.0, 39), (1, .45, .12), 160, 22)
for k in range(40):                                                                      # débris
    x, z = rng_l.uniform(-26, 36), rng_l.uniform(30, 47)
    box(AF, rng_l.choice(['Avion_Gris', 'Metal_Dark', 'Rust']), at(x, .08, z, rng_l.uniform(0, 6)), (0, 0, 0), (rng_l.uniform(.3, 1.8), rng_l.uniform(.05, .3), rng_l.uniform(.2, 1.0)))

# ================================================================================================ hangar de maintenance (gauche)
print('hangar...')
_zg = zone_scale((0, 0, 0), 1.0, (0, 0, -2.0))
HG = grp('Hangar_Maintenance', parent=ROOT, zone=25)
HX0_, HX1_, HZ0_, HZ1_, HH = -36.0, -16.0, 8.0, 26.0, 4.8
box(HG, 'Floor_Concrete', I4, ((HX0_ + HX1_) / 2, .06, (HZ0_ + HZ1_) / 2), (HX1_ - HX0_ + 1, .12, HZ1_ - HZ0_ + 1), world=4)
cols_x = np.linspace(HX0_, HX1_, 5)
for i, x in enumerate(cols_x):
    for z in (HZ0_, HZ1_):
        box(HG, 'Rust', I4, (x, HH / 2, z), (.35, HH, .35))
    collapsed = i == 4
    ridge = HH + 2.0 - (1.6 if collapsed else 0)
    for z0_, z1_ in ((HZ0_, (HZ0_ + HZ1_) / 2), (HZ1_, (HZ0_ + HZ1_) / 2)):
        cyl(HG, 'Rust', I4, (x, HH, z0_), (x, ridge, z1_), .14, 4)
    cyl(HG, 'Rust', I4, (x, HH, HZ0_), (x, HH, HZ1_), .1, 4)
for z in (HZ0_, HZ1_, (HZ0_ + HZ1_) / 2): cyl(HG, 'Rust', I4, (HX0_, HH if z != (HZ0_ + HZ1_) / 2 else HH + 2, z), (HX1_ - 5, HH if z != (HZ0_ + HZ1_) / 2 else HH + 2, z), .1, 4)
for i in range(4):                                                                       # toit en tôle (une travée effondrée)
    x0_, x1_ = cols_x[i], cols_x[i + 1]
    for s_ in (-1, 1):
        zc = (HZ0_ + HZ1_) / 2; ze = HZ0_ if s_ < 0 else HZ1_
        p0 = np.array([0, HH + 2.0, zc]); p1 = np.array([0, HH, ze]); L = np.linalg.norm(p1 - p0); ang = math.atan2(p1[1] - p0[1], abs(p1[2] - p0[2]))
        if i == 3 and s_ > 0:
            box(HG, 'Tole_Hangar', C(T((x0_ + x1_) / 2, HH - 1.4, (zc + ze) / 2), Rx(s_ * .9), Rz(.25)), (0, 0, 0), (x1_ - x0_ - .2, .06, L))
            continue
        if i == 2 and s_ < 0:
            for k in range(3): box(HG, 'Tole_Hangar', C(T(x0_ + 1.2 + k * 1.6, HH + 1.0, (zc + ze) / 2), Rx(-s_ * ang)), (0, 0, 0), (1.4, .05, L))
            continue
        box(HG, 'Tole_Hangar', C(T((x0_ + x1_) / 2, HH + 1.0, (zc + ze) / 2), Rx(-s_ * ang)), (0, 0, 0), (x1_ - x0_, .06, L + .4))
for k in range(5):                                                                       # tôles tombées
    box(HG, 'Tole_Hangar', at(-18 + rng_l.uniform(-2, 2), .15 + k * .03, 21 + rng_l.uniform(-3, 3), rng_l.uniform(0, 3)), (0, 0, 0), (3.0, .05, 1.4))
box(HG, 'Tole_Hangar', I4, ((HX0_ + HX1_) / 2 - 2, HH / 2, HZ0_ - .1), (HX1_ - HX0_ - 4, HH, .08))                 # mur du fond
# intérieur : moteur sur bâti, établis, chariots, compresseur, câbles, lampes
EG = grp('Moteur_Sur_Bati', (-27.0, 0, 17.0), HG, interactive='prop')
box(EG, 'Metal_Dark', I4, (-27.0, .45, 17.0), (2.2, .1, 1.2))
for sx in (-1, 1):
    for sz in (-1, 1): box(EG, 'Yellow_Paint', I4, (-27.0 + sx * .95, .22, 17.0 + sz * .5), (.1, .45, .1))
box(EG, 'Rust', I4, (-27.0, 1.05, 17.0), (1.7, .95, .9)); box(EG, 'Metal_Dark', I4, (-27.0, 1.65, 17.0), (1.5, .3, .6))
for k in range(4): cyl(EG, 'Metal_Steel', I4, (-27.6 + k * .4, 1.8, 16.75), (-27.6 + k * .4, 1.95, 16.6), .08, 8)
S_.add(EG, 'Metal_Dark', cyl_geom(.35, .35, .12, 16), C(T(-25.95, 1.0, 17.0), Rz(pi / 2)))
cyl(EG, 'Pipe_Black', I4, (-27.6, 1.3, 17.45), (-28.4, .2, 18.6), .05, 6)
for (x, z, yw) in ((-23.5, 15.0, .4), (-30.5, 19.5, -.6)): tool_cart(x, z, yw)
for (x, z) in ((-34.5, 12.0), (-34.5, 16.0)):
    box(HG, 'Bois_Palette', I4, (x, .9, z), (1.0, .08, 3.0)); box(HG, 'Metal_Dark', I4, (x, .45, z - 1.3), (.9, .9, .1)); box(HG, 'Metal_Dark', I4, (x, .45, z + 1.3), (.9, .9, .1))
    quad(HG, 'Pegboard_Guns', I4, (x - .45, 1.8, z), 3.0, 1.2, R=Ry(pi / 2)) if False else box(HG, 'Pipe_Red', I4, (x - .3, 1.4, z + .9), (.5, .9, .6))
cyl(HG, 'Pipe_Red', I4, (-19.5, .45, 11.0), (-18.0, .45, 11.0), .38, 14); box(HG, 'Metal_Dark', I4, (-18.8, .95, 11.0), (.5, .25, .4))    # compresseur
for (x, z, r) in ((-21.0, 23.5, .6), (-33.0, 24.0, .5)): spool(f'Touret_{int(-x)}', x, z, rng_l.uniform(0, 3), r)
for k in range(5): S_.add(HG, 'Pneu', torus_geom(.45, .17, 12, 6), C(T(-34.5, .17 + k * .34, 23.5), Rx(pi / 2)))
for k in range(6):
    a = np.array([-27 + rng_l.uniform(-4, 4), .03, 17 + rng_l.uniform(-4, 4)]); b = a + [rng_l.uniform(-3, 3), 0, rng_l.uniform(-3, 3)]
    cyl(HG, 'Rubber_Black', I4, tuple(a), tuple(b), .025, 4)
quad(HG, 'Huile_Sol', I4, (-27.0, .125, 17.6), 3.0, 2.2, R=Rx(-pi / 2))
for i, x in enumerate((-30.0, -22.0)):
    cyl(HG, 'Metal_Dark', I4, (x, HH + 1.6, 17.0), (x, 3.6, 17.0), .01, 4)
    S_.add(HG, 'Metal_Dark', cyl_geom(.12, .45, .35, 12, False), T(x, 3.45, 17.0)); S_.add(HG, 'Light_Warm', cyl_geom(.4, .4, .02, 12), T(x, 3.28, 17.0))
    S_.light(f'Point_Hangar_{i + 1}', 'point', (x, 3.1, 17.0), (1, .8, .55), 55, 14)
humvee('Humvee_Atelier', -21.0, 19.5, pi / 2 + .1, damaged=False)
col('Hangar_Moteur_Col', (-27, .9, 17), (2.4, 1.8, 1.4), parent=ROOT)
for x in cols_x:
    for z in (HZ0_, HZ1_): col(f'Hangar_Poteau_Col_{int(-x)}_{int(z)}', (x, HH / 2, z), (.5, HH, .5), parent=ROOT)

# ================================================================================================ antennes sur la falaise (comms)
zone_end(_zg)
print('comms array...')
AG = grp('Antennes_Comms', parent=ROOT, zone=26)
def dish_geom(Rd, depth, seg=36, rings=7):
    f = Rd * Rd / (4 * depth); P, N, U, I = [], [], [], []
    for j in range(rings + 1):
        r = Rd * j / rings; y = r * r / (4 * f)
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; nn = np.array([-r / (2 * f) * math.cos(a), 1, -r / (2 * f) * math.sin(a)]); nn /= np.linalg.norm(nn)
            P.append((math.cos(a) * r, y, math.sin(a) * r)); N.append(tuple(nn)); U.append((.5 + .5 * math.cos(a) * j / rings, .5 + .5 * math.sin(a) * j / rings))
    for j in range(rings):
        for i in range(seg):
            a_ = j * (seg + 1) + i; b_ = a_ + seg + 1; I += [a_, b_, a_ + 1, a_ + 1, b_, b_ + 1]
    return Geom(P, N, U, I), f
def dish(name, pos, Rd, aim, parent):
    pos = np.asarray(pos, float); d = np.asarray(aim, float) - pos; d /= np.linalg.norm(d)
    gg = grp(name, tuple(pos), parent, interactive='dish', animated='dish_sway')
    Md = C(T(*pos), align_y(d)); g_, f_ = dish_geom(Rd, Rd * .28)
    S_.add(gg, 'Antenne_Parabole', g_, Md); S_.add(gg, 'Metal_Dark', torus_geom(Rd, Rd * .03, 36, 5), C(Md, T(0, Rd * .28, 0), Rx(pi / 2)))
    for k in range(3):
        a = k * 2 * pi / 3; cyl(gg, 'Metal_Dark', Md, (math.cos(a) * Rd * .95, Rd * .27, math.sin(a) * Rd * .95), (0, f_, 0), Rd * .012, 4)
    cyl(gg, 'Plastic_Dark', Md, (0, f_ - .1, 0), (0, f_ + .15, 0), Rd * .06, 8)
    cyl(gg, 'Metal_Dark', Md, (0, 0, 0), (0, -Rd * .35, 0), Rd * .1, 8)
def lattice_tower(g, x, z, y0, H, base=2.2, top=.5):
    pts = lambda y: [(x + sx * (base + (top - base) * (y - y0) / H), y, z + sz * (base + (top - base) * (y - y0) / H)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lv = np.linspace(y0, y0 + H, 9)
    for i in range(4): cyl(g, 'Metal_Steel', I4, pts(y0)[i], pts(y0 + H)[i], .09, 4)
    for a, b in zip(lv[:-1], lv[1:]):
        P0, P1 = pts(a), pts(b)
        for i in range(4):
            cyl(g, 'Metal_Steel', I4, P0[i], P1[(i + 1) % 4], .035, 4); cyl(g, 'Metal_Steel', I4, P1[i], P1[(i + 1) % 4], .035, 4)
TY = CH + 1.5
_zc = zone_scale((44, TY, -45), .6, (-22, 0, 18))
box(AG, 'Beton_Gate', I4, (44, TY - .3, -45), (16, .6, 10), world=3)
lattice_tower(AG, 44, -45, TY, 26)
dish('Parabole_1', (44, TY + 15, -43.2), 2.2, (20, TY + 6, 30), AG)
dish('Parabole_2', (45.5, TY + 20, -44.5), 1.6, (60, TY + 30, 40), AG)
dish('Parabole_3', (42.6, TY + 10, -44.0), 1.2, (0, TY, 40), AG)
for k in range(4): cyl(AG, 'Plastic_Beige', I4, (44 + .5 * (k % 2), TY + 22 + k * .9, -44.6), (44 + .5 * (k % 2), TY + 22.6 + k * .9, -44.6), .32, 12)
cyl(AG, 'Metal_Dark', I4, (44, TY + 26, -45), (44, TY + 31, -45), .05, 6)
beacon('Balise_Antenne', AG, (44, TY + 31, -45))
lattice_tower(AG, 34, -42, TY, 13, 1.2, .35)
dish('Parabole_4', (34, TY + 10, -40.8), 1.4, (-10, TY + 4, 40), AG)
dish('Parabole_Sol', (52, TY + 2.2, -47), 3.6, (10, TY + 30, 40), AG)
box(AG, 'Cabane_Gris', I4, (38.5, TY + 1.4, -47.5), (4.0, 2.8, 3.0)); box(AG, 'Metal_Dark', I4, (38.5, TY + 2.95, -47.5), (4.4, .2, 3.4))
S_.light('Point_Antennes', 'point', (44, TY + 31.5, -44.4), (1, .1, .06), 120, 30)
zone_end(_zc)

# ================================================================================================ trappe de secours (fond droit)
print('escape hatch...')
_zt = zone_scale((0, 0, 0), 1.0, (HXC - 52.0, 0, 0))
_zh = zone_scale(H0, HS)
EH = grp('Trappe_Secours', parent=ROOT, zone=27)
HC = np.array([52.0, 3.85, CZ + .3]); HR = 3.6
box(EH, 'Beton_Gate', I4, (52.0, HY1 - .9, CZ + .5), (HX1 - HX0, 1.8, 3.0), world=3)
for s_ in (-1, 1): box(EH, 'Beton_Gate', I4, (52.0 + s_ * (HX1 - HX0) / 2 - s_ * .8, (HY1 - 1.8) / 2, CZ + .5), (1.6, HY1 - 1.8, 3.0), world=3)
S_.add(EH, 'Metal_Dark', torus_geom(HR + .25, .22, 56, 8), C(T(*HC), T(0, 0, -.5)))
hd = grp('Trappe_Secours_Porte', tuple(HC + [-HR - .35, 0, .7]), EH, interactive='vault_door', locked=True, swing=-1.5, wheel='Trappe_Secours_Volant')
S_.add(hd, 'Rust', cyl_geom(HR, HR, 1.0, 56, True), C(T(*HC), Rx(pi / 2)))
for R_ in (HR - .35, HR * .55): S_.add(hd, 'Metal_Dark', torus_geom(R_, .13, 48, 6), C(T(*(HC + [0, 0, .55]))))
for k in range(6): box(hd, 'Metal_Dark', C(T(*HC), Rz(k * pi / 3)), (HR * .55, 0, .58), (HR * .55, .3, .12))
hw = grp('Trappe_Secours_Volant', tuple(HC + [0, 0, .85]), hd, interactive='vault_wheel', animated='rotate')
S_.add(hw, 'Rust', torus_geom(.95, .07, 36, 8), C(T(*(HC + [0, 0, .9]))))
for k in range(4): a = k * pi / 2; cyl(hw, 'Rust', I4, tuple(HC + [0, 0, .9]), tuple(HC + [math.cos(a) * .95, math.sin(a) * .95, .9]), .04, 6)
quad(EH, 'Mot_Secours', I4, (52.0, HY1 - .9, CZ + 2.02), 7.0, 1.1)
S_.add(EH, 'Light_Red', sphere_geom(.18, 10, 8), T(52.0, HY1 + .3, CZ + 1.6))
S_.light('Point_Trappe', 'point', (52.0, HY1 - .4, CZ + 3.0), (1, .45, .25), 22, 12)
zone_end(_zh)
zone_end(_zt)
humvee('Humvee_Abandonne', 34.0, CZ + 4.5, 1.4, damaged=True)
sandbags('Sacs_Sable_Trappe', (HXC - 6.5, CZ + 5.5), (HXC - 3.5, CZ + 6.5), rows=3)
for (x, z, m_) in ((HXC + 4.5, CZ + 4.0, 'Fut_Rouge'), (HXC + 5.1, CZ + 4.6, 'Fut_Bleu')): drum(x, z, m_)
# ---- petit bureau derrière la trappe de secours
print('escape office...')
_zo = zone_scale((0, 0, 0), 1.0, (HXC - 52.0, 0, 0))
OB = grp('Bureau_Trappe', parent=ROOT, zone=28)
OX0, OX1, OZ0, OZ1, OH = 48.4, 55.6, CZ - 4.6, CZ + .9, 3.0
box(OB, 'Floor_Concrete', I4, ((OX0 + OX1) / 2, -.05, (OZ0 + OZ1) / 2), (OX1 - OX0, .1, OZ1 - OZ0), world=3)
box(OB, 'Wall_Dark', I4, ((OX0 + OX1) / 2, OH + .1, (OZ0 + OZ1) / 2), (OX1 - OX0 + .4, .2, OZ1 - OZ0 + .2), world=3)
box(OB, 'Wall_Plates', I4, ((OX0 + OX1) / 2, OH / 2, OZ0 - .1), (OX1 - OX0 + .4, OH, .2), world=3)
for x_ in (OX0 - .1, OX1 + .1): box(OB, 'Wall_Plates', I4, (x_, OH / 2, (OZ0 + OZ1) / 2), (.2, OH, OZ1 - OZ0), world=3)
DX0, DX1, DY1 = 51.05, 52.95, 2.5                                                      # ouverture derrière la porte ronde
box(OB, 'Beton_Gate', I4, ((OX0 - .9 + DX0) / 2, (OH + .9) / 2, OZ1 + .1), (DX0 - OX0 + 1.1, OH + .9, .3), world=3)
box(OB, 'Beton_Gate', I4, ((DX1 + OX1 + .9) / 2, (OH + .9) / 2, OZ1 + .1), (OX1 - DX1 + 1.1, OH + .9, .3), world=3)
box(OB, 'Beton_Gate', I4, (52.0, (DY1 + OH + .9) / 2, OZ1 + .1), (DX1 - DX0, OH + .9 - DY1, .3), world=3)
box(OB, 'Roche', I4, (52.0, OH + .55, OZ1 - 1.9), (OX1 - OX0 + 1.8, .7, 4.0), world=6)                      # bouchon rocheux au-dessus du bureau
for x_ in (DX0, DX1): box(OB, 'Hazard_Stripes', I4, (x_, DY1 / 2, OZ1 - .06), (.08, DY1, .04))
# mobilier
Bd = C(T(52.0, 0, OZ0 + .55))
box(OB, 'Bois_Palette', Bd, (0, .76, 0), (2.0, .05, .8)); box(OB, 'Metal_Dark', Bd, (-.85, .37, 0), (.3, .74, .7)); box(OB, 'Metal_Dark', Bd, (.85, .37, 0), (.3, .74, .7))
crt(OB, C(Bd, T(-.45, .79, -.12)), 3); crt(OB, C(Bd, T(.35, .79, -.1)), 6, flat=True)
desk_lamp(OB, C(Bd, T(.85, .79, .15))); mug(OB, C(Bd, T(-.1, .79, .25)))
for k in range(4): quad(OB, 'Paper', C(Bd, T(-.2 + k * .14, .79 + k * .002, .2), Rx(-pi / 2), Rz(rng_l.normal(0, .3))), (0, 0, 0), .21, .29)
chair(OB, C(T(52.2, 0, OZ0 + 1.45), Ry(pi + .3)))
quad(OB, 'World_Map', I4, (52.0, 1.75, OZ0 + .02), 2.2, 1.1)
for k in range(2):                                                                     # classeurs
    x_ = OX0 + .35 + k * .55; box(OB, 'Cabane_Gris', I4, (x_, .66, OZ0 + .35), (.5, 1.32, .6))
    for j in range(4): box(OB, 'Chrome', I4, (x_, .2 + j * .32, OZ0 + .66), (.14, .02, .02))
for j in range(4):                                                                     # étagère + classeurs
    box(OB, 'Metal_Dark', I4, (OX1 - .3, .35 + j * .5, (OZ0 + OZ1) / 2 - .4), (.4, .03, 1.6))
    for k in range(7): box(OB, ['Pipe_Red', 'Olive_Drab', 'Plastic_Dark', 'Carton'][(j + k) % 4], I4, (OX1 - .3, .5 + j * .5, (OZ0 + OZ1) / 2 - 1.05 + k * .2), (.3, .26, .1))
for z_ in ((OZ0 + OZ1) / 2 - 1.2, (OZ0 + OZ1) / 2 + .4): cyl(OB, 'Metal_Dark', I4, (OX1 - .1, 0, z_), (OX1 - .1, 2.05, z_), .02, 4); cyl(OB, 'Metal_Dark', I4, (OX1 - .5, 0, z_), (OX1 - .5, 2.05, z_), .02, 4)
box(OB, 'Olive_Drab', I4, (OX0 + .4, .2, OZ1 - 1.6), (.7, .25, 1.9)); box(OB, 'Mattress', I4, (OX0 + .4, .36, OZ1 - 1.6), (.65, .08, 1.8))   # lit de camp
box(OB, 'Metal_Dark', I4, (OX0 + 1.35, .45, OZ1 - .45), (.5, .9, .4)); box(OB, 'Plastic_Dark', I4, (OX0 + 1.35, .98, OZ1 - .45), (.42, .16, .28))   # radio
cyl(OB, 'Metal_Dark', I4, (52.0, OH, (OZ0 + OZ1) / 2), (52.0, OH - .35, (OZ0 + OZ1) / 2), .01, 4)
S_.add(OB, 'Metal_Dark', cyl_geom(.08, .3, .22, 12, False), T(52.0, OH - .42, (OZ0 + OZ1) / 2)); S_.add(OB, 'Light_Warm', cyl_geom(.27, .27, .02, 12), T(52.0, OH - .53, (OZ0 + OZ1) / 2))
S_.light('Point_Bureau_Trappe', 'point', (52.0, OH - .65, (OZ0 + OZ1) / 2), (1, .8, .55), 9, 7)
for (nm, c_, sz) in (('Bureau_Mur_Fond', ((OX0 + OX1) / 2, OH / 2, OZ0 - .1), (OX1 - OX0 + .4, OH, .2)), ('Bureau_Mur_G', (OX0 - .1, OH / 2, (OZ0 + OZ1) / 2), (.2, OH, OZ1 - OZ0)),
                     ('Bureau_Mur_D', (OX1 + .1, OH / 2, (OZ0 + OZ1) / 2), (.2, OH, OZ1 - OZ0)), ('Bureau_Facade_G', ((OX0 + DX0) / 2, OH / 2, OZ1 + .1), (DX0 - OX0, OH, .3)),
                     ('Bureau_Facade_D', ((DX1 + OX1) / 2, OH / 2, OZ1 + .1), (OX1 - DX1, OH, .3)), ('Bureau_Bureau', (52.0, .4, OZ0 + .55), (2.0, .8, .8)),
                     ('Bureau_Etagere', (OX1 - .3, 1.0, (OZ0 + OZ1) / 2 - .4), (.45, 2.0, 1.7))):
    col(nm, c_, sz, parent=ROOT)
col('Trappe_Porte_Col', (52.0, 1.25, OZ1 + .45), (DX1 - DX0, 2.5, .3), parent=ROOT)
grp('Trappe_Porte_Col_Note', (52.0, 1.25, OZ1 + .45), ROOT, note='collider de la porte ronde : à désactiver quand Trappe_Secours_Porte est ouverte')
zone_end(_zo)

# ================================================================================================ éclairage : mâts projecteurs + lune
print('lights...')
for i, (x, z, tx, tz) in enumerate(((-9.0, 7.0, -4, -10), (9.5, 8.0, 6, -10), (-16.0, -15.0, -29, -5), (14.0, -15.5, 28, -3), (12.0, 23.0, 0, 10), (-22.0, 29.0, -4, 39))):
    g_ = grp(f'Mat_Projecteur_{i + 1:02d}', parent=ROOT)
    H_ = 7.0
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(g_, 'Rust', I4, (x + sx * .5, 0, z + sz * .5), (x + sx * .15, H_, z + sz * .15), .06, 4)
    box(g_, 'Metal_Dark', I4, (x, H_, z), (1.8, .12, .6))
    d_ = np.array([tx - x, -H_, tz - z], float); d_ /= np.linalg.norm(d_)
    for s_ in (-1, 0, 1):
        p_ = np.array([x + s_ * .6, H_ + .3, z]); S_.add(g_, 'Metal_Dark', cyl_geom(.3, .2, .42, 10), C(T(*p_), align_y(d_)))
        S_.add(g_, 'Light_Warm', cyl_geom(.26, .26, .02, 10), C(T(*(p_ + d_ * .22)), align_y(d_)))
    S_.light(f'Spot_Mat_{i + 1}', 'spot', (x, H_ + .4, z), (1, .9, .74), 1100, 75, (tx, 0, tz), .4, .85)
    col(f'Mat_Projecteur_Col_{i + 1}', (x, 1.5, z), (1.2, 3.0, 1.2), parent=ROOT)
S_.lights.append(dict(name='Lune_Orage', kind='directional', pos=S_.mapP((-40, 60, 40)), color=(.62, .72, 1.0), intensity=.55, range=None,
                      target=S_.mapP((0, 0, 0)), inner=.3, outer=.7, parent=None))
# poteaux électriques + câbles le long de la route
poles = [(-8.8, 9.0 + k * 7.0) for k in range(3)]
for i, (x, z) in enumerate(poles):
    cyl(ROOT, 'Bois_Palette', I4, (x, 0, z), (x, 6.0, z), .14, 6); cyl(ROOT, 'Bois_Palette', I4, (x - 1.0, 5.5, z), (x + 1.0, 5.5, z), .06, 4)
for a, b in zip(poles[:-1], poles[1:]):
    for dx in (-.9, .9):
        P0 = np.array([a[0] + dx, 5.55, a[1]]); P1 = np.array([b[0] + dx, 5.55, b[1]])
        for k in range(5):
            t0, t1 = k / 5, (k + 1) / 5
            p0 = P0 + (P1 - P0) * t0 - [0, .9 * math.sin(pi * t0), 0]; p1 = P0 + (P1 - P0) * t1 - [0, .9 * math.sin(pi * t1), 0]
            cyl(ROOT, 'Rubber_Black', I4, tuple(p0), tuple(p1), .02, 4)
# flaques, traces d'huile, débris au sol
for k in range(18):
    x, z = rng_l.uniform(-16, 16), rng_l.uniform(-14, 24)
    quad(ROOT, 'Huile_Sol', I4, (x, .05, z), rng_l.uniform(1, 3), rng_l.uniform(.8, 2.4), R=Rx(-pi / 2) @ Rz(rng_l.uniform(0, 3)))

# ================================================================================================ caméras (12 points de vue de la planche)
S_.camera('Vue_L01_Perimetre_Gate4', (0, 11.0, FY + 3.0), (0, 3.0, CZ))
S_.camera('Vue_L02_Checkpoint_Gate4', (-3.0, 2.0, 10.5), (-13, 1.4, 0))
S_.camera('Vue_L03_Depot_Chars', (-15.0, 4.5, 4.5), (-30, 1.0, -6))
S_.camera('Vue_L04_Parc_Vehicules', (12.0, 3.5, 19.0), (30, 1.0, 3))
S_.camera('Vue_L05_Porte_Coffre', (0, 2.2, CZ + 14.0), (0, 3.0, CZ))
S_.camera('Vue_L06_Rampe_Contre_Plongee', (0, .45, CZ + 18.0), (0, 3.4, CZ))
S_.camera('Vue_L07_Postes_Controle', (-11.0, 1.6, 5.5), (-12.5, 1.3, -3))
S_.camera('Vue_L08_Mecanisme_Coffre', (-1.2, 4.7, CZ + 6.4), (-4.0, 5.0, CZ + 2.9))
S_.camera('Vue_L09_Epaves_Aerodrome', (-26.0, 9.0, 24.0), (5, 1.0, 40))
S_.camera('Vue_L10_Hangar_Maintenance', (-9.0, 2.6, 19.0), (-27, 1.6, 14))
S_.camera('Vue_L11_Antennes_Comms', (6.0, 6.0, 4.0), (21, CH + 7, -26))
S_.camera('Vue_L12_Trappe_Secours', (HXC - 1.5, 1.7, CZ + 9.0), (HXC, 1.4, CZ))
S_.camera('Vue_L13_Bureau_Trappe', (HXC + 2.8, 1.65, CZ + .2), (HXC - 1.5, 1.0, CZ - 4.4))
S_.camera('Vue_L14_Tunnel_Coffre', (2.0, 1.7, CZ - 1.0), (0, 1.8, CZ - 9.5))

assert len(S_.ctxs) == 1
S_.MERGE_STATIC = True; S_.QUANTIZE = True; S_.CHUNK = 40.0; S_.MR_MAX = 256
S_.KEEP = {'Vault_Gate4_Porte', 'Vault_Gate4_Volant', 'Vault_Gate4_Panneau', 'Trappe_Secours_Porte', 'Trappe_Secours_Volant', 'Barriere_Gate4',
           'Engrenage_A', 'Engrenage_B', 'Engrenage_C', 'Poste_Gate4_A_Porte', 'Poste_Gate4_B_Porte', 'Portail_Cloture_G', 'Portail_Cloture_D',
           'Parabole_1', 'Parabole_2', 'Parabole_3', 'Parabole_4', 'Parabole_Sol', 'Gyrophare_Vault_G', 'Gyrophare_Vault_D', 'Balise_Antenne',
           'Declencheur_Bunker', 'Spawn_Lobby', 'Spawn_Retour_Complexe', 'Trappe_Porte_Col_Note'}
S_.write(out, 'Z17_Lobby_Gate4') if 'root_name' in S_.write.__code__.co_varnames else S_.write(out)
meta = dict(fichier=out, unites='metres, Y vers le haut, echelle x2 (comme la base)', spawn=dict(depart='Spawn_Lobby', retour_complexe='Spawn_Retour_Complexe'),
            vers_bunker=dict(declencheur='Declencheur_Bunker', porte='Porte_Auto_Bunker', condition='Vault_Gate4_Porte ouverte', niveau_cible='bunker_z17', spawn_cible='Spawn_Depuis_Lobby'),
            interactifs=['Vault_Gate4_Porte (volant + ouverture)', 'Vault_Gate4_Panneau', 'Trappe_Secours_Porte', 'Barriere_Gate4', 'Poste_Gate4_A_Porte', 'Poste_Gate4_B_Porte', 'Portail_Cloture_G/D'],
            cameras=[c['name'] for c in S_.cams], lumieres=[L['name'] for L in S_.lights], colliders=len(COLS))
json.dump(meta, open(out.replace('.glb', '_meta.json'), 'w'), ensure_ascii=False, indent=1)
print('triangles', S_.tri, 'size MB', os.path.getsize(out) / 1e6, 'lights', len(S_.lights))
