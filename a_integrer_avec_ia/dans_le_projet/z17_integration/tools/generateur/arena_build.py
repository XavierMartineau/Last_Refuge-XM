"""ARÈNE FINALE — aérodrome avancé Écho-9 (design original) (map indépendante, chargée seulement après la grande porte de sortie).
python3 arena_build.py arene_finale.glb   ->  arene_finale.glb + arene_meta.json
Même échelle que la base (x2 uniforme : un joueur mesure ~3,4 unités)."""
import sys, json
_src = open('build.py').read()
exec(_src[:_src.index('# ================================================================= HALL SHELL')])     # Scene x2, matériaux & helpers de base
import arena_tex as AT, comms_tex as CT
out = sys.argv[1] if len(sys.argv) > 1 else 'arene_finale.glb'
print('arena textures...')
_c, _m, _n = AT.dirt(); S_.material('Terre_Arene', tex=tex('terre_arene', _c), mr=tex('terre_arene_mr', _m), normal=tex('terre_arene_n', _n), metal=1, rough=1)
_c, _m, _n = AT.ruined_plaster(); S_.material('Enduit_Ruine', tex=tex('enduit_ruine', _c), mr=tex('enduit_ruine_mr', _m), normal=tex('enduit_ruine_n', _n), metal=1, rough=1)
_c, _m, _n = CT.rock_tex(); S_.material('Roche', tex=tex('roche', _c), mr=tex('roche_mr', _m), normal=tex('roche_n', _n), metal=1, rough=1)
S_.material('Ciel_Arene', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('ciel_arene', AT.sky_ember()), emis_strength=1.0, rough=1, double=True)
S_.material('Toile_Verte', tex=tex('toile_verte', AT.canvas_green()), rough=.95, double=True)
S_.material('Planches', tex=tex('planches', AT.planks()), rough=.85)
S_.material('Grillage', tex=tex('grillage', AT.chainlink(), 'PNG'), rough=.6, metal=.5, alpha='MASK', cutoff=.4, double=True)
S_.material('Barbele', tex=tex('barbele', AT.barbed(), 'PNG'), rough=.5, metal=.6, alpha='MASK', cutoff=.4, double=True)
S_.material('Panneau_Zone_Infectee', tex=tex('panneau_zone', AT.warning_sign()), rough=.6)
S_.material('Panneau_Arene', tex=tex('panneau_arene', AT.warning_sign(512, ('ARENE', 'Z-17'))), rough=.6)
S_.material('Pin_Feuillage', color=(.11, .2, .09), rough=.9)
S_.material('Ecorce', color=(.22, .15, .1), rough=.95)
S_.material('Fenetre_Sombre', color=(.02, .025, .03), rough=.3, metal=.3)
S_.material('Pneu', color=(.04, .04, .04), rough=.85)
S_.material('Vitre_Cabine', color=(.5, .6, .65, .35), rough=.05, metal=.4, alpha='BLEND', double=True)
pm('Container_Rouge', seed=361, paint=(120, 38, 28), under=(70, 40, 30), chip=.7)
pm('Container_Bleu', seed=362, paint=(40, 66, 92), under=(70, 50, 36), chip=.7)
S_.material('Beton_Barriere', color=(1.5, 1.48, 1.4, 1), tex=t_floor, normal=t_floor_n, rough=.85)
S_.material('Sac_Sable', tex=tex('sandbag', TX.cloth(256, 81, (150, 132, 95))), rough=.95)
S_.material('Mot_Arene', tex=tex('mot_arene', TX.stencil_text('ARENE', 1024, 256, (225, 215, 185))), rough=.85, alpha='BLEND')

COLS = []                                          # (name, centre, taille, yaw) en unités plan -> exportés dans arene_meta.json
def col(name, c, s, yaw=0.0, parent=None):
    g_ = grp(name + '-colonly', parent=parent, collider=True)
    box(g_, 'Collider', I4, c, s, Ry(yaw)); COLS.append((name, c, s, yaw))
def at(x, y, z, yaw=0.0): return C(T(x, y, z), Ry(yaw))
rng_a = np.random.default_rng(2024)

ROOT = grp('Arene_Finale', zone=12)
# ---------------------------------------------------------------- terrain + ciel
print('terrain...')
_nz = TX.pnoise(256, 2.2, 401)
def nzs(a, b, s=1 / 90.0):
    u = (a * s) % 1 * 255; v = (b * s) % 1 * 255; i, j = int(u), int(v); fu, fv = u - i, v - j; i1, j1 = (i + 1) % 256, (j + 1) % 256
    return (_nz[j, i] * (1 - fu) + _nz[j, i1] * fu) * (1 - fv) + (_nz[j1, i] * (1 - fu) + _nz[j1, i1] * fu) * fv
def grid_geom(nu, nv, fn):
    P, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            p, uv = fn(i / nu, j / nv); P.append(p); U.append(uv)
    P = np.array(P, float); idx = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; b = a + nu + 1; idx += [a, b, a + 1, a + 1, b, b + 1]
    tri = np.array(idx).reshape(-1, 3); Nn = np.zeros_like(P)
    fnrm = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3): np.add.at(Nn, tri[:, k], fnrm)
    Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9
    return Geom([tuple(p) for p in P], [tuple(n) for n in Nn], U, idx)
AR = 32.0                                                                          # demi-côté de l'arène (clôture)
def ground_h(x, z):
    d = max(abs(x), abs(z)) - (AR + 4.0)
    if abs(x) < 12 and AR - 1 < z < AR + 16: d = min(d, -1.0 + max(0.0, abs(x) - 10) * 2)     # plateforme plate de l'armurerie
    base = .25 * (nzs(x, z, 1 / 9.0) - .5)
    if d <= 0: return base * (.4 if max(abs(x), abs(z)) < AR else 1.0)
    return base + 18.0 * (1 - math.exp(-d / 22.0)) * (.6 + .8 * nzs(x + 300, z, 1 / 40.0)) + 30.0 * max(0.0, (d - 50) / 60) ** 1.5
TG = grp('Terrain_Arene', parent=ROOT)
S_.add(TG, 'Terre_Arene', grid_geom(64, 64, lambda s, t: ((-130 + 260 * s, ground_h(-130 + 260 * s, -130 + 260 * t), -130 + 260 * t), ((-130 + 260 * s) / 6, (-130 + 260 * t) / 6))))
S_.add(TG, 'Ciel_Arene', sphere_geom(240.0, 48, 24), T(0, -25, 0))
col('Arene_Col_Sol', (0, -.2, 0), (2 * AR + 30, .4, 2 * AR + 30), parent=ROOT)

# ---------------------------------------------------------------- arbres (pins, arbres morts)
def pine(g, x, z, hgt=9.0, y0=None):
    y0 = ground_h(x, z) if y0 is None else y0
    cyl(g, 'Ecorce', I4, (x, y0 - .3, z), (x, y0 + hgt * .45, z), .18 * hgt / 9, 6)
    for k in range(4):
        yb = y0 + hgt * (.22 + k * .19); r = hgt * (.3 - k * .06)
        S_.add(g, 'Pin_Feuillage', cyl_geom(r, .05, hgt * .32, 8, False), T(x, yb + hgt * .16, z))
PT = grp('Arbres', parent=ROOT)
for k in range(45):
    a = rng_a.uniform(0, 2 * pi); r = rng_a.uniform(AR + 12, 95)
    x, z = math.cos(a) * r, math.sin(a) * r
    if abs(x) < 9 and z > AR: continue                                         # garder la vue depuis l'armurerie
    pine(PT, x, z, rng_a.uniform(7, 15))
for (x, z) in ((-29.0, 19.0), (-27.0, 27.0), (27.5, 3.5), (-6.0, 22.0), (-29.0, -6.0), (12.0, 28.0)):                # arbres morts calcinés
    y0 = ground_h(x, z); cyl(PT, 'Ecorce', I4, (x, y0, z), (x + .3, y0 + 7, z), .3, 6, True, .08); col(f'Arbre_Col_{int(x)}_{int(z)}', (x, 1.5, z), (.8, 3, .8), parent=ROOT)
    for b_ in range(4):
        a = b_ * 1.6; yb = y0 + 3 + b_ * .9; cyl(PT, 'Ecorce', I4, (x, yb, z), (x + math.cos(a) * 2.2, yb + 1.4, z + math.sin(a) * 2.2), .1, 5, True, .03)

# ---------------------------------------------------------------- enceinte : murs en T béton (certains tombés) + barbelés concertina
print('walls...')
FN_ = grp('Enceinte_Murs_T', parent=ROOT)
GAPS = {('S', 0.0): 2.0, ('N', 10.0): 3.7}                                   # S = armurerie, N = portail de sortie
for side, (ax, sgn) in (('S', ('z', 1)), ('N', ('z', -1)), ('E', ('x', 1)), ('O', ('x', -1))):
    gap = [(c, w) for (s_, c), w in GAPS.items() if s_ == side]
    t = -AR; yaw = 0.0 if ax == 'z' else pi / 2
    while t < AR - .01:
        mid = t + .65; t += 1.3
        if any(abs(mid - c) < w for c, w in gap): continue
        px, pz = (mid, sgn * AR) if ax == 'z' else (sgn * AR, mid)
        r = rng_a.random()
        if r < .07:                                                         # panneau tombé vers l'extérieur + concertina
            B_ = C(T(px, 0, pz), Ry(yaw), Rx(sgn * 1.35))
            box(FN_, 'Beton_Barriere', B_, (0, 1.8, 0), (1.24, 3.6, .25))
            for k in range(3): S_.add(FN_, 'Rust', torus_geom(.45, .02, 10, 3), C(T(px, .45, pz), Ry(yaw), Ry(pi / 2), T(0, 0, (k - 1) * .4)))
            continue
        tilt = rng_a.normal(0, .025)
        B_ = C(T(px, 0, pz), Ry(yaw), Rz(tilt))
        box(FN_, 'Beton_Barriere', B_, (0, 1.85, 0), (1.24, 3.7, .25), world=2)
        box(FN_, 'Beton_Barriere', B_, (0, .2, 0), (1.24, .4, 1.4), world=2)
        S_.add(FN_, 'Rust', torus_geom(.32, .015, 6, 3), C(B_, T(0, 3.95, 0), Ry(pi / 2)))
        if rng_a.random() < .12: quad(FN_, 'Panneau_Zone_Infectee', C(B_, T(0, 1.8, -sgn * .135), Ry(pi) if sgn > 0 else I4), (0, 0, 0), .8, .8)
    col(f'Enceinte_Col_{side}', ((0, 2.0, sgn * AR) if ax == 'z' else (sgn * AR, 2.0, 0)), ((2 * AR, 4.0, .4) if ax == 'z' else (.4, 4.0, 2 * AR)), parent=ROOT)
for (x, z) in ((-AR + .6, -AR + .6), (AR - .6, -AR + .6), (AR - .6, AR - .6), (-AR + .6, AR - .6)):
    sph(ROOT, 'Light_Red', I4, (x, 4.1, z), .12)

# ---------------------------------------------------------------- armurerie de départ (hors de l'arène, au sud)
print('armory...')
AM = grp('Armurerie_Arene', parent=ROOT, zone=12)
AX0, AX1, AZ0, AZ1, AH_ = -7.0, 7.0, AR + 1.0, AR + 11.0, 3.6
box(AM, 'Floor_Concrete', I4, (0, -.1, (AZ0 + AZ1) / 2), (AX1 - AX0 + .8, .2, AZ1 - AZ0 + .8), world=4)
box(AM, 'Beton_Barriere', I4, (0, AH_ + .2, (AZ0 + AZ1) / 2), (AX1 - AX0 + .8, .4, AZ1 - AZ0 + .8), world=4)
for x_ in (AX0 - .2, AX1 + .2): box(AM, 'Wall_Plates', I4, (x_, AH_ / 2, (AZ0 + AZ1) / 2), (.4, AH_, AZ1 - AZ0 + .8), world=4)
box(AM, 'Wall_Plates', I4, (0, AH_ / 2, AZ1 + .2), (AX1 - AX0 + .8, AH_, .4), world=4)
for x0_, x1_ in ((AX0 - .4, -1.6), (1.6, AX1 + .4)): box(AM, 'Wall_Plates', I4, ((x0_ + x1_) / 2, AH_ / 2, AZ0 - .2), (x1_ - x0_, AH_, .4), world=4)
box(AM, 'Wall_Plates', I4, (0, (2.8 + AH_) / 2, AZ0 - .2), (3.2, AH_ - 2.8, .4), world=4)
for x_ in (AX0 - .2, AX1 + .2): col(f'Armurerie_Col_Mur_{"O" if x_ < 0 else "E"}', (x_, AH_ / 2, (AZ0 + AZ1) / 2), (.4, AH_, AZ1 - AZ0 + .8), parent=ROOT)
col('Armurerie_Col_Mur_S', (0, AH_ / 2, AZ1 + .2), (AX1 - AX0 + .8, AH_, .4), parent=ROOT)
for x0_, x1_ in ((AX0 - .4, -1.6), (1.6, AX1 + .4)): col(f'Armurerie_Col_Mur_N{int(x0_)}', ((x0_ + x1_) / 2, AH_ / 2, AZ0 - .2), (x1_ - x0_, AH_, .4), parent=ROOT)
# porte coulissante blindée vers l'arène + bouton
DG = grp('Porte_Armurerie_Arene', (0, 0, AZ0 - .2), AM, interactive='door', mode='slide', slide=[3.2 * S_.K, 0, 0], state='closed', locked=False, label='Porte de l\'arène')
box(DG, 'Door_Blast', I4, (0, 1.4, AZ0 - .2), (3.2, 2.8, .25))
for y_ in (.5, 1.4, 2.3): box(DG, 'Metal_Dark', I4, (0, y_, AZ0 + .0), (3.0, .1, .06))
quad(DG, 'Hazard_Stripes', C(T(0, .2, AZ0 - .05)), (0, 0, 0), 3.0, .35, (0, 0, 5, 1))
quad(DG, 'Hazard_Stripes', C(T(0, .2, AZ0 - .35), Ry(pi)), (0, 0, 0), 3.0, .35, (0, 0, 5, 1))
col('Porte_Armurerie_Arene_Col', (0, 1.4, AZ0 - .2), (3.2, 2.8, .3), parent=ROOT)
for x_ in (-1.7, 1.7): quad(AM, 'Hazard_Stripes', C(T(x_, 1.4, AZ0 + .01)), (0, 0, 0), .2, 2.8, (0, 0, .4, 4.4))
bp = grp('Bouton_Porte_Arene', (2.3, 1.3, AZ0 + .05), AM, interactive='arena_door_button', label='Ouvrir la porte de l\'arène', door='Porte_Armurerie_Arene')
box(bp, 'Metal_Dark', I4, (2.3, 1.3, AZ0 + .05), (.25, .35, .1)); S_.add(bp, 'LED_Red', cyl_geom(.06, .06, .06, 12), C(T(2.3, 1.3, AZ0 + .12), Rx(pi / 2)))
quad(AM, 'Mot_Arene', C(T(0, 3.15, AZ0 + .01)), (0, 0, 0), 2.4, .6)
quad(AM, 'Panneau_Arene', C(T(0, 3.2, AZ0 - .41), Ry(pi)), (0, 0, 0), 1.0, 1.0)
sph(AM, 'Light_Red', I4, (2.3, 2.95, AZ0 + .1), .09)
# râtelier de l'arme du joueur (l'arme elle-même vient du système d'inventaire du jeu)
RK = grp('Ratelier_Arme_Joueur', (0, 1.35, AZ1 - .25), AM, interactive='weapon_rack', label='Récupérer mon arme')
box(RK, 'Planches', I4, (0, 1.35, AZ1 - .08), (2.4, 1.6, .1))
for x_ in (-.9, .9): box(RK, 'Metal_Dark', I4, (x_, 1.35, AZ1 - .2), (.08, .08, .25))
box(RK, 'Metal_Dark', I4, (0, .6, AZ1 - .25), (2.4, .08, .35))
sph(RK, 'Light_Warm', I4, (0, 2.3, AZ1 - .2), .08)
grp('Point_Arme_Joueur', (0, 1.42, AZ1 - .32), RK, anchor='player_weapon', note='placer ici le modèle 3D de l\'arme actuelle du joueur (inventaire existant)')
quad(AM, 'Mot_Arene', C(T(0, 2.55, AZ1 - .02), Ry(pi)), (0, 0, 0), 1.6, .4)
# décor : étagères de munitions (décor seulement), bancs, casiers, table, lumières
for x_ in (-5.6, 5.6):
    for lv in range(4):
        box(AM, 'Metal_Steel', I4, (x_, .3 + lv * .65, AZ0 + 5.0), (.6, .04, 3.2))
        for k in range(4): box(AM, 'Olive_Drab', I4, (x_, .45 + lv * .65, AZ0 + 3.8 + k * .8), (.4, .26, .5))
    for dz in (3.4, 6.6): box(AM, 'Metal_Dark', I4, (x_, 1.25, AZ0 + dz), (.6, 2.5, .05))
    col(f'Armurerie_Col_Etagere_{int(x_)}', (x_, 1.25, AZ0 + 5.0), (.7, 2.5, 3.3), parent=ROOT)
for x_ in (-2.6, 2.6):
    box(AM, 'Planches', I4, (x_, .45, AZ0 + 6.0), (2.0, .08, .45))
    for dx in (-.8, .8): box(AM, 'Metal_Dark', I4, (x_ + dx, .22, AZ0 + 6.0), (.06, .44, .4))
for i in range(4):
    B = at(-5.9, 0, AZ1 - .9 - i * .55, pi / 2); box(AM, 'Metal_Steel', B, (0, .95, 0), (.5, 1.9, .45)); box(AM, 'Chrome', B, (.18, 1.0, .235), (.03, .12, .02))
box(AM, 'Planches', I4, (4.4, .78, AZ1 - 1.4), (2.0, .06, 1.0))
for dx in (-.9, .9):
    for dz in (-.4, .4): box(AM, 'Metal_Dark', I4, (4.4 + dx, .38, AZ1 - 1.4 + dz), (.06, .76, .06))
quad(AM, 'Paper', C(T(4.3, .815, AZ1 - 1.4), Rx(-pi / 2), Rz(.2)), (0, 0, 0), .6, .42)
for x_ in (-3.5, 3.5):
    box(AM, 'Metal_Dark', I4, (x_, AH_ - .05, (AZ0 + AZ1) / 2), (1.4, .08, .25)); box(AM, 'Light_Cool', I4, (x_, AH_ - .1, (AZ0 + AZ1) / 2), (1.3, .03, .16))
S_.light('Point_Armurerie_Arene', 'point', (0, AH_ - .5, (AZ0 + AZ1) / 2), (1, .9, .75), 30, 14)
S_.light('Point_Porte_Arene', 'point', (0, 2.6, AZ0 + 1.0), (1, .15, .08), 10, 6)
grp('Spawn_Armurerie_Arene', (0, 0, AZ1 - 2.2), ROOT, spawn=True, yaw=0.0, note='le joueur regarde vers -Z (la porte de l\'arène)')

exec(open('arena_props.py').read())

# ---------------------------------------------------------------- projecteurs (éclairage cinématique)
print('lights...')
for i, (x, z) in enumerate(((-27.0, -27.0), (27.0, -27.0), (27.0, 26.0), (-27.0, 26.0))):
    g_ = grp(f'Mat_Eclairage_{i + 1:02d}', parent=ROOT)
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(g_, 'Rust', I4, (x + sx * .5, 0, z + sz * .5), (x + sx * .15, 9.0, z + sz * .15), .06, 4)
    box(g_, 'Metal_Dark', I4, (x, 9.0, z), (1.6, .12, .6))
    d_ = np.array([-x, -9.0 * 1.3, -z]); d_ /= np.linalg.norm(d_)
    for s_ in (-1, 1):
        p_ = np.array([x + s_ * .5, 9.3, z]); S_.add(g_, 'Metal_Dark', cyl_geom(.32, .22, .45, 10), C(T(*p_), align_y(d_)))
        S_.add(g_, 'Light_Warm', cyl_geom(.28, .28, .02, 10), C(T(*(p_ + d_ * .24)), align_y(d_)))
    S_.light(f'Spot_Projecteur_Arene_{i + 1}', 'spot', (x, 9.4, z), (1, .9, .72), 900, 70, (x * .15, 0, z * .15), .45, .9)
    col(f'Tour_Projecteur_Col_{i + 1}', (x, 1.5, z), (1.2, 3.0, 1.2), parent=ROOT)
# soleil bas (directionnel) — ajouté tel quel (pas de mise à l'échelle d'intensité pour un directionnel)
S_.lights.append(dict(name='Soleil_Couchant', kind='directional', pos=S_.mapP((60, 40, -20)), color=(1, .62, .4), intensity=2.4, range=None,
                      target=S_.mapP((0, 0, 0)), inner=.3, outer=.7, parent=None))

# ---------------------------------------------------------------- 75 points d'apparition de zombies
print('zombie spawns...')
ZTYPES = ['classique'] * 35 + ['rapide'] * 15 + ['massif'] * 10 + ['mutant'] * 10 + ['mutant_special'] * 5
def blocked(x, z, m=1.6):
    if abs(x) < 9 and z > AR - 12: return True                                     # couloir de sortie de l'armurerie
    for (_, c, s, yaw) in COLS:
        if s[0] > 40 or s[2] > 40: continue
        r = max(s[0], s[2]) / 2 + m
        if abs(x - c[0]) < r and abs(z - c[2]) < r: return True
    return False
pts = []; tries = 0
while len(pts) < len(ZTYPES) and tries < 20000:
    tries += 1; x, z = rng_a.uniform(-AR + 2, AR - 2), rng_a.uniform(-AR + 2, AR - 2)
    if blocked(x, z) or any((x - a) ** 2 + (z - b) ** 2 < 2.4 ** 2 for a, b in pts): continue
    pts.append((x, z))
pts.sort(key=lambda p: p[1])                                                        # les plus éloignés de l'armurerie d'abord
ZS = grp('Zombies_Spawns', parent=ROOT)
order = ['mutant_special'] * 5 + ['massif'] * 10 + ['mutant'] * 10 + ['rapide'] * 15 + ['classique'] * 35
for i, ((x, z), typ) in enumerate(zip(pts, order)):
    grp(f'Zombie_Spawn_{i + 1:02d}', (x, 0, z), ZS, zombie_spawn=True, type=typ, yaw=round(float(rng_a.uniform(0, 2 * pi)), 3))

# ---------------------------------------------------------------- caméras de présentation
S_.camera('Vue_A1_Armurerie', (-5.0, 1.75, AZ1 - 1.0), (0, 1.4, AZ0))
S_.camera('Vue_A2_Sortie_Arene', (0, 1.75, AR - 1.5), (4, 2.0, 0))
S_.camera('Vue_A3_Helico_Ecrase', (14.0, 2.4, 10.0), (4, 1.5, 1.5))
S_.camera('Vue_A4_Panorama', (26.0, 7.0, 30.0), (-4, 1.0, -6))
S_.camera('Vue_A5_Depot_Carburant', (8.0, 2.0, -4.0), (22, 2.5, -16))
S_.camera('Vue_A6_Hangar', (-22.0, 2.0, -4.0), (-10, 3.0, -22))
S_.camera('Vue_A7_Portail_Sortie', (6.0, 1.75, -AR + 10.0), (10, 2.5, -AR))

assert len(S_.ctxs) == 1
S_.MERGE_STATIC = True; S_.KEEP = {'Point_Arme_Joueur', 'Ratelier_Arme_Joueur', 'Porte_Armurerie_Arene', 'Bouton_Porte_Arene', 'Portail_Sortie_Arene', 'Porte_Retour_Complexe', 'Voyant_Sortie_Rouge', 'Voyant_Sortie_Vert'}
S_.write(out)
meta = dict(fichier=out, unites='metres, Y vers le haut, echelle x2 (comme la base)', taille_arene=[2 * AR * S_.K, 2 * AR * S_.K],
            spawn_joueur=dict(node='Spawn_Armurerie_Arene', position=[0, 0, (AZ1 - 2.2) * S_.K], regard='-Z'),
            arme_joueur=dict(ratelier='Ratelier_Arme_Joueur', ancre='Point_Arme_Joueur', regle="ne pas créer d'arme : afficher/équiper l'arme du système d'inventaire existant"),
            porte_arene=dict(node='Porte_Armurerie_Arene', bouton='Bouton_Porte_Arene', slide=[3.2 * S_.K, 0, 0]),
            portes_niveaux=dict(entree=dict(node='Porte_Retour_Complexe', vers='complexe', spawn_cible='Spawn_Retour_Arene'), sortie=dict(node='Portail_Sortie_Arene', vers='niveau suivant', verrou='tous les zombies morts', spawn_retour='Spawn_Retour_Niveau_Suivant')),
            zombies=[dict(node=f'Zombie_Spawn_{i + 1:02d}', type=t, position=[round(x * S_.K, 2), 0, round(z * S_.K, 2)]) for i, ((x, z), t) in enumerate(zip(pts, order))],
            colliders_aabb=[], lumieres=[L['name'] for L in S_.lights])
for (nm, c, s, yaw) in COLS:                                                       # AABB monde (x, z) pour l'IA (2D)
    hx, hz = s[0] / 2, s[2] / 2; ca, sa = abs(math.cos(yaw)), abs(math.sin(yaw)); ex, ez = hx * ca + hz * sa, hx * sa + hz * ca
    meta['colliders_aabb'].append(dict(name=nm, min=[round((c[0] - ex) * S_.K, 3), round((c[1] - s[1] / 2) * S_.K, 3), round((c[2] - ez) * S_.K, 3)],
                                       max=[round((c[0] + ex) * S_.K, 3), round((c[1] + s[1] / 2) * S_.K, 3), round((c[2] + ez) * S_.K, 3)]))
json.dump(meta, open(out.replace('.glb', '').replace('arene_finale', 'arene') + '_meta.json' if 'arene_finale' in out else 'arene_meta.json', 'w'), ensure_ascii=False, indent=1)
print('zombies', len(meta['zombies']), 'colliders', len(meta['colliders_aabb']))
import os; print('triangles', S_.tri, 'size MB', os.path.getsize(out) / 1e6)
