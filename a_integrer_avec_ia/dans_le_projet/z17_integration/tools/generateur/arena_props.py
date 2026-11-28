# =====================================================================================
#  ARÈNE — décor ORIGINAL « Aérodrome avancé Écho-9 » (inspiré de l'ambiance des références, pas copié)
#  piste d'atterrissage fissurée, hélicoptère écrasé en feu, hangar demi-lune effondré, dépôt de carburant,
#  château d'eau, gabions HESCO, convoi de camions brûlés, casemate, radôme, murs en T avec barbelés.
#  exécuté depuis arena_build.py (mêmes helpers / matériaux)
# =====================================================================================
print('echo-9 props...')
_bs = open('build.py').read(); exec(_bs[_bs.index('DOOR_TXT = {}'):_bs.index('DOOR_LABELS =')])     # helpers de portes (door_unit…)
_c, _m, _n = AT.asphalt(); S_.material('Asphalte_Piste', tex=tex('asphalte', _c), mr=tex('asphalte_mr', _m), normal=tex('asphalte_n', _n), metal=1, rough=1)
S_.material('Peinture_Piste', color=(.78, .76, .7, .85), rough=.8, alpha='BLEND')
S_.material('Gabion_HESCO', tex=tex('hesco', AT.hesco()), rough=.95)
S_.material('Brule', color=(.05, .045, .04), rough=.95)
S_.material('Trace_Brulure', color=(.02, .02, .02, .75), rough=1, alpha='BLEND')
S_.material('Feu', color=(0, 0, 0), emis=(1, .42, .08), emis_strength=6, rough=1)
S_.material('Mot_Echo9', tex=tex('mot_echo9', TX.stencil_text('ECHO-9', 1024, 256, (210, 200, 175))), rough=.85, alpha='BLEND')
S_.material('Mot_Sortie', tex=tex('mot_sortie', TX.stencil_text('SORTIE', 1024, 256, (225, 215, 185))), rough=.85, alpha='BLEND')
S_.material('Mot_Retour', tex=tex('mot_retour', TX.stencil_text('RETOUR', 1024, 256, (225, 215, 185))), rough=.85, alpha='BLEND')
pm('Helico_Kaki', seed=371, paint=(74, 80, 52), under=(60, 52, 40), chip=.72)
pm('Tole_Hangar', seed=372, paint=(98, 102, 94), under=(90, 60, 40), chip=.6)
pm('Cuve_Ocre', seed=373, paint=(150, 118, 62), under=(80, 54, 38), chip=.68)
pm('Camion_Brule', seed=374, paint=(52, 40, 34), under=(90, 50, 30), chip=.5)
EP = grp('Aerodrome_Echo9', parent=ROOT)
def ground_quad(mat, x, z, w, d, yaw=0.0, y=.06, rect=(0, 0, 1, 1)):
    quad(EP, mat, C(T(x, y, z), Ry(yaw), Rx(-pi / 2)), (0, 0, 0), w, d, rect)

# ---------------------------------------------------------------- piste (est-ouest) + marquages + cratères
ground_quad('Asphalte_Piste', 0, 1.0, 2 * AR, 11.0, 0, .05, (0, 0, 2 * AR / 6, 11 / 6))
for k in range(-13, 14, 2): ground_quad('Peinture_Piste', k * 2.2, 1.0, 2.4, .25, 0, .07)
for s_ in (-1, 1):
    for k in range(6): ground_quad('Peinture_Piste', s_ * (AR - 3.0), 1.0 - 4.0 + k * 1.6, 2.6, .5, 0, .07)
    ground_quad('Peinture_Piste', 0, 1.0 + s_ * 5.2, 2 * AR - 2, .18, 0, .07)
for (x, z, r) in ((-9.0, -1.5, 2.2), (17.0, 3.0, 1.6), (-21.0, 4.0, 1.8), (9.0, 15.0, 1.4), (-4.0, -11.0, 1.5)):
    ground_quad('Trace_Brulure', x, z, 2 * r, 2 * r, rng_a.uniform(0, 3), .08)
    for k in range(9):
        a = k * 2 * pi / 9; S_.add(EP, 'Roche', sphere_geom(1, 6, 4), C(T(x + math.cos(a) * r * 1.05, .05, z + math.sin(a) * r * 1.05), Ry(a), S(.5, .22, .3)))

# ---------------------------------------------------------------- hélicoptère de transport écrasé (pièce centrale)
HX, HZ, HY = 4.0, 1.5, .55
HB = C(T(HX, 0, HZ), Ry(.55), Rz(.22))                 # couché sur le flanc
HG = grp('Helico_Ecrase', parent=ROOT)
cyl(HG, 'Helico_Kaki', HB, (-3.6, 1.45, 0), (3.2, 1.45, 0), 1.35, 12, True, 1.3)
S_.add(HG, 'Helico_Kaki', sphere_geom(1.3, 12, 8), C(HB, T(3.3, 1.35, 0), S(1.35, 1.0, 1.0)))
quad(HG, 'Fenetre_Sombre', C(HB, T(4.2, 1.75, 0), Ry(pi / 2), Rx(-.5)), (0, 0, 0), 1.8, .9)
cyl(HG, 'Helico_Kaki', HB, (-3.6, 1.8, 0), (-9.0, 2.4, .5), .5, 8, True, .22)                 # poutre de queue
box(HG, 'Helico_Kaki', C(HB, T(-9.0, 3.0, .5), Rz(-.25)), (0, 0, 0), (1.2, 1.6, .12))
box(HG, 'Metal_Dark', HB, (-1.0, 3.0, 0), (1.8, .5, 1.1))                                    # moteur
cyl(HG, 'Metal_Dark', HB, (-.4, 3.2, 0), (-.4, 3.9, 0), .14, 8)
for a, L, droop in ((.3, 6.5, -.12), (1.9, 3.1, .05), (3.6, 6.8, -.2)):                       # pales tordues / cassées
    B_ = C(HB, T(-.4, 3.95, 0), Ry(a), Rz(droop)); box(HG, 'Metal_Dark', B_, (L / 2, 0, 0), (L, .05, .42))
box(HG, 'Metal_Dark', C(T(11.0, .04, -3.5), Ry(1.1)), (0, 0, 0), (5.6, .05, .42))              # pale arrachée au sol
for s_ in (-1, 1): cyl(HG, 'Metal_Dark', HB, (-2.0, .15, s_ * 1.1), (2.4, .15, s_ * 1.1), .07, 6)  # patins
quad(HG, 'Mot_Echo9', C(HB, T(-1.0, 1.6, 1.36)), (0, 0, 0), 2.6, .65)
for k in range(9):                                                                              # foyers d'incendie
    px, pz = HX + rng_a.uniform(-3, 4), HZ + rng_a.uniform(-2.5, 2.5)
    S_.add(HG, 'Feu', cyl_geom(.3 * rng_a.uniform(.5, 1), .05, rng_a.uniform(.35, .8), 6, False), T(px, .3, pz))
ground_quad('Trace_Brulure', HX, HZ, 13.0, 8.0, .55, .09)
col('Helico_Col', (HX, 1.3, HZ), (8.0, 2.6, 3.2), .55, parent=ROOT)
col('Helico_Col_Queue', (HX - 5.6 * math.cos(.55), 1.2, HZ + 5.6 * math.sin(.55)), (5.0, 2.4, 1.2), .55, parent=ROOT)
S_.light('Point_Feu_Helico', 'point', (HX + .5, 1.6, HZ), (1, .45, .12), 90, 20)

# ---------------------------------------------------------------- hangar demi-lune (nord), partie est effondrée
HGR = grp('Hangar_Effondre', parent=ROOT)
R_, HZc = 6.0, -22.0
arch = [(R_ * math.cos(a), R_ * math.sin(a)) for a in np.linspace(0, pi, 13)]
S_.add(HGR, 'Tole_Hangar', extrude_geom(arch, 14.0, 2.0), C(T(-9.0, 0, HZc), Ry(pi / 2)))      # x -16..-2
for xk in np.arange(-15.8, -1.8, 1.4): S_.add(HGR, 'Rust', torus_geom(R_ + .04, .06, 14, 4), C(T(xk, 0, HZc), Ry(pi / 2)))
quad(HGR, 'Fenetre_Sombre', C(T(-16.02, 0, HZc), Ry(-pi / 2)), (0, 2.6, 0), 6.5, 5.2)           # grande porte ouverte (noir)
quad(HGR, 'Mot_Echo9', C(T(-16.03, 0, HZc), Ry(-pi / 2)), (0, 5.4, 0), 3.2, .8)
S_.add(HGR, 'Tole_Hangar', extrude_geom([(p[0], p[1] * .55) for p in arch], 6.0, 2.0), C(T(1.4, -.4, HZc), Rz(-.12), Ry(pi / 2)))  # tronçon écrasé
for k in range(8):                                                                               # tôles tombées
    S_.add(HGR, 'Tole_Hangar', box_geom(2.4, .05, 1.2), C(T(rng_a.uniform(-2, 5), .1 + k * .02, HZc + rng_a.uniform(-6, 6)), Ry(rng_a.uniform(0, 3)), Rx(rng_a.uniform(-.3, .3))))
col('Hangar_Col', (-9.0, 3.0, HZc), (14.0, 6.0, 2 * R_), parent=ROOT)
col('Hangar_Col_Effondre', (1.4, 1.6, HZc), (6.0, 3.2, 2 * R_), parent=ROOT)

# ---------------------------------------------------------------- dépôt de carburant (est)
FD = grp('Depot_Carburant', parent=ROOT)
for i, (x, z, r, hgt, tilt) in enumerate(((22.0, -21.0, 2.4, 5.2, 0), (27.0, -14.0, 2.0, 4.4, 0), (20.5, -12.5, 2.2, 2.6, .18))):
    B_ = C(T(x, 0, z), Rx(tilt))
    S_.add(FD, 'Cuve_Ocre', cyl_geom(r, r, hgt, 16, True), C(B_, T(0, hgt / 2, 0)))
    S_.add(FD, 'Cuve_Ocre', cyl_geom(r, r * .2, .7, 16, True), C(B_, T(0, hgt + .35, 0)))
    for k in range(int(hgt / .5)): S_.add(FD, 'Rust', torus_geom(r + .02, .03, 16, 3), C(B_, T(0, .3 + k * .5, 0)))
    cyl(FD, 'Rust', B_, (r + .1, 0, 0), (r + .1, hgt, 0), .03, 4); cyl(FD, 'Rust', B_, (r + .5, 0, 0), (r + .5, hgt, 0), .03, 4)
    col(f'Cuve_Carburant_Col_{i + 1}', (x, hgt / 2, z), (2 * r, hgt, 2 * r), parent=ROOT)
    if tilt: ground_quad('Trace_Brulure', x - 1.0, z + 3.0, 6.0, 4.0, .4, .09)
for z in (-21.0, -14.0):                                                                           # tuyauterie
    cyl(FD, 'Rust', I4, (16.5, 1.2, z), (25.0, 1.2, z), .18, 8)
    for x in (17.0, 19.0): cyl(FD, 'Metal_Dark', I4, (x, 0, z), (x, 1.2, z), .06, 4)
for (x0, z0, x1, z1) in ((17.0, -25.0, 30.0, -25.0), (17.0, -9.5, 30.0, -9.5), (17.0, -25.0, 17.0, -9.5)):   # muret de rétention
    box(FD, 'Beton_Barriere', I4, ((x0 + x1) / 2, .3, (z0 + z1) / 2), (abs(x1 - x0) + .3, .6, abs(z1 - z0) + .3), world=3)
    col(f'Muret_Col_{int(x0)}_{int(z0)}_{int(z1)}', ((x0 + x1) / 2, .3, (z0 + z1) / 2), (abs(x1 - x0) + .3, .6, abs(z1 - z0) + .3), parent=ROOT)
for k in range(10):                                                                                # fûts
    x, z = 14.0 + rng_a.uniform(-2, 2), -17.0 + rng_a.uniform(-5, 5)
    S_.add(FD, 'Container_Rouge' if k % 3 else 'Container_Bleu', cyl_geom(.3, .3, .9, 10, True), C(T(x, .45 if k % 4 else .3, z), Rx(0 if k % 4 else pi / 2)))
col('Futs_Col', (14.0, .45, -17.0), (3.0, .9, 9.0), parent=ROOT)
S_.light('Point_Feu_Cuve', 'point', (20.0, 1.5, -10.0), (1, .4, .1), 60, 16)
for k in range(5): S_.add(FD, 'Feu', cyl_geom(.28, .05, .5 + k * .08, 6, False), T(19.5 + k * .4, .3, -10.0 + (k % 2) * .6))

# ---------------------------------------------------------------- château d'eau (ouest)
WT = grp('Chateau_Eau', parent=ROOT); WX_, WZ_ = -24.0, -15.0
for sx in (-1, 1):
    for sz in (-1, 1): cyl(WT, 'Rust', I4, (WX_ + sx * 1.8, 0, WZ_ + sz * 1.8), (WX_ + sx * 1.2, 9.0, WZ_ + sz * 1.2), .12, 6)
for y_ in (3.0, 6.0):
    for (ax, az, bx, bz) in ((-1, -1, 1, 1), (1, -1, -1, 1)):
        cyl(WT, 'Rust', I4, (WX_ + ax * 1.6, y_ - 1.4, WZ_ + az * 1.6), (WX_ + bx * 1.4, y_ + 1.4, WZ_ + bz * 1.4), .04, 4)
S_.add(WT, 'Rust', cyl_geom(2.4, 2.4, 3.2, 16, True), T(WX_, 10.6, WZ_))
S_.add(WT, 'Rust', cyl_geom(2.6, .2, 1.3, 16, True), T(WX_, 12.85, WZ_))
for k in range(22): box(WT, 'Metal_Dark', I4, (WX_ + 2.0, .3 + k * .42, WZ_), (.05, .04, .5))
col('Chateau_Eau_Col', (WX_, 1.5, WZ_), (3.8, 3.0, 3.8), parent=ROOT)

# ---------------------------------------------------------------- gabions HESCO (couverts) — remplacent sacs de sable / barrières
def hesco_line(x, z, yaw, n, h=1.0):
    B_ = at(x, 0, z, yaw)
    for k in range(n): box(EP, 'Gabion_HESCO', B_, ((k - (n - 1) / 2) * 1.1, h * .55, 0), (1.06, h * 1.1, 1.06))
    col(f'HESCO_Col_{int(x * 10)}_{int(z * 10)}', (x, h * .55, z), (n * 1.1, h * 1.1, 1.1), yaw, parent=ROOT)
for (x, z, yaw, n, h) in ((-9.0, 12.0, 0, 5, 1), (-11.2, 14.8, pi / 2, 4, 1), (12.0, 13.0, .3, 6, 1), (-2.0, -8.0, 0, 4, 1), (15.0, -3.5, pi / 2, 5, 1.6),
                          (-16.0, -4.0, .2, 6, 1), (6.0, -14.0, -.2, 4, 1), (24.0, 8.0, pi / 2, 4, 1.6), (-27.0, 6.0, pi / 2, 5, 1)):
    hesco_line(x, z, yaw, n, h)

# ---------------------------------------------------------------- convoi de camions brûlés (route ouest)
def truck(name, x, z, yaw):
    g_ = grp(name, parent=ROOT); B_ = at(x, 0, z, yaw)
    box(g_, 'Camion_Brule', B_, (0, 1.25, 2.6), (2.3, 1.7, 1.8)); box(g_, 'Fenetre_Sombre', B_, (0, 1.6, 3.51), (2.0, .7, .02))
    box(g_, 'Camion_Brule', B_, (0, .75, -.9), (2.4, .3, 5.0)); box(g_, 'Brule', B_, (0, .45, .5), (1.2, .35, 7.6))
    for s_ in (-1, 1): box(g_, 'Camion_Brule', B_, (s_ * 1.15, 1.25, -.9), (.08, .7, 5.0))
    for k in range(4):                                                                       # arceaux de bâche (toile brûlée)
        zk = -3.0 + k * 1.4; cyl(g_, 'Rust', B_, (-1.15, .9, zk), (-1.15, 2.4, zk), .03, 4); cyl(g_, 'Rust', B_, (1.15, .9, zk), (1.15, 2.4, zk), .03, 4)
        cyl(g_, 'Rust', B_, (-1.15, 2.4, zk), (1.15, 2.4, zk), .03, 4)
    for sx in (-1, 1):
        for sz in (2.4, -1.0, -2.6): S_.add(g_, 'Pneu', torus_geom(.42, .18, 10, 5), C(B_, T(sx * 1.1, .45, sz), Ry(pi / 2)))
    col(name + '_Col', (x, 1.2, z), (2.4, 2.4, 7.4), yaw, parent=ROOT)
truck('Camion_Convoi_01', -19.0, 13.0, -.15); truck('Camion_Convoi_02', -20.5, 22.5, .35); truck('Camion_Convoi_03', -14.0, -12.0, 1.35)
ground_quad('Trace_Brulure', -19.0, 13.0, 4.0, 9.0, -.15, .09)

# ---------------------------------------------------------------- casemate béton (sud-est) + radôme (nord-ouest)
PB = grp('Casemate', parent=ROOT); PX, PZ = 21.0, 22.0
S_.add(PB, 'Beton_Barriere', cyl_geom(2.8, 2.6, 2.2, 8, True), T(PX, 1.1, PZ))
S_.add(PB, 'Beton_Barriere', cyl_geom(3.1, 2.4, .5, 8, True), T(PX, 2.45, PZ))
for k in range(8): a = k * pi / 4 + pi / 8; quad(PB, 'Fenetre_Sombre', C(T(PX + 2.72 * math.cos(a), 1.5, PZ + 2.72 * math.sin(a)), Ry(pi / 2 - a)), (0, 0, 0), 1.2, .22)
col('Casemate_Col', (PX, 1.2, PZ), (5.4, 2.4, 5.4), parent=ROOT)
RD = grp('Radome', parent=ROOT); RX_, RZ_ = -22.0, -27.0
for k in range(3):
    a = k * 2 * pi / 3; cyl(RD, 'Rust', I4, (RX_ + 1.8 * math.cos(a), 0, RZ_ + 1.8 * math.sin(a)), (RX_ + .9 * math.cos(a), 5.0, RZ_ + .9 * math.sin(a)), .1, 5)
box(RD, 'Grating', I4, (RX_, 5.0, RZ_), (2.8, .08, 2.8), world=.5)
S_.add(RD, 'Tole_Hangar', sphere_geom(2.0, 14, 10), T(RX_, 6.6, RZ_))
quad(RD, 'Trace_Brulure', C(T(RX_ + 1.6, 6.9, RZ_ + .8), Ry(1.1)), (0, 0, 0), 1.4, 1.0)
col('Radome_Col', (RX_, 1.5, RZ_), (3.2, 3.0, 3.2), parent=ROOT)

# ---------------------------------------------------------------- poteaux électriques penchés + câbles
poles = [(-6.0, 26.0, .1), (2.0, 20.0, -.2), (10.0, 24.0, .25), (28.0, -2.0, -.15), (28.0, -28.0, .2)]
tops = []
for i, (x, z, tl) in enumerate(poles):
    top = (x + 7.5 * math.sin(tl), 7.5, z); cyl(EP, 'Ecorce', I4, (x, 0, z), top, .16, 6); tops.append(top)
    cyl(EP, 'Ecorce', I4, (top[0] - 1.0, top[1] - .4, z), (top[0] + 1.0, top[1] - .4, z), .06, 4)
    col(f'Poteau_Col_{i + 1}', (x, 1.5, z), (.5, 3.0, .5), parent=ROOT)
for a, b in zip(tops[:2], tops[1:3]):
    for k in range(6):
        t0, t1 = k / 6, (k + 1) / 6
        p0 = [a[j] + (b[j] - a[j]) * t0 for j in range(3)]; p1 = [a[j] + (b[j] - a[j]) * t1 for j in range(3)]
        p0[1] -= 1.6 * math.sin(pi * t0); p1[1] -= 1.6 * math.sin(pi * t1)
        cyl(EP, 'Rubber_Black', I4, tuple(p0), tuple(p1), .02, 4)

# ---------------------------------------------------------------- caisses, pneus, papiers (déplacés vers les nouveaux points de couvert)
def mil_crate(x, z, yaw, s=1.0, stack=1):
    for k in range(stack): crate(EP, at(x, k * .55 * s, z, yaw + k * .2), (1.0 * s, .55 * s, .6 * s))
    col(f'Caisse_Col_{int(x * 10)}_{int(z * 10)}', (x, .3 * s * stack, z), (1.0 * s, .6 * s * stack, .7 * s), yaw, parent=ROOT)
for (x, z, yaw, st) in ((-7.0, 16.0, .2, 2), (13.5, 16.0, -.5, 1), (-3.0, -6.0, .4, 2), (17.0, -1.0, 1.1, 1), (8.0, -11.0, .8, 1), (-24.0, 1.0, .1, 2), (26.0, 12.0, -.3, 1)):
    mil_crate(x, z, yaw, 1.0, st)
for k in range(9):
    x, z = rng_a.uniform(-26, 26), rng_a.uniform(-26, 24)
    S_.add(EP, 'Pneu', torus_geom(.42, .16, 10, 5), C(T(x, .16, z), Rx(pi / 2)))
for k in range(30): quad(EP, 'Paper', C(T(rng_a.uniform(-28, 28), .1, rng_a.uniform(-28, 26)), Rx(-pi / 2), Rz(rng_a.uniform(0, 6))), (0, 0, 0), .21, .29)

# ---------------------------------------------------------------- PORTE DE SORTIE (niveau suivant) — mur nord, verrouillée tant que la horde vit
GXX = 10.0
GX = grp('Portail_Sortie_Arene', (GXX, 0, -AR + .35), ROOT, interactive='level_door', level='next', locked=True, unlock_when='arena_cleared',
         label='Sortie — niveau suivant', note='se déverrouille quand les 75 créatures sont mortes ; utiliser = niveau suivant')
for s_ in (-1, 1):
    box(GX, 'Door_Blast', I4, (GXX + s_ * 1.6, 2.0, -AR + .45), (3.15, 4.0, .25))
    for y_ in (.6, 2.0, 3.4): box(GX, 'Metal_Dark', I4, (GXX + s_ * 1.6, y_, -AR + .6), (3.0, .12, .06))
for s_ in (-1, 1): box(GX, 'Beton_Barriere', I4, (GXX + s_ * 3.45, 2.3, -AR + .4), (.5, 4.6, .8))
box(GX, 'Beton_Barriere', I4, (GXX, 4.4, -AR + .4), (7.4, .6, .8))
quad(GX, 'Mot_Sortie', C(T(GXX, 4.4, -AR + .81)), (0, 0, 0), 2.6, .65)
sph(GX, 'Light_Red', I4, (GXX - 2.6, 4.4, -AR + .85), .14, 8, 6)
sph(GX, 'LED_Off', I4, (GXX + 2.6, 4.4, -AR + .85), .14, 8, 6)
grp('Voyant_Sortie_Rouge', (GXX - 2.6, 4.4, -AR + .85), GX); grp('Voyant_Sortie_Vert', (GXX + 2.6, 4.4, -AR + .85), GX)
S_.light('Point_Portail_Sortie', 'point', (GXX, 4.0, -AR + 2.0), (1, .12, .06), 30, 10)
grp('Spawn_Retour_Niveau_Suivant', (GXX, 0, -AR + 3.2), ROOT, spawn=True, yaw=pi, note='arrivée quand le joueur revient du niveau suivant (regard vers +Z)')

# ---------------------------------------------------------------- PORTE D'ENTRÉE (retour au complexe Z-17) — mur sud de l'armurerie
FA = frame((0, 0, AZ1), (-1, 0, 0), (0, 1, 0), (0, 0, -1))                # face intérieure du mur sud (vers -Z), u = -x
door_unit('Porte_Retour_Complexe', AM, FA, 2.75, 4.15, 0, 2.5, .14, -.02, hinge='L', open_to='out', kind='steel', mat='Door_Grey',
          window=False, label=None, keypad=False, frame=True, leaf_c=.07, t=.07,
          interactive='level_door', level='previous', target='complexe', target_spawn='Spawn_Retour_Arene', locked=False,
          label_txt='Retour au complexe Z-17')
quad(AM, 'Mot_Retour', C(T(-3.45, 2.85, AZ1 - .03), Ry(pi)), (0, 0, 0), 1.4, .35)
box(AM, 'Sign_Exit', I4, (-3.45, 3.25, AZ1 - .05), (.6, .2, .04))
