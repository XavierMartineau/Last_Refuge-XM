"""BUNKER Z-17 · ENTRÉE SOUTERRAINE — niveau entre le lobby Gate 4 et le complexe.
python3 bunker_build.py bunker_z17.glb  ->  bunker_z17.glb + bunker_z17_meta.json
Échelle réelle : 1 unité = 1 m (yeux du joueur 1,60 m, collision cylindre r 0,25 m).
Parcours : sas du coffre intérieur (arrivée du lobby) -> station de décontamination -> palier ->
escalier hélicoïdal géant (45 m, ~2,8 tours) -> salle mère circulaire (opérations centrales) ->
8 portes automatiques : couloir principal + poste interne (vers le complexe), salle des générateurs,
couplage électrique, recyclage de l'eau, filtration d'air, salle de stase, armurerie, archives."""
import sys, json, math, os
_src = open('build.py').read()
exec(_src[:_src.index('# ================================================================= HALL SHELL')])
from PIL import Image as _PI, ImageDraw as _PD
out = sys.argv[1] if len(sys.argv) > 1 else 'bunker_z17.glb'
S_.K = 1.0
rng_b = np.random.default_rng(1717)
def _import_defs(*names):
    L = _src.split('\n')
    for nm in names:
        i = next(k for k, l in enumerate(L) if l.startswith(f'def {nm}('))
        j = i + 1
        while j < len(L) and (L[j].startswith((' ', '\t')) or not L[j].strip()): j += 1
        exec('\n'.join(L[i:j]), globals())
_import_defs('tool_cart', 'spool')

# ================================================================================================ matériaux
print('textures bunker...')
def _holo_map(n=1024):
    a = TX.pnoise(256, 2.3, 77); a = np.array(_PI.fromarray((a * 255).astype(np.uint8)).resize((n, n), 2)) / 255.0
    yy, xx = np.mgrid[0:n, 0:n] / n; r = np.hypot(xx - .5, yy - .5) * 2
    land = (a > .55) & (r < .93)
    edge = land ^ np.roll(land, 2, 0) | land ^ np.roll(land, 2, 1)
    im = np.zeros((n, n, 3)); im[land] = (0.05, .35, .55); im[edge] = (.35, .95, 1.0)
    g = ((np.abs(((xx * 24) % 1) - .5) < .02) | (np.abs(((yy * 24) % 1) - .5) < .02)) & (r < .95); im[g & ~land] = (.02, .16, .24)
    for rr in (.95, .62, .3): im[np.abs(r - rr) < .006] = (.4, .95, 1)
    for k in range(9):                                                      # points d'intérêt rouges
        p = rng_b.uniform(.2, .8, 2); m = np.hypot(xx - p[0], yy - p[1]) < .012; im[m] = (1, .25, .15)
    im[r > .97] = 0
    al = np.clip(im.max(2) * 1.6 + .05, 0, 1) * (r <= .97)                    # transparence : seulement la carte, pas de carré noir
    return _PI.fromarray((np.dstack([np.clip(im, 0, 1), al]) * 255).astype(np.uint8), 'RGBA')
_hm = tex('holo_carte', _holo_map(), 'PNG')
S_.material('Holo_Carte', color=(0, 0, 0, 1), tex=_hm, emis=(1, 1, 1), emis_tex=_hm, emis_strength=2.2, rough=.2, alpha='BLEND', double=True)
S_.material('Holo_Cyan', color=(0, 0, 0), emis=(.3, .9, 1), emis_strength=3.0, rough=.2)
S_.material('Holo_Voile', color=(.2, .8, 1, .16), emis=(.2, .75, 1), emis_strength=.8, rough=.1, alpha='BLEND', double=True)
S_.material('Givre_Capsule', color=(.55, .8, .95, .55), emis=(.45, .75, 1), emis_strength=1.4, rough=.3, alpha='BLEND', double=True)
S_.material('Corps_Stase', color=(.42, .5, .55), rough=.6)
S_.material('Etincelle', color=(0, 0, 0), emis=(.65, .85, 1), emis_strength=8, rough=.2)
S_.material('UV_Bleu', color=(0, 0, 0), emis=(.35, .75, 1), emis_strength=6, rough=.2)
S_.material('Membrane_Blanche', color=(.86, .87, .86), rough=.45)
S_.material('Cuve_Blanche', color=(.78, .8, .8), tex=t_floor, rough=.35, metal=.4)
S_.material('Cuivre_Bobine', color=(.72, .4, .2), rough=.35, metal=1)
S_.material('Robot_Blanc', color=(.88, .9, .92), rough=.35, metal=.1)
S_.material('Robot_Visiere', color=(0, 0, 0), emis=(.3, .8, 1), emis_strength=3, rough=.1)
S_.material('Scan_Lampe', color=(0, 0, 0), emis=(1, .12, .06), emis_strength=4, rough=.3)
S_.material('Scan_Faisceau', color=(1, .2, .1, .35), emis=(1, .15, .08), emis_strength=5, rough=.2, alpha='BLEND', double=True)
S_.material('Brume', color=(.75, .82, .85, .12), rough=1, alpha='BLEND', double=True)
S_.material('Beton_Puits', color=(.95, .95, .93, 1), tex=t_floor, normal=t_floor_n, rough=.9)
S_.material('Carton', color=(.55, .42, .28), rough=.9)
S_.material('Boite_Archive', color=(.62, .58, .5), rough=.9)
def _sign(txt, w=1024, h=180): return TX.stencil_text(txt, w, h, (226, 214, 180))
ROOMS = [  # angle, clé, nom affiché, largeur, profondeur, hauteur
    (22.5, 'Couloir', 'COULOIR PRINCIPAL', 5.0, 34.0, 4.2),
    (67.5, 'Generateurs', 'GENERATEURS', 14.0, 20.0, 7.0),
    (112.5, 'Couplage', 'COUPLAGE ELECTRIQUE', 8.0, 8.0, 4.5),
    (157.5, 'Eau', 'RECYCLAGE EAU', 12.0, 14.0, 6.0),
    (202.5, 'Air', 'FILTRATION AIR', 12.0, 12.0, 6.0),
    (247.5, 'Stase', 'SALLE DE STASE', 12.0, 10.0, 4.5),
    (292.5, 'Armurerie', 'ARMURERIE', 12.0, 10.0, 4.2),
    (337.5, 'Archives', 'ARCHIVES', 12.0, 14.0, 4.5),
]
for (_, k_, t_, *_r) in ROOMS: S_.material(f'Mot_{k_}', tex=tex(f'mot_{k_.lower()}', _sign(t_)), rough=.85, alpha='BLEND')
S_.material('Mot_Decon', tex=tex('mot_decon', _sign('DECONTAMINATION')), rough=.85, alpha='BLEND')
S_.material('Mot_Sas', tex=tex('mot_sas', _sign('SAS COFFRE INTERIEUR')), rough=.85, alpha='BLEND')
S_.material('Mot_Niveau', tex=tex('mot_niveau', _sign('NIVEAU -1  ·  SALLE MERE')), rough=.85, alpha='BLEND')
S_.material('Mot_Sortie', tex=tex('mot_sortie', _sign('NIVEAU SUIVANT')), rough=.85, alpha='BLEND')
S_.material('LED_Niveau', color=(.05, .05, .05), emis=(1, .06, .04), emis_strength=2.5, rough=.25)       # voyants de la porte NIVEAU SUIVANT (rouge = aucun niveau assigné)
def _vault_face(n=1024, seed=5):                                                        # face de porte-coffre ronde (texture plaquée sur tout le disque)
    rr = np.random.default_rng(seed); yy, xx = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; r = np.hypot(xx, yy); a = np.arctan2(yy, xx)
    nz = np.array(_PI.fromarray((TX.pnoise(256, 2.2, seed) * 255).astype(np.uint8)).resize((n, n), 2)) / 255.0
    base = .36 + .10 * nz
    for (r0, w0, d0) in ((.97, .018, -.16), (.80, .012, -.12), (.58, .014, -.12), (.33, .012, -.10), (.16, .02, -.14)):
        base += d0 * np.exp(-((r - r0) / w0) ** 2)
        base += .06 * np.exp(-((r - r0 - w0 * 1.6) / (w0 * .7)) ** 2)
    for k in range(8):                                                                   # joints radiaux entre plaques
        ak = k * np.pi / 4; da = np.angle(np.exp(1j * (a - ak))); m = (r > .33) & (r < .80)
        base -= .11 * np.exp(-(da * r / .006) ** 2) * m
    img = np.stack([base * 1.02, base * 1.0, base * .96], -1)
    rust = np.clip((nz - .62) * 3, 0, 1) * np.clip((r - .82) * 6, 0, 1)                  # rouille sur le pourtour
    img = img * (1 - .5 * rust[..., None]) + rust[..., None] * np.array([.36, .2, .1]) * .5
    im = _PI.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = _PD.Draw(im)
    for (rr_, cnt, sz) in ((.885, 40, 9), (.69, 24, 8), (.245, 12, 7)):                  # rivets
        for k in range(cnt):
            t_ = 2 * np.pi * k / cnt; cx, cy = (1 + rr_ * np.cos(t_)) * n / 2, (1 + rr_ * np.sin(t_)) * n / 2
            d.ellipse([cx - sz, cy - sz, cx + sz, cy + sz], fill=(52, 50, 47)); d.ellipse([cx - sz * .55, cy - sz * .7, cx + sz * .2, cy - sz * .1], fill=(150, 146, 138))
    for k in range(600):                                                                 # rayures fines (courtes, toutes directions)
        x0, y0 = rr.uniform(0, n, 2); L = rr.uniform(8, 40); t_ = rr.uniform(0, np.pi); v = int(rr.uniform(120, 175))
        d.line([x0, y0, x0 + L * np.cos(t_), y0 + L * np.sin(t_)], fill=(v, v - 3, v - 8), width=1)
    return im
S_.material('Porte_Coffre_Face', tex=tex('porte_coffre_face', _vault_face()), rough=.55, metal=.75)
def vdisc_geom(r, seg=40):                                                               # disque plan (normale +z), UV planaires 0..1 sur tout le disque
    P, N, U, I = [(0, 0, 0)], [(0, 0, 1)], [(.5, .5)], []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg; P.append((math.cos(a) * r, math.sin(a) * r, 0)); N.append((0, 0, 1)); U.append((.5 + .5 * math.cos(a), .5 - .5 * math.sin(a)))
    for i in range(seg): I += [0, i + 1, i + 2]
    return Geom(P, N, U, I)

# ================================================================================================ helpers
ROOT = grp('Bunker_Z17', zone=30)
HP = ROOT
COLG = grp('Bunker_Collisions-colonly', parent=ROOT, collider=True)
NCOL = [0]
def colbox(B, c, s, R=I4):
    box(COLG, 'Collider', B, c, s, R); NCOL[0] += 1
def solid(g, mat, B, c, s, R=I4, world=3):
    box(g, mat, B, c, s, R, world=world); colbox(B, c, s, R)
def RF(a_deg, r=0.0, y=0.0):
    """repère d'une salle : +x = vers l'extérieur (radial), +z = tangent, origine sur le mur de la salle mère"""
    a = math.radians(a_deg); return C(T(r * math.cos(a), y, r * math.sin(a)), Ry(-a))
def lamp_strip(g, B, c, L, axis='z', mat='Light_Cool'):
    s_ = (L, .05, .14) if axis == 'x' else (.14, .05, L)
    box(g, 'Metal_Dark', B, (c[0], c[1] + .04, c[2]), tuple(v + .06 if v > .1 else v for v in s_)); box(g, mat, B, c, s_)
def figure(g, B, c, mat='Corps_Stase', h=1.75, yaw=0.0, scale=1.0):
    """silhouette humaine simple (pas de personnage reconnaissable)"""
    F = C(B, T(*c), Ry(yaw), S(scale))
    cyl(g, mat, F, (-.1, 0, 0), (-.1, .85, 0), .085, 8); cyl(g, mat, F, (.1, 0, 0), (.1, .85, 0), .085, 8)
    cyl(g, mat, F, (0, .85, 0), (0, 1.42, 0), .19, 10, r1=.21)
    cyl(g, mat, F, (-.27, 1.4, 0), (-.3, .82, .02), .06, 6); cyl(g, mat, F, (.27, 1.4, 0), (.3, .82, .02), .06, 6)
    sph(g, mat, F, (0, 1.6, 0), .12, 10, 8)
AUTO = []
def auto_door(name, B, w, h, thick=.16, mat='Door_Grey', split=True, frame_mat='Hazard_Stripes', led='LED_Green', **extra):
    """porte automatique coulissante dans le plan local x=0 (normale +x). Ouvre à 2,5 m, se referme quand on est passé de 0,5 m."""
    c = _W(B, (0, h / 2, 0)); nrm = _W(B, (1, 0, 0)) - _W(B, (0, 0, 0)); tz = _W(B, (0, 0, 1)) - _W(B, (0, 0, 0))
    g = grp(name, tuple(c), ROOT, interactive='auto_door', open_dist=2.5, close_dist=0.5,
            normal=[round(float(v), 4) for v in nrm], width=w, height=h, **extra)
    halves = (('_G', -1), ('_D', 1)) if split else (('', 1),)
    for suf, sg in halves:
        lw = w / 2 if split else w; zc = sg * lw / 2 if split else 0.0
        lg = grp(name + '_Battant' + suf, tuple(_W(B, (0, h / 2, zc))), g, leaf=True,
                 slide=[round(float(v), 4) for v in tz * sg * (lw + .05 if split else w + .05)])
        box(lg, mat, B, (0, h / 2, zc), (thick, h - .02, lw - .01), world=2)
        box(lg, 'Hazard_Stripes', B, (thick / 2 + .005, .35, zc), (.01, .2, lw - .1))
        box(lg, 'Glass', B, (thick / 2 + .006, h * .68, zc - sg * lw * .15 if split else zc), (.012, .5, lw * .35))
        box(lg, led, B, (thick / 2 + .01, h * .45, zc - sg * (lw / 2 - .12) if split else zc), (.02, .06, .04))
    # chambranle + voyant + capteur
    for sg in (-1, 1): box(ROOT, frame_mat, B, (0, h / 2, sg * (w / 2 + .09)), (.5, h + .02, .18), world=1)
    box(ROOT, frame_mat, B, (0, h + .09, 0), (.5, .18, w + .36), world=1)
    for sx in (-1, 1):
        box(ROOT, 'Metal_Dark', B, (sx * .28, h + .32, 0), (.06, .14, .3)); box(ROOT, led, B, (sx * .315, h + .32, 0), (.01, .06, .18))
    AUTO.append(name)
    return g

# ================================================================================================ dimensions générales
R_H, H_H = 18.0, 9.0           # salle mère : rayon, hauteur
NP = 48                        # panneaux du mur de la salle mère (7,5° chacun, 2,36 m)
R_S, NS = 6.4, 24              # puits : rayon (apothème), panneaux
TOPY = 45.0                    # sol du niveau d'arrivée (haut de l'escalier)
RI, RO = 3.2, 6.2              # escalier : rayon intérieur / extérieur
RISE, DTH = .18, .32 / 4.7     # contremarche, angle par marche (giron 0,32 m au rayon 4,7 m)
TH0 = .55                      # angle de départ (après le palier)
NSTEP = int(round(TOPY / RISE))
def step_y(k): return TOPY - (k + 1) * RISE
def step_a(k): return TH0 + k * DTH

# ================================================================================================ salle mère
print('salle mère...')
HB = grp('Salle_Mere', parent=ROOT, zone=31)
S_.add(HB, 'Floor_Concrete', cyl_geom(R_H + .6, R_H + .6, .3, 64), T(0, -.15, 0)); colbox(I4, (0, -.15, 0), (2 * R_H + 1, .3, 2 * R_H + 1))
S_.add(HB, 'Hazard_Stripes', annulus_geom(2.55, 2.85, 48, 12), C(T(0, .012, 0), Rx(-pi / 2)))
for rr in (7.2, 12.4):                                                     # anneaux peints au sol
    S_.add(HB, 'Yellow_Paint', annulus_geom(rr, rr + .14, 96, 1), C(T(0, .011, 0), Rx(-pi / 2)))
for k in range(16):                                                         # dalles de grille rayonnantes
    a = (k + .5) * 2 * pi / 16; box(HB, 'Grating', C(T(0, .006, 0), Ry(-a)), (15.2, 0, 0), (2.4, .012, .9), world=1)
S_.add(HB, 'Wall_Dark', annulus_geom(R_S, R_H + .6, 96, 8), C(T(0, H_H, 0), Rx(pi / 2)))      # plafond (face vers le bas)
S_.add(HB, 'Metal_Dark', cyl_geom(R_S + .02, R_S + .02, .9, NS, caps=False), T(0, H_H - .45, 0))  # lèvre du puits
door_angles = {r[0] for r in ROOMS}
DOORS = {r[0]: r for r in ROOMS}
for i in range(NP):
    a_deg = i * 360 / NP; F = RF(a_deg, R_H)
    pw = 2 * R_H * math.tan(pi / NP) + .02
    if a_deg in door_angles:
        key = DOORS[a_deg][1]; dw, dh = (2.05, 3.16) if key == 'Couloir' else (1.86, 2.46)
        for sg in (-1, 1): solid(HB, 'Wall_Plates', F, (.2, H_H / 2, sg * (pw / 2 + dw / 2 + .18) / 2), (.4, H_H, pw / 2 - dw / 2 - .18 + .01))
        solid(HB, 'Wall_Plates', F, (.2, (dh + .2 + H_H) / 2, 0), (.4, H_H - dh - .2, pw))
        auto_door(f'Porte_Auto_{key}', RF(a_deg, R_H + .2), dw, dh)        # battants dans l'épaisseur du mur (poche)
        quad(HB, f'Mot_{key}', F, (-.02, dh + .75, 0), 2.3, .4, R=Ry(-pi / 2))
        box(HB, 'Metal_Dark', F, (.0, dh + .75, 0), (.03, .5, 2.4))
    else:
        solid(HB, 'Wall_Plates', F, (.2, H_H / 2, 0), (.4, H_H, pw))
        if i % 2 == 0: box(HB, 'Metal_Dark', F, (-.05, H_H / 2, pw / 2), (.12, H_H, .22))           # nervures verticales
for k in range(NP // 2):                                                   # plinthe + bande lumineuse haute
    a_deg = (2 * k + 1) * 360 / NP; F = RF(a_deg, R_H)
    if any(abs(((a_deg - d) + 180) % 360 - 180) < 6 for d in door_angles): continue
    box(HB, 'Hazard_Stripes', F, (-.02, .15, 0), (.04, .3, 4.6), world=1)
    lamp_strip(HB, F, (-.08, 6.6, 0), 4.2)
# colonnes + écrans + consoles autour du centre
for k in range(8):
    a = k * 2 * pi / 8; x_, z_ = 12.4 * math.cos(a), 12.4 * math.sin(a)
    S_.add(HB, 'Beton_Puits', cyl_geom(.55, .55, H_H, 16), T(x_, H_H / 2, z_)); colbox(I4, (x_, H_H / 2, z_), (1.0, H_H, 1.0))
    S_.add(HB, 'Hazard_Stripes', cyl_geom(.57, .57, 1.0, 16, caps=False), T(x_, .5, z_))
    S_.add(HB, 'Metal_Dark', cyl_geom(.7, .7, .4, 16), T(x_, H_H - .2, z_))
    Fb = C(T(0, 0, 0), Ry(-a))                                                          # poutre rayonnante portée par la colonne
    box(HB, 'Metal_Dark', Fb, ((R_S + R_H) / 2, H_H - .4, 0), (R_H - R_S - .1, .8, .45)); box(HB, 'Rust', Fb, ((R_S + R_H) / 2, H_H - .82, 0), (R_H - R_S - .1, .05, .6))
    for rr in np.arange(R_S + 1.0, R_H - .5, 1.6): box(HB, 'Metal_Steel', Fb, (rr, H_H - .4, 0), (.06, .7, .5))
    a2 = a + 2 * pi / 8; q_ = (12.4 * math.cos(a2), 12.4 * math.sin(a2)); mid = ((x_ + q_[0]) / 2, (z_ + q_[1]) / 2)
    Lc = math.hypot(q_[0] - x_, q_[1] - z_); box(HB, 'Metal_Dark', C(T(mid[0], 0, mid[1]), Ry(-math.atan2(q_[1] - z_, q_[0] - x_))), (0, H_H - .3, 0), (Lc, .6, .35))   # poutre circulaire
    for sg in (-1, 1): box(HB, 'Metal_Dark', Fb, (12.4 + sg * .9, H_H - 1.0, 0), (1.6, .14, .3), Rz(sg * .6))                     # jambes de force
    F = C(T(x_, 0, z_), Ry(-a))
    box(HB, 'Screen_Map' if k % 2 else 'Screen_CCTV', F, (-.58, 2.6, 0), (.03, .9, 1.5)); box(HB, 'Metal_Dark', F, (-.55, 2.6, 0), (.06, 1.0, 1.62))
for k in range(6):                                                          # pupitres en arc face à la table
    a = k * 2 * pi / 6 + .3; F = C(T(8.6 * math.cos(a), 0, 8.6 * math.sin(a)), Ry(-a))
    solid(HB, 'Metal_Dark', F, (0, .45, 0), (.7, .9, 1.8)); box(HB, 'Screen_Console', F, (-.33, 1.02, 0), (.3, .02, 1.6), Rz(.5))
    box(HB, 'Panel_Buttons', F, (-.2, .93, 0), (.3, .02, 1.6))
    chair(HB, C(F, T(-1.0, 0, 0), Ry(pi / 2)))
quad(HB, 'Mot_Niveau', RF(-90 + 3.75, R_H - .45), (0, 7.6, 0), 6.0, 1.05, R=Ry(-pi / 2))
# table holographique (opérations centrales, animée)
OP = grp('Operations_Centrales', parent=HB, zone=32)
S_.add(OP, 'Metal_Dark', cyl_geom(2.25, 2.4, .9, 48), T(0, .45, 0)); colbox(I4, (0, .45, 0), (4.6, .9, 4.6))
S_.add(OP, 'Chrome', torus_geom(2.27, .06, 64, 6), C(T(0, .92, 0), Rx(pi / 2)))
S_.add(OP, 'Wall_Dark', cyl_geom(2.15, 2.15, .04, 48), T(0, .9, 0))
for k in range(12):
    a = k * 2 * pi / 12; box(OP, 'Screen_Console', C(T(0, 0, 0), Ry(-a)), (2.34, .62, 0), (.02, .3, .9), Rz(-.35))
HM = grp('Holo_Carte', (0, .95, 0), OP, animated='holo_spin', speed=.08)
def disc_geom(r, seg=64):
    P = [(0, 0, 0)] + [(r * math.cos(k * 2 * pi / seg), 0, r * math.sin(k * 2 * pi / seg)) for k in range(seg)]
    U = [(.5, .5)] + [(.5 + .5 * math.cos(k * 2 * pi / seg), .5 + .5 * math.sin(k * 2 * pi / seg)) for k in range(seg)]
    I = [i for k in range(seg) for i in (0, 1 + (k + 1) % seg, 1 + k)]
    return Geom(P, [(0, 1, 0)] * len(P), U, I)
S_.add(HM, 'Holo_Carte', disc_geom(2.05), T(0, .95, 0))                       # disque (plus de carré qui dépasse de la table ronde)
HR = grp('Holo_Anneaux', (0, 1.3, 0), OP, animated='holo_spin', speed=-.35)
for rr, yy in ((2.0, 1.2), (1.55, 1.55), (1.1, 1.9)):
    S_.add(HR, 'Holo_Cyan', torus_geom(rr, .012, 64, 4), C(T(0, yy, 0), Rx(pi / 2)))
HB_ = grp('Holo_Balayage', (0, .95, 0), OP, animated='holo_spin', speed=.9)
box(HB_, 'Holo_Cyan', I4, (1.0, .975, 0), (2.0, .012, .03))                       # ligne de balayage radar (plus de rectangle)
for k in range(1, 7): box(HB_, 'Holo_Voile', C(T(0, 0, 0), Ry(-k * .07)), (1.0, .97, 0), (2.0, .006, .05 + .02 * k))
S_.add(OP, 'Holo_Voile', cyl_geom(2.05, 1.6, 1.4, 48, caps=False), T(0, 1.65, 0))
S_.light('Point_Holo', 'point', (0, 2.2, 0), (.35, .85, 1), 40, 9)
for k in range(6):
    a = k * 2 * pi / 6; S_.light(f'Point_Salle_Mere_{k + 1}', 'point', (11.0 * math.cos(a), 7.6, 11.0 * math.sin(a)), (1, .86, .66), 160, 16)

# ================================================================================================ puits + escalier hélicoïdal
print('escalier...')
SH = grp('Puits_Escalier', parent=ROOT, zone=33)
pwS = 2 * R_S * math.tan(pi / NS) + .02
for i in range(NS):
    a_deg = (i + .5) * 360 / NS; F = RF(a_deg, R_S)
    top_open = abs(((a_deg + 180) % 360) - 180) < 23                    # ouverture vers le niveau d'arrivée (angle 0)
    y1 = TOPY if top_open else TOPY + 5.0
    solid(SH, 'Beton_Puits', F, (.25, (H_H + y1) / 2, 0), (.5, y1 - H_H, pwS), world=4)
    if top_open: solid(SH, 'Beton_Puits', F, (.25, TOPY + 4.6, 0), (.5, .8, pwS), world=4)
    for yb in np.arange(H_H + 4, TOPY + 4, 6.0):                         # anneaux de béton
        if not (top_open and yb > TOPY - .5): box(SH, 'Metal_Dark', F, (-.04, yb, 0), (.1, .25, pwS))
S_.add(SH, 'Wall_Dark', cyl_geom(R_S + .5, R_S + .5, .4, NS), T(0, TOPY + 5.2, 0))   # plafond du puits
S_.add(SH, 'Light_Cool', annulus_geom(1.2, 1.5, 32, 1), C(T(0, TOPY + 4.98, 0), Rx(pi / 2)))
S_.add(SH, 'Metal_Dark', cyl_geom(1.6, 1.6, .2, 32), T(0, TOPY + 5.05, 0))
def wedge_geom(r0, r1, a0, a1, y0, y1, seg=1):
    """secteur d'anneau plein (marche / palier) : faces planes, sans jour entre les marches"""
    P, N, U, I = [], [], [], []
    def quad(p, n, uv):
        b = len(P); P.extend(p); N.extend([n] * 4); U.extend(uv); I.extend([b, b + 1, b + 2, b, b + 2, b + 3])
    ts = np.linspace(a0, a1, seg + 1)
    pt = lambda r, t, y: (r * math.cos(t), y, r * math.sin(t))
    for i in range(seg):
        t0, t1 = ts[i], ts[i + 1]
        for (y, up) in ((y1, 1), (y0, -1)):
            q = [pt(r0, t0, y), pt(r0, t1, y), pt(r1, t1, y), pt(r1, t0, y)]
            if up < 0: q = q[::-1]
            quad(q, (0, up, 0), [(v[0] / 2, v[2] / 2) for v in q])
        for (r, sgn) in ((r1, 1), (r0, -1)):
            tm = (t0 + t1) / 2; n = (sgn * math.cos(tm), 0, sgn * math.sin(tm))
            q = [pt(r, t0, y0), pt(r, t1, y0), pt(r, t1, y1), pt(r, t0, y1)]
            if sgn < 0: q = q[::-1]
            quad(q, n, [(r * t0 / 2, y0 / 2), (r * t1 / 2, y0 / 2), (r * t1 / 2, y1 / 2), (r * t0 / 2, y1 / 2)])
    for (t, sgn) in ((a0, -1), (a1, 1)):
        n = (-sgn * math.sin(t) * -1, 0, sgn * math.cos(t) * 1)
        n = (-math.sin(t) * sgn, 0, math.cos(t) * sgn)
        q = [pt(r0, t, y0), pt(r0, t, y1), pt(r1, t, y1), pt(r1, t, y0)]
        if sgn < 0: q = q[::-1]
        quad(q, n, [(r0 / 2, y0 / 2), (r0 / 2, y1 / 2), (r1 / 2, y1 / 2), (r1 / 2, y0 / 2)])
    g_ = Geom(P, N, U, I)
    # orientation : on vérifie chaque triangle contre sa normale
    idx = g_.idx.copy(); pp = g_.p
    for j, tri in enumerate(idx):
        fn = np.cross(pp[tri[1]] - pp[tri[0]], pp[tri[2]] - pp[tri[0]])
        if np.dot(fn, g_.n[tri[0]]) < 0: idx[j] = tri[::-1]
    g_.idx = idx
    return g_
def wedge(g, mat, r0, r1, a0, a1, y0, y1, seg=1, collide=True):
    S_.add(g, mat, wedge_geom(r0, r1, a0, a1, y0, y1, seg))
    if collide: S_.add(COLG, 'Collider', wedge_geom(r0, r1, a0, a1, y0, y1, seg))
# palier du haut
LD = C(T(0, 0, 0))
solid(SH, 'Floor_Concrete', I4, (5.25, TOPY - .2, 0), (2.5, .4, 5.0))
wedge(SH, 'Floor_Concrete', RI, R_S + .06, -TH0, TH0 - DTH / 2 + .004, TOPY - .4, TOPY, seg=8)          # palier en secteur : raccord sans trou avec la 1re marche
for t_ in np.linspace(-TH0, TH0, 9): cyl(SH, 'Metal_Steel', I4, ((RI + .05) * math.cos(t_), TOPY, (RI + .05) * math.sin(t_)), ((RI + .05) * math.cos(t_), TOPY + 1.05, (RI + .05) * math.sin(t_)), .025, 6)
_ts = np.linspace(-TH0, TH0, 13)
for t0_, t1_ in zip(_ts[:-1], _ts[1:]):
    cyl(SH, 'Yellow_Paint', I4, ((RI + .05) * math.cos(t0_), TOPY + 1.05, (RI + .05) * math.sin(t0_)), ((RI + .05) * math.cos(t1_), TOPY + 1.05, (RI + .05) * math.sin(t1_)), .03, 6, caps=False)
wedge(SH, 'Hazard_Stripes', RI, RI + .15, -TH0, TH0, TOPY, TOPY + .012, seg=8, collide=False)
S_.add(COLG, 'Collider', wedge_geom(RI - .1, RI + .05, -TH0, TH0, TOPY - .05, TOPY + 1.25, 8))
# bord du palier côté vide (θ = -TH0) : garde-corps radial jusqu'au mur
_ca, _sa = math.cos(-TH0), math.sin(-TH0)
for rr in np.linspace(RI + .05, R_S - .05, 5): cyl(SH, 'Metal_Steel', I4, (rr * _ca, TOPY, rr * _sa), (rr * _ca, TOPY + 1.05, rr * _sa), .025, 6)
for hh, mt in ((1.05, 'Yellow_Paint'), (.55, 'Metal_Steel')): cyl(SH, mt, I4, ((RI + .05) * _ca, TOPY + hh, (RI + .05) * _sa), ((R_S - .05) * _ca, TOPY + hh, (R_S - .05) * _sa), .03, 6)
wedge(SH, 'Hazard_Stripes', RI, R_S, -TH0, -TH0 + .025, TOPY, TOPY + .012, collide=False)
S_.add(COLG, 'Collider', wedge_geom(RI - .1, R_S + .1, -TH0 - .02, -TH0 + .015, TOPY - .05, TOPY + 4.0))
wedge(SH, 'Hazard_Stripes', RI, R_S, TH0 - DTH / 2 - .03, TH0 - DTH / 2, TOPY, TOPY + .012, collide=False)   # début de la descente          # garde-corps du palier (arc)
for sg in (-1, 1): solid(SH, 'Beton_Puits', I4, (6.8, TOPY + 2.3, sg * 3.35), (1.3, 4.6, 1.75))
for sg in (-1, 1):                                                              # remplissage polaire entre l'ouverture du puits et les murs du couloir
    t0_, t1_ = sorted((sg * math.radians(20.5), sg * math.radians(31.5)))
    wedge(SH, 'Beton_Puits', R_S - .05, 8.2, t0_, t1_, TOPY - .02, TOPY + 5.2, seg=3)        # raccord puits / couloir
for k in range(NSTEP):
    a = step_a(k); y = step_y(k); F = C(T(0, 0, 0), Ry(-a))
    ro_s = R_S + .06 if y > H_H + .3 else RO                                         # dans le puits, la marche entre dans le mur
    wedge(SH, 'Beton_Puits', RI, ro_s, a - DTH / 2 - .003, a + DTH / 2 + .003, y - .4, y)
    box(SH, 'Yellow_Paint', F, ((RI + RO) / 2, y + .002, -.15), (RO - RI - .1, .006, .04))  # nez de marche
    box(SH, 'Metal_Dark', F, (RI - .05, y - .1, 0), (.1, .7, .36))                         # limon intérieur
    colbox(F, (RI - .05, y + 1.9, 0), (.12, 3.9, .38))                                      # garde-corps + mur invisible anti-saut (collision 3,9 m)
    if k % 3 == 0: cyl(SH, 'Metal_Steel', F, (RI + .05, y, 0), (RI + .05, y + 1.05, 0), .025, 6)
    if k < NSTEP - 1:
        p0 = np.array([(RI + .05) * math.cos(a), y + 1.05, (RI + .05) * math.sin(a)]); a1, y1_ = step_a(k + 1), step_y(k + 1)
        p1 = np.array([(RI + .05) * math.cos(a1), y1_ + 1.05, (RI + .05) * math.sin(a1)])
        cyl(SH, 'Yellow_Paint', I4, tuple(p0), tuple(p1), .03, 6, caps=False)
    # garde-corps côté extérieur : dans la salle mère (vide), main courante murale dans le puits
    ro_ = RO - .05 if y < H_H + .6 else R_S - .12; hr_ = 1.05 if y < H_H + .6 else .9
    if y < H_H + .6:
        colbox(F, (RO - .02, y + 1.9, 0), (.1, 3.9, .38))                                   # mur invisible anti-saut
        if k % 3 == 0: cyl(SH, 'Metal_Steel', F, (RO - .05, y, 0), (RO - .05, y + 1.05, 0), .025, 6)
        if k % 2 == 0: box(SH, 'Metal_Steel', F, (RO - .05, y + .5, 0), (.02, .02, .36))           # lisse intermédiaire
    if k < NSTEP - 1:
        a1, y1_ = step_a(k + 1), step_y(k + 1)
        cyl(SH, 'Yellow_Paint' if y < H_H + .6 else 'Metal_Steel', I4, (ro_ * math.cos(a), y + hr_, ro_ * math.sin(a)), (ro_ * math.cos(a1), y1_ + hr_, ro_ * math.sin(a1)), .03, 6, caps=False)
    if 0.4 < y - .4 < 2.1:                                                               # dessous trop bas pour passer : socle plein
        wedge(SH, 'Beton_Puits', RI, RO, a - DTH / 2 - .003, a + DTH / 2 + .003, 0, y - .4)
    if k % 8 == 0 and y > H_H + 1:                                                         # appliques le long du mur
        box(SH, 'Metal_Dark', F, (R_S - .06, y + 2.1, 0), (.1, .32, .4)); box(SH, 'Light_Warm', F, (R_S - .12, y + 2.1, 0), (.04, .2, .3))
    if y < H_H - .3 and k % 6 == 0 and y > .8:                                              # poteaux sous la partie dans la salle mère
        cyl(SH, 'Metal_Dark', I4, (RO * .97 * math.cos(a), 0, RO * .97 * math.sin(a)), (RO * .97 * math.cos(a), y - .4, RO * .97 * math.sin(a)), .1, 8)
        colbox(I4, (RO * .97 * math.cos(a), (y - .4) / 2, RO * .97 * math.sin(a)), (.2, y - .4, .2))
# barrière autour du pied de l'escalier (ouvertures : sortie de l'escalier + accès à la table)
AEND = step_a(NSTEP - 1) % (2 * pi); RB_ = 7.0
def _gap(t): return min(abs(((t - g_ + pi) % (2 * pi)) - pi) for g_ in (AEND + .05, AEND + pi)) < .42
BR = grp('Barrieres_Pied_Escalier', parent=ROOT)
ts_ = [k * 2 * pi / 36 for k in range(36)]
for i, t_ in enumerate(ts_):
    if _gap(t_): continue
    p_ = (RB_ * math.cos(t_), 0, RB_ * math.sin(t_))
    cyl(BR, 'Yellow_Paint', I4, p_, (p_[0], 1.05, p_[2]), .045, 8); S_.add(BR, 'Metal_Dark', cyl_geom(.12, .12, .05, 10), T(p_[0], .025, p_[2]))
    t2 = ts_[(i + 1) % 36]
    if _gap(t2): continue
    q_ = (RB_ * math.cos(t2), 0, RB_ * math.sin(t2))
    for hh, mt in ((1.0, 'Hazard_Stripes'), (.55, 'Metal_Steel')):
        cyl(BR, mt, I4, (p_[0], hh, p_[2]), (q_[0], hh, q_[2]), .035 if hh > .9 else .025, 6, caps=False)
    m_ = ((p_[0] + q_[0]) / 2, .55, (p_[2] + q_[2]) / 2); colbox(C(T(*m_), Ry(-(t_ + pi / 36))), (0, 0, 0), (.12, 1.1, RB_ * 2 * pi / 36 + .1))
S_.light('Point_Palier', 'point', (5.0, TOPY + 3.6, 0), (1, .86, .66), 60, 10)
for yl in (40.0, 30.0, 20.0, 11.0):
    S_.light(f'Point_Puits_{int(yl)}', 'point', (0, yl, 0), (1, .84, .62), 220, 18)

# ================================================================================================ niveau d'arrivée : sas + décontamination
print('sas + décontamination...')
TP = grp('Arrivee_Sas', parent=ROOT, zone=34)
CW, CH_ = 4.6, 4.2                    # couloir du sas
X_DEC0, X_DEC1, X_END = 10.0, 16.0, 28.0
solid(TP, 'Floor_Concrete', I4, ((R_S + X_END + 3) / 2, TOPY - .2, 0), (X_END + 3 - R_S + .4, .4, CW + .6))
solid(TP, 'Wall_Dark', I4, ((R_S + X_END + 3) / 2, TOPY + CH_ + .2, 0), (X_END + 3 - R_S + .4, .4, CW + .6))
for sg in (-1, 1):
    solid(TP, 'Wall_Plates', I4, ((R_S + X_END + 3) / 2, TOPY + CH_ / 2, sg * (CW / 2 + .2)), (X_END + 3 - R_S, CH_, .4), world=3)
    box(TP, 'Yellow_Paint', I4, ((R_S + X_END) / 2, TOPY + .004, sg * (CW / 2 - .35)), (X_END - R_S, .006, .12))
    for x_ in np.arange(X_DEC1 + 2, X_END - 1, 2.5): cyl(TP, 'Pipe_Black' if sg < 0 else 'Pipe_Red', I4, (x_, TOPY + CH_ - .35, sg * (CW / 2 - .3)), (x_ + 2.5, TOPY + CH_ - .35, sg * (CW / 2 - .3)), .09, 10)
for x_ in np.arange(R_S + 1.5, X_END, 3.5): lamp_strip(TP, I4, (x_, TOPY + CH_ - .05, 0), 1.6, 'x')
# cloisons de la décontamination avec portes automatiques
for xw, nm in ((X_DEC0, 'Porte_Auto_Decon_Entree'), (X_DEC1, 'Porte_Auto_Decon_Sortie')):
    for sg in (-1, 1): solid(TP, 'Wall_Plates', I4, (xw, TOPY + CH_ / 2, sg * (CW / 2 + 1.86 / 2 + .2) / 2), (.4, CH_, CW / 2 - 1.86 / 2 - .18))
    solid(TP, 'Wall_Plates', I4, (xw, TOPY + (2.46 + .2 + CH_) / 2, 0), (.4, CH_ - 2.66, CW))
    auto_door(nm, C(T(xw, TOPY, 0), Ry(pi)), 1.86, 2.46, mat='Door_Blast')
DC = grp('Station_Decontamination', parent=TP, zone=35)
# ---- V2 : habillage léger de la décontamination (panneaux de commande, plaques, gyrophares, bandes au sol, rampes de pulvérisation, siphons)
S_.material('Mot_Combi', tex=tex('mot_combi', TX.stencil_text('COMBINAISON OBLIGATOIRE', 1024, 160, (25, 22, 18))), rough=.85, alpha='BLEND')
for (xw, sx) in ((X_DEC1, 1), (X_DEC0, -1)):
    xf = xw + sx * .21
    box(DC, 'Metal_Dark', I4, (xf + sx * .03, TOPY + 1.45, 1.6), (.06, .62, .4)); box(DC, 'Screen_K_statut', I4, (xf + sx * .065, TOPY + 1.62, 1.6), (.01, .2, .3))
    box(DC, 'Panel_Buttons', I4, (xf + sx * .065, TOPY + 1.3, 1.6), (.01, .2, .3))
    box(DC, 'Yellow_Paint', I4, (xf + sx * .015, TOPY + 1.75, -1.7), (.02, .3, .92)); quad(DC, 'Mot_Combi', I4, (xf + sx * .03, TOPY + 1.75, -1.7), .86, .14, R=Ry(sx * pi / 2))
    for zz in (-1.12, 1.12):
        cyl(DC, 'Metal_Dark', I4, (xf + sx * .05, TOPY + 2.62, zz), (xf + sx * .05, TOPY + 2.68, zz), .09, 10)
        cyl(DC, 'LED_Amber', I4, (xf + sx * .05, TOPY + 2.68, zz), (xf + sx * .05, TOPY + 2.84, zz), .07, 10)
    box(DC, 'Hazard_Stripes', I4, (xw + sx * .75, TOPY + .006, 0), (.45, .008, 2.1), world=1)
for x_ in np.linspace(X_DEC0 + 1.4, X_DEC1 - 1.4, 3):                                               # rampes de pulvérisation au plafond
    cyl(DC, 'Metal_Steel', I4, (x_, TOPY + CH_ - .45, -CW / 2 + .2), (x_, TOPY + CH_ - .45, CW / 2 - .2), .045, 8)
    for zz in np.linspace(-CW / 2 + .6, CW / 2 - .6, 5): cyl(DC, 'Chrome', I4, (x_, TOPY + CH_ - .45, zz), (x_, TOPY + CH_ - .6, zz), .025, 6)
for x_ in (X_DEC0 + 2.0, X_DEC1 - 2.0): box(DC, 'Metal_Dark', I4, (x_, TOPY + .025, 0), (.5, .012, .5))   # siphons de sol
S_.light('Point_Decon_Ambre', 'point', ((X_DEC0 + X_DEC1) / 2, TOPY + 2.6, 0), (1.0, .6, .2), 8, 7)
box(DC, 'Grating', I4, ((X_DEC0 + X_DEC1) / 2, TOPY + .01, 0), (X_DEC1 - X_DEC0 - .5, .02, CW - .3), world=1)
for sg in (-1, 1):
    for x_ in np.linspace(X_DEC0 + .9, X_DEC1 - .9, 4):
        box(DC, 'Metal_Dark', I4, (x_, TOPY + 1.5, sg * (CW / 2 - .05)), (.16, 2.6, .1)); box(DC, 'Light_Blue', I4, (x_, TOPY + 1.5, sg * (CW / 2 - .11)), (.06, 2.4, .03))
        for yy in (2.9, 3.3): cyl(DC, 'Chrome', I4, (x_, TOPY + yy, sg * (CW / 2)), (x_, TOPY + yy - .1, sg * (CW / 2 - .3)), .04, 6)
    box(DC, 'Light_Cool', I4, ((X_DEC0 + X_DEC1) / 2, TOPY + CH_ - .06, sg * .8), (X_DEC1 - X_DEC0 - 1, .04, .16))
box(DC, 'Panel_Buttons', I4, (X_DEC0 + .25, TOPY + 1.5, 1.6), (.04, .5, .35)); box(DC, 'Screen_K_statut', I4, (X_DEC0 + .25, TOPY + 2.0, 1.6), (.03, .35, .5))
box(DC, 'Metal_Dark', I4, (X_DEC1 - .9, TOPY + 1.4, -CW / 2 + .2), (.9, 2.4, .35))                    # casier à combinaisons (mural)
for k in range(3): box(DC, 'Hazmat_Yellow', I4, (X_DEC1 - 1.2 + k * .3, TOPY + 1.3, -CW / 2 + .4), (.22, 1.3, .06))
S_.add(DC, 'Brume', box_geom(X_DEC1 - X_DEC0 - .6, 1.2, CW - .4), T((X_DEC0 + X_DEC1) / 2, TOPY + .6, 0))
quad(TP, 'Mot_Decon', I4, (X_DEC1 + .21, TOPY + 3.4, 0), 2.6, .45, R=Ry(pi / 2))
S_.light('Point_Decon', 'point', ((X_DEC0 + X_DEC1) / 2, TOPY + 3.4, 0), (.45, .7, 1), 45, 9)
# sas du coffre intérieur : portes rondes latérales + porte ronde d'arrivée (retour lobby)
def round_door(g, B, c, r, open_a=0.0, name=None, interactive=None):
    gg = grp(name, tuple(_W(B, c)), g, **({'interactive': interactive, 'swing': -1.6} if interactive else {})) if name else g
    F = C(B, T(*c))
    S_.add(g, 'Metal_Steel', torus_geom(r + .16, .14, 48, 8), C(F, Ry(pi / 2)))
    S_.add(g, 'Hazard_Stripes', annulus_geom(r + .3, r + .5, 48, 10), C(F, T(.02, 0, 0), Ry(pi / 2)))
    hinge = np.array([0, 0, -r - .1])
    D = C(F, T(*hinge), Ry(open_a), T(*(-hinge)))
    S_.add(gg, 'Metal_Dark', cyl_geom(r, r, .45, 40, caps=False, tile=.6), C(D, T(-.25, 0, 0), Rz(pi / 2)))      # tranche
    S_.add(gg, 'Porte_Coffre_Face', vdisc_geom(r - .002, 48), C(D, T(-.025, 0, 0), Ry(pi / 2)))                     # face avant (texture plaquée)
    S_.add(gg, 'Porte_Coffre_Face', vdisc_geom(r - .002, 48), C(D, T(-.475, 0, 0), Ry(-pi / 2)))                    # face arrière
    for rr in (r * .78, r * .45): S_.add(gg, 'Metal_Dark', torus_geom(rr, .04, 40, 6), C(D, T(-.48, 0, 0), Ry(pi / 2)))
    for rr in (r * .78, r * .45): S_.add(gg, 'Metal_Dark', torus_geom(rr, .045, 40, 6), C(D, T(-.02, 0, 0), Ry(pi / 2)))
    for k in range(6):
        a = k * pi / 3; box(gg, 'Metal_Steel', C(D, Rx(a)), (-.02, 0, 0), (.06, .08, 2 * r * .9))
    S_.add(gg, 'Brass', torus_geom(r * .28, .04, 24, 6), C(D, T(.12, 0, 0), Ry(pi / 2)))
    for k in range(3): box(gg, 'Brass', C(D, Rx(k * pi / 3)), (.12, 0, 0), (.03, .04, r * .56))
    return gg
for sg in (-1, 1):
    for x_ in (22.0,):
        round_door(TP, C(T(0, 0, 0), Ry(-sg * pi / 2)), (-sg * 0, 0, 0) if False else (0, 0, 0), 0) if False else None
        pass                                                                                     # (portes rondes décoratives du couloir supprimées : mur seul)
REN = round_door(TP, C(T(X_END, TOPY + 1.62, 0), Ry(pi)), (0, 0, 0), 1.5, open_a=1.45, name='Porte_Coffre_Interieur', interactive='vault')
solid(TP, 'Wall_Plates', I4, (X_END + .3, TOPY + CH_ / 2, 0), (.4, CH_, CW), world=3) if False else None
def plate_hole(x, yc, zc, r, z0, z1, y0, y1, sgn, seg=64):                          # plaque verticale (plan x) percée d'un cercle : bouche l'ouverture rectangulaire autour de la porte ronde
    P, N, U, I = [], [], [], []
    for i in range(seg + 1):
        a_ = 2 * math.pi * i / seg; ca, sa = math.cos(a_), math.sin(a_)
        t_ = min([v for v in ((z1 - zc) / ca if ca > 1e-6 else 1e9, (z0 - zc) / ca if ca < -1e-6 else 1e9,
                               (y1 - yc) / sa if sa > 1e-6 else 1e9, (y0 - yc) / sa if sa < -1e-6 else 1e9)])
        t_ = max(t_, r)
        for rr in (r, t_):
            zz, yy = zc + ca * rr, yc + sa * rr
            P.append((x, yy, zz)); N.append((sgn, 0, 0)); U.append((zz / 3.0, yy / 3.0))
    for i in range(seg):
        k = 2 * i
        I += ([k, k + 2, k + 1, k + 1, k + 2, k + 3] if sgn > 0 else [k, k + 1, k + 2, k + 1, k + 3, k + 2])
    return Geom(P, N, U, I)
_rh, _yc = 1.52, TOPY + 1.62
for (xx, sg_) in ((X_END + .05, -1), (X_END + .45, 1)):
    S_.add(TP, 'Wall_Plates', plate_hole(xx, _yc, 0.0, _rh, -(CW / 2 - .55), CW / 2 - .55, TOPY - .01, TOPY + 3.01, sg_), I4)
    S_.add(TP, 'Wall_Plates', plate_hole(xx, _yc, 0.0, _rh, -(CW / 2 - .55), CW / 2 - .55, TOPY - .01, TOPY + 3.01, -sg_), I4)   # double face
S_.add(TP, 'Metal_Steel', cyl_geom(_rh, _rh, .42, 64, caps=False, tile=.6, inside=True), C(T(X_END + .25, _yc, 0), Rz(pi / 2)))   # tableau (jambage) circulaire
for sg in (-1, 1): solid(TP, 'Wall_Plates', I4, (X_END + .25, TOPY + CH_ / 2, sg * (CW / 2 - .28)), (.4, CH_, .56))
solid(TP, 'Wall_Plates', I4, (X_END + .25, TOPY + 3.6, 0), (.4, 1.2, CW))
LINK = os.environ.get('BUNKER_LINK') == '1'                                    # version « monde » : raccordée au tunnel du lobby
if not LINK: solid(TP, 'Wall_Dark', I4, (X_END + 3.25, TOPY + CH_ / 2, 0), (.4, CH_, CW))                       # fond du tunnel d'arrivée
quad(TP, 'Mot_Sas', I4, (X_END - .1, TOPY + 3.75, 0), 3.4, .55, R=Ry(-pi / 2))
if not LINK: grp('Declencheur_Retour_Lobby', (X_END + 1.9, TOPY + 1.2, 0), ROOT, trigger=True, half=[1.0, 1.2, 2.0], target_level='lobby_gate4',
    target_spawn='Spawn_Retour_Bunker', note='derrière la porte ronde : retour au lobby Gate 4')
grp('Spawn_Depuis_Lobby', (X_END - 2.5, TOPY, 0), ROOT, spawn=True, yaw=pi / 2, note='arrivée depuis le lobby (tunnel du coffre) ; regard vers -X (le puits)')
for x_ in (X_DEC1 + 3, 25.0): S_.light(f'Point_Sas_{int(x_)}', 'point', (x_, TOPY + CH_ - .5, 0), (1, .8, .55), 60, 10)
S_.light('Point_Coffre_Interieur', 'point', (X_END - 1.2, TOPY + 3.2, 0), (1, .25, .15), 12, 6)

# ================================================================================================ salles autour de la salle mère
print('salles...')
STUB = 2.6
def room_shell(key, a, W, D, H, wall='Wall_Plates', floor='Floor_Concrete', dw=1.86, dh=2.46, stub_w=3.0):
    F = RF(a, R_H)
    g = grp(f'Salle_{key}', parent=ROOT, zone=40 + ROOMS.index(next(r for r in ROOMS if r[1] == key)))
    sh = 3.2 if dh < 3 else dh + .7
    # couloir court entre la salle mère et la salle
    solid(g, floor, F, (.4 + STUB / 2, -.15, 0), (STUB + .02, .3, stub_w + .8))
    solid(g, 'Wall_Dark', F, (.4 + STUB / 2, sh + .15, 0), (STUB + .02, .3, stub_w + .8))
    for sg in (-1, 1): solid(g, wall, F, (.4 + STUB / 2, sh / 2, sg * (stub_w / 2 + .2)), (STUB, sh, .4))
    lamp_strip(g, F, (.4 + STUB / 2, sh - .03, 0), STUB - .6, 'x')
    x0 = .4 + STUB; x1 = x0 + D
    solid(g, floor, F, ((x0 + x1) / 2, -.15, 0), (D + .8, .3, W + .8))
    solid(g, 'Wall_Dark', F, ((x0 + x1) / 2, H + .15, 0), (D + .8, .3, W + .8))
    solid(g, wall, F, (x1 + .2, H / 2, 0), (.4, H, W + .8), world=3)
    for sg in (-1, 1):
        solid(g, wall, F, ((x0 + x1) / 2, H / 2, sg * (W / 2 + .2)), (D, H, .4), world=3)
        solid(g, wall, F, (x0 - .2, H / 2, sg * (W / 2 + stub_w / 2 + .4) / 2), (.4, H, W / 2 - stub_w / 2))
        box(g, 'Hazard_Stripes', F, ((x0 + x1) / 2, .12, sg * (W / 2 - .01)), (D, .24, .02), world=1)
    solid(g, wall, F, (x0 - .2, (sh + H) / 2, 0), (.4, H - sh, stub_w + .02))
    return g, F, x0, x1
def light_rows(g, F, key, x0, x1, W, H, n=2, col=(1, .86, .66), inten=60, rng=12, strips=True):
    for i in range(n):
        x_ = x0 + (i + .5) * (x1 - x0) / n
        if strips:
            for sg in (-1, 1): lamp_strip(g, F, (x_, H - .05, sg * W / 4), 2.4, 'x')
        S_.light(f'Point_{key}_{i + 1}', 'point', tuple(_W(F, (x_, H - .7, 0))), col, inten, rng)
# ---------------------------------------------------------------- couloir principal + poste de contrôle interne
a, key, _, W, D, H = ROOMS[0]
F = RF(a, R_H); g = grp('Couloir_Principal', parent=ROOT, zone=40)
x0, x1 = .4, .4 + D
solid(g, 'Floor_Concrete', F, ((x0 + x1) / 2, -.15, 0), (D, .3, W + .8))
solid(g, 'Wall_Dark', F, ((x0 + x1) / 2, H + .15, 0), (D, .3, W + .8))
for sg in (-1, 1):
    solid(g, 'Wall_Plates', F, ((x0 + x1) / 2, H / 2, sg * (W / 2 + .2)), (D, H, .4), world=3)
    box(g, 'Yellow_Paint', F, ((x0 + x1) / 2, .004, sg * (W / 2 - .45)), (D, .006, .12))
    for x_ in np.arange(x0 + 1, x1 - 2, 3.0):
        cyl(g, 'Pipe_Black', F, (x_, H - .3, sg * (W / 2 - .25)), (x_ + 3, H - .3, sg * (W / 2 - .25)), .1, 8)
        cyl(g, 'Pipe_Red' if sg > 0 else 'Metal_Steel', F, (x_, H - .62, sg * (W / 2 - .2)), (x_ + 3, H - .62, sg * (W / 2 - .2)), .06, 8)
for x_ in np.arange(x0 + 2, x1, 4.0): lamp_strip(g, F, (x_, H - .04, 0), 1.6, 'x', 'Light_Warm')
for i, x_ in enumerate((6.0, 16.0, 28.0)): S_.light(f'Point_Couloir_{i + 1}', 'point', tuple(_W(F, (x_, H - .5, 0))), (1, .82, .55), 70, 12)
# poste de contrôle interne (vitre blindée, tourelle, portique)
CPX = 14.0
CK = grp('Poste_Controle_Interne', parent=g, zone=41)
# guérite vitrée collée au mur : x CPX±1.6, z de -W/2 (mur) à ZF (façade)
ZW, ZF, BX, YC, YR = -W / 2, -W / 2 + 1.5, 1.6, 1.05, 2.55
solid(CK, 'Metal_Dark', F, (CPX, YC / 2, ZF - .15), (2 * BX, YC, .3))                                   # muret avant
for sx in (-1, 1): solid(CK, 'Metal_Dark', F, (CPX + sx * (BX - .05), YC / 2, (ZW + ZF) / 2), (.1, YC, ZF - ZW))   # murets latéraux
box(CK, 'Metal_Steel', F, (CPX, YC + .03, ZF - .25), (2 * BX + .1, .06, .55))                          # tablette du guichet
for (cx_, cz_) in ((CPX - BX, ZF), (CPX + BX, ZF), (CPX - BX, ZW + .05), (CPX + BX, ZW + .05)):       # montants d'angle
    box(CK, 'Metal_Dark', F, (cx_, YR / 2, cz_), (.1, YR, .1))
box(CK, 'Glass', F, (CPX, (YC + YR) / 2, ZF), (2 * BX - .1, YR - YC - .06, .03))                       # vitre avant
for sx in (-1, 1): box(CK, 'Glass', F, (CPX + sx * BX, (YC + YR) / 2, (ZW + ZF) / 2), (.03, YR - YC - .06, ZF - ZW - .1))   # vitres latérales
box(CK, 'Metal_Dark', F, (CPX, YC + .02, ZF), (2 * BX, .06, .08)); box(CK, 'Metal_Dark', F, (CPX, (YC + YR) / 2, ZF), (.06, YR - YC, .08))
box(CK, 'Metal_Dark', F, (CPX, YR + .06, (ZW + ZF) / 2 + .05), (2 * BX + .3, .12, ZF - ZW + .2))      # toit collé au mur
box(CK, 'Light_Cool', F, (CPX, YR - .02, (ZW + ZF) / 2), (1.6, .03, .12))
box(CK, 'Hazard_Stripes', F, (CPX, .12, ZF + .005), (2 * BX, .24, .01), world=1)
box(CK, 'Metal_Dark', F, (CPX, .8, ZW + .35), (2.6, .05, .6)); box(CK, 'Screen_CCTV', F, (CPX - .6, 1.55, ZW + .03), (.9, .55, .03))
box(CK, 'Screen_K_statut' if 'Screen_K_statut' in S_.mats else 'Screen_Console', F, (CPX + .6, 1.55, ZW + .03), (.9, .55, .03))
box(CK, 'Panel_Buttons', F, (CPX, 1.1, ZF - .3), (1.2, .02, .3)); chair(CK, C(F, T(CPX + .2, 0, ZW + .85), Ry(pi)))
colbox(F, (CPX, YR / 2, (ZW + ZF) / 2), (2 * BX, YR, ZF - ZW))
# portique scanner (s'allume vert quand on le traverse)
SZ0, SZ1 = ZF + .35, W / 2 - .15; SW = SZ1 - SZ0; SC = (SZ0 + SZ1) / 2
SCN = grp('Portique_Scanner', tuple(_W(F, (CPX, 1.25, SC))), CK, interactive='scanner', width=round(SW - .4, 2),
          axis=[round(float(v), 4) for v in (_W(F, (1, 0, 0)) - _W(F, (0, 0, 0)))])
for zz in (SZ0 + .15, SZ1 - .15):
    solid(CK, 'Metal_Steel', F, (CPX, 1.25, zz), (.5, 2.5, .3)); box(CK, 'Metal_Dark', F, (CPX, .04, zz), (.7, .08, .5))
    sg = 1 if zz < SC else -1
    for k in range(6): box(SCN, 'Scan_Lampe', F, (CPX, .35 + k * .36, zz + sg * .155), (.3, .05, .01))
box(CK, 'Metal_Steel', F, (CPX, 2.62, SC), (.5, .25, SW)); box(CK, 'Metal_Dark', F, (CPX, 2.62, SC), (.52, .1, SW - .2))
box(SCN, 'Scan_Lampe', F, (CPX, 2.49, SC), (.3, .02, SW - .4))
FA = grp('Scanner_Faisceau', tuple(_W(F, (CPX, 1.25, SC))), SCN, animated='scan_beam')
box(FA, 'Scan_Faisceau', F, (CPX, 1.25, SC), (.02, .06, SW - .32))
for zz in (SZ0 + .15, SZ1 - .15): box(CK, 'Metal_Dark', F, (CPX + .26, 1.5, zz), (.02, .4, .25)); box(CK, 'LED_Red', F, (CPX + .275, 1.6, zz), (.01, .08, .08))
TU = grp('Tourelle_Poste_Interne', tuple(_W(F, (CPX + 3.2, 1.3, 1.6))), CK, animated='turret')
for k in range(3):
    t_ = k * 2 * pi / 3; cyl(CK, 'Metal_Dark', F, (CPX + 3.2, 1.0, 1.6), (CPX + 3.2 + .55 * math.cos(t_), 0, 1.6 + .55 * math.sin(t_)), .04, 6)
box(TU, 'Olive_Drab', F, (CPX + 3.2, 1.3, 1.6), (.7, .4, .45)); box(TU, 'Metal_Dark', F, (CPX + 3.2, 1.3, 1.95), (.5, .35, .25))
cyl(TU, 'Metal_Dark', F, (CPX + 2.85, 1.35, 1.6), (CPX + 1.9, 1.35, 1.6), .045, 8); cyl(TU, 'Metal_Dark', F, (CPX + 2.85, 1.35, 1.6), (CPX + 2.5, 1.35, 1.6), .08, 8)
box(TU, 'Light_Red', F, (CPX + 2.95, 1.55, 1.6), (.05, .05, .05)); colbox(F, (CPX + 3.2, .8, 1.6), (1.1, 1.6, 1.1))
crate(CK, C(F, T(CPX + 5.0, 0, -W / 2 + .7), Ry(.2)))
# porte du fond + sortie vers le complexe
auto_door('Porte_Auto_Sortie_Complexe', C(F, T(x1 - 1.2, 0, 0), Ry(pi)), 2.05, 3.16, mat='Door_Blast', led='LED_Niveau', niveau_suivant=True)
for sg in (-1, 1): solid(g, 'Wall_Plates', F, (x1 - 1.2, H / 2, sg * (W / 2 + 2.05 / 2 + .2) / 2), (.4, H, W / 2 - 2.05 / 2 - .18))
solid(g, 'Wall_Plates', F, (x1 - 1.2, (3.36 + H) / 2, 0), (.4, H - 3.36, W))
solid(g, 'Wall_Dark', F, (x1 + .2, H / 2, 0), (.4, H, W + .8))
quad(g, 'Mot_Sortie', F, (x1 - 1.42, 3.75, 0), 3.4, .55, R=Ry(-pi / 2))
grp('Declencheur_Niveau_Suivant', tuple(_W(F, (x1 - .45, 1.4, 0))), ROOT, trigger=True, half=[.6, 1.4, 2.2], target_level='niveau_suivant',
    target_spawn='Spawn_Depuis_Niveau_Precedent', note='derrière la porte NIVEAU SUIVANT : téléporte au niveau configuré dans le code (NIVEAU_SUIVANT)')
SPC = _W(F, (x1 - 3.5, 0, 0))
grp('Spawn_Retour_Complexe', tuple(SPC), ROOT, spawn=True, yaw=float(math.atan2(math.cos(math.radians(a)), math.sin(math.radians(a))) - pi / 2) if False else float(pi / 2 - math.radians(a) + pi),
    note='retour depuis le complexe : devant la porte du fond, regard vers la salle mère')
# ---------------------------------------------------------------- salle des générateurs
a, key, _, W, D, H = ROOMS[1]
g, F, x0, x1 = room_shell(key, a, W, D, H, dw=1.86, dh=2.46)
for row in (-1, 1):
    for i in range(4):
        cx, cz = x0 + 3.0 + i * 4.2, row * 3.6
        GG = grp(f'Generateur_{"GD"[row > 0]}{i + 1}', tuple(_W(F, (cx, 0, cz))), g)
        solid(GG, 'Metal_Dark', F, (cx, .3, cz), (3.4, .6, 2.6))
        S_.add(GG, 'Rust' if i % 2 else 'Brass', cyl_geom(1.05, 1.05, 2.4, 28), C(F, T(cx, 1.65, cz), Rx(pi / 2)))
        for dz in (-1.0, 0, 1.0): S_.add(GG, 'Metal_Dark', torus_geom(1.08, .06, 28, 6), C(F, T(cx, 1.65, cz + dz)))
        S_.add(GG, 'Cuivre_Bobine', cyl_geom(.6, .6, 1.0, 20), C(F, T(cx + 1.35, 1.35, cz), Rz(pi / 2)))
        box(GG, 'Metal_Dark', F, (cx - 1.4, 1.2, cz), (.5, 1.2, 1.4)); box(GG, 'Cadran_Voltmetre' if 'Cadran_Voltmetre' in S_.mats else 'Panel_Buttons', F, (cx - 1.66, 1.4, cz), (.02, .4, .4))
        cyl(GG, 'Pipe_Black', F, (cx, 2.7, cz), (cx, H - .2, cz), .12, 8)
        box(GG, 'LED_Green' if (i + row) % 3 else 'LED_Amber', F, (cx - 1.66, 1.75, cz + .45), (.02, .07, .07))
        colbox(F, (cx, 1.4, cz), (3.4, 2.8, 2.6))
box(g, 'Grating', F, ((x0 + x1) / 2, .01, 0), (D - 1, .02, 2.6), world=1)
solid(g, 'Metal_Dark', F, (x1 - 1.0, 1.0, 0), (1.0, 2.0, 4.0))                                        # pupitre central
box(g, 'Panel_Buttons', F, (x1 - 1.52, 1.2, 0), (.02, .8, 3.6))
box(g, 'Metal_Dark', F, (x1 - .05, 3.6, 0), (.1, 2.3, 4.1)); box(g, 'Wall_Dark', F, (x1 - .101, 3.6, 0), (.005, 2.1, 3.9))   # écran mural
HS = grp('Holo_Schema_Generateurs', tuple(_W(F, (x1 - .12, 3.6, 0))), g, animated='holo_pulse')
box(HS, 'Holo_Voile', F, (x1 - .11, 3.6, 0), (.01, 2.0, 3.8))
for k in range(6): box(HS, 'Holo_Cyan', F, (x1 - .12, 3.0 + (k % 3) * .55, -1.4 + (k // 3) * 2.6 - (k % 2) * .4), (.01, .04, 1.1 + (k % 3) * .3))
for k in range(4): box(HS, 'Holo_Cyan', F, (x1 - .12, 3.6, -1.2 + k * .8), (.01, 1.4, .03))
light_rows(g, F, key, x0, x1, W, H, n=3, inten=90, rng=14)
# ---------------------------------------------------------------- couplage de transfert d'énergie
a, key, _, W, D, H = ROOMS[2]
g, F, x0, x1 = room_shell(key, a, W, D, H)
CC = (x1 - .2, 1.6, 0)                                                         # bride murale (prise femelle)
X_ = lambda d: CC[0] - d
def cx_(g_, mat, r, x0_, x1_, seg=40): S_.add(g_, mat, cyl_geom(r, r, x1_ - x0_, seg), C(F, T((X_(x0_) + X_(x1_)) / 2, CC[1], 0), Rz(pi / 2)))
cx_(g, 'Metal_Dark', 1.6, 0, .4); cx_(g, 'Rust', 1.2, .4, .6); cx_(g, 'Metal_Steel', .62, .6, .85, 32); cx_(g, 'Wall_Dark', .34, .85, .87, 24)
for k in range(16):
    t_ = k * 2 * pi / 16; sph(g, 'Chrome', F, (X_(.42), CC[1] + 1.4 * math.sin(t_), 1.4 * math.cos(t_)), .06, 6, 4)
for k in range(6):
    t_ = k * 2 * pi / 6; cyl(g, 'Cuivre_Bobine', F, (X_(.6), CC[1] + .45 * math.sin(t_), .45 * math.cos(t_)), (X_(.86), CC[1] + .45 * math.sin(t_), .45 * math.cos(t_)), .04, 6)
# connecteur mâle sur son support, à 0,45 m de la bride : l'arc électrique saute dans l'intervalle
cx_(g, 'Cuivre_Bobine', .28, 1.32, 1.75, 20); cx_(g, 'Metal_Steel', .5, 1.75, 2.1, 28); cx_(g, 'Metal_Dark', .68, 2.1, 3.1, 32)
for k in range(6):
    t_ = k * 2 * pi / 6; box(g, 'Metal_Steel', C(F, T(X_(2.6), CC[1], 0), Rx(t_)), (0, .7, 0), (.9, .06, .1))
for sg in (-1, 1): box(g, 'Metal_Dark', F, (X_(2.6), CC[1] * .5 - .1, sg * .45), (.2, CC[1] - .6, .2))
box(g, 'Metal_Dark', F, (X_(2.6), .05, 0), (1.2, .1, 1.4)); box(g, 'Hazard_Stripes', F, (X_(2.6), CC[1] - .62, 0), (.9, .12, 1.2), world=1)
for k in range(3): cyl(g, 'Rubber_Black', F, (X_(3.1), CC[1] - .2 + k * .2, -.3 + k * .3), (X_(4.2), .08, -.8 + k * .8), .07, 8)
colbox(F, (X_(.45), CC[1], 0), (.9, 3.2, 3.2)); colbox(F, (X_(2.4), CC[1] * .55, 0), (1.6, CC[1] + .8, 1.5))
SP = grp('Etincelles_Couplage', tuple(_W(F, (X_(1.1), CC[1], 0))), g, animated='sparks')
for j in range(3):                                                             # 3 arcs entre la bride et le connecteur
    a0 = j * 2.1 + .4; p_ = np.array([X_(.87), CC[1] + .3 * math.sin(a0), .3 * math.cos(a0)])
    for k in range(5):
        q_ = np.array([X_(.87 + .45 * (k + 1) / 5), CC[1] + .22 * math.sin(a0 + .5 * k) + rng_b.uniform(-.06, .06), .22 * math.cos(a0 + .5 * k) + rng_b.uniform(-.06, .06)])
        cyl(SP, 'Etincelle', F, tuple(p_), tuple(q_), .01, 4); p_ = q_
S_.light('Point_Etincelles', 'point', tuple(_W(F, (X_(1.4), CC[1] + 1.3, 1.2))), (.6, .8, 1), 6, 5)
for sg in (-1, 1):
    for k in range(3): cyl(g, 'Rubber_Black', F, (CC[0] - .3, .4 + k * .4, sg * (1.0 + k * .2)), (x0 + .6, .1, sg * (2.5 + k * .3)), .07, 8)
    solid(g, 'Breaker_Cabinet' if 'Breaker_Cabinet' in S_.mats else 'Metal_Dark', F, (x0 + 2.0, 1.1, sg * (W / 2 - .35)), (1.4, 2.2, .6))
box(g, 'Panneau_Haute_Tension' if 'Panneau_Haute_Tension' in S_.mats else 'Danger_Sign', F, (x1 - .02, 3.8, 1.8), (.02, .5, .5))
_tc = _W(F, (x0 + 3.6, 0, 1.6)); tool_cart(_tc[0], _tc[2], -math.radians(a))
light_rows(g, F, key, x0, x1, W, H, n=1, inten=35, rng=9)
# ---------------------------------------------------------------- recyclage de l'eau
a, key, _, W, D, H = ROOMS[3]
g, F, x0, x1 = room_shell(key, a, W, D, H)
for i in range(4):
    cx, cz = x0 + 2.4 + i * 2.4, -W / 2 + 1.7
    S_.add(g, 'Cuve_Blanche', cyl_geom(.95, .95, 4.0, 28), C(F, T(cx, 2.3, cz)))
    S_.add(g, 'Cuve_Blanche', sphere_geom(.95, 20, 8), C(F, T(cx, 4.3, cz), S(1, .45, 1)))
    S_.add(g, 'Cuve_Blanche', sphere_geom(.95, 20, 8), C(F, T(cx, .3, cz), S(1, .3, 1)))
    for yy in (1.2, 3.4): S_.add(g, 'Metal_Dark', torus_geom(.97, .05, 28, 6), C(F, T(cx, yy, cz), Rx(pi / 2)))
    for k in range(3): cyl(g, 'Metal_Dark', F, (cx + .6 * math.cos(k * 2.1), 0, cz + .6 * math.sin(k * 2.1)), (cx + .6 * math.cos(k * 2.1), .5, cz + .6 * math.sin(k * 2.1)), .06, 6)
    cyl(g, 'Pipe_Black', F, (cx, 4.6, cz), (cx, H - .5, cz), .1, 8); cyl(g, 'Pipe_Black', F, (cx, H - .5, cz), (cx, H - .5, 1.5), .1, 8)
    colbox(F, (cx, 2.3, cz), (1.9, 4.6, 1.9))
cyl(g, 'Pipe_Black', F, (x0 + 1, H - .5, 1.5), (x1 - 1, H - .5, 1.5), .14, 10)
RK = (x1 - 3.5, 0, 2.6)                                                       # rack de membranes d'osmose
for dz in (-1.6, 1.6):
    for dx in (-1.8, 1.8): box(g, 'Metal_Steel', F, (RK[0] + dx, 1.4, RK[2] + dz * .5), (.08, 2.8, .08))
for k in range(5):
    cyl(g, 'Membrane_Blanche', F, (RK[0] - 2.0, .5 + k * .5, RK[2]), (RK[0] + 2.0, .5 + k * .5, RK[2]), .17, 14)
    S_.add(g, 'Metal_Dark', cyl_geom(.2, .2, .1, 14), C(F, T(RK[0] - 2.0, .5 + k * .5, RK[2]), Rz(pi / 2)))
colbox(F, (RK[0], 1.4, RK[2]), (4.0, 2.8, 1.0))
UX, UZ = x1 - .9, -1.0
box(g, 'Metal_Dark', F, (UX, .1, UZ), (1.0, .2, 1.0)); box(g, 'Hazard_Stripes', F, (UX, .1, UZ), (1.02, .08, 1.02), world=1)   # socle au sol
S_.add(g, 'Metal_Dark', cyl_geom(.42, .45, .35, 20), T(UX + 0, 0, 0) @ C(F, T(UX, .375, UZ)) if False else C(F, T(UX, .375, UZ)))
S_.add(g, 'Glass', cyl_geom(.32, .32, 2.9, 20, caps=False), C(F, T(UX, 2.0, UZ)))
UVg = grp('Reacteur_UV', tuple(_W(F, (UX, 2.0, UZ))), g, animated='uv_glow')
S_.add(UVg, 'UV_Bleu', cyl_geom(.06, .06, 2.7, 10), C(F, T(UX, 2.0, UZ)))
S_.add(g, 'Metal_Dark', cyl_geom(.42, .42, .3, 20), C(F, T(UX, 3.6, UZ)))
for k in range(4): cyl(g, 'Metal_Steel', F, (UX + .36 * math.cos(k * pi / 2 + .785), .55, UZ + .36 * math.sin(k * pi / 2 + .785)), (UX + .36 * math.cos(k * pi / 2 + .785), 3.45, UZ + .36 * math.sin(k * pi / 2 + .785)), .025, 6)
cyl(g, 'Pipe_Black', F, (UX, 3.75, UZ), (UX, H - .5, UZ), .1, 8); cyl(g, 'Pipe_Black', F, (UX, H - .5, UZ), (UX, H - .5, 1.5), .1, 8)
cyl(g, 'Pipe_Black', F, (UX + .42, .4, UZ), (x1 - .05, .4, UZ), .09, 8)
colbox(F, (x1 - .9, 2.0, -1.0), (.9, 4.0, .9))
S_.light('Point_UV', 'point', tuple(_W(F, (x1 - 1.4, 2.2, -1.0))), (.35, .65, 1), 30, 8)
light_rows(g, F, key, x0, x1, W, H, n=2, col=(.8, .9, 1), inten=50, rng=11)
# ---------------------------------------------------------------- filtration d'air
a, key, _, W, D, H = ROOMS[4]
g, F, x0, x1 = room_shell(key, a, W, D, H)
box(g, 'Grating', F, ((x0 + x1) / 2, .012, 0), (D - .6, .02, 2.4), world=1)                           # allée en caillebotis
# --- ventilateur géant encastré dans le mur du fond (droite)
FC = (x1 - .45, 2.75, 2.5); RF_ = 2.3
def axc(mat, r0, r1, xa, xb, seg=48, caps=True): S_.add(g, mat, cyl_geom(r0, r1, xb - xa, seg, caps=caps), C(F, T((xa + xb) / 2, FC[1], FC[2]), Rz(pi / 2)))
axc('Metal_Dark', RF_ + .25, RF_ + .25, x1 - 1.1, x1 - .02, caps=False)                                  # virole
S_.add(g, 'Metal_Dark', cyl_geom(RF_ + .27, RF_ + .27, 1.08, 48, caps=False, inside=True), C(F, T(x1 - .56, FC[1], FC[2]), Rz(pi / 2)))
S_.add(g, 'Metal_Steel', torus_geom(RF_ + .3, .14, 64, 8), C(F, T(x1 - 1.1, FC[1], FC[2]), Ry(pi / 2)))  # bride avant
for k in range(20):
    t_ = k * 2 * pi / 20; sph(g, 'Chrome', F, (x1 - 1.25, FC[1] + (RF_ + .3) * math.sin(t_), FC[2] + (RF_ + .3) * math.cos(t_)), .05, 6, 4)
S_.add(g, 'Light_Cool', cyl_geom(RF_, RF_, .02, 48), C(F, T(x1 - .05, FC[1], FC[2]), Rz(pi / 2)))      # fond lumineux : silhouette des pales
FAN = grp('Ventilateur_Geant', tuple(_W(F, (x1 - .55, FC[1], FC[2]))), g, animated='fan',
          axis=[round(float(v), 4) for v in (_W(F, (1, 0, 0)) - _W(F, (0, 0, 0)))], speed=3.2)
S_.add(FAN, 'Metal_Dark', cyl_geom(.42, .42, .55, 24), C(F, T(x1 - .55, FC[1], FC[2]), Rz(pi / 2)))
S_.add(FAN, 'Metal_Steel', sphere_geom(.42, 16, 8), C(F, T(x1 - .85, FC[1], FC[2]), S(.6, 1, 1)))
for k in range(8):
    box(FAN, 'Metal_Steel', C(F, T(x1 - .55, FC[1], FC[2]), Rx(k * 2 * pi / 8)), (0, 1.3, 0), (.05, 1.85, .62), Ry(.42))
for rr in (.8, 1.5, RF_ - .05): S_.add(g, 'Metal_Dark', torus_geom(rr, .03, 48, 4), C(F, T(x1 - 1.15, FC[1], FC[2]), Ry(pi / 2)))   # grille de protection
for k in range(12): box(g, 'Metal_Dark', C(F, T(x1 - 1.15, FC[1], FC[2]), Rx(k * pi / 12)), (0, 0, 0), (.04, 2 * RF_, .05))
solid(g, 'Metal_Dark', F, (x1 - .7, .22, FC[2]), (1.4, .44, 3.4))
colbox(F, (x1 - .7, FC[1], FC[2]), (1.4, 2 * RF_ + .6, 2 * RF_ + .6))
box(g, 'Grating', F, (x1 - 2.2, .02, FC[2]), (1.6, .02, 3.2), world=1)
# --- caisson de filtres (gauche du fond) : grille avant + filtres plissés visibles derrière
CB = (x1 - .85, 0, -3.3); CW_, CH2 = 3.0, 4.2
solid(g, 'Metal_Dark', F, (CB[0], CH2 / 2, CB[2]), (1.7, CH2, CW_))
box(g, 'Wall_Dark', F, (CB[0] - .86, CH2 / 2 + .1, CB[2]), (.02, CH2 - .7, CW_ - .4))
for k in range(16): box(g, 'Metal_Steel', F, (CB[0] - .9, CH2 / 2 + .1, CB[2] - CW_ / 2 + .3 + k * (CW_ - .6) / 15), (.06, CH2 - .8, .03))   # plis
box(g, 'Grating', F, (CB[0] - .95, CH2 / 2 + .1, CB[2]), (.03, CH2 - .6, CW_ - .3), world=1)
for (dy, dz, sy, sz) in ((CH2 - .2, 0, .3, CW_), (.25, 0, .5, CW_), (CH2 / 2, -CW_ / 2 + .1, CH2, .2), (CH2 / 2, CW_ / 2 - .1, CH2, .2)):
    box(g, 'Metal_Steel', F, (CB[0] - .92, dy, CB[2] + dz), (.08, sy, sz))
box(g, 'Danger_Sign', F, (CB[0] - .98, CH2 - .7, CB[2] + 1.0), (.01, .45, .45))
cyl(g, 'Metal_Dark', F, (CB[0] - .95, 1.4, CB[2] - 1.15), (CB[0] - 1.05, 1.4, CB[2] - 1.15), .14, 16); box(g, 'Paper', F, (CB[0] - 1.06, 1.4, CB[2] - 1.15), (.005, .2, .2))
cyl(g, 'Metal_Steel', F, (CB[0], CH2, CB[2]), (CB[0], H - .05, CB[2]), .55, 20)
# --- soufflante centrifuge (centre) + moteur + gaine vers le plafond
BL = (x1 - 5.2, 1.5, -2.2)
S_.add(g, 'Olive_Drab', cyl_geom(1.25, 1.25, 1.0, 36), C(F, T(*BL), Rx(pi / 2)))
S_.add(g, 'Metal_Dark', torus_geom(1.25, .06, 36, 6), C(F, T(BL[0], BL[1], BL[2] + .5)))
S_.add(g, 'Metal_Dark', torus_geom(1.25, .06, 36, 6), C(F, T(BL[0], BL[1], BL[2] - .5)))
S_.add(g, 'Metal_Steel', cyl_geom(.55, .55, .3, 24), C(F, T(BL[0], BL[1], BL[2] + .62), Rx(pi / 2)))
solid(g, 'Olive_Drab', F, (BL[0] + .75, BL[1] + 1.3, BL[2]), (.9, 1.4, 1.0))                          # sortie vers le haut
box(g, 'Metal_Steel', F, (BL[0] + .75, H - .9, BL[2]), (1.0, 1.0, 1.1))
solid(g, 'Metal_Dark', F, (BL[0], .2, BL[2]), (2.8, .4, 1.6))
S_.add(g, 'Metal_Dark', cyl_geom(.42, .42, 1.0, 20), C(F, T(BL[0] - .4, .82, BL[2] - 1.0), Rx(pi / 2)))  # moteur
for k in range(6): S_.add(g, 'Metal_Steel', cyl_geom(.45, .45, .04, 20), C(F, T(BL[0] - .4, .82, BL[2] - .65 - k * .14), Rx(pi / 2)))
colbox(F, (BL[0], 1.4, BL[2] - .3), (2.8, 2.8, 2.2))
# gaine rectangulaire au plafond, de la soufflante au caisson
box(g, 'Metal_Steel', F, ((BL[0] + .75 + CB[0]) / 2, H - .55, BL[2] - .3), (CB[0] - BL[0] - .75, .8, 1.0))
for xx in np.arange(BL[0] + 1.2, CB[0], 1.2): box(g, 'Metal_Dark', F, (xx, H - .55, BL[2] - .3), (.06, .9, 1.1))
# --- rangée de cartouches filtrantes (mur gauche)
for i in range(4):
    cx = x0 + 1.3 + i * 1.5; cz = -W / 2 + .5
    solid(g, 'Metal_Dark', F, (cx, 1.2, cz), (1.2, 2.4, .9))
    box(g, 'Grating', F, (cx, 1.25, cz + .46), (1.0, 2.0, .02), world=1)
    box(g, 'LED_Green' if i != 2 else 'LED_Red', F, (cx + .45, 2.25, cz + .46), (.05, .05, .02))
    cyl(g, 'Pipe_Black', F, (cx, 2.4, cz), (cx, H - .3, cz), .12, 8)
cyl(g, 'Pipe_Black', F, (x0 + 1.3, H - .3, -W / 2 + .5), (x0 + 1.3 + 4.5, H - .3, -W / 2 + .5), .16, 10)
# --- panneau de contrôle (mur droit, près de l'entrée)
solid(g, 'Metal_Dark', F, (x0 + 2.0, 1.0, W / 2 - .35), (1.6, 2.0, .5)); box(g, 'Panel_Buttons', F, (x0 + 2.0, 1.2, W / 2 - .61), (1.4, .7, .02))
box(g, 'Screen_K_statut' if 'Screen_K_statut' in S_.mats else 'Screen_Console', F, (x0 + 2.0, 1.75, W / 2 - .61), (1.0, .35, .02))
# --- brume qui sort du ventilateur
MI = grp('Brume_Filtration', tuple(_W(F, (x1 - 2.5, 1.5, FC[2]))), g, animated='mist')
for k in range(5):
    S_.add(MI, 'Brume', box_geom(1.8 + k * .4, 2.2 - k * .2, 3.2 + k * .3), C(F, T(x1 - 1.8 - k * .7, 1.3 + k * .1, FC[2] - k * .2)))
S_.light('Point_Air_1', 'point', tuple(_W(F, (x0 + 3.0, H - .7, 0))), (.85, .9, .95), 45, 11)
S_.light('Point_Air_Ventilateur', 'point', tuple(_W(F, (x1 - 1.9, 3.0, FC[2]))), (.8, .9, 1), 30, 8)
for sg in (-1, 1): lamp_strip(g, F, ((x0 + x1) / 2, H - .05, sg * 2.0), 3.0, 'x')
# ---------------------------------------------------------------- salle de stase
a, key, _, W, D, H = ROOMS[5]
g, F, x0, x1 = room_shell(key, a, W, D, H, wall='Wall_Cell' if 'Wall_Cell' in S_.mats else 'Wall_Plates')
for k in range(6):
    side = -1 if k < 3 else 1; cx = x0 + 2.0 + (k % 3) * 3.0; cz = side * (W / 2 - 1.0)
    PG = grp(f'Capsule_Stase_{k + 1}', tuple(_W(F, (cx, 0, cz))), g, animated='pod_glow', phase=k * .7)
    S_.add(g, 'Metal_Dark', cyl_geom(.75, .8, .35, 28), C(F, T(cx, .175, cz)))
    S_.add(g, 'Metal_Dark', cyl_geom(.8, .75, .4, 28), C(F, T(cx, 2.65, cz)))
    S_.add(PG, 'Givre_Capsule', cyl_geom(.62, .62, 2.1, 28, caps=False), C(F, T(cx, 1.4, cz)))
    S_.add(g, 'Light_Cool', torus_geom(.66, .03, 28, 4), C(F, T(cx, 2.42, cz), Rx(pi / 2)))
    box(g, 'Metal_Dark', F, (cx + .95, 1.2, cz - side * .5), (.3, .8, .25)); box(g, 'Screen_K_statut', F, (cx + .95, 1.35, cz - side * .37), (.25, .3, .01))
    colbox(F, (cx, 1.45, cz), (1.6, 2.9, 1.6))
box(g, 'Light_Cool', F, ((x0 + x1) / 2, .02, 0), (D - 1, .02, .08))
light_rows(g, F, key, x0, x1, W, H, n=2, col=(.6, .8, 1), inten=30, rng=10)
# ---------------------------------------------------------------- armurerie
a, key, _, W, D, H = ROOMS[6]
g, F, x0, x1 = room_shell(key, a, W, D, H)
for sg in (-1, 1):
    for i in range(3):
        cx = x0 + 1.8 + i * 3.0
        box(g, 'Pegboard_Guns' if 'Pegboard_Guns' in S_.mats else 'Pegboard', F, (cx, 1.9, sg * (W / 2 - .06)), (2.7, 2.0, .04), R=Ry(0) if sg < 0 else Ry(pi))
        solid(g, 'Metal_Dark', F, (cx, .45, sg * (W / 2 - .35)), (2.7, .9, .6))
        for j in range(4): crate(g, C(F, T(cx - 1.0 + j * .65, .9, sg * (W / 2 - .4)), Ry(rng_b.uniform(-.1, .1))), (.5, .3, .4)) if 'crate' in globals() else None
for i in range(2):                                                          # étagères de munitions au fond
    cz = -2.5 + i * 5.0
    for yy in (.1, .9, 1.7, 2.5): box(g, 'Metal_Steel', F, (x1 - .55, yy, cz), (.9, .05, 3.0))
    for dz in (-1.45, 1.45): box(g, 'Metal_Dark', F, (x1 - .55, 1.4, cz + dz), (.9, 2.8, .05))
    for yy in (.1, .9, 1.7):
        for j in range(5): box(g, 'Olive_Drab', F, (x1 - .55, yy + .17, cz - 1.15 + j * .58), (.6, .3, .45))
    colbox(F, (x1 - .55, 1.4, cz), (.9, 2.8, 3.0))
WB = (x0 + 5.5, 0, 0)                                                          # établi + bras robotisé
solid(g, 'Metal_Dark', F, (WB[0], .45, 0), (2.4, .9, 1.2)); box(g, 'Bois_Palette' if 'Bois_Palette' in S_.mats else 'Metal_Steel', F, (WB[0], .92, 0), (2.5, .05, 1.3))
for j in range(8): cyl(g, 'Brass', F, (WB[0] - .4 + j * .07, .95, -.3), (WB[0] - .4 + j * .07, 1.1, -.3), .012, 6)
RA = grp('Bras_Robot_Armurerie', tuple(_W(F, (WB[0] + .8, .95, .3))), g, animated='robot_arm')
S_.add(RA, 'Yellow_Paint', cyl_geom(.18, .22, .2, 16), C(F, T(WB[0] + .8, 1.05, .3)))
cyl(RA, 'Yellow_Paint', F, (WB[0] + .8, 1.1, .3), (WB[0] + .8, 1.75, .3), .08, 10); sph(RA, 'Metal_Dark', F, (WB[0] + .8, 1.75, .3), .11, 10, 6)
cyl(RA, 'Yellow_Paint', F, (WB[0] + .8, 1.75, .3), (WB[0] + .2, 1.55, .1), .065, 10); sph(RA, 'Metal_Dark', F, (WB[0] + .2, 1.55, .1), .08, 8, 6)
cyl(RA, 'Metal_Dark', F, (WB[0] + .2, 1.55, .1), (WB[0] + .05, 1.2, .05), .04, 8)
for d_ in (-.04, .04): box(RA, 'Metal_Steel', F, (WB[0] + .05, 1.12, .05 + d_), (.02, .12, .02))
light_rows(g, F, key, x0, x1, W, H, n=2, inten=45, rng=10)
# ---------------------------------------------------------------- archives historiques
a, key, _, W, D, H = ROOMS[7]
g, F, x0, x1 = room_shell(key, a, W, D, H)
for row in (-1, 1):
    for i in range(4):
        cx = x0 + 2.2 + i * 2.8; cz = row * 3.4
        for yy in (.1, .8, 1.5, 2.2): box(g, 'Metal_Dark', F, (cx, yy, cz), (2.2, .04, .7))
        for dx in (-1.08, 1.08): box(g, 'Metal_Dark', F, (cx + dx, 1.25, cz), (.05, 2.5, .7))
        for yy in (.1, .8, 1.5):
            for j in range(6):
                if rng_b.random() < .85: box(g, 'Boite_Archive' if j % 3 else 'Carton', F, (cx - .9 + j * .36, yy + .2, cz), (.32, .36, .55))
        colbox(F, (cx, 1.25, cz), (2.2, 2.5, .7))
for sg in (-1, 1):
    for j in range(3):
        solid(g, 'Server_Rack' if 'Server_Rack' in S_.mats else 'Metal_Dark', F, (x1 - .5, 1.1, sg * (1.0 + j * .7)), (.8, 2.2, .66))
solid(g, 'Metal_Dark', F, (x1 - 2.3, .4, 0), (1.0, .8, 2.0)); crt(g, C(F, T(x1 - 2.2, .8, -.3), Ry(pi / 2)), 0)
box(g, 'Screen_K_feed' if 'Screen_K_feed' in S_.mats else 'Screen_Console', F, (x1 - 2.2, 1.15, .5), (.04, .5, .8), Rz(-.15))
chair(g, C(F, T(x1 - 3.2, 0, 0), Ry(-pi / 2)))
RB = grp('Robot_Archiviste', tuple(_W(F, (x0 + 6.0, 0, .9))), g, animated='robot_idle')
FR = C(F, T(x0 + 6.0, 0, .9), Ry(pi / 2))
for sx in (-.12, .12): cyl(RB, 'Robot_Blanc', FR, (sx, 0, 0), (sx, .82, 0), .07, 10)
cyl(RB, 'Robot_Blanc', FR, (0, .82, 0), (0, 1.38, 0), .17, 14, r1=.2); cyl(RB, 'Metal_Dark', FR, (0, 1.38, 0), (0, 1.48, 0), .06, 8)
sph(RB, 'Robot_Blanc', FR, (0, 1.6, 0), .14, 14, 10); box(RB, 'Robot_Visiere', FR, (0, 1.62, .12), (.18, .05, .03))
for sx in (-1, 1):
    cyl(RB, 'Robot_Blanc', FR, (sx * .24, 1.33, 0), (sx * .3, 1.0, .15), .045, 8); cyl(RB, 'Robot_Blanc', FR, (sx * .3, 1.0, .15), (sx * .2, .98, .45), .04, 8)
box(RB, 'Boite_Archive', FR, (0, 1.0, .5), (.36, .3, .32))
light_rows(g, F, key, x0, x1, W, H, n=3, inten=35, rng=10)

# ================================================================================================ caméras
print('caméras...')
def rp(a, r, y): t = math.radians(a); return (r * math.cos(t), y, r * math.sin(t))
S_.camera('Vue_B01_Sas_Coffre_Interieur', (X_END - 3.0, TOPY + 1.7, 1.3), (X_DEC1, TOPY + 1.4, -.4))
S_.camera('Vue_B02_Decontamination', (X_DEC1 + 2.5, TOPY + 1.7, .9), (X_DEC0, TOPY + 1.2, -.5))
S_.camera('Vue_B03_Escalier_Haut', (5.2, TOPY + 1.7, -1.6), (-2.0, TOPY - 9, 1.5), yfov=1.1)
S_.camera('Vue_B04_Escalier_Contre_Plongee', (.4, 1.6, -1.6), (0, TOPY, 0), yfov=1.2)
S_.camera('Vue_B05_Salle_Mere', rp(200, 16.0, 5.5), (0, 1.0, 0), yfov=1.1)
S_.camera('Vue_B06_Operations_Centrales', rp(140, 5.0, 3.0), (0, .9, 0))
S_.camera('Vue_B07_Couloir_Principal', rp(22.5, R_H + 4, 1.7), rp(22.5, R_H + 20, 1.4))
S_.camera('Vue_B08_Poste_Interne', tuple(_W(RF(22.5, R_H), (CPX - 4, 1.7, 1.2))), tuple(_W(RF(22.5, R_H), (CPX + 1, 1.3, -1.2))))
for i, (a, key, title, W, D, H) in enumerate(ROOMS[1:]):
    x0 = .4 + STUB
    S_.camera(f'Vue_B{9 + i:02d}_{key}', tuple(_W(RF(a, R_H), (x0 + .5, 1.7, 1.0))), tuple(_W(RF(a, R_H), (x0 + D * .75, 1.2, -W / 4))), yfov=1.05)

# ================================================================================================ écriture
for L in S_.lights:                                                             # éclairage adouci (pièces trop brillantes)
    if L['name'] != 'Point_Etincelles': L['intensity'] *= .55
for nm_, es_ in (('Light_Cool', 2.0), ('Light_Warm', 2.6), ('Light_Blue', 2.4), ('Givre_Capsule', .55), ('UV_Bleu', 2.4), ('Holo_Carte', 1.5), ('Holo_Cyan', 1.8), ('Etincelle', 5)):
    if nm_ in S_.mats: S_.mats[nm_]['es'] = es_
S_.MERGE_STATIC = True; S_.QUANTIZE = True; S_.CHUNK = 25.0; S_.MR_MAX = 256
print('écriture...', NCOL[0], 'collisions,', len(AUTO), 'portes automatiques')
S_.write(out, 'Bunker_Z17')
tris = 0
meta = dict(niveau='bunker_z17', echelle='1 unité = 1 m', joueur=dict(yeux=1.6, yeux_accroupi=.85, rayon=.25, camera_3p=[2.3, .5]),
            portes_auto=dict(noms=AUTO, ouverture_m=2.5, fermeture_apres_passage_m=.5),
            liens=dict(depuis_lobby='Spawn_Depuis_Lobby', vers_lobby='Declencheur_Retour_Lobby', vers_niveau_suivant='Declencheur_Niveau_Suivant',
                       depuis_complexe='Spawn_Retour_Complexe'),
            escalier=dict(marches=NSTEP, hauteur=TOPY, contremarche=RISE, tours=round(NSTEP * DTH / (2 * pi), 2)))
json.dump(meta, open(out.replace('.glb', '_meta.json'), 'w'), ensure_ascii=False, indent=1)
print('triangles', S_.tri, 'size MB', os.path.getsize(out) / 1e6, 'lights', len(S_.lights))
