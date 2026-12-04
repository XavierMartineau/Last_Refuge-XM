"""Z-17 — Hall principal / Poste de commande central. Builds hall_principal.glb"""
import numpy as np, math, json, sys
from PIL import Image
from glb import *
import textures as TX

pi = math.pi
S_ = Scene()
S_.TEX_MAX = 1024; S_.TEX_BIG = {'ciel_apocalyptique': 2048, 'zone_signs': 1536, 'comms_plaques': 1536, 'map_screen': 1536}
S_.K = 2.0          # global scale
S_.UNIFORM = True   # objects + heights + plan all x2 (player-scale x2)
I4 = np.eye(4)
rng = np.random.default_rng(17)

# ================================================================= MATERIALS
def tex(name, im, fmt=None): return S_.image(name, im, fmt)
print('textures...')
wc, wmr, wn = TX.wall_plates()
t_wall, t_wall_mr, t_wall_n = tex('wall_plates', wc), tex('wall_plates_mr', wmr), tex('wall_plates_n', wn)
fc, fmr, fn = TX.floor_concrete()
t_floor, t_floor_mr, t_floor_n = tex('floor', fc), tex('floor_mr', fmr), tex('floor_n', fn)
S_.material('Wall_Plates', tex=t_wall, mr=t_wall_mr, normal=t_wall_n, metal=1, rough=1)
S_.material('Wall_Dark', color=(.55, .55, .55), tex=t_wall, mr=t_wall_mr, normal=t_wall_n, metal=1, rough=1)
S_.material('Wall_Cell', color=(.8, .62, .58), tex=t_wall, mr=t_wall_mr, normal=t_wall_n, metal=1, rough=1)
S_.material('Floor_Concrete', tex=t_floor, mr=t_floor_mr, normal=t_floor_n, metal=1, rough=1)
def pm(name, **kw):
    c, mr, n = TX.painted_metal(**kw)
    S_.material(name, tex=tex(name, c), mr=tex(name + '_mr', mr), normal=tex(name + '_n', n), metal=1, rough=1)
pm('Metal_Dark', seed=21, paint=(58, 60, 62))
pm('Metal_Steel', seed=22, paint=(105, 107, 104), chip=0.8)
pm('Yellow_Paint', seed=23, paint=(205, 160, 28), under=(55, 50, 45), chip=0.7)
pm('Olive_Drab', seed=24, paint=(78, 84, 46), under=(50, 48, 40), chip=0.78)
pm('Pipe_Red', seed=25, paint=(125, 28, 22), chip=0.8)
pm('Pipe_Black', seed=26, paint=(34, 35, 36), chip=0.8)
pm('Door_Grey', seed=27, paint=(82, 88, 84), chip=0.76)
pm('Door_Olive', seed=31, paint=(66, 74, 56), under=(48, 46, 40), chip=0.72)
pm('Door_Blast', seed=33, paint=(92, 90, 80), under=(60, 52, 44), chip=0.62)
rc, rmr, rn = TX.rust_tex(); S_.material('Rust', tex=tex('rust', rc), mr=tex('rust_mr', rmr), normal=tex('rust_n', rn), metal=1, rough=1)
gc, gmr, gn = TX.grating(); S_.material('Grating', tex=tex('grating', gc, 'PNG'), mr=tex('grating_mr', gmr), normal=tex('grating_n', gn), metal=1, rough=1, alpha='MASK', double=True)
hc, hmr = TX.hazard(); S_.material('Hazard_Stripes', tex=tex('hazard', hc), mr=tex('hazard_mr', hmr), metal=1, rough=1)
S_.material('Brass', color=(.78, .58, .28), metal=1, rough=.32)
S_.material('Chrome', color=(.75, .75, .75), metal=1, rough=.22)
S_.material('Rubber_Black', color=(.03, .03, .03), rough=.9)
S_.material('Plastic_Dark', color=(.06, .065, .07), rough=.5)
S_.material('Plastic_Beige', color=(.55, .52, .45), rough=.6)
lc, lmr, ln_ = TX.leather(); S_.material('Leather', tex=tex('leather', lc), mr=tex('leather_mr', lmr), normal=tex('leather_n', ln_), metal=1, rough=1)
S_.material('Mattress_Blood', tex=tex('mattress', TX.cloth(256, 61, (160, 152, 135), 0.35)), rough=.95)
S_.material('Mattress', tex=tex('mattress2', TX.cloth(256, 62, (120, 118, 105))), rough=.95)
S_.material('Paper', color=(.82, .8, .72), rough=.9, double=True)
S_.material('Hazmat_Yellow', tex=tex('hazmat', TX.hazmat()), rough=.55)
S_.material('Visor', color=(.05, .07, .08), metal=.6, rough=.1)
glc, glmr = TX.glass_tex(); S_.material('Glass', color=(1, 1, 1, 1), tex=tex('glass', glc, 'PNG'), mr=tex('glass_mr', glmr), metal=1, rough=1, alpha='BLEND', double=True)
S_.material('Strip_Curtain', tex=tex('curtain', TX.strip_curtain(), 'PNG'), rough=.2, alpha='BLEND', double=True)
# emissive / screens
S_.material('Screen_Map', color=(0, 0, 0), tex=None, emis=(1, 1, 1), emis_tex=tex('map_screen', TX.map_screen()), emis_strength=1.6, rough=.2)
S_.material('Screen_CCTV', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('cctv_atlas', TX.cctv_atlas()), emis_strength=1.4, rough=.2)
S_.material('Screen_Console', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('console_atlas', TX.console_atlas()), emis_strength=1.8, rough=.2)
bp, be, bmr, bn = TX.button_panel()
S_.material('Panel_Buttons', tex=tex('buttons', bp), mr=tex('buttons_mr', bmr), normal=tex('buttons_n', bn), emis=(1, 1, 1), emis_tex=tex('buttons_em', be), emis_strength=2.0, metal=1, rough=1)
ZONES = [(1, 'POSTE DE COMMANDE (HAUT)'), (2, 'BLOC DE CELLULES N°1'), (3, 'BLOC DE CELLULES N°2'), (4, '2E POSTE DE COMMANDE\n(RÉPARER LA CAMÉRA)'),
         (5, 'ARMURERIE /\nCASIERS MILITAIRES'), (6, 'LOCAL ÉLECTRIQUE'), (7, 'SALLE RADIO /\nTRANSMISSIONS'), (8, 'INFIRMERIE /\nCONFINEMENT BIOLOGIQUE'),
         (9, 'SAS TECHNIQUE /\nVENTILATION'), (10, 'SORTIE FINALE\n(VAULT)'), (None, 'ENTRÉE — HALL PRINCIPAL'), (None, 'ZONE DE QUARANTAINE'),
         (1, "POSTE D'OBSERVATION\nCENTRAL"), (1, 'POSTE OBS. A\n(GAUCHE)'), (1, 'POSTE OBS. B\n(DROITE)'), (None, 'ACCÈS RESTREINT')]
atlas = Image.new('RGB', (2048, 2048))
for k, (num, txt) in enumerate(ZONES): atlas.paste(TX.zone_sign(num, txt, seed=k), ((k % 2) * 1024, (k // 2) * 256))
t_signs = tex('zone_signs', atlas)
S_.material('Sign_Zones', tex=t_signs, emis=(.55, .55, .55), emis_tex=t_signs, rough=.5)
def sign_rect(k): u0 = (k % 2) * .5; v0 = (k // 2) * .125; return (u0, v0, u0 + .5, v0 + .125)
S_.material('Sign_Exit', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('exit', TX.exit_sign()), emis_strength=3.5)
S_.material('Stencil_Wall', tex=tex('stencil_wall', TX.stencil_wall(), 'PNG'), rough=.9, alpha='BLEND')
S_.material('Banner_Quarantaine', tex=tex('banner', TX.banner()), rough=.95, double=True)
S_.material('Floor_Decal', tex=tex('floor_decal', TX.floor_decal(), 'PNG'), rough=.5, alpha='BLEND')
S_.material('Floor_Decal_Q', tex=tex('floor_decal_q', TX.floor_decal(1024, 19, ('ZONE DE', 'QUARANTAINE NIV. 4')), 'PNG'), rough=.5, alpha='BLEND')
S_.material('Floor_Dash', tex=tex('dash', TX.dash_line(), 'PNG'), rough=.5, alpha='BLEND')
S_.material('Crate_Stencil', tex=tex('crate_z17', TX.stencil_text('Z-17'), 'PNG'), rough=.8, alpha='BLEND')
S_.material('Danger_Sign', tex=tex('danger', TX.danger_sign(), 'PNG'), rough=.6, alpha='MASK')
bio = TX.biohazard_mask(512); bio_im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); TX.paste_mask(bio_im, bio, (0, 0), (20, 20, 20))
S_.material('Biohazard_Black', tex=tex('bio_black', bio_im, 'PNG'), rough=.6, alpha='BLEND', double=True)
bio_y = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); TX.paste_mask(bio_y, bio, (0, 0), (225, 180, 30))
S_.material('Biohazard_Yellow', tex=tex('bio_yellow', bio_y, 'PNG'), rough=.6, alpha='BLEND')
for nm_, val in (('Light_Warm', (1, .78, .5)), ('Light_Cool', (.85, .93, 1)), ('Light_Red', (1, .07, .04)), ('Light_Green', (.25, 1, .4)), ('Light_Blue', (.3, .6, 1))):
    S_.material(nm_, color=(0, 0, 0), emis=val, emis_strength={'Light_Green': 1.2, 'Light_Cool': 3.5}.get(nm_, 4), rough=.3)
S_.material('Skylight', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('skylight', TX.skylight()), emis_strength=2.2)
S_.material('Tunnel_Glow', color=(0, 0, 0), emis=(.35, .7, 1), emis_strength=2.5)
bc, be2 = TX.breaker_cabinet(); S_.material('Breaker_Cabinet', tex=tex('breaker', bc), emis=(1, 1, 1), emis_tex=tex('breaker_em', be2), emis_strength=2, rough=.5, metal=.4)
sc, se = TX.server_rack(); S_.material('Server_Rack', tex=tex('server', sc), emis=(1, 1, 1), emis_tex=tex('server_em', se), emis_strength=2.5, rough=.4, metal=.5)
S_.material('World_Map', tex=tex('world_map', TX.world_map()), rough=.9)
S_.material('Pegboard_Guns', tex=tex('pegboard', TX.pegboard_guns()), rough=.6, metal=.3)
vp, ve = TX.vault_panel(); S_.material('Vault_Panel', tex=tex('vault_panel', vp), emis=(1, 1, 1), emis_tex=tex('vault_panel_em', ve), emis_strength=2, rough=.4)
def laptop_tex(w=512, h=336):
    a = np.zeros((h, w, 3)); yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w * .55) / w) ** 2 + ((yy - h * .45) / h) ** 2)
    a += np.array([.05, .25, .75]) * np.exp(-r * 4)[..., None] + np.array([.6, .85, 1]) * np.exp(-r * 18)[..., None] + np.array([.02, .05, .12])
    im = TX.to_img(np.clip(a, 0, 1)); d = ImageDraw.Draw(im)
    for i, t in enumerate(['VENTILATION SECTEUR 9', 'TURBINE 01  ....  OK', 'TURBINE 02  ....  OK', 'TURBINE 03  ....  DEFAUT', 'PORTE BLINDEE ... VERR.']):
        d.text((14, 12 + i * 22), t, font=TX.font(TX.MONO, 15), fill=(255, 90, 80) if 'DEFAUT' in t else (170, 220, 255))
    return im
from PIL import ImageDraw
S_.material('Laptop_Screen', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('laptop', laptop_tex()), emis_strength=2.2, rough=.2)
S_.material('Zone09_Stencil', tex=tex('stencil_v09', TX.stencil_text('V-09', color=(200, 195, 180)), 'PNG'), rough=.9, alpha='BLEND')
S_.material('Collider', color=(1, 0, 1, 0), rough=1, alpha='BLEND')
def blood_tex(n=512, seed=33):
    m = TX.pnoise(n, 2.4, seed); yy, xx = np.mgrid[0:n, 0:n] / n
    r = np.sqrt((xx - .5) ** 2 + (yy - .5) ** 2)
    a = np.clip((m - .45 + .55 * (.5 - r)) * 5, 0, 1)
    sp = (TX.pnoise(n, .6, seed + 1) > .8) * np.clip(1 - r * 1.8, 0, 1)
    a = np.clip(a + sp, 0, 1) * (r < .5)
    rgb = np.dstack([np.full((n, n), .32), np.full((n, n), .02), np.full((n, n), .02)]) * (.6 + .5 * TX.pnoise(n, 1.0, seed + 2)[..., None])
    return Image.fromarray((np.dstack([np.clip(rgb, 0, 1), a * .92]) * 255).astype(np.uint8), 'RGBA')
def cell_numbers():
    im = Image.new('RGBA', (1024, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(16):
        x0, y0 = (k % 4) * 256, (k // 4) * 128
        d.rectangle([x0 + 6, y0 + 6, x0 + 250, y0 + 122], fill=(190, 185, 170, 235))
        f, b = TX.fit_font(d, f'C-{k + 1:02d}', TX.ANTON, 220, 96)
        d.text((x0 + 128 - (b[2] + b[0]) / 2, y0 + 64 - (b[3] + b[1]) / 2), f'C-{k + 1:02d}', font=f, fill=(25, 22, 20, 255))
    a = np.asarray(im).astype(np.float32); w = cv2.resize(TX.pnoise(256, 1.2, 9), (1024, 512)); g2 = cv2.resize(TX.pnoise(256, 2.4, 10), (1024, 512))
    a[..., :3] *= (.7 + .35 * g2[..., None]); a[..., 3] *= np.clip(1.25 - 1.1 * w, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
import cv2
S_.material('Blood_Decal', tex=tex('blood_decal', blood_tex(), 'PNG'), rough=.15, alpha='BLEND')
S_.material('Cell_Numbers', tex=tex('cell_numbers', cell_numbers(), 'PNG'), rough=.85, alpha='BLEND')
for nm_, val in (('LED_Green', (.2, 1, .35)), ('LED_Red', (1, .06, .04)), ('LED_Amber', (1, .55, .05)), ('LED_Off', (0, 0, 0))):
    S_.material(nm_, color=(.05, .05, .05), emis=val, emis_strength=2.5 if nm_ != 'LED_Off' else 1, rough=.25)
def statut_tex(w=1024, h=576):
    from PIL import ImageDraw as _D
    im = Image.new('RGB', (w, h), (6, 12, 18)); d = _D.Draw(im)
    d.text((30, 18), 'STATUT DES SECTEURS — Z-17', font=TX.font(TX.ANTON, 52), fill=(235, 235, 228))
    zs = ['Poste de commande', 'Cellules bloc 1', 'Cellules bloc 2', '2e poste', 'Armurerie', 'Local électrique', 'Salle radio', 'Infirmerie', 'Ventilation', 'Vault']
    stt = ['ok', 'verr', 'verr', 'panne', 'verr', 'ok', 'ok', 'alerte', 'panne', 'verr']
    colr = {'ok': (60, 235, 100), 'verr': (255, 170, 40), 'panne': (255, 60, 50), 'alerte': (255, 60, 50)}
    lab = {'ok': 'OPÉRATIONNEL', 'verr': 'VERROUILLÉ', 'panne': 'HORS SERVICE', 'alerte': 'ALERTE BIO'}
    for i, (z, st) in enumerate(zip(zs, stt)):
        x = 30 + (i // 5) * 500; y = 110 + (i % 5) * 72
        d.ellipse([x, y + 8, x + 30, y + 38], fill=colr[st]); d.text((x + 46, y + 4), f'{i + 1:02d}  {z}', font=TX.font(TX.DJB, 28), fill=(220, 225, 230))
        d.text((x + 300, y + 8), lab[st], font=TX.font(TX.MONO, 20), fill=colr[st])
    d.rectangle([30, h - 74, w - 30, h - 24], fill=(120, 10, 8)); d.text((50, h - 70), '⚠ ALERTE BIOHAZARD — NIVEAU 4 — CONFINEMENT ACTIF', font=TX.font(TX.DJB, 30), fill=(255, 230, 220))
    a = np.asarray(im).astype(np.float32) / 255; a[::3] *= .85
    return TX.to_img(a)
for kd in TX.CONSOLE_KINDS:
    S_.material(f'Screen_K_{kd}', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex(f'screen_{kd}', TX.console_screen(kd, 256, 40 + TX.CONSOLE_KINDS.index(kd))), emis_strength=1.8, rough=.2)
S_.material('Screen_K_statut', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_statut', statut_tex()), emis_strength=1.6, rough=.2)
def text_screen(lines, colors, bg=(4, 12, 22), w=512, h=256, title=None):
    from PIL import ImageDraw as _D
    im = Image.new('RGB', (w, h), bg); d = _D.Draw(im)
    y = 10
    if title: d.text((14, 8), title, font=TX.font(TX.ANTON, 30), fill=(235, 235, 228)); y = 52
    for i, (l, c) in enumerate(zip(lines, colors)): d.text((14, y + i * 31), l, font=TX.font(TX.MONO, 21), fill=c)
    a = np.asarray(im).astype(np.float32) / 255; a[::3] *= .85
    return TX.to_img(a)
G_, R_, A_ = (80, 255, 120), (255, 70, 55), (255, 170, 40)
S_.material('Screen_K_acces', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_acces', text_screen(['01 POSTE CENTRAL   VERR.', '02 SALLE SERVEURS  VERR.', '03 ARCHIVES       VERR.', '04 CELLULES       VERR.', '05 SAS / BLINDEE  VERR.', '06 VAULT          VERR.'], [R_] * 6, title='CONTROLE DES ACCES')), emis_strength=1.7, rough=.2)
S_.material('Screen_K_power', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_power', text_screen(['01 POSTE COMMANDE  ON', '02 CELLULES       ON', '03 CAMERAS        ON', '04 VENTILATION    ON', '05 INFIRMERIE     OFF', '06 VAULT          OFF'], [G_] * 4 + [R_] * 2, bg=(4, 18, 8), title='ALIMENTATION SECTEURS')), emis_strength=1.7, rough=.2)
def feed_tex(w=640, h=360):
    a = np.random.default_rng(3).random((h, w)) * .55; im = TX.to_img(np.dstack([a * .8, a * .9, a]))
    from PIL import ImageDraw as _D
    d = _D.Draw(im); d.rectangle([w / 2 - 170, h / 2 - 40, w / 2 + 170, h / 2 + 40], fill=(0, 0, 0)); d.text((w / 2 - 150, h / 2 - 28), 'SELECTION CAMERA', font=TX.font(TX.ANTON, 46), fill=(235, 235, 235))
    return im
S_.material('Screen_K_feed', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_feed', feed_tex()), emis_strength=1.5, rough=.2)
S_.material('Blood', color=(.25, .01, .01, .85), rough=.15, alpha='BLEND')

# ================================================================= HELPERS
def grp(name, origin=(0, 0, 0), parent=None, **extras):
    S_.group(name, origin, parent)
    if extras: S_.groups[name]['extras'].update(extras)
    return name
def box(g, mat, B, c, s, R=I4, world=None, tile=1.0):
    S_.add(g, mat, box_geom(*s, tile=tile), C(B, T(*c), R), world)
def _W(B, p): return (np.asarray(B, float) @ np.r_[np.asarray(p, float), 1.0])[:3]
def cyl(g, mat, B, p0, p1, r, seg=12, caps=True, r1=None):
    if S_.mode() == 'stretch' and S_.K != 1:        # rebuild round in mapped space (no elliptic tubes)
        a, b = S_.stretchP(_W(B, p0)), S_.stretchP(_W(B, p1))
        with S_.raw(): return cyl(g, mat, I4, a, b, r, seg, caps, r1)
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; h = np.linalg.norm(d)
    if h < 1e-6: return
    if mat.startswith(('LED', 'Light')): seg = min(seg, 6)
    if r <= .02: seg = min(seg, 4)                 # optimisation : nombre de côtés selon le rayon
    elif r <= .04: seg = min(seg, 6)
    elif r <= .09: seg = min(seg, 8)
    elif r <= .16: seg = min(seg, 10)
    else: seg = min(seg, 14)
    S_.add(g, mat, cyl_geom(r, r if r1 is None else r1, h, seg, caps), C(B, T(*((p0 + p1) / 2)), align_y(d)))
TEXT_MATS = {'Sign_Zones', 'Sign_Exit', 'Screen_Map', 'Screen_CCTV', 'Screen_Console', 'Crate_Stencil', 'Cell_Numbers', 'Danger_Sign',
             'Panneau_Haute_Tension', 'World_Map', 'Paper', 'Biohazard_Black', 'Biohazard_Yellow', 'Tableau_Statut_Elec', 'Tableau_Frequences',
             'Cadran_Voltmetre', 'Laptop_Screen', 'Panel_Buttons', 'Panneau_Boutons_Elec', 'Breaker_Cabinet', 'Server_Rack', 'Zone09_Stencil',
             'Vault_Panel', 'Pegboard_Guns', 'Visor', 'Stencil_Wall', 'Banner_Quarantaine', 'Sign_Exit'}
GROW_MATS = {'Floor_Decal', 'Floor_Decal_Q'}
def quad(g, mat, B, c, w, h, rect=(0, 0, 1, 1), R=I4):
    M = C(B, T(*c), R)
    if S_.mode() == 'stretch' and (mat in TEXT_MATS or mat.startswith('Screen_K_')):
        with S_.move(M[:3, 3]): return S_.add(g, mat, plane_geom(w, h, rect), M)
    if S_.mode() == 'stretch' and mat in GROW_MATS:
        with S_.grow(M[:3, 3]): return S_.add(g, mat, plane_geom(w, h, rect), M)
    S_.add(g, mat, plane_geom(w, h, rect), M)
def sph(g, mat, B, c, r, su=12, sv=8):
    if mat.startswith(('LED', 'Light')): su, sv = min(su, 6), min(sv, 4)   # luminaires / voyants : forme simplifiée (l'éclairage ne change pas)
    if r < .045:                                                    # optimisation : rivets + voyants = octaèdre (8 triangles)
        if S_.mode() == 'stretch' and S_.K != 1:
            p = S_.stretchP(_W(B, c))
            with S_.raw(): return S_.add(g, mat, octa_geom(r), T(*p))
        return S_.add(g, mat, octa_geom(r), C(B, T(*c)))
    if r < .045: su, sv = min(su, 6), min(sv, 4)                    # voyants
    elif r < .16: su, sv = min(su, 8), min(sv, 5)                  # boules de jonction des tuyaux, petites sphères
    if S_.mode() == 'stretch' and S_.K != 1:
        p = S_.stretchP(_W(B, c))
        with S_.raw(): return S_.add(g, mat, sphere_geom(r, su, sv), T(*p))
    S_.add(g, mat, sphere_geom(r, su, sv), C(B, T(*c)))
def MV(a): S_._ctx(); S_.ctxs.append(('move', np.asarray(a, float)))
def POP(): S_.ctxs.pop()
def movable(anchor_fn):
    def deco(f):
        def w(*a, **k):
            with S_.move(anchor_fn(*a, **k)): return f(*a, **k)
        w.__name__ = f.__name__; return w
    return deco
A_B = lambda g, B, *a, **k: np.asarray(B, float)[:3, 3]                 # (g, B, ...)
A_F = lambda g, F, a, y, c=0, *r, **k: _W(F, (a, y, c))                  # (g, F, a, y, c)
A_NB = lambda name, parent, B, *a, **k: np.asarray(B, float)[:3, 3]      # (name, parent, B, ...)
A_NP = lambda name, parent, p, *a, **k: np.asarray(p, float)             # (name, parent, pos, ...)

BACK = frame((0, 0, -12), (1, 0, 0), (0, 1, 0), (0, 0, 1))
LEFT = frame((-15, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))
RIGHT = frame((15, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
FRONT = frame((0, 0, 12), (-1, 0, 0), (0, 1, 0), (0, 0, -1))
CEIL = frame((0, 16, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))

def wall_rect(g, mat, F, u0, u1, y0, y1, holes, thick=0.6, tile=4.0):
    xs = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]}); ys = sorted({y0, y1, *[h[2] for h in holes], *[h[3] for h in holes]})
    xs = [x for x in xs if u0 <= x <= u1]; ys = [y for y in ys if y0 <= y <= y1]
    for j in range(len(ys) - 1):
        run = None
        for i in range(len(xs) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            inside = any(h[0] <= cx <= h[1] and h[2] <= cy <= h[3] for h in holes)
            if not inside:
                run = [xs[i], xs[i + 1]] if run is None else [run[0], xs[i + 1]]
            if (inside or i == len(xs) - 2) and run is not None:
                box(g, mat, F, ((run[0] + run[1]) / 2, cy, -thick / 2), (run[1] - run[0], ys[j + 1] - ys[j], thick), world=tile); run = None

def railing(g, p0, p1, y, posts=True, h=1.1):
    if S_.mode() == 'stretch' and S_.K != 1:
        with S_.raw(): return railing(g, (p0[0] * S_.K, p0[1] * S_.K), (p1[0] * S_.K, p1[1] * S_.K), y, posts, h)
    p0 = np.array([p0[0], y, p0[1]]); p1 = np.array([p1[0], y, p1[1]]); L = np.linalg.norm(p1 - p0)
    n = max(1, int(math.ceil(L / 1.3)))
    up = np.array([0, h, 0]); mid = np.array([0, h * .5, 0])
    cyl(g, 'Yellow_Paint', I4, p0 + up, p1 + up, .028, 8)
    cyl(g, 'Yellow_Paint', I4, p0 + mid, p1 + mid, .02, 6)
    if posts:
        for i in range(n + 1):
            p = p0 + (p1 - p0) * i / n; cyl(g, 'Yellow_Paint', I4, p, p + up, .024, 8)
    d = (p1 - p0) / L; yaw = math.atan2(d[0], d[2])
    box(g, 'Yellow_Paint', I4, tuple((p0 + p1) / 2 + np.array([0, .06, 0])), (.012, .12, L), Ry(yaw))

def deck(g, x0, x1, z0, z1, y, lights=True):
    w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(g, 'Grating', I4, (cx, y - .02, cz), (w, .04, d), world=.5)
    for z in (z0 + .04, z1 - .04): box(g, 'Metal_Dark', I4, (cx, y - .16, z), (w, .28, .08))
    for x in (x0 + .04, x1 - .04): box(g, 'Metal_Dark', I4, (x, y - .16, cz), (.08, .28, d))
    if w > d:
        for x in np.arange(x0 + 1.2, x1 - .1, 1.2): box(g, 'Metal_Dark', I4, (x, y - .14, cz), (.06, .22, d - .1))
        if lights:
            for x in np.arange(x0 + 2.5, x1 - 1, 4.0): box(g, 'Light_Cool', I4, (x, y - .31, cz), (1.2, .04, .1))
    else:
        for z in np.arange(z0 + 1.2, z1 - .1, 1.2): box(g, 'Metal_Dark', I4, (cx, y - .14, z), (w - .1, .22, .06))
        if lights:
            for z in np.arange(z0 + 2.5, z1 - 1, 4.0): box(g, 'Light_Cool', I4, (cx, y - .31, z), (.1, .04, 1.2))

def stair(g, x0, x1, zb, zt, yb, yt):
    rise = yt - yb; run = zt - zb; n = int(math.ceil(abs(rise) / .21)); L = math.hypot(rise, run)
    sgn = 1 if run > 0 else -1; tread = abs(run) / n
    for i in range(n):
        z = zb + run * (i + .5) / n; y = yb + rise * (i + 1) / n
        box(g, 'Grating', I4, ((x0 + x1) / 2, y - .02, z), (x1 - x0 - .12, .04, tread + .04), world=.5)
        box(g, 'Metal_Dark', I4, ((x0 + x1) / 2, y - .05, z + sgn * tread / 2), (x1 - x0 - .12, .06, .03))
    ang = math.atan2(rise, abs(run))
    for x in (x0 + .03, x1 - .03):
        box(g, 'Yellow_Paint', I4, (x, (yb + yt) / 2 - .05, (zb + zt) / 2), (.06, .3, L + .25), Rx(ang) if sgn < 0 else Rx(-ang))
        k = 1.0
        a = np.array([x, yb + k, zb]); b = np.array([x, yt + k, zt]); cyl(g, 'Yellow_Paint', I4, a, b, .028, 8)
        cyl(g, 'Yellow_Paint', I4, a - [0, .5, 0], b - [0, .5, 0], .02, 6)
        for t in np.linspace(0, 1, max(2, int(L / 1.4) + 1)):
            p = a + (b - a) * t; cyl(g, 'Yellow_Paint', I4, p - [0, k, 0], p, .024, 8)

def post(g, x, z, y0, y1, s=.16):
    box(g, 'Metal_Dark', I4, (x, (y0 + y1) / 2, z), (s, y1 - y0, s))
    box(g, 'Metal_Dark', I4, (x, y0 + .02, z), (s + .14, .04, s + .14))

def pipe_run(g, mat, pts, r, flanges=3.0):
    if S_.mode() == 'stretch' and S_.K != 1:
        with S_.raw(): return pipe_run(g, mat, [S_.stretchP(p) for p in pts], r, flanges)
    if S_.mode() == 'move':
        a_ = S_._ctx()[1]; sh_ = np.array([(S_.K - 1) * a_[0], 0, (S_.K - 1) * a_[2]])
        with S_.raw(): return pipe_run(g, mat, [np.asarray(p, float) + sh_ for p in pts], r, flanges)
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        cyl(g, mat, I4, a, b, r, 14, caps=False)
        L = np.linalg.norm(b - a); d = (b - a) / L
        for t in np.arange(flanges / 2, L, flanges): cyl(g, mat, I4, a + d * (t - .04), a + d * (t + .04), r * 1.3, 14)
    for p in pts[1:-1]: sph(g, mat, I4, p, r * 1.02, 14, 8)
    for p in (pts[0], pts[-1]): sph(g, mat, I4, p, r, 12, 6)

@movable(A_F)
def wall_lamp(g, F, a, y, c=0, kind='warm'):
    box(g, 'Metal_Dark', F, (a, y, c + .05), (.22, .3, .1))
    S_.add(g, 'Light_Warm' if kind == 'warm' else 'Light_Red', cyl_geom(.07, .07, .16, 10), C(F, T(a, y, c + .16), Rx(pi / 2)))
    for k in range(3): box(g, 'Metal_Dark', F, (a - .07 + k * .07, y, c + .19), (.012, .24, .012))

@movable(A_F)
def red_beacon(g, F, a, y, c=0):
    box(g, 'Metal_Dark', F, (a, y, c + .04), (.18, .12, .08))
    sph(g, 'Light_Red', F, (a, y, c + .12), .07)

@movable(lambda g, F, k, a, y, w, h, c=0.04: _W(F, (a, y, c)))
def sign(g, F, k, a, y, w, h, c=0.04):
    box(g, 'Metal_Dark', F, (a, y, c), (w + .08, h + .08, .05))
    quad(g, 'Sign_Zones', F, (a, y, c + .03), w, h, sign_rect(k))
    for dx in (-w / 2 + .15, w / 2 - .15): sph(g, 'Chrome', F, (a + dx, y + h / 2 - .06, c + .035), .015, 6, 4)

@movable(A_B)
def crate(g, B, size=(1.0, .55, .6), stencil=True, lid=True):
    w, h, d = size
    box(g, 'Olive_Drab', B, (0, h / 2, 0), (w, h, d))
    if lid: box(g, 'Olive_Drab', B, (0, h - .06, 0), (w + .02, .05, d + .02))
    box(g, 'Olive_Drab', B, (0, .04, 0), (w + .02, .06, d + .02))
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(g, 'Metal_Dark', B, (sx * (w / 2 - .02), h / 2, sz * (d / 2 - .02)), (.07, h + .01, .07))
    for sx in (-1, 1): box(g, 'Metal_Dark', B, (sx * (w / 2 + .02), h * .62, 0), (.03, .05, min(.22, d * .5)))
    for sx in (-.3, .3): box(g, 'Chrome', B, (sx * w, h - .12, d / 2 + .012), (.06, .08, .02))
    if stencil and w > .5: quad(g, 'Crate_Stencil', B, (0, h * .45, d / 2 + .004), min(w * .6, .6), min(w * .3, .3))

@movable(A_B)
def chair(g, B):
    for k in range(5):
        a = k * 2 * pi / 5
        box(g, 'Plastic_Dark', B, (math.sin(a) * .2, .08, math.cos(a) * .2), (.05, .04, .4), Ry(a))
        sph(g, 'Rubber_Black', B, (math.sin(a) * .38, .04, math.cos(a) * .38), .035, 6, 4)
    cyl(g, 'Chrome', B, (0, .1, 0), (0, .45, 0), .03, 8)
    box(g, 'Leather', B, (0, .5, 0), (.5, .09, .5))
    box(g, 'Leather', B, (0, .9, -.24), (.46, .66, .08), Rx(-.12))
    for sx in (-1, 1):
        box(g, 'Plastic_Dark', B, (sx * .26, .66, -.02), (.04, .03, .3)); box(g, 'Plastic_Dark', B, (sx * .26, .58, -.1), (.03, .16, .03))

@movable(A_B)
def desk_lamp(g, B, light=False):
    cyl(g, 'Metal_Dark', B, (0, 0, 0), (0, .03, 0), .08, 12)
    cyl(g, 'Metal_Dark', B, (0, .03, 0), (.05, .35, -.05), .012, 6)
    cyl(g, 'Metal_Dark', B, (.05, .35, -.05), (.18, .42, .08), .012, 6)
    S_.add(g, 'Metal_Dark', cyl_geom(.09, .03, .14, 12, False), C(B, T(.2, .38, .1), Rx(.5), Rz(.3)))
    sph(g, 'Light_Warm', B, (.21, .33, .12), .035)

@movable(A_B)
def mug(g, B):
    S_.add(g, 'Plastic_Beige' if rng.random() < .5 else 'Metal_Dark', cyl_geom(.04, .04, .1, 10), C(B, T(0, .05, 0)))

@movable(A_B)
def crt(g, B, k, flat=False):
    if flat:
        box(g, 'Plastic_Dark', B, (0, .26, 0), (.52, .36, .04)); cyl(g, 'Plastic_Dark', B, (0, 0, -.03), (0, .1, -.03), .02, 6)
        box(g, 'Plastic_Dark', B, (0, .01, -.03), (.2, .02, .14))
        quad(g, 'Screen_Console', B, (0, .26, .021), .47, .31, ((k % 4) / 4, (k // 4) / 2, (k % 4) / 4 + .25, (k // 4) / 2 + .5))
    else:
        box(g, 'Plastic_Beige', B, (0, .2, -.05), (.44, .4, .32)); box(g, 'Plastic_Beige', B, (0, .19, -.28), (.32, .3, .2))
        box(g, 'Plastic_Dark', B, (0, .2, .115), (.4, .36, .02))
        quad(g, 'Screen_Console', B, (0, .21, .126), .32, .27, ((k % 4) / 4, (k // 4) / 2, (k % 4) / 4 + .25, (k // 4) / 2 + .5))

@movable(A_F)
def cctv_monitor(g, F, a, y, c, k, w=.68, h=.5):
    box(g, 'Plastic_Dark', F, (a, y, c + .07), (w, h, .14))
    gi = k % 16; u0 = (gi % 4) / 4; v0 = (gi // 4) / 4
    quad(g, 'Screen_CCTV', F, (a, y, c + .142), w - .06, h - .06, (u0, v0, u0 + .25, v0 + .25))

@movable(A_B)
def desk(g, B, w, d=.75, h=.76):
    box(g, 'Metal_Steel', B, (0, h - .02, 0), (w, .04, d))
    for sx in (-1, 1): box(g, 'Metal_Dark', B, (sx * (w / 2 - .25), (h - .04) / 2, 0), (.45, h - .04, d - .05))
    for sx in (-1, 1):
        for yy in (.2, .45): box(g, 'Chrome', B, (sx * (w / 2 - .25), yy, d / 2 - .015), (.12, .02, .02))

# ================================================================= HALL SHELL
print('shell...')
G = grp('Hall_Structure')
wall_rect(G, 'Wall_Plates', BACK, -15, 15, 0, 16, [(-1.6, 1.6, 0, 3.4), (-6, 6, 8.4, 12.2), (-8.2, -7.0, 8.4, 10.6)])
ROOM_U = (2, 10)
wall_rect(G, 'Wall_Plates', LEFT, -12, 12, 0, 16, [(2, 10, 0, 3.2), (2, 10, 4.2, 7.4), (2, 10, 8.4, 11.6), (-9.4, -5.2, 4.2, 7.5)])
wall_rect(G, 'Wall_Plates', RIGHT, -12, 12, 0, 16, [(-10, -2, 4.2, 7.4), (-10, -2, 8.4, 11.6), (-10.5, -6.5, 0, 3.2)])
wall_rect(G, 'Wall_Plates', FRONT, -15, 15, 0, 16, [(-2.2, 2.2, 0, 4.4)])
wall_rect(G, 'Wall_Dark', CEIL, -15, 15, -12, 12, [(-9.5, -4.5, -8, 8), (-2.5, 2.5, -8, 8), (4.5, 9.5, -8, 8)], thick=.5)
box(G, 'Floor_Concrete', I4, (0, -.1, 0), (30, .2, 24), world=4)
# skirting / base trims
for F, L, holes in ((BACK, 30, [(-1.6, 1.6)]), (FRONT, 30, [(-2.2, 2.2)]), (LEFT, 24, [(2, 10)]), (RIGHT, 24, [(-10.5, -6.5)])):
    edges = [-L / 2] + [v for h in sorted(holes) for v in h] + [L / 2]
    for a0, a1 in zip(edges[0::2], edges[1::2]):
        box(G, 'Metal_Dark', F, ((a0 + a1) / 2, .15, .03), (a1 - a0, .3, .06))
# wall columns (I-beams)
def column(g, F, a, y1=16):
    box(g, 'Metal_Dark', F, (a, y1 / 2, .2), (.12, y1, .4)); box(g, 'Metal_Dark', F, (a, y1 / 2, .42), (.38, y1, .05)); box(g, 'Metal_Dark', F, (a, y1 / 2, .03), (.38, y1, .05))
    for y in np.arange(1, y1, 2.5):
        for dx in (-.14, .14): sph(g, 'Rust', F, (a + dx, y, .45), .02, 6, 4)
for a in (-13.8, -9.4, 9.4, 13.8): column(G, BACK, a)
for a in (-10, -5, 5, 10): column(G, FRONT, a)
for a in (-9.6, 1.0, 11.2): column(G, LEFT, a, 11.6)
for a in (-11.2, -1.0, 9.6): column(G, RIGHT, a, 11.6)

# ---------------------------------------------------------------- ceiling: trusses, skylights
G = grp('Ceiling_Trusses')
for z in (-9, -4.5, 0, 4.5, 9):
    box(G, 'Metal_Dark', I4, (0, 15.75, z), (30, .25, .25)); box(G, 'Metal_Dark', I4, (0, 14.5, z), (30, .2, .2))
    xs = np.arange(-15, 15.01, 1.5)
    for i, x in enumerate(xs):
        box(G, 'Metal_Dark', I4, (x, 15.12, z), (.1, 1.15, .1))
        if i < len(xs) - 1:
            a = (x, 14.5, z) if i % 2 == 0 else (x, 15.75, z); b = (x + 1.5, 15.75, z) if i % 2 == 0 else (x + 1.5, 14.5, z)
            cyl(G, 'Metal_Dark', I4, a, b, .045, 6)
for x in (-12, -7, -3.5, 0, 3.5, 7, 12): box(G, 'Metal_Dark', I4, (x, 15.9, 0), (.18, .2, 24))
G = grp('Skylights')
for x0, x1 in ((-9.5, -4.5), (-2.5, 2.5), (4.5, 9.5)):
    quad(G, 'Skylight', I4, ((x0 + x1) / 2, 16.45, 0), x1 - x0, 16, R=Rx(pi / 2))
    for x in np.arange(x0, x1 + .01, 1.25): box(G, 'Metal_Dark', I4, (x, 16.3, 0), (.08, .12, 16))
    for z in np.arange(-8, 8.01, 1.6): box(G, 'Metal_Dark', I4, ((x0 + x1) / 2, 16.3, z), (x1 - x0, .12, .08))
# pendant lamps
G = grp('Pendant_Lamps')
PEND = [(-7, -4.5), (0, -4.5), (7, -4.5), (-7, 4.5), (0, 4.5), (7, 4.5)]
def pendant(x, z, light_name=None):
    with S_.move((x, 12.8, z)):
        cyl(G, 'Pipe_Black', I4, (x, 14.4, z), (x, 13.0, z), .012, 6)
        S_.add(G, 'Metal_Dark', cyl_geom(.5, .14, .38, 20, False), C(T(x, 12.82, z)))
        cyl(G, 'Metal_Dark', I4, (x, 13.0, z), (x, 13.12, z), .1, 10)
        sph(G, 'Light_Warm', I4, (x, 12.7, z), .13)
        if light_name: S_.light(light_name, 'spot', (x, 12.6, z), (1, .8, .55), 700, 60, (x, 0, z), .45, 1.0)
for i, (x, z) in enumerate(PEND): pendant(x, z, f'Spot_Pendant_{i + 1}')
for x, z in ((-10.5, 0), (-3.5, 0), (3.5, 0), (10.5, 0), (-10.5, -9), (10.5, -9), (-3.5, 9), (3.5, 9)): pendant(x, z)
for i, x in enumerate((-7, 0, 7)):
    S_.light(f'Spot_Skylight_{i + 1}', 'spot', (x, 15.6, 0), (.62, .76, 1), 520, 60, (x * .9, 0, 1.5), .6, 1.1)

# ---------------------------------------------------------------- pipes
G = grp('Pipes')
for y, r, m in ((14.6, .16, 'Pipe_Black'), (14.95, .1, 'Rust'), (13.6, .12, 'Pipe_Black')):
    pipe_run(G, m, [(-14.6, y, -11.7 + r), (14.6, y, -11.7 + r)], r)
    pipe_run(G, m, [(-14.7 + r, y - .9, -11.6), (-14.7 + r, y - .9, 11.6)], r)
    pipe_run(G, m, [(14.7 - r, y - .9, -11.6), (14.7 - r, y - .9, 11.6)], r)
for x in (-11.2, 11.2): pipe_run(G, 'Pipe_Black', [(x, 0, -11.75), (x, 14.6, -11.75)], .14)
pipe_run(G, 'Rust', [(-14.6, 0, 11.4), (-14.6, 15.2, 11.4)], .2)
pipe_run(G, 'Rust', [(14.6, 0, 11.4), (14.6, 15.2, 11.4)], .2)
# red pipes framing the vault (right wall)
with S_.move((15, 3.4, 4.5)):
    pipe_run(G, 'Pipe_Red', [(14.75, 0, .35), (14.75, 9.3, .35), (14.75, 9.3, 9.2), (14.75, 0, 9.2)], .18)
    pipe_run(G, 'Pipe_Red', [(14.55, 0, -.05), (14.55, 9.62, -.05), (14.55, 9.62, 10.5), (14.55, 13.6, 10.5)], .12)
    pipe_run(G, 'Pipe_Black', [(14.8, 8.6, 9.8), (14.8, 14, 9.8)], .1)
# conduits on left wall
pipe_run(G, 'Pipe_Black', [(-14.85, 0, -1.2), (-14.85, 12.5, -1.2)], .06, 2)
pipe_run(G, 'Pipe_Black', [(-14.85, 0, -1.45), (-14.85, 12.5, -1.45)], .05, 2)

# ================================================================= CATWALKS & STAIRS
print('catwalks...')
A, B_ = 4.2, 8.4
G = grp('Catwalks')
deck(G, -12, 12, -12, -9.6, B_)
for sx in (-1, 1):
    deck(G, *sorted((sx * 15, sx * 12)), -12, 0, B_)
    deck(G, *sorted((sx * 15, sx * 12)), -12, 0, A)
    deck(G, *sorted((sx * 12, sx * 10.8)), -4.7, -3.5, A, lights=False)
    for z in (-.25, -6.2 if sx > 0 else -8.6, -11.75):      # (gauche : poteau décalé, il bloquait l'entrée de la décontamination)
        post(G, sx * 12.15, z, 0, A - .3); post(G, sx * 12.15, z, A, B_ - .3)
    post(G, sx * 10.85, -3.6, 0, A - .3); post(G, sx * 10.85, -4.6, 0, A - .3)
    # railings
    railing(G, (sx * 12, -12), (sx * 12, -4.7), A); railing(G, (sx * 12, -3.5), (sx * 12, 0), A)
    if sx > 0: railing(G, (sx * 15, 0), (sx * 12, 0), A)
    railing(G, (sx * 10.8, -4.7), (sx * 10.8, -3.5), A)
    railing(G, (sx * 12, -9.6), (sx * 12, 0), B_); railing(G, (sx * 15, 0), (sx * 12, 0), B_)
    # stairs
    x0, x1 = sorted((sx * 12, sx * 10.8))
    stair(G, x0, x1, 1.0, -3.5, 0, A)
    stair(G, x0, x1, -4.7, -9.6, A, B_)
railing(G, (-10.8, -9.6), (10.8, -9.6), B_)
for x in (-6, -3, 0, 3, 6): cyl(G, 'Metal_Dark', I4, (x, B_ - .3, -9.66), (x, 14.4, -9.66), .03, 6)

# ================================================================= BACK WALL: map, monitors, cells, signs
print('back wall...')
G = grp('Ecran_Plan_Complexe', interactive='map')
with S_.move(_W(BACK, (0, 6.35, 0))):
    box(G, 'Metal_Dark', BACK, (0, 6.35, .12), (8.6, 3.5, .24))
    quad(G, 'Screen_Map', BACK, (0, 6.35, .245), 8.3, 3.3, (0, 0, 1, 1))
    for a in (-3, 0, 3): box(G, 'Light_Cool', BACK, (a, 8.0, .4), (1.6, .05, .12))
G = grp('Mur_Surveillance', interactive='cctv')
k = 0
for side in (-1, 1):
  with S_.move(_W(BACK, (side * 5.3 + side * 1.4, 6.38, 0))):
    box(G, 'Metal_Dark', BACK, (side * 5.3, 6.38, .05), (1.62, 3.2, .1))
    for r in range(4):
        for cc in range(2):
            cctv_monitor(G, BACK, side * 5.3 + (cc - .5) * .72, 7.55 - r * .78, .1, k + 1, .7, .72 * .72 + .2); k += 1
G = grp('Cellules_Facade')
box(G, 'Metal_Dark', BACK, (0, 4.25, .25), (14.2, .45, .5))
sign(G, BACK, 1, -3.6, 4.25, 2.9, .72, .52); sign(G, BACK, 2, 3.6, 4.25, 2.9, .72, .52)
for a in (-6.9, -.4, .4, 6.9): red_beacon(G, BACK, a, 4.65, .5)
for a in (-7.4, 7.4): wall_lamp(G, BACK, a, 2.6)
for a in (-1.78, 1.78): box(G, 'Hazard_Stripes', BACK, (a, 1.7, .06), (.32, 3.4, .12))
box(G, 'Hazard_Stripes', BACK, (0, 3.55, .06), (3.9, .3, .12))
sign(G, BACK, 0, 0, 12.85, 4.8, 1.2)
for a in (-6.5, 6.5): red_beacon(G, BACK, a, 12.6)

def cell_block(idx, u0, u1):
    g = grp(f'Bloc_Cellules_{idx}', zone=idx + 1)
    w = u1 - u0; cu = (u0 + u1) / 2; D = 7
    box(g, 'Floor_Concrete', BACK, (cu, -.05, -D / 2), (w, .1, D), world=4)
    box(g, 'Wall_Cell', BACK, (cu, 4.0, -D / 2), (w, .2, D), world=4)
    box(g, 'Wall_Cell', BACK, (cu, 2, -D - .1), (w, 4, .2), world=4)
    for a in (u0 - .1, u1 + .1): box(g, 'Wall_Cell', BACK, (a, 2, -D / 2), (.2, 4, D), world=4)
    # inner cells: bars partition + bunks
    for side in (-1, 1):
        x = cu + side * (w / 2 - 1.1)
        for zz in (-2.2, -5.2):
            box(g, 'Metal_Dark', BACK, (x, .45, zz), (.9, .06, 1.9)); box(g, 'Mattress_Blood' if rng.random() < .5 else 'Mattress', BACK, (x, .53, zz), (.8, .1, 1.8))
            box(g, 'Metal_Dark', BACK, (x, 1.45, zz), (.9, .06, 1.9)); box(g, 'Mattress', BACK, (x, 1.53, zz), (.8, .1, 1.8))
            for dx in (-.43, .43):
                for dz in (-.93, .93): box(g, 'Metal_Dark', BACK, (x + dx, .9, zz + dz), (.04, 1.8, .04))
        bx = cu + side * (w / 2 - 2.0)
        for zz in np.arange(-.9, -D + .2, -.16): cyl(g, 'Rust', BACK, (bx, 0, zz), (bx, 3.9, zz), .018, 6, False)
        box(g, 'Rust', BACK, (bx, 1.2, -D / 2 - .45), (.05, .05, D - .9))
        box(g, 'Rust', BACK, (bx, 3.6, -D / 2 - .45), (.05, .05, D - .9))
    box(g, 'Metal_Steel', BACK, (cu, .4, -D + .5), (1.0, .05, .6))
    for dx in (-.45, .45): box(g, 'Metal_Steel', BACK, (cu + dx, .2, -D + .5), (.04, .4, .5))
    box(g, 'Light_Red', BACK, (cu, 3.88, -D / 2), (.15, .04, D - 1))
    quad(g, 'Blood', BACK, (cu + .4, .006, -2.8), 1.2, .8, R=Rx(-pi / 2))
    S_.light(f'Point_Cellule_{idx}', 'point', C(BACK, T(cu, 3.3, -3.5))[:3, 3], (1, .1, .05), 35, 12)
    # gate (interactive)
    gg = grp(f'Grille_Cellule_{idx}', tuple(C(BACK, T(cu, 0, -.25))[:3, 3]), g, interactive='gate', locked=True)
    box(gg, 'Rust', BACK, (cu, 3.75, -.25), (w, .1, .08)); box(gg, 'Rust', BACK, (cu, .06, -.25), (w, .12, .08))
    for y in (1.2, 2.5): box(gg, 'Rust', BACK, (cu, y, -.25), (w, .06, .04))
    for a in np.arange(u0 + .08, u1, .14): cyl(gg, 'Rust', BACK, (a, .1, -.25), (a, 3.72, -.25), .02, 6, False)
    for a in (u0 + .03, u1 - .03, cu - .7, cu + .7): box(gg, 'Rust', BACK, (a, 1.9, -.25), (.08, 3.8, .1))
    box(gg, 'Metal_Dark', BACK, (cu + .58, 1.15, -.17), (.12, .22, .08)); sph(gg, 'Light_Red', BACK, (cu + .58, 1.24, -.12), .015, 6, 4)
def cell_corridor():
    g = grp('Zone_02_03_Couloir_Cellules', zone='2-3')
    ZA, ZB = -12.6, -13.6            # vestibule
    NC, CW, CD = 7, 2.6, 3.0         # cells per side, width (z), depth (x)
    ZE = ZB - NC * CW                # -31.8 : end of the aisle
    ZF = ZE - 3.0                    # back of cell 15
    AH = 3.6                         # ceiling height
    st = grp('Couloir_Structure', parent=g)
    box(st, 'Floor_Concrete', I4, (0, -.05, (-12.0 + ZF) / 2 - .1), (9.6, .1, -12.0 - ZF + .2), world=4)
    box(st, 'Wall_Dark', I4, (0, AH + .1, (ZA + ZF) / 2 - .1), (9.6, .2, ZA - ZF + .4), world=4)
    for sx in (-1, 1):
        box(st, 'Wall_Cell', I4, (sx * 4.6, AH / 2, (ZB + ZE) / 2), (.2, AH, ZB - ZE + .4), world=4)
        box(st, 'Wall_Cell', I4, (sx * 1.7, AH / 2, (ZA + ZB) / 2 + .15), (.2, AH, ZA - ZB + .3), world=4)
        box(st, 'Wall_Cell', I4, (sx * 1.7, AH / 2, (ZE + ZF) / 2), (.2, AH, ZE - ZF), world=4)
        box(st, 'Wall_Cell', I4, (sx * 3.1, AH / 2, ZB + .05), (2.9, AH, .1), world=4)
    box(st, 'Wall_Cell', I4, (0, AH / 2, ZF - .1), (3.6, AH, .2), world=4)
    for k in range(NC + 1):
        zk = ZB - k * CW
        for sx in (-1, 1):
            box(st, 'Wall_Plates', I4, (sx * 1.62, AH / 2, zk), (.55, AH, .6), world=4)
            if 0 < k < NC or k == NC: box(st, 'Wall_Cell', I4, (sx * 3.2, AH / 2, zk), (2.7, AH, .2), world=4)
        box(st, 'Metal_Dark', I4, (0, AH - .12, zk), (9.2, .24, .2))
    # ceiling lights, cables, pipes
    for z in (-15.0, -20.2, -25.4, -30.6):
        box(st, 'Metal_Dark', I4, (0, AH - .05, z), (.34, .06, 1.3)); box(st, 'Light_Cool', I4, (0, AH - .1, z), (.2, .04, 1.15))
    pipe_run(st, 'Rust', [(-1.1, AH - .25, ZA), (-1.1, AH - .25, ZE)], .08, 2.6)
    pipe_run(st, 'Pipe_Black', [(1.15, AH - .2, ZA), (1.15, AH - .2, ZE)], .05, 2.6)
    for z in np.arange(ZB, ZE, -CW):
        a = np.array([.6, AH - .05, z]); b = np.array([.6, AH - .05, z - CW]); m = (a + b) / 2 - [0, .3, 0]
        cyl(st, 'Rubber_Black', I4, a, m, .015, 4, False); cyl(st, 'Rubber_Black', I4, m, b, .015, 4, False)
    S_.light('Point_Couloir_Cellules_1', 'point', (0, 3.1, -16.5), (.8, .88, 1), 26, 16)
    S_.light('Point_Couloir_Cellules_2', 'point', (0, 3.1, -25.5), (.8, .88, 1), 22, 16)
    S_.light('Point_Couloir_Cellules_Fond', 'point', (0, 2.9, -31.0), (1, .1, .05), 30, 14)
    for z in (-31.4,): red_beacon(st, frame((1.36, 0, z), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), 0, 3.0)
    # blood on aisle floor
    for (x, z, s, r) in ((.3, -15.2, 1.4, .4), (-.5, -19.0, .9, 1.3), (.2, -23.5, 2.0, 2.2), (-.3, -27.8, 1.1, .2), (.4, -30.4, 1.6, 1.0)):
        quad(st, 'Blood_Decal', C(T(x, .01, z), Rx(-pi / 2), Rz(r)), (0, 0, 0), s, s * .7)

    def bars(gg, B, w, h=AH - .25, door=False):
        if S_.mode() == 'stretch' and S_.K != 1:
            B2 = np.array(B, float).copy(); B2[:3, 3] = S_.stretchP(B2[:3, 3])
            with S_.raw(): return bars(gg, B2, w * S_.K, h, door)
        box(gg, 'Metal_Dark', B, (w / 2, h - .04, 0), (w, .08, .07)); box(gg, 'Metal_Dark', B, (w / 2, .05, 0), (w, .1, .07))
        for y in (h * .35, h * .7): box(gg, 'Metal_Dark', B, (w / 2, y, 0), (w, .06, .035))
        n = max(2, int(w / .12))
        for i in range(n + 1):
            x = .03 + (w - .06) * i / n; cyl(gg, 'Metal_Dark', B, (x, .1, 0), (x, h - .08, 0), .016, 6, False)
        if door:
            for x in (.03, w - .03): box(gg, 'Metal_Dark', B, (x, h / 2, 0), (.06, h, .07))
            box(gg, 'Metal_Steel', B, (w - .1, 1.1, .06), (.14, .24, .08)); sph(gg, 'Light_Red', B, (w - .1, 1.2, .105), .012, 6, 4)
            for y in (.3, h - .3): cyl(gg, 'Metal_Dark', B, (0, y - .12, 0), (0, y + .12, 0), .035, 8)

    def interior(cg, F, idx):
        # F: origin at cell front centre, n -> aisle, u along aisle, c<0 into cell
        bb = C(F, T(.62, 0, -2.0))
        mat = 'Mattress_Blood' if idx % 3 == 1 else 'Mattress'
        with S_.move(_W(F, (1.2, 0, -3.0))):          # bunk kept in the back corner
          for y in (.42, 1.42):
            box(cg, 'Metal_Dark', bb, (0, y, 0), (.88, .05, 1.92)); box(cg, mat if y < 1 else 'Mattress', bb, (0, y + .08, 0), (.8, .1, 1.84))
            box(cg, 'Mattress', bb, (0, y + .17, -.75), (.55, .08, .3))
          for dx in (-.43, .43):
            for dz in (-.95, .95): box(cg, 'Metal_Dark', bb, (dx, .82, dz), (.04, 1.64, .04))
        if idx == 4:   # C-05: guard desk (reference image 2)
          with S_.move(_W(F, (-.45, 0, -3.0))):
            desk(cg, C(F, T(-.45, 0, -2.45), Ry(0)), 1.4, .7)
            desk_lamp(cg, C(F, T(-.85, .76, -2.6), Ry(.8)))
            for k in range(4): quad(cg, 'Paper', C(F, T(-.6 + k * .18, .77, -2.35), Rx(-pi / 2), Rz(rng.random() - .5)), (0, 0, 0), .21, .29)
            box(cg, 'Plastic_Dark', C(F, T(-.15, .8, -2.65)), (0, 0, 0), (.2, .06, .14)); sph(cg, 'LED_Green', C(F, T(-.15, .8, -2.65)), (.06, .035, .072), .008, 6, 4)
            for k in range(3): quad(cg, 'Paper', C(F, T(-.75 + k * .42, 1.75, -2.98)), (0, 0, 0), .34, .46)
            quad(cg, 'World_Map', C(F, T(-.3, 2.35, -2.98)), (0, 0, 0), .9, .45)
            chair(cg, C(F, T(-.45, 0, -1.7)))
        else:
            tb = C(F, T(-.7, 0, -2.72))
            with S_.move(_W(F, (-1.2, 0, -3.0))):
                box(cg, 'Metal_Steel', tb, (0, .2, 0), (.42, .4, .36)); S_.add(cg, 'Metal_Steel', cyl_geom(.19, .15, .12, 14), C(tb, T(0, .46, .02)))
            if idx % 2 == 0:
              with S_.move(_W(F, (-1.2, 0, -1.4))):
                box(cg, 'Metal_Steel', C(F, T(-.75, 0, -1.4)), (0, .72, 0), (.5, .04, .6))
                for dz in (-.25, .25): box(cg, 'Metal_Dark', C(F, T(-.75, 0, -1.4)), (0, .36, dz), (.45, .72, .04))
                if idx % 4 == 0: quad(cg, 'Paper', C(F, T(-.75, .745, -1.4), Rx(-pi / 2), Rz(.4)), (0, 0, 0), .21, .3)
        if idx % 2 == 1: quad(cg, 'Blood_Decal', C(F, T(-.2, .012, -1.3), Rx(-pi / 2), Rz(idx)), (0, 0, 0), 1.0, .8)
        if idx % 3 == 0: quad(cg, 'Blood_Decal', C(F, T(.2, 1.4, -2.98)), (0, 0, 0), 1.2, 1.0)

    cells = []
    for side, sx in (('G', -1), ('D', 1)):
        for i in range(NC):
            num = i + 1 if sx < 0 else NC + i + 1
            zs = ZB - i * CW
            cg = grp(f'Cellule_C{num:02d}', parent=g, cell=num, bloc=1 if sx < 0 else 2)
            xf = sx * 1.45
            phi = pi / 2   # panel runs toward -z
            # fixed bars after the door
            bars(cg, C(T(xf, 0, zs - 1.28), Ry(phi)), (zs - 1.28) - (zs - CW + .3))
            dg = grp(f'Cellule_C{num:02d}_Porte', (xf, 0, zs - .3), cg, interactive='cell_door', swing=(-1.45 if sx < 0 else 1.45), locked=True, cell=num)
            bars(dg, C(T(xf, 0, zs - .3), Ry(phi)), .96, door=True)
            dcol = grp(f'Cellule_C{num:02d}_Porte_Col-colonly', (xf, 0, zs - .3), dg, collider=True)
            box(dcol, 'Collider', C(T(xf, 0, zs - .3), Ry(phi)), (.48, 1.6, 0), (.96, 3.2, .1))
            F = frame((sx * 1.5, 0, zs - CW / 2), (0, 0, sx), (0, 1, 0), (-sx, 0, 0))
            interior(cg, F, num - 1)
            # number stencil + lamp on the pillar (aisle face)
            PF = frame((sx * 1.34, 0, zs - CW / 2 + 1.3), (0, 0, sx), (0, 1, 0), (-sx, 0, 0))
            k = num - 1
            quad(cg, 'Cell_Numbers', PF, (0, 2.35, .01), .5, .28, ((k % 4) / 4, (k // 4) / 4, (k % 4) / 4 + .25, (k // 4) / 4 + .25))
            if i % 2 == 1: wall_lamp(cg, PF, 0, 2.95, 0)
            cells.append(cg)
    # cell 15 at the end of the aisle
    cg = grp('Cellule_C15', parent=g, cell=15, bloc='isolement')
    bars(cg, C(T(-1.35, 0, ZE)), .85); bars(cg, C(T(.45, 0, ZE)), .9)
    box(cg, 'Metal_Dark', I4, (0, AH - .2, ZE), (2.8, .12, .1))
    dg = grp('Cellule_C15_Porte', (-.5, 0, ZE), cg, interactive='cell_door', swing=-1.45, locked=True, cell=15)
    bars(dg, C(T(-.5, 0, ZE)), .95, door=True)
    dcol = grp('Cellule_C15_Porte_Col-colonly', (-.5, 0, ZE), dg, collider=True)
    box(dcol, 'Collider', I4, (-.02, 1.6, ZE), (.96, 3.2, .1))
    F15 = frame((0, 0, ZE), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    interior(cg, C(F15, T(0, 0, 0)), 14)
    quad(cg, 'Cell_Numbers', frame((0, 0, ZE + .08), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, AH - .45, 0), .5, .28, (.5, .75, .75, 1.0))
    # entrance gate (double barred door) in the hall back wall
    for side, hx, sw in (('G', -1.55, 1.45), ('D', 1.55, -1.45)):
        dg = grp(f'Couloir_Porte_Entree_{side}', (hx, 0, -12.3), g, interactive='cell_door', swing=sw, locked=True)
        bars(dg, C(T(hx, 0, -12.3), Ry(0 if hx < 0 else pi)), 1.53, 3.3, door=True)
        dcol = grp(f'Couloir_Porte_Entree_{side}_Col-colonly', (hx, 0, -12.3), dg, collider=True)
        box(dcol, 'Collider', C(T(hx, 0, -12.3), Ry(0 if hx < 0 else pi)), (.76, 1.6, 0), (1.53, 3.2, .1))
    # collisions (static)
    def col(name, c, s):
        cc = grp(name + '-colonly', parent=g, collider=True); box(cc, 'Collider', I4, c, s)
    col('Cellules_Col_Sol', (0, -.1, (ZA + ZF) / 2), (9.4, .2, ZA - ZF))
    for sx in (-1, 1):
        col(f'Cellules_Col_Mur_{"G" if sx < 0 else "D"}', (sx * 4.6, 1.8, (ZB + ZE) / 2), (.2, 3.6, ZB - ZE))
        for k in range(NC + 1): col(f'Cellules_Col_Pilier_{"G" if sx < 0 else "D"}{k}', (sx * 2.5, 1.8, ZB - k * CW), (2.6, 3.6, .3))
        for i in range(NC): col(f'Cellules_Col_Barreaux_{"G" if sx < 0 else "D"}{i + 1}', (sx * 1.45, 1.8, ZB - i * CW - 1.79), (.1, 3.6, 1.02))
    col('Cellules_Col_Fond', (0, 1.8, ZF - .1), (3.6, 3.6, .2))
    for nm, p in (('Spawn_Cellules_Entree', (0, 0, -13.2)), ('Spawn_Cellules_Milieu', (0, 0, -22.0)), ('Spawn_Cellules_Fond', (0, 0, -30.8))):
        grp(nm, p, g, spawn=True)

cell_corridor()



# ================================================================= DOORS (shared builder)
# Every walk-through door of the scene is built here: steel frame (jambs, lintel, threshold,
# architrave on both faces) + a leaf group whose ORIGIN IS THE HINGE AXIS (so rotation.y opens it).
# extras.swing = signed angle (rad) that opens the door toward the requested side.
DOOR_TXT = {}
def door_txt(text):
    if text not in DOOR_TXT:
        nm = f'Porte_Txt_{len(DOOR_TXT) + 1:02d}'
        S_.material(nm, tex=tex(nm.lower(), TX.stencil_text(text, color=(225, 215, 185)), 'PNG'), rough=.85, alpha='BLEND')
        TEXT_MATS.add(nm); DOOR_TXT[text] = nm
    return DOOR_TXT[text]

def _swing_sign(F, u_h, uc, open_c, ang):
    """sign of the y-rotation that moves the leaf toward local c*open_c."""
    d = F[:3, :3] @ np.array([uc - u_h, 0, 0.0]); o = F[:3, :3] @ np.array([0, 0, float(open_c)])
    return ang if (Ry(ang)[:3, :3] @ d) @ o > 0 else -ang

def door_frame(g, F, u0, u1, y0, h, c0, c1, jw=.1, mat='Metal_Dark', trim=True, hazard=True):
    """frame filling a wall opening u0..u1 x y0..y0+h, depth from c0 (hall face) to c1 (room face)."""
    D = abs(c1 - c0); cm = (c0 + c1) / 2; uc = (u0 + u1) / 2; w = u1 - u0
    for s_, a in ((-1, u0 - jw / 2), (1, u1 + jw / 2)):
        box(g, mat, F, (a, y0 + (h + jw) / 2, cm), (jw, h + jw, D + .02))
        box(g, 'Rubber_Black', F, (a - s_ * (jw / 2 + .006), y0 + h / 2, cm), (.012, h, .05))          # seal
    box(g, mat, F, (uc, y0 + h + jw / 2, cm), (w + 2 * jw, jw, D + .02))
    box(g, 'Metal_Steel', F, (uc, y0 + .012, cm), (w, .024, D + .02))                                  # threshold
    box(g, 'Rubber_Black', F, (uc, y0 + h - .006, cm), (w, .012, .05))
    if hazard: quad(g, 'Hazard_Stripes', C(F, T(uc, y0 + .026, c0 - .06), Rx(-pi / 2)), (0, 0, 0), w, .1, (0, 0, w / .6, 1))
    if trim:
        for cf, R in ((c0 + .015, I4), (c1 - .015, Ry(pi))):
            for a in (u0 - jw - .06, u1 + jw + .06): box(g, mat, F, (a, y0 + (h + jw + .12) / 2, cf), (.12, h + jw + .12, .03))
            box(g, mat, F, (uc, y0 + h + jw + .06, cf), (w + 2 * jw + .24, .12, .03))
            for a in (u0 - jw - .06, u1 + jw + .06):
                for y in (y0 + .3, y0 + h / 2, y0 + h - .2): sph(g, 'Chrome', F, (a, y, cf + (.018 if cf > cm else -.018)), .012, 6, 4)

def door_leaf(g, F, u_h, uc, y0, w, h, c, t=.06, kind='steel', mat='Door_Grey', window=True, label=None, closer=True, kick=True):
    """leaf geometry (in frame F) for a leaf centred on uc, hinge edge at u_h. Faces: +c = hall side."""
    sd = 1 if uc > u_h else -1                     # leaf extends from hinge toward +u (sd=1) or -u
    uf = uc + sd * w / 2                           # free (latch) edge
    if kind == 'blast':
        t = max(t, .16)
        box(g, mat, F, (uc, y0 + h / 2, c), (w, h, t))
        for fc in (1, -1):
            cf = c + fc * t / 2; R = I4 if fc > 0 else Ry(pi)
            for y in np.linspace(y0 + .35, y0 + h - .35, 5): box(g, 'Metal_Dark', F, (uc, y, cf + fc * .02), (w - .1, .08, .04))
            for y in np.linspace(y0 + .35, y0 + h - .35, 5):
                for a in np.linspace(uc - w / 2 + .1, uc + w / 2 - .1, 6): sph(g, 'Chrome', F, (a, y, cf + fc * .045), .016, 6, 4)
            box(g, 'Metal_Dark', F, (uc, y0 + h / 2, cf + fc * .02), (.08, h - .2, .04))
            # porthole
            Mw = C(F, T(uc, y0 + h * .72, cf + fc * .01), Rx(pi / 2))
            S_.add(g, 'Metal_Dark', cyl_geom(.2, .2, .05, 24, True, 1), Mw)
            S_.add(g, 'Chrome', torus_geom(.18, .025, 24, 6), C(F, T(uc, y0 + h * .72, cf + fc * .04)))
            S_.add(g, 'Glass', cyl_geom(.155, .155, .06, 24, True, 1), Mw)
            for k in range(8):
                a_ = k * pi / 4; sph(g, 'Chrome', F, (uc + .24 * math.cos(a_), y0 + h * .72 + .24 * math.sin(a_), cf + fc * .035), .014, 6, 4)
            # push bar
            cyl(g, 'Chrome', F, (uc - w * .35, y0 + 1.05, cf + fc * .11), (uc + w * .35, y0 + 1.05, cf + fc * .11), .022, 10)
            for a in (uc - w * .35, uc + w * .35): box(g, 'Metal_Steel', F, (a, y0 + 1.05, cf + fc * .06), (.05, .07, .1))
            quad(g, 'Hazard_Stripes', F, (uc, y0 + .22, cf + fc * .005), w - .06, .3, (0, 0, w / .6, 1), R)
        # locking bolts on the free edge
        for y in (y0 + .4, y0 + h / 2, y0 + h - .4):
            box(g, 'Metal_Steel', F, (uf - sd * .04, y, c), (.1, .18, t + .04))
        for y in (y0 + .35, y0 + h - .35):
            box(g, 'Metal_Steel', F, (u_h + sd * .02, y, c), (.08, .3, t + .08))           # heavy hinge
            cyl(g, 'Chrome', F, (u_h, y - .17, c), (u_h, y + .17, c), .05, 12)
        return
    # ---- standard steel / service door, built as a frame around the vision window
    wy0, wy1 = y0 + h * .56, y0 + h * .84; ww = min(.34, w * .32)
    if window:
        box(g, mat, F, (uc, (y0 + wy0) / 2, c), (w, wy0 - y0, t))
        box(g, mat, F, (uc, (wy1 + y0 + h) / 2, c), (w, y0 + h - wy1, t))
        sw = (w - ww) / 2
        for a in (uc - ww / 2 - sw / 2, uc + ww / 2 + sw / 2): box(g, mat, F, (a, (wy0 + wy1) / 2, c), (sw, wy1 - wy0, t))
        box(g, 'Glass', F, (uc, (wy0 + wy1) / 2, c), (ww, wy1 - wy0, .012))
        for k in range(1, 6): box(g, 'Metal_Dark', F, (uc, wy0 + (wy1 - wy0) * k / 6, c), (ww, .004, .014))    # wire glass
        for k in (1, 2): box(g, 'Metal_Dark', F, (uc - ww / 2 + ww * k / 3, (wy0 + wy1) / 2, c), (.004, wy1 - wy0, .014))
    else:
        box(g, mat, F, (uc, y0 + h / 2, c), (w, h, t))
    for fc in (1, -1):
        cf = c + fc * t / 2; R = I4 if fc > 0 else Ry(pi)
        if window:                                                       # window bezel
            for a in (uc - ww / 2 - .025, uc + ww / 2 + .025): box(g, 'Metal_Dark', F, (a, (wy0 + wy1) / 2, cf + fc * .008), (.05, wy1 - wy0 + .1, .016))
            for y in (wy0 - .025, wy1 + .025): box(g, 'Metal_Dark', F, (uc, y, cf + fc * .008), (ww, .05, .016))
        # pressed panels (raised borders)
        py0, py1 = y0 + .32, (wy0 - .14) if window else y0 + h * .48
        for y in (py0, py1): box(g, mat, F, (uc, y, cf + fc * .006), (w - .2, .035, .012))
        for a in (uc - w / 2 + .1, uc + w / 2 - .1): box(g, mat, F, (a, (py0 + py1) / 2, cf + fc * .006), (.035, py1 - py0, .012))
        if not window:
            for y in (y0 + h * .55, y0 + h - .14): box(g, mat, F, (uc, y, cf + fc * .006), (w - .2, .035, .012))
            for a in (uc - w / 2 + .1, uc + w / 2 - .1): box(g, mat, F, (a, y0 + h * .55 + (h * .45 - .14) / 2, cf + fc * .006), (.035, h * .45 - .14, .012))
        if kick: box(g, 'Metal_Steel', F, (uc, y0 + .13, cf + fc * .004), (w - .04, .24, .008))
        # lever handle + rose + key cylinder
        hu = uf - sd * .1
        cyl(g, 'Chrome', F, (hu, y0 + 1.05, cf), (hu, y0 + 1.05, cf + fc * .03), .032, 12)
        cyl(g, 'Chrome', F, (hu, y0 + 1.05, cf + fc * .055), (hu - sd * .15, y0 + 1.05, cf + fc * .055), .012, 8)
        cyl(g, 'Chrome', F, (hu, y0 + 1.05, cf + fc * .03), (hu, y0 + 1.05, cf + fc * .06), .012, 8)
        cyl(g, 'Brass', F, (hu, y0 + .92, cf), (hu, y0 + .92, cf + fc * .012), .016, 10)
        if fc > 0 and label:
            quad(g, door_txt(label), F, (uc, y0 + h * .46, cf + .009), min(w * .8, .7), min(w * .4, .35))
    # hinges (3)
    for y in (y0 + .25, y0 + h / 2 + .1, y0 + h - .25):
        cyl(g, 'Chrome', F, (u_h, y - .07, c), (u_h, y + .07, c), .022, 10)
        box(g, 'Metal_Steel', F, (u_h + sd * .03, y, c), (.06, .14, t + .008))
    # door closer (room side, top, hinge side)
    if closer:
        cr = c - t / 2 - .035
        box(g, 'Metal_Dark', F, (u_h + sd * .3, y0 + h - .1, cr), (.32, .07, .06))
        box(g, 'Metal_Steel', F, (u_h + sd * .3, y0 + h - .1, cr - .045), (.28, .02, .03))

def door_unit(name, parent, F, u0, u1, y0, h, c0, c1, hinge='L', open_to='in', kind='steel', mat='Door_Grey',
              window=True, label=None, keypad=True, frame=True, leaf_c=None, t=None, pre_open=0.0, swing_ang=1.55, closer=True, **extras):
    """complete single-leaf door in wall frame F. opening u0..u1, y0..y0+h, wall depth c0 (hall) -> c1 (room).
    open_to='in' opens toward the room (c1 side), 'out' toward the hall. Returns the leaf group name."""
    w = u1 - u0; uc = (u0 + u1) / 2; t = t or (.2 if kind == 'blast' else .06)
    if frame: door_frame(parent if isinstance(parent, str) else parent, F, u0, u1, y0, h, c0, c1)
    sg = np.sign(c0 - c1)                                   # +1 if the hall face has the larger c
    if leaf_c is None: leaf_c = (c1 + sg * (t / 2 + .03)) if open_to == 'in' else (c0 - sg * (t / 2 + .03))
    u_h = u0 if hinge == 'L' else u1
    oc = np.sign(c1 - c0) if open_to == 'in' else np.sign(c0 - c1)
    sw = _swing_sign(F, u_h, uc, oc, swing_ang)
    piv = _W(F, (u_h, y0, leaf_c + oc * t / 2))          # charnière sur l'arête de la face d'ouverture (le vantail ne rentre pas dans le cadre)
    st = 'open' if pre_open else 'closed'
    ex = dict(interactive='door', mode='swing', axis='y', swing=round(float(sw), 3), state=st); ex.update(extras)
    lg = grp(name, tuple(piv), parent, **ex)
    Fl = F if not pre_open else C(T(*piv), Ry(sw * pre_open), T(*(-piv)), F)
    door_leaf(lg, Fl, u_h, uc, y0 + .005, w - .02, h - .045, leaf_c, t, kind, mat, window, label, closer)
    if keypad:
        ku = (u1 + .32) if hinge == 'L' else (u0 - .32)
        cf = c0 + (.02 if c0 > c1 else -.02)
        kp = grp(name + '_Clavier', tuple(_W(F, (ku, y0 + 1.3, cf))), parent, interactive='keypad', door=name)
        box(kp, 'Metal_Dark', F, (ku, y0 + 1.3, cf), (.16, .24, .04))
        box(kp, 'Plastic_Dark', F, (ku, y0 + 1.27, cf + .021), (.12, .14, .006))
        for i in range(3):
            for j in range(4): box(kp, 'Metal_Steel', F, (ku - .035 + i * .035, y0 + 1.215 + j * .033, cf + .026), (.026, .024, .008))
        sph(kp, 'LED_Red' if extras.get('locked', True) else 'LED_Green', F, (ku, y0 + 1.395, cf + .022), .012, 6, 4)
    return lg

DOOR_LABELS = {'Zone_07_Salle_Radio': 'RADIO', 'Zone_04_Poste_Commande_2': 'POSTE 2', 'Zone_05_Armurerie': 'ARMURERIE', 'Zone_06_Local_Electrique': 'DANGER 400V'}

# ================================================================= SIDE ROOMS
print('rooms...')
def room(F, name, zone, u0, u1, y0, y1, depth, facade='window', sign_k=None, light=None, facade_u=None):
    g = grp(name, zone=zone)
    w = u1 - u0; cu = (u0 + u1) / 2; H = y1 - y0 + .6
    box(g, 'Floor_Concrete', F, (cu, y0 - .05, -depth / 2), (w + .4, .1, depth), world=4)
    box(g, 'Wall_Dark', F, (cu, y0 + H + .1, -depth / 2), (w + .4, .2, depth), world=4)
    box(g, 'Wall_Dark', F, (cu, y0 + H / 2, -depth - .1), (w + .4, H, .2), world=4)
    for a in (u0 - .1, u1 + .1): box(g, 'Wall_Dark', F, (a, y0 + H / 2, -depth / 2), (.2, H, depth), world=4)
    for a in np.linspace(u0 + 1.5, u1 - 1.5, 2): box(g, 'Light_Cool', F, (a, y0 + H - .04, -depth / 2), (1.3, .05, .16))
    if light: S_.light(f'Point_{name}', 'point', C(F, T(cu, y0 + H - .5, -depth / 2))[:3, 3], light[0], light[1] * 1.8, 22)
    if facade_u: u0, u1 = facade_u; w = u1 - u0; cu = (u0 + u1) / 2
    fr = grp(name + '_Facade', parent=g)
    if facade == 'window':
        box(fr, 'Wall_Plates', F, (cu - .7, y0 + .5, -.3), (w - 1.4, 1.0, .6), world=4)
        box(fr, 'Metal_Dark', F, (cu - .7, y0 + 1.03, -.05), (w - 1.4, .06, .14))
        box(fr, 'Metal_Dark', F, (cu - .7, y1 - .04, -.05), (w - 1.4, .08, .14))
        for a in np.linspace(u0, u1 - 1.4, 5): box(fr, 'Metal_Dark', F, (a, (y0 + 1 + y1) / 2, -.05), (.08, y1 - y0 - 1, .12))
        quad(fr, 'Glass', F, (cu - .7, (y0 + 1 + y1) / 2, -.06), w - 1.4, y1 - y0 - 1)
        box(fr, 'Wall_Plates', F, (u1 - .7, (y0 + 2.3 + y1) / 2, -.3), (1.4, y1 - y0 - 2.3, .6), world=4)     # transom
        door_unit(name + '_Porte', g, F, u1 - 1.3, u1 - .1, y0, 2.2, 0.0, -.6, hinge='L', open_to='out', label=DOOR_LABELS.get(name), locked=True)
    if sign_k is not None: sign(g, F, sign_k, cu, y1 + .38, 2.6, .58)
    for a in (u0 - .35, u1 + .5): wall_lamp(g, F, a, y1 - .3)
    red_beacon(g, F, u0 - .35, y1 + .35)
    return g

def interior_infirmary(F, g, u0, u1, depth):
    cu = (u0 + u1) / 2
    fr = grp('Infirmerie_Vitrage', parent=g)
    for a in np.arange(u0, u1 - 1.4 + .01, 1.65):
        box(fr, 'Metal_Steel', F, (a, 1.6, -.05), (.07, 3.2, .1))
    box(fr, 'Metal_Steel', F, (cu, 3.17, -.05), (u1 - u0, .07, .1)); box(fr, 'Metal_Steel', F, (cu, .03, -.05), (u1 - u0, .06, .1))
    quad(fr, 'Glass', F, (cu - .7, 1.6, -.06), u1 - u0 - 1.4, 3.1)
    quad(fr, 'Biohazard_Black', F, (cu - 1.3, 1.9, -.05), 1.1, 1.1)
    quad(fr, 'Strip_Curtain', F, (u1 - .7, 1.55, -.08), 1.4, 3.1)
    quad(fr, 'Strip_Curtain', F, (u1 - .7, 1.55, -.12), 1.4, 3.1)
    # bed
    B = C(F, T(cu - .4, 0, -3.4), Ry(pi / 2))
    with S_.move(_W(F, (cu, 0, -3.0))):
        box(g, 'Metal_Steel', B, (0, .55, 0), (1.0, .08, 2.0)); box(g, 'Mattress_Blood', B, (0, .66, 0), (.9, .14, 1.9)); box(g, 'Mattress', B, (0, .76, -.75), (.6, .1, .35))
        for dx in (-.45, .45):
            for dz in (-.95, .95): cyl(g, 'Chrome', B, (dx, 0, dz), (dx, .55, dz), .02, 6)
        box(g, 'Chrome', B, (0, .9, -1.0), (1.0, .7, .04))
        cyl(g, 'Chrome', F, (cu + .9, 0, -2.2), (cu + .9, 1.9, -2.2), .015, 6); box(g, 'Glass', F, (cu + .9, 1.75, -2.2), (.12, .2, .05))
    quad(g, 'Blood', F, (cu - .2, .006, -2.2), 1.0, .7, R=Rx(-pi / 2))
    # cabinets
    for i in range(3):
        a = u0 + .7 + i * .9
        with S_.move(_W(F, (a, 0, -depth))):
            box(g, 'Metal_Steel', F, (a, 1.0, -depth + .3), (.85, 2.0, .5)); quad(g, 'Glass', F, (a, 1.3, -depth + .56), .7, 1.0)
            for y in (.95, 1.35, 1.75): box(g, 'Plastic_Beige', F, (a, y, -depth + .3), (.7, .02, .4))
    quad(g, 'Biohazard_Black', F, (cu + 1.4, 2.0, -depth + .02), 1.3, 1.3)
    # hazmat suits
    for i, a in enumerate((u0 + .55, u0 + 1.25)):
        B = C(F, T(a, 0, -.9), Ry(.2 * (i - .5)))
        with S_.move(_W(F, (a, 0, -.9))):
            for dx in (-.11, .11): cyl(g, 'Hazmat_Yellow', B, (dx, 0, 0), (dx, .85, 0), .09, 10)
            cyl(g, 'Hazmat_Yellow', B, (0, .8, 0), (0, 1.5, 0), .2, 12); sph(g, 'Hazmat_Yellow', B, (0, 1.5, 0), .2)
            sph(g, 'Hazmat_Yellow', B, (0, 1.75, 0), .15); quad(g, 'Visor', B, (0, 1.76, .14), .16, .1)
            for dx in (-.26, .26): cyl(g, 'Hazmat_Yellow', B, (dx, 1.5, 0), (dx * 1.1, .85, .05), .07, 8)
    with S_.move(_W(F, (cu + 1.9, 0, -1.2))):
        box(g, 'Metal_Steel', F, (cu + 1.9, .8, -1.2), (.6, .04, .4)); crt(g, C(F, T(cu + 1.9, .82, -1.2)), 1, True)

def interior_electrical(F, g, u0, u1, y0, depth):
    for i in range(6):
        a = u0 + .7 + i * .95
        box(g, 'Door_Grey', F, (a, y0 + 1.05, -depth + .35), (.9, 2.1, .5))
        quad(g, 'Breaker_Cabinet', F, (a, y0 + 1.05, -depth + .605), .86, 2.0)
    quad(g, 'Danger_Sign', F, (u1 - 1.8, y0 + 1.6, -depth + .02), .5, .5)
    for k in range(4): pipe_run(g, 'Pipe_Black', [C(F, T(u0 + .5 + k * 1.5, y0 + 2.1, -depth + .3))[:3, 3], C(F, T(u0 + .5 + k * 1.5, y0 + 3.6, -depth + .3))[:3, 3]], .04, 9)
    box(g, 'Metal_Dark', F, ((u0 + u1) / 2, y0 + 2.25, -depth + .3), (u1 - u0 - .4, .12, .3))

def interior_radio(F, g, u0, u1, y0, depth):
    cu = (u0 + u1) / 2
    with S_.move(_W(F, (cu, y0, -depth))):
        desk(g, C(F, T(cu - .8, y0, -depth + .55)), 4.5)
        for i in range(4):
            a = cu - 2.6 + i * 1.1
            box(g, 'Olive_Drab', F, (a, y0 + .95, -depth + .35), (.8, .38, .4)); quad(g, 'Panel_Buttons', F, (a, y0 + .95, -depth + .551), .78, .36)
        for i, a in enumerate((cu - 1.5, cu + .2)): crt(g, C(F, T(a, y0 + 1.15, -depth + .45)), [0, 1][i], True)
        quad(g, 'World_Map', F, (cu + 1.6, y0 + 2.0, -depth + .02), 2.0, 1.0)
        chair(g, C(F, T(cu - .8, y0, -depth + 1.3), Ry(pi)))
    with S_.move(_W(F, (u1, y0, -1.2))):
        box(g, 'Olive_Drab', F, (u1 - .6, y0 + 1.0, -1.2), (.6, 2.0, .6)); quad(g, 'Panel_Buttons', F, (u1 - .6, y0 + 1.4, -.89), .56, .3)

def interior_command(F, g, u0, u1, y0, depth, monitors=(6, 3), broken=False):
    cu = (u0 + u1) / 2; cols, rows = monitors
    with S_.move(_W(F, (cu, y0, -depth))):
        for r in range(rows):
            for cc in range(cols):
                cctv_monitor(g, F, cu + (cc - (cols - 1) / 2) * .78, y0 + 1.6 + r * .62, -depth + .02, r * cols + cc + 5, .74, .56)
    for row in (0, 1):
        z = -depth + 1.6 + row * 1.5
        with S_.move(_W(F, (cu, y0, z))):
            desk(g, C(F, T(cu, y0, z)), u1 - u0 - 1.8)
            for i in range(4): crt(g, C(F, T(cu - 2.1 + i * 1.4, y0 + .76, z - .15)), (i + row * 3) % 8, flat=True)
            for i in range(2): chair(g, C(F, T(cu - 1.2 + i * 2.4, y0, z + .7), Ry(pi)))
            if broken and row == 0:
                B = C(F, T(cu + 1.6, y0 + .78, -depth + 1.6))
                S_.add(g, 'Chrome', cyl_geom(.09, .11, .45, 12), C(B, T(0, .1, 0), Rz(pi / 2))); box(g, 'Plastic_Beige', B, (-.3, .1, 0), (.15, .18, .14))
                box(g, 'Pipe_Red', B, (.6, .08, .2), (.45, .16, .22))
    for a in (u0 + .4, u1 - .4):
        with S_.move(_W(F, (u0 if a < cu else u1, y0, -depth + .9))):
            box(g, 'Plastic_Dark', F, (a, y0 + 1.0, -depth + .9), (.6, 2.0, .9)); quad(g, 'Server_Rack', F, (a, y0 + 1.0, -depth + .9), .58, 1.9, R=Ry(pi / 2 if a < cu else -pi / 2) @ T(0, 0, .31))

def interior_armory(F, g, u0, u1, y0, depth):
    cu = (u0 + u1) / 2
    with S_.move(_W(F, (cu - 1, y0, -depth))):
        box(g, 'Metal_Dark', F, (cu - 1, y0 + 1.6, -depth + .03), (4.1, 2.1, .05)); quad(g, 'Pegboard_Guns', F, (cu - 1, y0 + 1.6, -depth + .06), 4.0, 2.0)
    with S_.move(_W(F, (u1 - 1.4, y0, -depth))):
        for i in range(4):
            a = u1 - .5 - i * .62
            box(g, 'Olive_Drab', F, (a, y0 + 1.0, -depth + .35), (.58, 2.0, .55))
            for y in (y0 + 1.75, y0 + 1.6): box(g, 'Metal_Dark', F, (a, y, -depth + .63), (.4, .02, .01))
    with S_.move(_W(F, (cu - .8, y0, -1.6))):
        desk(g, C(F, T(cu - .8, y0, -1.6)), 2.4, .8)
        crate(g, C(F, T(cu - 1.3, y0 + .76, -1.6)), (.8, .25, .4), False)
    crate(g, C(F, T(u0 + .8, y0, -2.0)), (1.0, .55, .6)); crate(g, C(F, T(u0 + .8, y0 + .55, -2.0), Ry(.2)), (.8, .45, .5))

# Zone 8 (infirmerie) : voir infirm_block.py
R = room(LEFT, 'Zone_07_Salle_Radio', 7, 2, 10, B_, B_ + 3.2, 5, sign_k=6, light=((.6, 1, .7), 10)); interior_radio(LEFT, R, 2, 10, B_, 5)
R = room(RIGHT, 'Zone_04_Poste_Commande_2', 4, -10, -2, A, A + 3.2, 5, sign_k=3, light=((.45, .65, 1), 12)); interior_command(RIGHT, R, -10, -2, A, 5, (6, 2), broken=True)
# ===================================================== ZONE 1 — 3 POSTES D'OBSERVATION (haut)
# Conventions (pour le JS plus tard) : chaque élément pilotable est un nœud nommé avec extras.interactive :
#   led | screen | lever | button | searchlight | cctv_camera | door | hatch | beacon | dish
#   pivots : l'origine du nœud = point de rotation. Les axes/angles utiles sont dans les extras.
FLO, ROO = 10.9, 13.3          # side pods floor / ceiling
OBS = grp('Zone_01_Postes_Observation', zone=1)

def grid_bars(g, F, w, y0, y1, step=.15, bar=.035, fr=.1):
    """robust small-square bar grid in frame F: a 0..w along u, plane c=0"""
    if S_.mode() == 'stretch' and S_.K != 1:
        F2 = np.array(F, float).copy(); F2[:3, 3] = S_.stretchP(F2[:3, 3])
        with S_.raw(): return grid_bars(g, F2, w * S_.K, y0, y1, step, bar, fr)
    h = y1 - y0
    for a in (0, w): box(g, 'Metal_Dark', F, (a, (y0 + y1) / 2, 0), (fr, h, fr * 1.2))
    for y in (y0, y1): box(g, 'Metal_Dark', F, (w / 2, y, 0), (w + fr, fr, fr * 1.2))
    n = max(1, int(round(w / step)))
    for i in range(1, n): box(g, 'Metal_Dark', F, (w * i / n, (y0 + y1) / 2, 0), (bar, h, bar))
    m = max(1, int(round(h / step)))
    for j in range(1, m): box(g, 'Metal_Dark', F, (w / 2, y0 + h * j / m, -.0), (w, bar, bar * .9))

@movable(A_NP)
def led(name, parent, pos, state='green', r=.022):
    gg = grp(name, tuple(pos), parent, interactive='led', state=state, states=['off', 'green', 'red', 'amber'])
    sph(gg, {'green': 'LED_Green', 'red': 'LED_Red', 'amber': 'LED_Amber', 'off': 'LED_Off'}[state], I4, pos, r, 10, 6)
    return gg

@movable(A_NB)
def screen(name, parent, B, w, h, kind, bezel=.04):
    o = C(B, T(0, 0, 0))[:3, 3]
    gg = grp(name, tuple(o), parent, interactive='screen', content=kind, width=w, height=h)
    box(gg, 'Plastic_Dark', B, (0, 0, -.03), (w + bezel * 2, h + bezel * 2, .05))
    quad(gg, f'Screen_K_{kind}', B, (0, 0, .001), w, h)
    return gg

@movable(A_NB)
def lever(name, parent, B, state='off'):
    ax_ = [round(float(v), 4) for v in B[:3, 0] / np.linalg.norm(B[:3, 0])]
    base = C(B, T(0, 0, 0))[:3, 3]
    box(parent, 'Metal_Dark', B, (0, .02, 0), (.12, .04, .2))
    piv = C(B, T(0, .04, 0))[:3, 3]
    gg = grp(name, tuple(piv), parent, interactive='lever', state=state, axis_vec=ax_, angle_on=-.9, angle_off=.0)
    if state == 'on': pass
    cyl(gg, 'Chrome', B, (0, .04, 0), (0, .3, .08), .012, 8)
    sph(gg, 'Pipe_Red', B, (0, .31, .085), .035, 10, 6)
    return gg

@movable(A_NB)
def button(name, parent, B, color='red'):
    p = C(B, T(0, 0, 0))[:3, 3]
    gg = grp(name, tuple(p), parent, interactive='button', color=color, press_depth=.012, press_axis=[round(float(v), 4) for v in B[:3, 1] / np.linalg.norm(B[:3, 1])])
    S_.add(parent, 'Metal_Dark', cyl_geom(.05, .05, .02, 14), C(B, T(0, .01, 0)))
    S_.add(gg, 'LED_Red' if color == 'red' else 'LED_Green', cyl_geom(.035, .03, .035, 14), C(B, T(0, .035, 0)))
    return gg

@movable(A_NP)
def searchlight(name, parent, mount, aim, wall_n=None, light=True, rng_=30, power=180):
    mount = np.asarray(mount, float); aim0 = np.asarray(aim, float)
    aim = aim0 if S_.UNIFORM else S_.stretchP(aim0) - np.array([(S_.K - 1) * mount[0], 0, (S_.K - 1) * mount[2]])
    if wall_n is not None:   # bracket from wall
        cyl(parent, 'Metal_Dark', I4, mount - np.asarray(wall_n) * .35, mount, .04, 8)
    yaw = grp(name, tuple(mount), parent, interactive='searchlight', yaw_axis='y', yaw_range=[-1.2, 1.2], pitch_range=[-.6, .6], on=True)
    cyl(yaw, 'Metal_Dark', I4, mount, mount + [0, .18, 0], .05, 10)
    piv = mount + [0, .28, 0]
    d = aim - piv; d /= np.linalg.norm(d); side = np.cross(d, [0, 1, 0]); side /= np.linalg.norm(side)
    for s_ in (-1, 1): box(yaw, 'Metal_Dark', I4, tuple(piv + side * .27 * s_ - [0, .06, 0]), (.04, .24, .04))
    head = grp(name + '_Tete', tuple(piv), yaw, interactive='searchlight_head', pitch_axis=[round(float(v), 4) for v in side])
    cyl(head, 'Metal_Steel', I4, piv - d * .22, piv + d * .22, .23, 20)
    cyl(head, 'Metal_Dark', I4, piv - d * .26, piv - d * .2, .17, 16)
    S_.add(head, 'Light_Warm', cyl_geom(.2, .2, .02, 20), C(T(*(piv + d * .23)), align_y(d)))
    for t in (-.1, .05): S_.add(head, 'Metal_Dark', torus_geom(.235, .02, 20, 4), C(T(*(piv + d * t)), align_y(d), Rx(pi / 2)))
    if light: S_.light(name + '_Light', 'spot', piv + d * .3, (1, .9, .72), power, rng_, aim0, .1, .26, parent=name + '_Tete')
    return yaw

@movable(A_NP)
def cctv_cam(name, parent, mount, aim, wall_n):
    mount = np.asarray(mount, float); n = np.asarray(wall_n, float)
    aim = np.asarray(aim, float) if S_.UNIFORM else S_.stretchP(np.asarray(aim, float)) - np.array([(S_.K - 1) * mount[0], 0, (S_.K - 1) * mount[2]])
    box(parent, 'Metal_Dark', I4, tuple(mount - n * .02), (.12, .16, .12) if abs(n[2]) > .5 else (.12, .16, .12))
    arm = mount + n * .25
    cyl(parent, 'Metal_Dark', I4, mount, arm, .02, 6)
    gg = grp(name, tuple(arm), parent, interactive='cctv_camera', yaw_axis='y', pan_range=[-.9, .9], rec=True)
    d = aim - arm; d /= np.linalg.norm(d)
    cyl(gg, 'Plastic_Beige', I4, arm - d * .12, arm + d * .2, .065, 12)
    cyl(gg, 'Plastic_Dark', I4, arm + d * .2, arm + d * .23, .045, 12)
    box(gg, 'Plastic_Beige', C(T(*(arm + d * .05 + [0, .08, 0])), Ry(math.atan2(d[0], d[2]))), (0, 0, 0), (.16, .015, .36))
    led(name + '_LED', gg, arm - d * .1 + [0, .07, 0], 'red', .012)
    return gg

@movable(A_NP)
def beacon(name, parent, pos):
    pos = np.asarray(pos, float)
    gg = grp(name, tuple(pos), parent, interactive='beacon', on=True, spin_speed=4)
    cyl(gg, 'Metal_Dark', I4, pos, pos + [0, .06, 0], .09, 12)
    S_.add(gg, 'LED_Red', cyl_geom(.08, .06, .16, 14), T(*(pos + [0, .14, 0])))
    return gg

def stair_x(g, x0, x1, z0, z1, yb, yt):
    """stair running along X from (x0,yb) to (x1,yt), width z0..z1"""
    run = x1 - x0; rise = yt - yb; n = int(math.ceil(rise / .2)); tr = run / n; zc = (z0 + z1) / 2; w = z1 - z0
    for i in range(n):
        x = x0 + tr * (i + .5); y = yb + rise * (i + 1) / n
        box(g, 'Grating', I4, (x, y - .02, zc), (abs(tr) + .03, .04, w - .1), world=.5)
        box(g, 'Hazard_Stripes', I4, (x - tr / 2 + np.sign(tr) * .03, y - .008, zc), (.06, .018, w - .1))
    ang = math.atan2(rise, abs(run)); L = math.hypot(rise, run); sg = np.sign(run)
    for z in (z0 + .03, z1 - .03):
        box(g, 'Yellow_Paint', I4, ((x0 + x1) / 2, (yb + yt) / 2 - .05, z), (L + .2, .26, .05), Rz(ang * sg))
        a = np.array([x0, yb + 1.0, z]); b = np.array([x1, yt + 1.0, z])
        cyl(g, 'Yellow_Paint', I4, a, b, .028, 8); cyl(g, 'Yellow_Paint', I4, a - [0, .5, 0], b - [0, .5, 0], .02, 6)
        for t in np.linspace(0, 1, 3):
            p = a + (b - a) * t; cyl(g, 'Yellow_Paint', I4, p - [0, 1.0, 0], p, .024, 8)

def catenary(g, a, b, sag=.3, mat='Rubber_Black', r=.015):
    a = np.asarray(a, float); b = np.asarray(b, float); pts = [a + (b - a) * t - [0, sag * 4 * t * (1 - t), 0] for t in np.linspace(0, 1, 6)]
    for p, q in zip(pts[:-1], pts[1:]): cyl(g, mat, I4, p, q, r, 6 if r > .025 else 4, False)

# ------------------------------------------------------------- CENTRAL POST (behind back wall)
c0 = grp('Poste_Obs_Central', parent=OBS, poste='central')
sh = grp('Poste_Obs_Central_Structure', parent=c0)
RW, RD, RH = 24.0, 12.0, 13.4          # x2 : 24 m x 12 m, ceiling 13.4
box(sh, 'Floor_Concrete', BACK, (0, B_ - .05, -RD / 2), (RW + .4, .1, RD), world=4)
box(sh, 'Wall_Dark', BACK, (0, RH + .1, -RD / 2), (RW + .4, .2, RD), world=4)
box(sh, 'Wall_Plates', BACK, (0, (B_ + RH) / 2, -RD - .1), (RW + .4, RH - B_, .2), world=4)
for a in (-RW / 2 - .1, RW / 2 + .1): box(sh, 'Wall_Plates', BACK, (a, (B_ + RH) / 2, -RD / 2), (.2, RH - B_, RD), world=4)
for c in np.arange(-1.5, -RD, -3.0): box(sh, 'Metal_Dark', BACK, (0, RH - .15, c), (RW, .3, .25))
for a in (-8, 0, 8): box(sh, 'Metal_Dark', BACK, (a, RH - .35, -RD / 2), (.4, .1, RD - .4))     # cable trays
for a in (-8, 0, 8):
    for c in np.arange(-.7, -RD + .5, -1.6): cyl(sh, 'Rubber_Black', BACK, (a - .12, RH - .3, c), (a + .12, RH - .3, c - .8), .025, 4, False)
for a in (-8, -4, 0, 4, 8):
    for c in (-3.0, -6.0, -9.0):
        box(sh, 'Metal_Dark', BACK, (a, RH - .42, c), (1.5, .06, .3)); box(sh, 'Light_Cool', BACK, (a, RH - .46, c), (1.35, .04, .16))
for a in (-RW / 2 + .05, RW / 2 - .05): box(sh, 'Light_Blue', BACK, (a, RH - .2, -RD / 2), (.04, .04, RD - .4))
for a, c in ((-11.9, -1.5), (11.9, -1.5), (-11.9, -11.5), (11.9, -11.5)): red_beacon(sh, C(BACK, T(a, 0, c), Ry(pi / 2 if a < 0 else -pi / 2)), 0, RH - .8)
for c in np.arange(-1.0, -RD, -2.0):   # floor cable runs
    box(sh, 'Metal_Dark', BACK, (-9.5, B_ + .03, c), (.3, .06, 1.6))
S_.light('Point_Obs_Central', 'point', C(BACK, T(0, 12.6, -3))[:3, 3], (.5, .68, 1), 60, 34)
S_.light('Point_Obs_Central_Fond', 'point', C(BACK, T(0, 12.6, -9.5))[:3, 3], (.45, .6, 1), 55, 34)
S_.light('Spot_Table_Tactique', 'spot', C(BACK, T(0, RH - .5, -6))[:3, 3], (1, .82, .6), 60, 12, C(BACK, T(0, B_, -6))[:3, 3], .4, .8)
# facade: sill + heavy grid (replaces glass)
gr = grp('Grille_Obs_Central', parent=c0, interactive='grille', material='Metal_Dark')
box(gr, 'Wall_Plates', BACK, (0, B_ + .45, -.3), (12, .9, .6), world=4)
box(gr, 'Hazard_Stripes', BACK, (0, B_ + .87, .005), (12, .06, .02))
for a0 in (-6, -3, 0, 3):
    grid_bars(gr, C(BACK, T(a0, 0, -.06)), 3.0, 9.3, 12.15)
for a in (-6, -3, 0, 3, 6): box(gr, 'Metal_Dark', BACK, (a, 10.72, -.02), (.16, 2.95, .18))
# LED strip on the sill (8 status LEDs)
for i, st_ in enumerate(['green', 'green', 'amber', 'green', 'red', 'green', 'green', 'amber']):
    box(c0, 'Metal_Dark', BACK, (-4.9 + i * 1.4, B_ + .62, .02), (.16, .1, .04))
    led(f'LED_Obs_Central_{i + 1:02d}', c0, C(BACK, T(-4.9 + i * 1.4, B_ + .62, .05))[:3, 3], st_)
# exterior: searchlights, cameras, sign, restricted signs, cables
searchlight('Projecteur_Obs_Central_G', c0, C(BACK, T(-5.6, 12.45, .4))[:3, 3], (-10.5, 0, -1.5), wall_n=(0, 0, 1))
searchlight('Projecteur_Obs_Central_D', c0, C(BACK, T(5.6, 12.45, .4))[:3, 3], (10.5, 0, -1.5), wall_n=(0, 0, 1))
cctv_cam('Camera_Surveillance_Central_G', c0, C(BACK, T(-6.6, 12.1, .02))[:3, 3], (-4, 1, 4), (0, 0, 1))
cctv_cam('Camera_Surveillance_Central_D', c0, C(BACK, T(6.6, 12.1, .02))[:3, 3], (4, 1, 4), (0, 0, 1))
for a in (-6.55, 6.55): quad(c0, 'Sign_Zones', BACK, (a, 10.75, .03), .9, .25, sign_rect(15))
catenary(c0, C(BACK, T(-6.6, 12.05, .05))[:3, 3], C(BACK, T(-5.6, 12.4, .05))[:3, 3], .15)
catenary(c0, C(BACK, T(6.6, 12.05, .05))[:3, 3], C(BACK, T(5.6, 12.4, .05))[:3, 3], .15)
# central door (left of facade)
door_unit('Porte_Obs_Central', c0, BACK, -8.2, -7.0, B_, 2.2, 0.0, -.6, hinge='L', open_to='in', mat='Door_Olive', label='POSTE CENTRAL', locked=True, keypad=False,
          leaf_c=-.3, closer=False, mode='slide', slide=[-2.2, 0, 0], note='porte coulissante a galandage : glisse dans le mur (offset deja a l echelle)')
box(c0, 'Plastic_Dark', BACK, (-6.6, B_ + 1.3, .05), (.14, .22, .05))
led('LED_Porte_Obs_Central', c0, C(BACK, T(-6.6, B_ + 1.36, .08))[:3, 3], 'red', .014)
# interior (x2) — front console row, lateral consoles, tactical table, 3 new panels, chests, locks, doors
def Pb(x, y, c, *R): return C(BACK, T(x, y, c), *R)
def Pw(x, y, c): return C(BACK, T(x, y, c))[:3, 3]
ic = grp('Poste_Obs_Central_Interieur', parent=c0)
kinds = ['radar', 'map', 'text', 'wave', 'grid']
for i, a in enumerate((-4, -2, 0, 2, 4)):            # front row facing the grid (kept)
    B = Pb(a, B_, -1.0); MV(Pw(a, B_, -1.0))
    box(ic, 'Metal_Dark', B, (0, .39, 0), (1.96, .78, .7)); box(ic, 'Metal_Steel', B, (0, .8, -.05), (2.0, .05, .85))
    box(ic, 'Metal_Dark', B, (0, 1.0, .28), (1.96, .4, .3))
    S_.add(ic, 'Panel_Buttons', plane_geom(1.9, .36), C(B, T(0, 1.02, .12), Ry(pi), Rx(-.5)))
    box(ic, 'Light_Blue', B, (0, .74, -.36), (1.8, .02, .02))
    screen(f'Ecran_Obs_Central_{i + 1:02d}', ic, C(B, T(0, 1.55, .3), Ry(pi), Rx(-.12)), .8, .48, kinds[i])
    cyl(ic, 'Metal_Dark', B, (0, 1.2, .32), (0, 1.32, .32), .03, 8)
    box(ic, 'Plastic_Dark', B, (-.5, .835, -.2), (.44, .025, .16))
    if i in (1, 3):
        for j in range(2): lever(f'Levier_Obs_Central_{(i // 2) * 2 + j + 1:02d}', ic, C(B, T(.45 + j * .22, .825, -.15), Ry(pi)))
    if i in (0, 2, 4): button(f'Bouton_Obs_Central_{i // 2 + 1:02d}', ic, C(B, T(.55, .825, -.18)), 'red' if i != 2 else 'green')
    for j in range(3): led(f'LED_Console_Central_{i * 3 + j + 1:02d}', ic, C(B, T(-.15 + j * .12, .86, .14))[:3, 3], ['green', 'amber', 'red'][(i + j) % 3], .014)
    if i % 2 == 0: mug(ic, C(B, T(-.8, .825, -.25)))
    POP()
for a in (-2.6, 0, 2.6):
    MV(Pw(a, B_, -1.0)); chair(ic, Pb(a, B_, -1.95)); POP()
# lateral observation consoles (angled, left & right of the grid)
for sx in (-1, 1):
    for j in range(3):
        B = Pb(sx * (7.2 + j * 1.55), B_, -1.6 - j * .55, Ry(sx * .35)); MV(B[:3, 3])
        box(ic, 'Metal_Dark', B, (0, .39, 0), (1.5, .78, .7)); box(ic, 'Metal_Steel', B, (0, .8, -.05), (1.55, .05, .85))
        box(ic, 'Metal_Dark', B, (0, 1.0, .28), (1.5, .4, .3))
        S_.add(ic, 'Panel_Buttons', plane_geom(1.44, .36), C(B, T(0, 1.02, .12), Ry(pi), Rx(-.5)))
        screen(f'Ecran_Lateral_{"G" if sx < 0 else "D"}_{j + 1:02d}', ic, C(B, T(0, 1.5, .3), Ry(pi), Rx(-.12)), .7, .42, ['bars', 'amber', 'grid'][j])
        chair(ic, C(B, T(0, 0, -.95))); POP()
# tactical map table (emissive top)
TB = Pb(0, B_, -5.6); MV(TB[:3, 3])
box(ic, 'Metal_Dark', TB, (0, .45, 0), (4.6, .9, 2.1)); box(ic, 'Metal_Steel', TB, (0, .92, 0), (4.8, .06, 2.3))
tt = grp('Table_Tactique', tuple(C(TB, T(0, .955, 0))[:3, 3]), ic, interactive='screen', content='carte_tactique', width=4.4, height=1.85)
quad(tt, 'Screen_Map', C(TB, T(0, .955, 0), Rx(-pi / 2)), (0, 0, 0), 4.4, 1.85)
box(ic, 'Light_Blue', TB, (0, .7, 1.06), (4.4, .03, .02)); box(ic, 'Light_Blue', TB, (0, .7, -1.06), (4.4, .03, .02))
for dx in (-1.6, 0, 1.6):
    for dz in (-1.5, 1.5): chair(ic, C(TB, T(dx, 0, dz), Ry(0 if dz < 0 else pi)))
mug(ic, C(TB, T(1.9, .95, .8))); quad(ic, 'Paper', C(TB, T(-1.9, .956, .7), Rx(-pi / 2), Rz(.3)), (0, 0, 0), .21, .3)
POP()

# ---------- PANEL 1 : access / doors control (left wall)
PA = frame(Pw(-RW / 2, 0, -4.6), (0, 0, -1), (0, 1, 0), (1, 0, 0)); MV(Pw(-RW / 2, B_, -4.6))
pa = grp('Panneau_Acces_Portes', tuple(Pw(-RW / 2 + .1, 10.3, -4.6)), ic, interactive='panel', role='access')
box(pa, 'Metal_Dark', PA, (0, 10.3, .08), (3.4, 2.3, .16)); box(pa, 'Hazard_Stripes', PA, (0, 11.5, .17), (3.4, .1, .02))
screen('Ecran_Acces_Portes', pa, C(PA, T(0, 10.85, .17)), 2.2, 1.0, 'acces')
ACCESS = ['Porte_Obs_Central', 'Porte_Salle_Serveurs', 'Porte_Armoire_Archives', 'Couloir_Porte_Entree', 'HeavyBlastDoor', 'Vault_Porte']
for i, nm in enumerate(ACCESS):
    a = -1.25 + i * .5
    button(f'Bouton_Acces_{i + 1:02d}', pa, C(PA, T(a, 9.75, .17), Rx(pi / 2)), 'green' if i % 2 else 'red')
    led(f'LED_Acces_{i + 1:02d}', pa, C(PA, T(a, 9.98, .19))[:3, 3], 'red', .02)
    quad(pa, 'Paper', C(PA, T(a, 9.55, .165)), (0, 0, 0), .4, .08)
desk(ic, C(PA, T(0, B_, .5), Ry(0)), 3.0, .7)
box(ic, 'Light_Blue', PA, (0, B_ + .72, .86), (2.8, .02, .02)); chair(ic, C(PA, T(0, B_, 1.3), Ry(pi)))
POP()
# ---------- PANEL 2 : power / sectors (right wall)
PP = frame(Pw(RW / 2, 0, -4.6), (0, 0, 1), (0, 1, 0), (-1, 0, 0)); MV(Pw(RW / 2, B_, -4.6))
pp = grp('Panneau_Alimentation_Secteurs', tuple(Pw(RW / 2 - .1, 10.3, -4.6)), ic, interactive='panel', role='power')
box(pp, 'Metal_Dark', PP, (0, 10.3, .08), (3.4, 2.3, .16)); box(pp, 'Hazard_Stripes', PP, (0, 11.5, .17), (3.4, .1, .02))
screen('Ecran_Alimentation', pp, C(PP, T(0, 10.85, .17)), 2.2, 1.0, 'power')
SECT = ['Poste commande', 'Cellules', 'Cameras', 'Ventilation', 'Infirmerie', 'Vault']
for i in range(6):
    a = -1.25 + i * .5
    box(pp, 'Metal_Steel', PP, (a, 9.75, .19), (.2, .36, .06))
    lever(f'Levier_Secteur_{i + 1:02d}', pp, C(PP, T(a, 9.65, .22), Rx(pi / 2)), state='on' if i < 4 else 'off')
    led(f'LED_Secteur_{i + 1:02d}', pp, C(PP, T(a, 10.0, .23))[:3, 3], 'green' if i < 4 else 'red', .02)
desk(ic, C(PP, T(0, B_, .5)), 3.0, .7); box(ic, 'Light_Blue', PP, (0, B_ + .72, .86), (2.8, .02, .02))
POP()
# ---------- PANEL 3 : camera management (back wall + console)
MV(Pw(0, 10.9, -RD))
cm = grp('Panneau_Cameras', tuple(Pw(0, 10.9, -RD + .1)), ic, interactive='panel', role='cameras')
screen('Ecran_Camera_Principal', cm, Pb(0, 10.95, -RD + .06), 3.6, 2.0, 'feed')
screen('Ecran_Statut_Secteurs', cm, Pb(-8.6, 10.9, -RD + .06), 2.8, 1.58, 'statut')
k = 0
for side in (-1, 1):
    for r in range(4):
        for cc in range(3):
            cctv_monitor(cm, BACK, side * 4.25 + (cc - 1) * .74, 9.4 + r * .62, -RD, k + 3, .72, .56); k += 1
POP()
CB = Pb(0, B_, -9.6, Ry(pi)); MV(CB[:3, 3])
box(cm, 'Metal_Dark', CB, (0, .39, 0), (3.6, .78, .7)); box(cm, 'Metal_Steel', CB, (0, .8, -.05), (3.7, .05, .85))
box(cm, 'Metal_Dark', CB, (0, 1.0, .28), (3.6, .4, .3)); box(cm, 'Light_Blue', CB, (0, .74, -.36), (3.4, .02, .02))
S_.add(cm, 'Panel_Buttons', plane_geom(3.5, .36), C(CB, T(0, 1.02, .12), Ry(pi), Rx(-.5)))
for i in range(6):
    a = -1.25 + i * .5
    button(f'Bouton_Cam_{i + 1:02d}', cm, C(CB, T(a, .825, -.15)), 'green')
    led(f'LED_Cam_{i + 1:02d}', cm, C(CB, T(a, .86, .05))[:3, 3], 'off', .016)
for j in range(2): screen(f'Ecran_Cam_Mini_{j + 1:02d}', cm, C(CB, T(-1.0 + j * 2.0, 1.5, .3), Ry(pi), Rx(-.12)), .7, .45, 'grid' if j else 'radar')
chair(cm, C(CB, T(-.6, 0, -.95))); chair(cm, C(CB, T(.7, 0, -.95)))
POP()

# ---------- SERVER ROOM enclosure (back-right corner) + door + padlock
SX0, SX1, SC0 = 7.8, RW / 2, -8.4
sv = grp('Salle_Serveurs', parent=ic)
for i in range(4):
    a = SX0 + .7 + i * .95; MV(Pw(a, B_, -RD))
    box(sv, 'Plastic_Dark', BACK, (a, B_ + 1.0, -RD + .5), (.8, 2.0, .9)); quad(sv, 'Server_Rack', BACK, (a, B_ + 1.0, -RD + .96), .76, 1.9); POP()
grid_bars(sv, frame(Pw(SX0, 0, SC0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 1.2, B_, RH - .2)
grid_bars(sv, frame(Pw(SX0 + 2.3, 0, SC0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), SX1 - SX0 - 2.3, B_, RH - .2)
grid_bars(sv, frame(Pw(SX0, 0, -RD), (0, 0, 1), (0, 1, 0), (-1, 0, 0)), RD + SC0, B_, RH - .2)
box(sv, 'Metal_Dark', BACK, (SX0 + 1.75, B_ + 2.4, SC0), (1.1, .1, .12)); grid_bars(sv, frame(Pw(SX0 + 1.2, 0, SC0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 1.1, B_ + 2.45, RH - .2)
dps = grp('Porte_Salle_Serveurs', tuple(Pw(SX0 + 1.2, B_, SC0)), sv, interactive='door', mode='swing', axis='y', swing=-1.5, locked=True)
grid_bars(dps, frame(Pw(SX0 + 1.22, 0, SC0 + .02), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 1.06, B_ + .05, B_ + 2.35, .15, .03, .07)
box(dps, 'Metal_Steel', BACK, (SX0 + 2.12, B_ + 1.05, SC0 + .09), (.1, .14, .04))
@movable(A_NP)
def padlock(name, parent, pos, yaw=0.0, mat='Brass'):
    pos = np.asarray(pos, float); R_ = Ry(yaw)
    g_ = grp(name, tuple(pos), parent, interactive='lock', state='locked')
    box(g_, mat, C(T(*pos), R_), (0, 0, 0), (.1, .11, .045)); box(g_, 'Metal_Dark', C(T(*pos), R_), (0, -.01, .024), (.03, .04, .005))
    sh_ = grp(name + '_Anse', tuple(pos + [0, .055, 0]), g_, interactive='lock_shackle', lift=.05)
    S_.add(sh_, 'Chrome', torus_geom(.035, .009, 16, 6, arc=pi), C(T(*(pos + [0, .055, 0])), R_))
    return g_
padlock('Cadenas_Porte_Serveurs', dps, Pw(SX0 + 2.12, B_ + .9, SC0 + .16))
S_.light('Point_Salle_Serveurs', 'point', Pw(SX0 + 2.0, RH - .6, -10.2), (.35, .55, 1), 10, 8)

# ---------- ARCHIVES locker (left wall) + door + padlock
AZ0 = -7.6; MV(Pw(-RW / 2, B_, AZ0 - .6))
box(ic, 'Olive_Drab', BACK, (-RW / 2 + .3, B_ + 1.1, AZ0 - .6), (.6, 2.2, 1.2))
for y in (B_ + .6, B_ + 1.2, B_ + 1.8): box(ic, 'Metal_Dark', BACK, (-RW / 2 + .3, y, AZ0 - .6), (.55, .03, 1.1))
for k_ in range(5): box(ic, 'Paper', BACK, (-RW / 2 + .25, B_ + .7 + (k_ % 3) * .6, AZ0 - .3 - k_ * .15), (.35, .3, .05))
dar = grp('Porte_Armoire_Archives', tuple(Pw(-RW / 2 + .62, B_, AZ0)), ic, interactive='door', mode='swing', axis='y', swing=-1.6, locked=True)
box(dar, 'Olive_Drab', BACK, (-RW / 2 + .62, B_ + 1.1, AZ0 - .6), (.04, 2.15, 1.18))
for y in (B_ + 1.9, B_ + 1.8, B_ + .4, B_ + .3): box(dar, 'Metal_Dark', BACK, (-RW / 2 + .645, y, AZ0 - .6), (.01, .03, .8))
box(dar, 'Metal_Steel', BACK, (-RW / 2 + .66, B_ + 1.1, AZ0 - 1.08), (.04, .14, .1))
padlock('Cadenas_Armoire_Archives', dar, Pw(-RW / 2 + .71, B_ + .95, AZ0 - 1.08), yaw=pi / 2)
quad(ic, 'Sign_Zones', C(BACK, T(-RW / 2 + .02, B_ + 2.45, AZ0 - .6), Ry(pi / 2)), (0, 0, 0), .9, .25, sign_rect(15))
POP()

# ---------- CHESTS
@movable(lambda name, B, *a, **k: np.asarray(B, float)[:3, 3])
def chest(name, B, size=(1.1, .5, .6), lock=None):
    w, h, d = size
    o = C(B, T(0, 0, 0))[:3, 3]
    box(name, 'Olive_Drab', B, (0, h / 2, 0), (w, h, d)); box(name, 'Olive_Drab', B, (0, .04, 0), (w + .03, .06, d + .03))
    for sx_ in (-1, 1):
        for sz_ in (-1, 1): box(name, 'Metal_Dark', B, (sx_ * (w / 2 - .02), h / 2, sz_ * (d / 2 - .02)), (.07, h, .07))
    for sx_ in (-1, 1): box(name, 'Metal_Dark', B, (sx_ * (w / 2 + .02), h * .6, 0), (.03, .05, .22))
    hinge = C(B, T(0, h, -d / 2))[:3, 3]
    lid = grp(name + '_Couvercle', tuple(hinge), name, interactive='chest_lid', axis='x', swing=-1.9)
    box(lid, 'Olive_Drab', B, (0, h + .06, 0), (w + .03, .12, d + .03))
    box(lid, 'Metal_Steel', B, (0, h + .02, d / 2 + .02), (.12, .1, .03))
    quad(lid, 'Crate_Stencil', C(B, T(0, h + .121, 0), Rx(-pi / 2)), (0, 0, 0), w * .5, d * .5)
    box(name, 'Metal_Steel', B, (0, h - .05, d / 2 + .02), (.1, .08, .03))
    if lock: padlock(lock, name, C(B, T(0, h - .12, d / 2 + .05))[:3, 3])
grp('Coffre_Commandement', tuple(Pw(-6.2, B_, -8.8)), ic, interactive='chest', state='closed')
chest('Coffre_Commandement', Pb(-6.2, B_, -8.8, Ry(.15)), (1.2, .55, .65), lock='Cadenas_Coffre_Commandement')
grp('Caisse_Fusibles', tuple(Pw(6.0, B_, -6.4)), ic, interactive='chest', state='closed')
chest('Caisse_Fusibles', Pb(6.0, B_, -6.4, Ry(-.3)), (.8, .4, .5))

# ---------- surveillance cameras feeding the camera panel (models + glTF cameras)
cctv_cam('Camera_Surveillance_Cellules', ic, (0, 3.45, -13.3), (0, 1.0, -30), (0, -1, 0))
cctv_cam('Camera_Surveillance_Sas', ic, (16.0, 3.95, -6.45), (32, 1, -9), (0, -1, 0))
cctv_cam('Camera_Surveillance_Infirmerie', ic, (-15.7, 3.6, -2.4), (-20, .5, -8), (0, -1, 0))
cctv_cam('Camera_Surveillance_Poste', ic, Pw(RW / 2 - .4, RH - .1, -RD + .4), Pw(-4, B_, -3), (0, -1, 0))
S_.camera('CamSurv_01_Hall_Entree', (-6.6, 12.0, -11.5), (0, 1, 5), .9)
S_.camera('CamSurv_02_Hall_Vault', (12.4, 12.9, -7.6), (12, 2, 5), .9)
S_.camera('CamSurv_03_Couloir_Cellules', (0, 3.2, -13.7), (0, 1.0, -31), .9)
S_.camera('CamSurv_04_Sas_Ventilation', (16.2, 3.6, -6.9), (32, 1, -9), .9)
S_.camera('CamSurv_05_Infirmerie', (-15.8, 3.3, -2.8), (-20, .5, -8), 1.0)
S_.camera('CamSurv_06_Poste_Commande', tuple(Pw(RW / 2 - .7, RH - .4, -RD + .7)), tuple(Pw(-4, B_, -2)), 1.0)


# ------------------------------------------------------------- SIDE PODS (A gauche / B droite)
for sx, tag, letter, sk in ((-1, 'G', 'A', 13), (1, 'D', 'B', 14)):
    xi, xo = sx * 8.6, sx * 12.6; x0_, x1_ = sorted((xi, xo)); xc = (xi + xo) / 2
    ZB_, ZF_ = -11.5, -8.0; zc = (ZB_ + ZF_) / 2
    P = grp(f'Poste_Obs_{tag}', parent=OBS, poste=letter)
    st_ = grp(f'Poste_Obs_{tag}_Structure', parent=P)
    box(st_, 'Metal_Dark', I4, (xc, FLO - .1, zc), (4.2, .2, 3.7), world=1)
    box(st_, 'Metal_Steel', I4, (xc, FLO + .005, zc), (3.9, .01, 3.4), world=1)
    for x in np.linspace(x0_, x1_, 4): box(st_, 'Metal_Dark', I4, (x, FLO - .32, zc), (.12, .25, 3.7))
    box(st_, 'Metal_Dark', I4, (xc, ROO + .075, zc), (4.3, .15, 3.8))
    box(st_, 'Yellow_Paint', I4, (xc, ROO + .075, ZF_ + .1), (4.3, .15, .02))
    box(st_, 'Wall_Plates', I4, (xc, (FLO + ROO) / 2, ZB_), (4.2, ROO - FLO, .12), world=4)
    for x in (x0_, x1_, xc):
        box(st_, 'Metal_Dark', I4, (x, (FLO + ROO) / 2 - .1, ZF_), (.16, ROO - FLO + .2, .16))
    for x in (x0_, x1_): box(st_, 'Metal_Dark', I4, (x, (FLO + ROO) / 2 - .1, ZB_ + .05), (.16, ROO - FLO + .2, .16))
    # kick panels + grids (front, outer side, inner side part)
    box(st_, 'Metal_Dark', I4, (xc, FLO + .4, ZF_), (4.0, .8, .06)); box(st_, 'Hazard_Stripes', I4, (xc, FLO + .82, ZF_ + .02), (4.0, .05, .03))
    box(st_, 'Metal_Dark', I4, (xo, FLO + .4, zc), (.06, .8, 3.5))
    gg_ = grp(f'Grille_Obs_{tag}', parent=P, interactive='grille', material='Metal_Dark')
    for a0 in (0, 2.0): grid_bars(gg_, frame((x0_ + a0, 0, ZF_), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 2.0, FLO + .8, ROO - .05)
    Fo = frame((xo, 0, ZB_ if sx < 0 else ZF_), (0, 0, 1) if sx < 0 else (0, 0, -1), (0, 1, 0), (sx, 0, 0))
    grid_bars(gg_, Fo, 3.5, FLO + .8, ROO - .05)
    # inner side: solid near back, door, grid near front
    box(st_, 'Wall_Plates', I4, (xi, (FLO + ROO) / 2, -11.0), (.1, ROO - FLO, 1.0), world=4)
    box(st_, 'Wall_Plates', I4, (xi, ROO - .15, -10.0), (.1, .3, 1.0), world=4)
    box(st_, 'Metal_Dark', I4, (xi, FLO + .4, -8.75), (.06, .8, 1.5))
    Fi = frame((xi, 0, -9.5 if sx < 0 else -8.0), (0, 0, 1) if sx < 0 else (0, 0, -1), (0, 1, 0), (sx, 0, 0))
    grid_bars(gg_, Fi, 1.5, FLO + .8, ROO - .05)
    sign(P, frame((xc, 0, ZF_ + .04), (1, 0, 0), (0, 1, 0), (0, 0, 1)), sk, 0, FLO + .38, 2.3, .55, 0)
    # door
    dg = grp(f'Porte_Obs_{tag}', (xi, FLO, -10.5), P, interactive='door', mode='swing', swing=sx * 1.4, axis='y', locked=False, state='open', note='porte ouverte par defaut ; swing = angle de fermeture')
    Hr = C(T(xi, FLO, -10.5), Ry(-sx * 1.4), T(-xi, -FLO, 10.5))          # leaf built in the open position
    Fp = frame((xi, 0, 0), (0, 0, sx), (0, 1, 0), (-sx, 0, 0))             # u = sx*z, +c = landing side
    uA, uB = sorted((sx * -10.5, sx * -9.53))
    door_frame(P, Fp, uA, uB, FLO, 2.1, .07, -.07, jw=.06, trim=False, hazard=False)
    door_leaf(dg, Hr @ Fp, sx * -10.5, (uA + uB) / 2, FLO + .005, .95, 2.085, .0, .05, 'steel', 'Door_Olive', label='POSTE ' + tag, closer=False)
    led(f'LED_Porte_Obs_{tag}', P, (xi - sx * .06, FLO + 1.35, -9.42), 'red', .014)
    # landing + stair down to catwalk B
    lx0, lx1 = sorted((sx * 7.6, xi))
    box(P, 'Grating', I4, ((lx0 + lx1) / 2, FLO - .02, -10.0), (1.0, .04, 1.2), world=.5)
    box(P, 'Metal_Dark', I4, ((lx0 + lx1) / 2, FLO - .14, -10.0), (1.0, .2, 1.2))
    cyl(P, 'Metal_Dark', I4, (sx * 7.65, B_, -9.45), (sx * 7.65, FLO - .2, -9.45), .05, 8)
    railing(P, (sx * 7.6, -9.4), (xi, -9.4), FLO)
    stair_x(P, sx * 5.0, sx * 7.6, -10.55, -9.75, B_, FLO)
    # interior
    it = grp(f'Poste_Obs_{tag}_Interieur', parent=P)
    CB = C(T(xc, FLO, ZF_ - .5), Ry(pi)); MV(CB[:3, 3])
    box(it, 'Metal_Dark', CB, (0, .4, 0), (3.4, .8, .6)); box(it, 'Metal_Steel', CB, (0, .82, .05), (3.5, .04, .75))
    S_.add(it, 'Panel_Buttons', plane_geom(3.3, .32), C(CB, T(0, .98, -.2), Rx(-.6)))
    box(it, 'Metal_Dark', CB, (0, .95, -.25), (3.4, .26, .2))
    for j, kd in enumerate(('radar', 'wave')):
        screen(f'Ecran_Obs_{tag}_{j + 1:02d}', it, C(CB, T(-.8 + j * 1.6, 1.32, -.22), Rx(-.15)), .62, .4, kd)
    for j in range(2): lever(f'Levier_Obs_{tag}_{j + 1:02d}', it, C(CB, T(.2 + j * .24, .84, .15)))
    for j, cl in enumerate(('red', 'green')): button(f'Bouton_Obs_{tag}_{j + 1:02d}', it, C(CB, T(-.4 - j * .18, .84, .2)), cl)
    for j in range(4): led(f'LED_Obs_{tag}_{j + 1:02d}', it, C(CB, T(-.3 + j * .2, 1.1, -.13))[:3, 3], ['green', 'green', 'amber', 'red'][j], .016)
    box(it, 'Light_Red', CB, (0, .72, .33), (3.2, .02, .02))
    chair(it, C(T(xc, FLO, -9.4))); POP()
    MV((xc - sx * .6, FLO, ZB_)); box(it, 'Olive_Drab', I4, (xc - sx * .6, FLO + .35, ZB_ + .35), (.9, .7, .5)); quad(it, 'Panel_Buttons', C(T(xc - sx * .6, FLO + .45, ZB_ + .61)), (0, 0, 0), .86, .42); POP()
    box(it, 'Metal_Dark', I4, (xc, ROO - .05, zc), (1.4, .05, .25)); box(it, 'Light_Cool', I4, (xc, ROO - .09, zc), (1.25, .03, .12))
    S_.light(f'Point_Obs_{tag}', 'point', (xc, ROO - .4, zc), (1, .7, .5), 9, 7)
    # ladder + roof hatch
    lx = xo - sx * .45; lz = ZB_ + .3
    MV((lx, FLO, lz))
    for dx in (-.2, .2): cyl(it, 'Metal_Dark', I4, (lx + dx, FLO, lz), (lx + dx, ROO + .9, lz), .02, 6)
    for y in np.arange(FLO + .3, ROO + .8, .3): cyl(it, 'Metal_Dark', I4, (lx - .2, y, lz), (lx + .2, y, lz), .015, 6)
    hz = lz + .05
    ht = grp(f'Trappe_Toit_Obs_{tag}', (lx, ROO + .16, hz - .4), P, interactive='hatch', axis='x', swing=-1.7, locked=False)
    box(ht, 'Door_Grey', I4, (lx, ROO + .18, hz), (.75, .05, .75)); box(ht, 'Chrome', I4, (lx, ROO + .22, hz + .25), (.2, .03, .03))
    POP()
    # roof: railing, antenna mast + dish, beacon, searchlight, cables
    rf = grp(f'Poste_Obs_{tag}_Toit', parent=P)
    railing(rf, (x0_ + .05, ZF_ + .05), (x1_ - .05, ZF_ + .05), ROO + .15, h=.85)
    railing(rf, (xo, ZB_ + .05), (xo, ZF_ + .05), ROO + .15, h=.85)
    railing(rf, (xi, ZB_ + .05), (xi, ZF_ + .05), ROO + .15, h=.85)
    mx = xc - sx * .4; mz = ZB_ + .5
    MV((mx, ROO, mz))
    ant = grp(f'Antenne_Obs_{tag}', (mx, ROO + .15, mz), P, interactive='antenna', signal=True)
    cyl(ant, 'Metal_Steel', I4, (mx, ROO + .15, mz), (mx, 15.7, mz), .045, 10)
    for y in (14.6, 15.2):
        cyl(ant, 'Metal_Steel', I4, (mx - .35, y, mz), (mx + .35, y, mz), .012, 6)
    cyl(ant, 'Chrome', I4, (mx, 15.7, mz), (mx, 15.95, mz), .008, 4)
    led(f'LED_Antenne_Obs_{tag}', ant, (mx, 15.97, mz), 'red', .03)
    for dx in (-.5, .5): cyl(ant, 'Pipe_Black', I4, (mx, 15.0, mz), (mx + dx, ROO + .15, mz + .5), .006, 4)
    dsh = grp(f'Parabole_Obs_{tag}', (mx, 14.2, mz), ant, interactive='dish', yaw_axis='y')
    dd = np.array([-sx * .5, -.2, 1.0]); dd /= np.linalg.norm(dd)
    S_.add(dsh, 'Metal_Steel', cyl_geom(.4, .05, .18, 24, False), C(T(*(np.array([mx, 14.2, mz]) + dd * .2)), align_y(-dd)))
    cyl(dsh, 'Metal_Dark', I4, (mx, 14.2, mz), np.array([mx, 14.2, mz]) + dd * .5, .012, 4)
    POP()
    beacon(f'Gyrophare_Obs_{tag}', P, (xo - sx * .25, ROO + .15, ZF_ + .25))
    searchlight(f'Projecteur_Obs_{tag}', P, (xc + sx * .6, ROO + .15, ZF_ + .3), (sx * 11.5, 0, 5.5) if sx > 0 else (-9, 0, 8))
    cctv_cam(f'Camera_Surveillance_Obs_{tag}', P, (xo, ROO - .25, ZF_ + .02), (sx * 7, 1, 2), (0, 0, 1))
    catenary(rf, (mx, 14.6, mz), (mx, 14.0, -12.0), .1)
    catenary(rf, (xo, ROO - .1, ZB_), (xo + sx * .1, ROO + .6, -12.0), .1, 'Pipe_Black', .025)
    # hanger rods to the trusses
    for x in (x0_ + .1, x1_ - .1): cyl(st_, 'Metal_Dark', I4, (x, ROO + .15, ZF_ + .15), (x, 14.4, -9.0), .03, 6)
    cyl(P, 'Metal_Dark', I4, (sx * 4.7, B_, -9.72), (sx * 4.7, B_ + 1.75, -9.72), .025, 6)
    quad(P, 'Sign_Zones', frame((sx * 4.7, 0, -9.69), (1, 0, 0), (0, 1, 0), (0, 0, 1)), (0, B_ + 1.6, 0), .9, .25, sign_rect(15))
# collisions for the posts
def col_o(name, c, s):
    cc = grp(name + '-colonly', parent=OBS, collider=True); box(cc, 'Collider', I4, c, s)
col_o('Obs_Col_Central_Sol', (0, B_ - .1, -18), (24, .2, 12))
col_o('Obs_Col_Table_Tactique', (0, B_ + .5, -17.6), (4.8, 1.0, 2.3))
col_o('Obs_Col_Salle_Serveurs_Avant', (10.0, 10.9, -20.4), (4.4, 5.0, .12))
col_o('Obs_Col_Salle_Serveurs_Cote', (7.8, 10.9, -22.2), (.12, 5.0, 3.6))
col_o('Obs_Col_Central_Grille', (0, 10.75, -12.06), (12, 2.9, .15))
for sx, tag in ((-1, 'G'), (1, 'D')):
    xc = sx * 10.6
    col_o(f'Obs_Col_{tag}_Sol', (xc, FLO - .1, -9.75), (4.2, .2, 3.7))
    col_o(f'Obs_Col_{tag}_Avant', (xc, (FLO + ROO) / 2, -8.0), (4.0, ROO - FLO, .12))
    col_o(f'Obs_Col_{tag}_Cote', (sx * 12.6, (FLO + ROO) / 2, -9.75), (.12, ROO - FLO, 3.5))
    col_o(f'Obs_Col_{tag}_Palier', (sx * 8.1, FLO - .1, -10.0), (1.0, .2, 1.2))
    cc = grp(f'Obs_Col_{tag}_Escalier-colonly', parent=OBS, collider=True)
    box(cc, 'Collider', I4, (sx * 6.3, (B_ + FLO) / 2 - .1, -10.15), (math.hypot(2.6, 2.5), .2, .8), Rz(sx * math.atan2(2.5, 2.6)))
for nm, p in (('Spawn_Obs_Central', (0, B_, -14.0)), ('Spawn_Obs_G', (-10.6, FLO, -10.2)), ('Spawn_Obs_D', (10.6, FLO, -10.2))):
    grp(nm, p, OBS, spawn=True)

def elec_textures():
    from PIL import ImageDraw as _D
    # breaker push-button panel (base + emissive)
    w, h = 512, 576
    im = Image.new('RGB', (w, h), (58, 60, 60)); em = Image.new('RGB', (w, h)); d = _D.Draw(im); de = _D.Draw(em)
    d.rectangle([8, 8, w - 9, h - 9], outline=(25, 25, 25), width=6)
    r_ = np.random.default_rng(6)
    for r in range(5):
        for c in range(4):
            x, y = 48 + c * 110, 40 + r * 100; on = r_.random() < .6; red = (r + c) % 3 == 0
            col_ = (230, 40, 30) if red else (40, 220, 70)
            d.rectangle([x - 6, y - 6, x + 66, y + 66], fill=(30, 30, 30))
            d.rectangle([x, y, x + 60, y + 60], fill=col_ if on else tuple(v // 4 for v in col_))
            if on: de.rectangle([x + 4, y + 4, x + 56, y + 56], fill=col_)
            d.rectangle([x, y + 70, x + 60, y + 80], fill=(200, 195, 180))
    elec_panel = (TX.grunge(im, 61, .3, .3), em)
    # status board "LOCAL ELECTRIQUE"
    w, h = 512, 704
    im = Image.new('RGB', (w, h), (18, 20, 20)); d = _D.Draw(im)
    d.rectangle([6, 6, w - 7, h - 7], outline=(150, 140, 110), width=6)
    d.rectangle([20, 20, w - 20, 100], fill=(205, 170, 40)); d.polygon([(40, 88), (70, 32), (100, 88)], fill=(20, 20, 20))
    d.text((115, 30), 'LOCAL ÉLECTRIQUE', font=TX.font(TX.ANTON, 50), fill=(20, 20, 20))
    for i, t in enumerate(['Poste de commande', 'Cellules', 'Caméras', 'Ventilation', 'Infirmerie', 'Armurerie', 'Radio', 'Vault']):
        y = 140 + i * 68
        d.rectangle([30, y + 8, 58, y + 36], outline=(200, 200, 190), width=3)
        d.text((76, y), t, font=TX.font(TX.DJB, 34), fill=(225, 225, 215))
        d.ellipse([w - 86, y + 2, w - 46, y + 42], fill=(8, 8, 8), outline=(90, 90, 90), width=3)
    status_board = TX.grunge(im, 62, .25, .25)
    # gauge face
    n = 256; im = Image.new('RGB', (n, n), (225, 220, 205)); d = _D.Draw(im)
    d.ellipse([4, 4, n - 5, n - 5], outline=(20, 20, 20), width=8)
    for k in range(11):
        a = math.pi * (1.25 - k * .15); r0, r1 = 92, 112 if k % 5 == 0 else 104
        d.line([(n / 2 + math.cos(a) * r0, n / 2 - math.sin(a) * r0), (n / 2 + math.cos(a) * r1, n / 2 - math.sin(a) * r1)], fill=(20, 20, 20), width=4)
    d.arc([30, 30, n - 30, n - 30], -40, -5, fill=(200, 30, 20), width=10)
    d.text((n / 2 - 14, n / 2 + 40), 'V', font=TX.font(TX.ANTON, 36), fill=(20, 20, 20))
    gauge = TX.grunge(im, 63, .2, .3)
    # frequencies chalkboard
    w, h = 384, 448; im = Image.new('RGB', (w, h), (22, 26, 24)); d = _D.Draw(im)
    d.rectangle([4, 4, w - 5, h - 5], outline=(110, 85, 55), width=10)
    d.text((30, 24), 'FRÉQUENCES', font=TX.font(TX.ANTON, 46), fill=(220, 220, 210))
    for i, f in enumerate(['142.750 MHz', '146.200 MHz', '151.875 MHz', '156.400 MHz', '230 V  —  50 Hz']):
        d.text((34, 110 + i * 62), f, font=TX.font(TX.MONO, 32), fill=(210, 210, 200))
    freq = TX.grunge(im, 64, .3, .3)
    # high-voltage sign
    w, h = 384, 256; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = _D.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=(232, 228, 215, 255)); d.rectangle([0, 0, w - 1, 70], fill=(200, 30, 25, 255))
    d.text((70, 6), 'DANGER', font=TX.font(TX.ANTON, 56), fill=(255, 255, 255, 255))
    d.polygon([(w / 2, 82), (w / 2 + 60, 186), (w / 2 - 60, 186)], fill=(230, 185, 30, 255), outline=(15, 15, 15))
    d.polygon([(w / 2 + 6, 100), (w / 2 - 14, 150), (w / 2 + 2, 150), (w / 2 - 8, 180), (w / 2 + 18, 136), (w / 2 + 2, 136)], fill=(15, 15, 15))
    d.text((40, 196), 'HAUTE TENSION 400 V', font=TX.font(TX.ANTON, 40), fill=(20, 20, 20, 255))
    ht = TX.grunge(im, 65, .25, .2)
    return elec_panel, status_board, gauge, freq, ht

(_ep, _epe), _sb, _gf, _fq, _ht = elec_textures()
S_.material('Panneau_Boutons_Elec', tex=tex('elec_panel', _ep), emis=(1, 1, 1), emis_tex=tex('elec_panel_em', _epe), emis_strength=2.2, rough=.5, metal=.3)
S_.material('Tableau_Statut_Elec', tex=tex('elec_status', _sb), emis=(.35, .35, .35), emis_tex=tex('elec_status', _sb), rough=.6)
S_.material('Cadran_Voltmetre', tex=tex('gauge_face', _gf), emis=(.25, .25, .22), emis_tex=tex('gauge_face', _gf), rough=.3)
S_.material('Tableau_Frequences', tex=tex('freq_board', _fq), rough=.9)
S_.material('Panneau_Haute_Tension', tex=tex('ht_sign', _ht, 'PNG'), rough=.6, alpha='MASK')
S_.material('Cuivre', color=(.72, .42, .25), metal=1, rough=.35)
S_.material('Rouge_Extincteur', color=(.55, .03, .02), metal=.2, rough=.35)


def interior_electrical(F, g, u0, u1, y0, depth):
    """Local électrique (zone 6) — salle 'fully électrique'. F = LEFT frame, u along wall, c<0 into room."""
    D = depth
    def FL(c): return C(F, T(u0 + .1, 0, c), Ry(pi / 2))       # left side wall, local x -> deeper, z -> room
    def FR(c): return C(F, T(u1 - .1, 0, c), Ry(-pi / 2))      # right side wall
    def W(a, y, c): return C(F, T(a, y, c))[:3, 3]
    # ---- floor & ceiling details
    box(g, 'Rubber_Black', F, (6.0, y0 + .01, -D + 1.35), (5.8, .02, 1.1))
    box(g, 'Hazard_Stripes', F, (6.0, y0 + .012, -D + 2.0), (5.8, .015, .08))
    box(g, 'Metal_Dark', F, ((u0 + u1) / 2, y0 + .02, -3.2), (u1 - u0 - .3, .04, .35))          # cable channel cover
    box(g, 'Light_Red', F, ((u0 + u1) / 2, y0 + 3.72, -2.4), (u1 - u0 - 1.2, .04, .05))
    for a in (3.2, 7.8):
        box(g, 'Metal_Dark', F, (a, y0 + 3.45, -D / 2), (.35, .05, D - .3))
        for c in np.arange(-.6, -D + .4, -1.6): catenary(g, W(a - .1, y0 + 3.43, c), W(a + .1, y0 + 3.43, c - 1.4), .18)
    pipe_run(g, 'Pipe_Black', [W(u0 + .3, y0 + 3.0, -D + .25), W(u1 - .3, y0 + 3.0, -D + .25)], .07, 2)
    pipe_run(g, 'Cuivre', [W(u0 + .3, y0 + 3.2, -D + .2), W(u1 - .3, y0 + 3.2, -D + .2)], .03, 3)
    # ---- back wall: main switchgear + main lever, 4 cabinets, gauge cabinet
    mg = grp('Tableau_General_Elec', tuple(W(3.1, y0, -D + .35)), g, interactive='switchgear')
    box(mg, 'Door_Grey', F, (3.1, y0 + 1.2, -D + .35), (1.55, 2.4, .65))
    for y in np.arange(y0 + .25, y0 + .85, .1): box(mg, 'Metal_Dark', F, (3.1, y, -D + .68), (1.3, .03, .03))
    quad(mg, 'Panneau_Haute_Tension', F, (3.1, y0 + 1.75, -D + .68), .7, .47)
    box(mg, 'Metal_Dark', F, (3.1, y0 + 2.48, -D + .35), (1.6, .16, .7))
    beacon('Gyrophare_Elec', g, W(3.1, y0 + 2.56, -D + .4))
    piv = W(3.9, y0 + 1.25, -D + .45)
    box(mg, 'Metal_Dark', F, (3.9, y0 + 1.25, -D + .45), (.06, .5, .3))
    box(mg, 'Cuivre', F, (3.95, y0 + 1.45, -D + .45), (.04, .06, .2)); box(mg, 'Cuivre', F, (3.95, y0 + 1.05, -D + .45), (.04, .06, .2))
    lv = grp('Levier_Principal_Elec', tuple(piv), g, interactive='lever', state='off', axis_vec=[round(float(v), 4) for v in C(F, Ry(0))[:3, 0]], angle_on=-1.4, angle_off=0.0, role='courant_general')
    cyl(lv, 'Cuivre', I4, piv + C(F, Ry(0))[:3, 0] * .05, piv + C(F, Ry(0))[:3, 0] * .05 + [0, .55, 0], .025, 8)
    box(lv, 'Pipe_Red', I4, tuple(piv + C(F, Ry(0))[:3, 0] * .05 + [0, .62, 0]), (.08, .16, .08))
    for i in range(4):
        a = 4.45 + i * .95; cg = grp(f'Armoire_Elec_{i + 1:02d}', tuple(W(a, y0, -D + .35)), g, interactive='cabinet')
        box(cg, 'Door_Grey', F, (a, y0 + 1.1, -D + .35), (.9, 2.2, .6))
        box(cg, 'Metal_Dark', F, (a, y0 + 2.25, -D + .35), (.95, .1, .65))
        for y in (y0 + .2, y0 + .32): box(cg, 'Metal_Dark', F, (a, y, -D + .66), (.7, .03, .02))
        if i % 2 == 0:
            quad(cg, 'Panneau_Boutons_Elec', F, (a, y0 + 1.35, -D + .655), .78, .88)
            for j in range(2):
                button(f'Bouton_Elec_{i + j + 1:02d}', cg, C(F, T(a - .2 + j * .4, y0 + .78, -D + .655), Rx(pi / 2)), 'red' if j else 'green')
            led(f'LED_Armoire_Elec_{i + 1:02d}', cg, W(a + .32, y0 + 1.95, -D + .67), 'green' if i == 0 else 'red', .022)
        else:
            quad(cg, 'Breaker_Cabinet', F, (a, y0 + 1.1, -D + .652), .82, 2.0)
            dg = grp(f'Armoire_Elec_{i + 1:02d}_Porte', tuple(W(a - .45, y0, -D + .67)), cg, interactive='door', mode='swing', axis='y', swing=-1.5, locked=False)
            box(dg, 'Door_Grey', F, (a, y0 + 1.1, -D + .67), (.88, 2.1, .03))
            box(dg, 'Chrome', F, (a + .36, y0 + 1.1, -D + .7), (.03, .18, .03))
            quad(dg, 'Danger_Sign', F, (a, y0 + 1.6, -D + .686), .3, .3)
            for y in (y0 + .35, y0 + 1.85): box(dg, 'Metal_Dark', F, (a, y, -D + .688), (.6, .02, .01))
        cyl(cg, 'Pipe_Black', F, (a - .2, y0 + 2.3, -D + .3), (a - .2, y0 + 3.45, -D + .3), .04, 8)
        cyl(cg, 'Pipe_Black', F, (a + .2, y0 + 2.3, -D + .3), (a + .2, y0 + 3.45, -D + .3), .03, 8)
    a5 = 8.65; c5 = grp('Armoire_Elec_05', tuple(W(a5, y0, -D + .35)), g, interactive='cabinet')
    box(c5, 'Door_Grey', F, (a5, y0 + 1.1, -D + .35), (1.4, 2.2, .6))
    for y in np.arange(y0 + 1.6, y0 + 2.1, .08): box(c5, 'Metal_Dark', F, (a5, y, -D + .66), (1.1, .03, .02))
    for j in range(3):
        gx = a5 - .45 + j * .45; gp = W(gx, y0 + 1.15, -D + .66)
        S_.add(c5, 'Metal_Dark', cyl_geom(.17, .17, .05, 24), C(F, T(gx, y0 + 1.15, -D + .66), Rx(pi / 2)))
        quad(c5, 'Cadran_Voltmetre', F, (gx, y0 + 1.15, -D + .688), .3, .3)
        ng = grp(f'Aiguille_Voltmetre_{j + 1:02d}', tuple(W(gx, y0 + 1.15, -D + .7)), c5, interactive='gauge', axis_vec=[round(float(v), 4) for v in C(F, Ry(0))[:3, 2]], value=.6, angle_min=1.0, angle_max=-1.0)
        box(ng, 'Pipe_Red', F, (gx, y0 + 1.15 + .055, -D + .7), (.012, .11, .006))
        sph(ng, 'Metal_Dark', I4, W(gx, y0 + 1.15, -D + .705), .012, 6, 4)
    quad(c5, 'Panneau_Haute_Tension', F, (a5, y0 + .55, -D + .655), .5, .33)
    # ---- right wall: status board + 8 LEDs, fuse box, knife switches, phone, junction boxes
    SB = FR(-5.0)
    sb = grp('Tableau_Statut_Elec', tuple(C(SB, T(0, y0 + 1.75, .06))[:3, 3]), g, interactive='screen', content='statut_elec')
    box(sb, 'Metal_Dark', SB, (0, y0 + 1.75, .03), (1.36, 1.84, .06))
    quad(sb, 'Tableau_Statut_Elec', SB, (0, y0 + 1.75, .065), 1.28, 1.76)
    for i in range(8):
        yy = y0 + 1.75 + .88 - (140 + i * 68 + 22) / 704 * 1.76
        led(f'LED_Elec_{i + 1:02d}', sb, C(SB, T(.64 - (66 / 512) * 1.28, yy, .08))[:3, 3], ['green', 'green', 'red', 'green', 'amber', 'red', 'green', 'red'][i], .028)
    box(g, 'Light_Red', SB, (0, y0 + 2.75, .1), (1.2, .05, .05)); box(g, 'Metal_Dark', SB, (0, y0 + 2.75, .06), (1.3, .1, .06))
    FB = FR(-3.25)
    fb = grp('Boitier_Fusibles', tuple(C(FB, T(0, y0 + 1.5, .1))[:3, 3]), g, interactive='fuse_box')
    box(fb, 'Door_Grey', FB, (0, y0 + 1.5, .06), (.62, .72, .12)); box(fb, 'Metal_Dark', FB, (0, y0 + 1.5, .121), (.56, .66, .005))
    for k in range(4):
        sx_ = -.2 + k * .133; sp = C(FB, T(sx_, y0 + 1.5, .13))[:3, 3]
        box(fb, 'Plastic_Dark', FB, (sx_, y0 + 1.5, .125), (.07, .36, .02))
        if k < 3:
            fu = grp(f'Fusible_{k + 1:02d}', tuple(sp), fb, interactive='fuse', present=True)
            cyl(fu, 'Plastic_Beige', FB, (sx_, y0 + 1.36, .15), (sx_, y0 + 1.64, .15), .025, 10)
            for yy in (y0 + 1.36, y0 + 1.64): cyl(fu, 'Chrome', FB, (sx_, yy - .02, .15), (sx_, yy + .02, .15), .028, 10)
        else:
            grp('Fusible_Slot_04', tuple(sp), fb, interactive='fuse_slot', accepts='fusible_30a', present=False)
            for yy in (y0 + 1.36, y0 + 1.64): cyl(fb, 'Cuivre', FB, (sx_ - .02, yy, .15), (sx_ + .02, yy, .15), .01, 6)
    dfb = grp('Boitier_Fusibles_Porte', tuple(C(FB, T(-.31, y0 + 1.5, .125))[:3, 3]), fb, interactive='door', mode='swing', axis='y', swing=1.7, locked=False)
    box(dfb, 'Door_Grey', FB, (0, y0 + 1.5, .135), (.6, .7, .02)); quad(dfb, 'Danger_Sign', FB, (0, y0 + 1.58, .146), .22, .22)
    box(dfb, 'Chrome', FB, (.26, y0 + 1.5, .15), (.02, .1, .02))
    KS = FR(-1.9)
    box(g, 'Metal_Dark', KS, (0, y0 + 1.35, .04), (1.25, .7, .08)); box(g, 'Hazard_Stripes', KS, (0, y0 + 1.72, .085), (1.25, .05, .01))
    for k in range(4):
        kx = -.45 + k * .3; p = C(KS, T(kx, y0 + 1.2, .14))[:3, 3]
        box(g, 'Plastic_Dark', KS, (kx, y0 + 1.3, .1), (.16, .44, .04))
        for yy in (y0 + 1.18, y0 + 1.48): box(g, 'Cuivre', KS, (kx, yy, .13), (.08, .04, .03))
        ks = grp(f'Levier_Elec_{k + 1:02d}', tuple(p), g, interactive='lever', state='on' if k < 3 else 'off', axis_vec=[round(float(v), 4) for v in KS[:3, 0]], angle_on=0.0, angle_off=2.6, role=f'disjoncteur_{k + 1}')
        cyl(ks, 'Cuivre', KS, (kx, y0 + 1.2, .14), (kx, y0 + 1.48, .14), .012, 6)
        box(ks, 'Rubber_Black', KS, (kx, y0 + 1.52, .14), (.12, .05, .05))
        led(f'LED_Levier_Elec_{k + 1:02d}', g, C(KS, T(kx, y0 + 1.6, .1))[:3, 3], 'green' if k < 3 else 'red', .016)
    box(g, 'Plastic_Dark', FR(-.9), (0, y0 + 1.45, .06), (.2, .3, .1)); cyl(g, 'Rubber_Black', FR(-.9), (-.04, y0 + 1.45, .13), (.04, y0 + 1.6, .13), .03, 8)
    for c, y in ((-4.0, y0 + .7), (-6.0, y0 + .75)): box(g, 'Door_Grey', FR(c), (0, y, .08), (.3, .36, .14)); cyl(g, 'Pipe_Black', FR(c), (0, y + .18, .08), (0, y0 + 3.45, .08), .025, 6)
    # ---- left wall: radio / measurement station (reference image 2)
    DC = -2.25; DB = C(FL(DC), T(0, y0, .45))
    desk(g, DB, 2.9, .8)
    box(g, 'Metal_Dark', DB, (0, 1.35, -.42), (2.9, 1.2, .04))
    st = grp('Poste_Radio_Mesure', tuple(C(DB, T(0, .76, 0))[:3, 3]), g, interactive='station')
    for j, (dx, w_, h_, m_) in enumerate(((-1.05, .55, .38, 'Olive_Drab'), (-.4, .6, .5, 'Metal_Steel'), (.95, .55, .42, 'Olive_Drab'))):
        box(st, m_, DB, (dx, .76 + h_ / 2, -.17), (w_, h_, .4))
        quad(st, 'Panel_Buttons', DB, (dx, .76 + h_ / 2, .031), w_ - .06, h_ - .06)
        for q in range(2): S_.add(st, 'Plastic_Dark', cyl_geom(.03, .03, .03, 12), C(DB, T(dx - .12 + q * .24, .76 + .08, .045), Rx(pi / 2)))
    box(st, 'Plastic_Beige', DB, (-.4, 1.53, -.2), (.5, .26, .36))
    S_.add(st, 'Metal_Dark', cyl_geom(.1, .1, .03, 20), C(DB, T(-.55, 1.53, -.01), Rx(pi / 2))); quad(st, 'Cadran_Voltmetre', DB, (-.55, 1.53, .006), .17, .17)
    box(st, 'Plastic_Dark', DB, (.3, .76 + .21, -.12), (.5, .42, .36))
    screen('Ecran_Oscilloscope', st, C(DB, T(.3, .76 + .23, .061)), .36, .27, 'wave')
    box(g, 'Plastic_Dark', DB, (.3, .79, .2), (.45, .02, .15))
    desk_lamp(g, C(DB, T(1.25, .76, .1), Ry(-2.2)))
    box(g, 'Plastic_Dark', DB, (-.1, .8, .22), (.2, .06, .14)); cyl(g, 'Plastic_Dark', DB, (-.17, .86, .22), (-.03, .86, .22), .02, 6)
    for k in range(3): quad(g, 'Paper', C(DB, T(-.8 + k * .3, .767, .22), Rx(-pi / 2), Rz(rng.random() - .5)), (0, 0, 0), .21, .29)
    mug(g, C(DB, T(.75, .76, .25))); chair(g, C(FL(DC), T(.2, y0, 1.35), Ry(pi)))
    quad(g, 'World_Map', FL(-1.4), (0, y0 + 2.35, .03), 1.6, .8)
    quad(g, 'Tableau_Frequences', FL(-3.35), (0, y0 + 2.3, .03), .75, .88)
    box(g, 'Metal_Dark', FL(-1.4), (0, y0 + 2.92, .08), (.5, .04, .25)); box(g, 'Light_Warm', FL(-1.4), (0, y0 + 2.89, .08), (.4, .02, .12))
    # ---- back-left: transformer, front: cable drum, toolbox, extinguisher, HT signs
    tr = grp('Transformateur_Elec', tuple(W(u0 + .55, y0, -4.6)), g, interactive='transformer')
    box(tr, 'Pipe_Black', F, (u0 + .55, y0 + .65, -4.6), (.8, 1.3, 1.0))
    for k in range(7): box(tr, 'Metal_Dark', F, (u0 + .97, y0 + .65, -4.25 - k * .12), (.06, 1.1, .04))
    for k in range(3): S_.add(tr, 'Plastic_Beige', cyl_geom(.06, .04, .3, 10), T(*W(u0 + .4 + k * .15, y0 + 1.45, -4.6)))
    quad(tr, 'Panneau_Haute_Tension', C(F, T(u0 + 1.0, y0 + .95, -4.6), Ry(pi / 2)), (0, 0, 0), .45, .3)
    cb = W(7.2, y0 + .45, -1.3)
    S_.add(g, 'Olive_Drab', cyl_geom(.45, .45, .06, 24), C(T(*(cb + C(F, Ry(0))[:3, 0] * .3)), align_y(C(F, Ry(0))[:3, 0])))
    S_.add(g, 'Olive_Drab', cyl_geom(.45, .45, .06, 24), C(T(*(cb - C(F, Ry(0))[:3, 0] * .3)), align_y(C(F, Ry(0))[:3, 0])))
    S_.add(g, 'Rubber_Black', cyl_geom(.3, .3, .54, 20), C(T(*cb), align_y(C(F, Ry(0))[:3, 0])))
    box(g, 'Pipe_Red', F, (5.6, y0 + .15, -1.0), (.5, .3, .25)); box(g, 'Metal_Dark', F, (5.6, y0 + .33, -1.0), (.3, .04, .04))
    ex = W(u1 - .35, y0, -.55)
    S_.add(g, 'Rouge_Extincteur', cyl_geom(.09, .09, .5, 14), T(*(ex + [0, .25, 0]))); S_.add(g, 'Rubber_Black', cyl_geom(.03, .03, .12, 8), T(*(ex + [0, .56, 0])))
    quad(g, 'Panneau_Haute_Tension', FL(-5.6), (0, y0 + 1.9, .02), .55, .37)

S_.material('Screen_K_gen', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_gen', text_screen(['ETAT ...... ARRET', 'CARBURANT .. 18 %', 'TENSION .... 0 V', 'HUILE ...... OK', 'TEMP. ...... 21 C'], [R_, A_, R_, G_, G_], bg=(16, 10, 2), title='GENERATEUR G-1')), emis_strength=1.8, rough=.2)
S_.material('Screen_K_distrib', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_distrib', text_screen(['S1 POSTE ..... 42 A', 'S2 CELLULES .. 18 A', 'S3 CAMERAS ... 07 A', 'S4 VENTIL. ... 00 A', 'S5 INFIRM. ... 00 A', 'S6 VAULT ..... 00 A'], [G_, G_, G_, R_, R_, R_], title='DISTRIBUTION')), emis_strength=1.8, rough=.2)
S_.material('Screen_K_charge', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_charge', text_screen(['BANC A ..... 64 %', 'BANC B ..... 12 %', 'BANC C ..... 00 %'], [G_, A_, R_], bg=(4, 16, 8), title='BATTERIES')), emis_strength=1.8, rough=.2)

def rotary(name, parent, B, state=0):
    """rotary selector: B local z = panel normal"""
    piv = _W(B, (0, 0, .03))
    S_.add(parent, 'Metal_Dark', cyl_geom(.06, .06, .02, 16), C(B, T(0, 0, .01), Rx(pi / 2)))
    g_ = grp(name, tuple(piv), parent, interactive='rotary', state=state, positions=[-1.0, 0.0, 1.0],
             axis_vec=[round(float(v), 4) for v in B[:3, 2] / np.linalg.norm(B[:3, 2])])
    S_.add(g_, 'Plastic_Dark', cyl_geom(.035, .03, .05, 14), C(B, T(0, 0, .045), Rx(pi / 2)))
    box(g_, 'Plastic_Beige', B, (0, .02, .072), (.012, .05, .006))
    return g_

def gauge(name, parent, B, r=.15):
    S_.add(parent, 'Metal_Dark', cyl_geom(r + .02, r + .02, .05, 24), C(B, T(0, 0, .0), Rx(pi / 2)))
    quad(parent, 'Cadran_Voltmetre', B, (0, 0, .027), r * 1.8, r * 1.8)
    g_ = grp(name, tuple(_W(B, (0, 0, .035))), parent, interactive='gauge', value=.5, angle_min=1.0, angle_max=-1.0,
             axis_vec=[round(float(v), 4) for v in B[:3, 2] / np.linalg.norm(B[:3, 2])])
    box(g_, 'Pipe_Red', B, (0, r * .37, .035), (.01, r * .74, .005)); sph(g_, 'Metal_Dark', I4, _W(B, (0, 0, .038)), .01, 6, 4)
    return g_

def interior_electrical(F, g, u0, u1, y0, depth):
    """Local électrique (zone 6) — built directly at final (x2) size: 16 m x 14 m."""
    E = C(F, T(u0 - 4.0, 0, 0))          # content authored with u in 4..20 -> room u0..u1
    _elec(E, g, 4.0, 4.0 + (u1 - u0), y0, depth)

def _elec(E, g, U0, U1, y0, D):
    W = lambda a, y, c: _W(E, (a, y, c))
    FL = lambda c: C(E, T(U0, 0, c), Ry(pi / 2))       # left wall face (local x -> deeper, z -> room)
    FR = lambda c: C(E, T(U1, 0, c), Ry(-pi / 2))      # right wall face (local x -> facade, z -> room)
    BK = lambda a: C(E, T(a, 0, -D))                   # back wall face (z -> room)
    uax = [round(float(v), 4) for v in E[:3, 0]]
    # ================= floor / ceiling
    box(g, 'Rubber_Black', E, ((U0 + U1) / 2, y0 + .01, -D + 1.5), (U1 - U0 - .8, .02, 1.3))
    box(g, 'Hazard_Stripes', E, ((U0 + U1) / 2, y0 + .012, -D + 2.25), (U1 - U0 - .8, .015, .1))
    for c in (-3.3, -9.3): box(g, 'Metal_Dark', E, ((U0 + U1) / 2, y0 + .02, c), (U1 - U0 - .6, .04, .4))
    for c in (-4.6, -10.0): box(g, 'Light_Red', E, ((U0 + U1) / 2, y0 + 3.72, c), (U1 - U0 - 2.0, .04, .05))
    for a in (7.0, 12.0, 17.0):
        box(g, 'Metal_Dark', E, (a, y0 + 3.45, -D / 2), (.4, .05, D - 1.6))
        for c in np.arange(-1.6, -D + 1.0, -1.8): catenary(g, W(a - .12, y0 + 3.43, c), W(a + .12, y0 + 3.43, c - 1.6), .2)
    for a in (8.0, 16.0):
        for c in (-6.5, -11.0): box(g, 'Metal_Dark', E, (a, y0 + 3.74, c), (1.5, .06, .3)); box(g, 'Light_Cool', E, (a, y0 + 3.7, c), (1.35, .04, .16))
    box(g, 'Metal_Dark', E, ((U0 + U1) / 2, y0 + 3.3, -D + .35), (U1 - U0 - .6, .35, .5))        # bus duct
    for k in range(3):
        box(g, 'Cuivre', E, (9.5, y0 + 2.85 + k * .12, -D + .12), (10.2, .05, .02))
    for a in np.arange(5.0, 14.6, 1.6): S_.add(g, 'Plastic_Beige', cyl_geom(.03, .03, .4, 8), C(E, T(a, y0 + 2.97, -D + .1), Rx(pi / 2)))
    pipe_run(g, 'Pipe_Black', [W(U0 + .3, y0 + 3.05, -D + .7), W(U1 - .3, y0 + 3.05, -D + .7)], .07, 2.5)

    # ================= BACK ROW : main switchgear, 8 cabinets, gauges, batteries
    MB = BK(5.6)
    mg = grp('Tableau_General_Elec', tuple(W(5.6, y0, -D + .4)), g, interactive='switchgear', state='off')
    box(mg, 'Door_Grey', MB, (0, y0 + 1.3, .42), (2.4, 2.6, .84)); box(mg, 'Metal_Dark', MB, (0, y0 + 2.68, .42), (2.5, .16, .9))
    for y in np.arange(y0 + .25, y0 + .9, .1): box(mg, 'Metal_Dark', MB, (0, y, .85), (2.0, .03, .03))
    quad(mg, 'Panneau_Haute_Tension', MB, (-.55, y0 + 1.85, .845), .8, .53)
    for j in range(3): gauge(f'Aiguille_General_{j + 1:02d}', mg, C(MB, T(.35 + j * .38, y0 + 1.9, .845)), .13)
    for j in range(4): led(f'LED_General_{j + 1:02d}', mg, _W(MB, (.3 + j * .25, y0 + 1.45, .86)), 'red' if j == 0 else 'off', .022)
    beacon('Gyrophare_Elec', g, W(5.6, y0 + 2.77, -D + .45))
    piv = W(6.85, y0 + 1.4, -D + .55)
    box(mg, 'Metal_Dark', E, (6.83, y0 + 1.4, -D + .55), (.06, .7, .36))
    for dy in (-.22, .22): box(mg, 'Cuivre', E, (6.88, y0 + 1.4 + dy, -D + .55), (.04, .07, .24))
    lv = grp('Levier_Principal_Elec', tuple(piv), g, interactive='lever', state='off', axis_vec=uax, angle_on=-1.4, angle_off=0.0, role='courant_general')
    cyl(lv, 'Cuivre', I4, piv + E[:3, 0] * .06, piv + E[:3, 0] * .06 + [0, .7, 0], .03, 10)
    box(lv, 'Pipe_Red', I4, tuple(piv + E[:3, 0] * .06 + [0, .78, 0]), (.1, .2, .1))
    for i in range(8):
        a = 7.5 + i * .95; B = BK(a)
        cg = grp(f'Armoire_Elec_{i + 1:02d}', tuple(W(a, y0, -D + .35)), g, interactive='cabinet')
        box(cg, 'Door_Grey', B, (0, y0 + 1.15, .32), (.9, 2.3, .64)); box(cg, 'Metal_Dark', B, (0, y0 + 2.35, .32), (.95, .1, .68))
        for y in (y0 + .2, y0 + .32): box(cg, 'Metal_Dark', B, (0, y, .645), (.7, .03, .02))
        if i % 2 == 0:
            quad(cg, 'Panneau_Boutons_Elec', B, (0, y0 + 1.4, .646), .78, .88)
            button(f'Bouton_Elec_{i // 2 * 2 + 1:02d}', cg, C(B, T(-.2, y0 + .8, .646), Rx(pi / 2)), 'green')
            button(f'Bouton_Elec_{i // 2 * 2 + 2:02d}', cg, C(B, T(.2, y0 + .8, .646), Rx(pi / 2)), 'red')
            led(f'LED_Armoire_Elec_{i + 1:02d}', cg, _W(B, (.32, y0 + 2.02, .66)), 'green' if i == 0 else 'red', .022)
        else:
            quad(cg, 'Breaker_Cabinet', B, (0, y0 + 1.15, .642), .82, 2.1)
            dg = grp(f'Armoire_Elec_{i + 1:02d}_Porte', tuple(W(a - .45, y0, -D + .66)), cg, interactive='door', mode='swing', axis='y', swing=-1.5, locked=False)
            box(dg, 'Door_Grey', B, (0, y0 + 1.15, .66), (.88, 2.2, .03)); box(dg, 'Chrome', B, (.36, y0 + 1.15, .69), (.03, .18, .03))
            quad(dg, 'Danger_Sign', B, (0, y0 + 1.7, .676), .3, .3)
            for y in (y0 + .35, y0 + 1.95): box(dg, 'Metal_Dark', B, (0, y, .678), (.6, .02, .01))
        for dx, r in ((-.2, .045), (.2, .035)): cyl(cg, 'Pipe_Black', B, (dx, y0 + 2.4, .3), (dx, y0 + 3.45, .3), r, 8)
    GB = BK(15.6)
    c9 = grp('Armoire_Elec_09', tuple(W(15.6, y0, -D + .35)), g, interactive='cabinet')
    box(c9, 'Door_Grey', GB, (0, y0 + 1.15, .32), (1.6, 2.3, .64))
    for y in np.arange(y0 + 1.75, y0 + 2.2, .08): box(c9, 'Metal_Dark', GB, (0, y, .645), (1.3, .03, .02))
    for j in range(3): gauge(f'Aiguille_Voltmetre_{j + 1:02d}', c9, C(GB, T(-.5 + j * .5, y0 + 1.2, .645)), .17)
    quad(c9, 'Panneau_Haute_Tension', GB, (0, y0 + .55, .645), .55, .37)
    BB = BK(18.3)
    bt = grp('Baie_Batteries', tuple(W(18.3, y0, -D + .4)), g, interactive='battery_bank', charge=[.64, .12, 0.0])
    for x in (-1.25, 1.25):
        for z in (.05, .75): box(bt, 'Metal_Dark', BB, (x, y0 + 1.1, z), (.06, 2.2, .06))
    for r_ in range(3):
        y = y0 + .15 + r_ * .7
        box(bt, 'Metal_Dark', BB, (0, y, .4), (2.56, .04, .8))
        for b in range(4):
            bx = -.9 + b * .6
            box(bt, 'Plastic_Dark', BB, (bx, y + .2, .4), (.5, .36, .6))
            for t, m in ((-.12, 'LED_Red'), (.12, 'Metal_Dark')): cyl(bt, m, BB, (bx + t, y + .38, .55), (bx + t, y + .43, .55), .025, 8)
        catenary(bt, _W(BB, (-.9, y + .43, .55)), _W(BB, (.9, y + .43, .55)), .05, 'Pipe_Red', .01)
        led(f'LED_Batterie_{r_ + 1:02d}', bt, _W(BB, (1.15, y + .3, .82)), ['green', 'amber', 'red'][r_], .022)
    screen('Ecran_Charge_Batteries', bt, C(BB, T(0, y0 + 2.45, .6), Rx(-.1)), .9, .45, 'charge')
    box(bt, 'Metal_Dark', BB, (0, y0 + 2.45, .55), (1.0, .55, .08))

    # ================= RIGHT WALL : status board, fuse box (6), knife switches, emergency stop, phone
    SB = FR(-9.0)
    sb = grp('Tableau_Statut_Elec', tuple(_W(SB, (0, y0 + 1.75, .06))), g, interactive='screen', content='statut_elec')
    box(sb, 'Metal_Dark', SB, (0, y0 + 1.75, .03), (1.36, 1.84, .06)); quad(sb, 'Tableau_Statut_Elec', SB, (0, y0 + 1.75, .065), 1.28, 1.76)
    for i in range(8):
        yy = y0 + 1.75 + .88 - (140 + i * 68 + 22) / 704 * 1.76
        led(f'LED_Elec_{i + 1:02d}', sb, _W(SB, (.64 - (66 / 512) * 1.28, yy, .08)), ['green', 'green', 'red', 'green', 'amber', 'red', 'green', 'red'][i], .028)
    box(g, 'Light_Red', SB, (0, y0 + 2.75, .1), (1.2, .05, .05)); box(g, 'Metal_Dark', SB, (0, y0 + 2.75, .06), (1.3, .1, .06))
    FB = FR(-6.4)
    fb = grp('Boitier_Fusibles', tuple(_W(FB, (0, y0 + 1.5, .1))), g, interactive='fuse_box')
    box(fb, 'Door_Grey', FB, (0, y0 + 1.5, .06), (.9, .75, .12)); box(fb, 'Metal_Dark', FB, (0, y0 + 1.5, .121), (.84, .69, .005))
    for k in range(6):
        sx_ = -.33 + k * .132; sp = _W(FB, (sx_, y0 + 1.5, .13))
        box(fb, 'Plastic_Dark', FB, (sx_, y0 + 1.5, .125), (.07, .38, .02))
        if k < 5:
            fu = grp(f'Fusible_{k + 1:02d}', tuple(sp), fb, interactive='fuse', present=True)
            cyl(fu, 'Plastic_Beige', FB, (sx_, y0 + 1.36, .15), (sx_, y0 + 1.64, .15), .025, 10)
            for yy in (y0 + 1.36, y0 + 1.64): cyl(fu, 'Chrome', FB, (sx_, yy - .02, .15), (sx_, yy + .02, .15), .028, 10)
        else:
            grp('Fusible_Slot_06', tuple(sp), fb, interactive='fuse_slot', accepts='fusible_30a', present=False)
            for yy in (y0 + 1.36, y0 + 1.64): cyl(fb, 'Cuivre', FB, (sx_ - .02, yy, .15), (sx_ + .02, yy, .15), .01, 6)
    dfb = grp('Boitier_Fusibles_Porte', tuple(_W(FB, (-.45, y0 + 1.5, .125))), fb, interactive='door', mode='swing', axis='y', swing=1.7, locked=False)
    box(dfb, 'Door_Grey', FB, (0, y0 + 1.5, .135), (.88, .73, .02)); quad(dfb, 'Danger_Sign', FB, (0, y0 + 1.6, .146), .24, .24)
    box(dfb, 'Chrome', FB, (.4, y0 + 1.5, .15), (.02, .1, .02))
    KS = FR(-4.0)
    box(g, 'Metal_Dark', KS, (0, y0 + 1.35, .04), (1.25, .7, .08)); box(g, 'Hazard_Stripes', KS, (0, y0 + 1.72, .085), (1.25, .05, .01))
    for k in range(4):
        kx = -.45 + k * .3; p = _W(KS, (kx, y0 + 1.2, .14))
        box(g, 'Plastic_Dark', KS, (kx, y0 + 1.3, .1), (.16, .44, .04))
        for yy in (y0 + 1.18, y0 + 1.48): box(g, 'Cuivre', KS, (kx, yy, .13), (.08, .04, .03))
        ks = grp(f'Levier_Elec_{k + 1:02d}', tuple(p), g, interactive='lever', state='on' if k < 3 else 'off', axis_vec=[round(float(v), 4) for v in KS[:3, 0]], angle_on=0.0, angle_off=2.6, role=f'disjoncteur_{k + 1}')
        cyl(ks, 'Cuivre', KS, (kx, y0 + 1.2, .14), (kx, y0 + 1.48, .14), .012, 6); box(ks, 'Rubber_Black', KS, (kx, y0 + 1.52, .14), (.12, .05, .05))
        led(f'LED_Levier_Elec_{k + 1:02d}', g, _W(KS, (kx, y0 + 1.6, .1)), 'green' if k < 3 else 'red', .016)
    EB = FR(-2.2)
    box(g, 'Yellow_Paint', EB, (0, y0 + 1.45, .07), (.3, .3, .14))
    eg = grp('Bouton_Arret_Urgence', tuple(_W(EB, (0, y0 + 1.45, .15))), g, interactive='button', role='arret_urgence', color='red', press_depth=.02,
             press_axis=[round(float(v), 4) for v in EB[:3, 2]])
    S_.add(eg, 'LED_Red', cyl_geom(.08, .06, .07, 18), C(EB, T(0, y0 + 1.45, .175), Rx(pi / 2)))
    quad(g, 'Panneau_Haute_Tension', EB, (0, y0 + 1.9, .02), .45, .3)
    box(g, 'Plastic_Dark', FR(-1.5), (0, y0 + 1.45, .06), (.2, .3, .1)); cyl(g, 'Rubber_Black', FR(-1.5), (-.04, y0 + 1.45, .13), (.04, y0 + 1.6, .13), .03, 8)
    for c, y in ((-11.0, y0 + .7), (-12.4, y0 + .75)):
        box(g, 'Door_Grey', FR(c), (0, y, .08), (.32, .38, .14)); cyl(g, 'Pipe_Black', FR(c), (0, y + .2, .08), (0, y0 + 3.45, .08), .03, 6)

    # ================= LEFT WALL : radio / measurement station + 2 transformers
    DC = -4.0; DB = C(FL(DC), T(0, y0, .45))
    desk(g, DB, 2.9, .8)
    box(g, 'Metal_Dark', DB, (0, 1.35, -.42), (2.9, 1.2, .04))
    st = grp('Poste_Radio_Mesure', tuple(_W(DB, (0, .76, 0))), g, interactive='station')
    for j, (dx, w_, h_, m_) in enumerate(((-1.05, .55, .38, 'Olive_Drab'), (-.4, .6, .5, 'Metal_Steel'), (.95, .55, .42, 'Olive_Drab'))):
        box(st, m_, DB, (dx, .76 + h_ / 2, -.17), (w_, h_, .4)); quad(st, 'Panel_Buttons', DB, (dx, .76 + h_ / 2, .031), w_ - .06, h_ - .06)
        for q in range(2): rotary(f'Bouton_Radio_{j * 2 + q + 1:02d}', st, C(DB, T(dx - .12 + q * .24, .76 + .08, .031)))
    box(st, 'Plastic_Beige', DB, (-.4, 1.53, -.2), (.5, .26, .36)); gauge('Aiguille_Radio', st, C(DB, T(-.55, 1.53, -.01)), .09)
    box(st, 'Plastic_Dark', DB, (.3, .76 + .21, -.12), (.5, .42, .36))
    screen('Ecran_Oscilloscope', st, C(DB, T(.3, .76 + .23, .061)), .36, .27, 'wave')
    box(g, 'Plastic_Dark', DB, (.3, .79, .2), (.45, .02, .15))
    desk_lamp(g, C(DB, T(1.25, .76, .1), Ry(-2.2)))
    box(g, 'Plastic_Dark', DB, (-.1, .8, .22), (.2, .06, .14)); cyl(g, 'Plastic_Dark', DB, (-.17, .86, .22), (-.03, .86, .22), .02, 6)
    for k in range(3): quad(g, 'Paper', C(DB, T(-.8 + k * .3, .767, .22), Rx(-pi / 2), Rz(rng.random() - .5)), (0, 0, 0), .21, .29)
    mug(g, C(DB, T(.75, .76, .25))); chair(g, C(FL(DC), T(.2, y0, 1.35), Ry(pi)))
    quad(g, 'World_Map', FL(-3.0), (0, y0 + 2.35, .03), 1.6, .8)
    quad(g, 'Tableau_Frequences', FL(-5.0), (0, y0 + 2.3, .03), .75, .88)
    box(g, 'Metal_Dark', FL(-4.0), (0, y0 + 2.92, .08), (.5, .04, .25)); box(g, 'Light_Warm', FL(-4.0), (0, y0 + 2.89, .08), (.4, .02, .12))
    for t_, cc in enumerate((-8.6, -11.0)):
        TF = FL(cc)
        tr = grp(f'Transformateur_Elec_{t_ + 1:02d}', tuple(_W(TF, (0, y0, .6))), g, interactive='transformer', state='on' if t_ == 0 else 'off')
        box(tr, 'Pipe_Black', TF, (0, y0 + .85, .6), (1.7, 1.7, 1.1))
        for k in range(9): box(tr, 'Metal_Dark', TF, (-.72 + k * .18, y0 + .85, 1.2), (.04, 1.4, .12))
        for k in range(3): S_.add(tr, 'Plastic_Beige', cyl_geom(.07, .045, .4, 12), C(TF, T(-.45 + k * .45, y0 + 1.9, .6)))
        quad(tr, 'Panneau_Haute_Tension', TF, (0, y0 + 1.25, 1.27), .5, .33)
        led(f'LED_Transformateur_{t_ + 1:02d}', tr, _W(TF, (.65, y0 + 1.55, 1.17)), 'green' if t_ == 0 else 'red', .022)
        box(tr, 'Metal_Dark', TF, (0, y0 + .05, .6), (1.9, .1, 1.3))
        cyl(tr, 'Pipe_Black', TF, (.5, y0 + 1.7, .6), (.5, y0 + 3.45, .6), .06, 8)
    quad(g, 'Panneau_Haute_Tension', FL(-12.6), (0, y0 + 1.9, .02), .55, .37)

    # ================= CENTER : diesel generator + control panel
    GU, GC = 11.4, -6.9
    gen = grp('Generateur_Diesel', tuple(W(GU, y0, GC)), g, interactive='generator', state='off', fuel=.18)
    GBm = C(E, T(GU, y0, GC))
    box(gen, 'Metal_Dark', GBm, (0, .08, 0), (4.0, .16, 1.7))
    box(gen, 'Olive_Drab', GBm, (-.3, .8, 0), (2.4, 1.28, 1.25))
    for k in range(6): box(gen, 'Metal_Dark', GBm, (-1.2 + k * .38, 1.0, .63), (.05, .8, .02))
    S_.add(gen, 'Metal_Steel', cyl_geom(.5, .5, 1.0, 24), C(GBm, T(-2.0 + .0, .75, 0), Rz(pi / 2)))
    S_.add(gen, 'Metal_Dark', torus_geom(.5, .04, 24, 6), C(GBm, T(-1.55, .75, 0), Ry(pi / 2)))
    box(gen, 'Metal_Dark', GBm, (1.45, .85, 0), (.5, 1.5, 1.45))
    for k in range(9): box(gen, 'Metal_Dark', GBm, (1.72, .25 + k * .15, 0), (.04, .03, 1.3))
    fan = grp('Ventilateur_Generateur', tuple(_W(GBm, (1.62, .85, 0))), gen, interactive='fan', animated='rotate', speed=0.0, axis_vec=uax)
    for b in range(5): box(fan, 'Metal_Steel', C(GBm, T(1.62, .85, 0), Rx(b * 2 * pi / 5)), (0, 0, .28), (.02, .14, .5), Rz(.4))
    S_.add(fan, 'Metal_Dark', cyl_geom(.08, .08, .08, 12), C(GBm, T(1.62, .85, 0), Rz(pi / 2)))
    hood = grp('Generateur_Capot', tuple(_W(GBm, (-.3, 1.44, -.62))), gen, interactive='hatch', axis_vec=uax, swing=-1.3, locked=False)
    box(hood, 'Olive_Drab', GBm, (-.3, 1.47, 0), (2.42, .06, 1.27)); box(hood, 'Chrome', GBm, (-.3, 1.52, .55), (.3, .03, .03))
    quad(hood, 'Crate_Stencil', C(GBm, T(-.3, 1.505, 0), Rx(-pi / 2)), (0, 0, 0), .9, .45)
    pipe_run(gen, 'Rust', [_W(GBm, (-.9, 1.44, -.35)), _W(GBm, (-.9, 3.5, -.35)), W(GU - .9, y0 + 3.5, -D + 1.0)], .09, 1.5)
    S_.add(gen, 'Rust', cyl_geom(.12, .1, .25, 14), C(GBm, T(-.9, 1.6, -.35)))
    for k, (dx, dz) in enumerate(((-2.4, .4), (-2.4, -.25))):
        box(gen, 'Pipe_Red', GBm, (dx, .3, dz), (.18, .5, .36)); box(gen, 'Metal_Dark', GBm, (dx, .58, dz + .1), (.06, .06, .06))
    for (x0_, z0_, x1_, z1_) in ((-2.7, 1.25, 2.3, 1.25), (-2.7, -1.25, 2.3, -1.25), (-2.7, -1.25, -2.7, 1.25), (2.3, -1.25, 2.3, 1.25)):
        box(g, 'Hazard_Stripes', GBm, ((x0_ + x1_) / 2, .012, (z0_ + z1_) / 2), (abs(x1_ - x0_) + .1, .015, abs(z1_ - z0_) + .1))
    for k in range(3): cyl(g, 'Rubber_Black', E, (GU - 2.0, y0 + .05, GC - .3 + k * .12), (GU - 2.0, y0 + .05, -D + .7), .035, 6)
    CPm = C(GBm, T(.2, 0, .95))
    cp = grp('Panneau_Generateur', tuple(_W(CPm, (0, 1.25, 0))), gen, interactive='panel', role='generator')
    box(cp, 'Metal_Dark', CPm, (0, .6, -.05), (.08, 1.2, .08))
    box(cp, 'Metal_Dark', CPm, (0, 1.25, 0), (1.0, .7, .14), Rx(-.3))
    PB_ = C(CPm, T(0, 1.25, .075), Rx(-.3))
    screen('Ecran_Generateur', cp, C(PB_, T(-.22, .12, .005)), .42, .26, 'gen')
    button('Bouton_Demarrage_Generateur', cp, C(PB_, T(.18, .14, 0), Rx(pi / 2)), 'green')
    button('Bouton_Arret_Generateur', cp, C(PB_, T(.36, .14, 0), Rx(pi / 2)), 'red')
    gauge('Aiguille_Carburant_Generateur', cp, C(PB_, T(.27, -.15, 0)), .1)
    led('LED_Generateur', cp, _W(PB_, (-.4, -.2, .02)), 'red', .02)
    lever('Levier_Starter_Generateur', cp, C(PB_, T(-.1, -.2, 0), Rx(pi / 2)))

    # ================= distribution console (faces the back row)
    PDm = C(E, T(11.5, y0, -10.7), Ry(pi))
    pd = grp('Pupitre_Distribution', tuple(_W(PDm, (0, .9, 0))), g, interactive='panel', role='distribution')
    box(pd, 'Metal_Dark', PDm, (0, .4, 0), (3.0, .8, .7)); box(pd, 'Metal_Steel', PDm, (0, .82, -.05), (3.1, .04, .85))
    box(pd, 'Metal_Dark', PDm, (0, 1.05, .25), (3.0, .45, .3))
    S_.add(pd, 'Panneau_Boutons_Elec', plane_geom(2.9, .4), C(PDm, T(0, 1.06, .1), Ry(pi), Rx(-.5)))
    screen('Ecran_Distribution', pd, C(PDm, T(0, 1.6, .3), Ry(pi), Rx(-.12)), .9, .5, 'distrib')
    for i in range(6): rotary(f'Commutateur_Secteur_{i + 1:02d}', pd, C(PDm, T(-1.25 + i * .5, .84, -.15), Rx(-pi / 2)), state=1 if i < 3 else 0)
    for i in range(6): led(f'LED_Secteur_Pupitre_{i + 1:02d}', pd, _W(PDm, (-1.25 + i * .5, .86, .05)), 'green' if i < 3 else 'red', .016)
    for j in range(2): gauge(f'Aiguille_Amperemetre_{j + 1:02d}', pd, C(PDm, T(-1.1 + j * 2.2, 1.42, .2), Ry(pi)), .12)
    box(pd, 'Light_Red', PDm, (0, .74, -.37), (2.8, .02, .02))
    chair(g, C(PDm, T(-.5, 0, -.95)))

    # ================= front area : workbench, drum, crates, extinguisher
    WB = C(E, T(15.8, y0, -2.2))
    desk(g, WB, 2.2, .75)
    box(g, 'Yellow_Paint', WB, (-.5, .82, .1), (.2, .1, .3)); quad(g, 'Cadran_Voltmetre', C(WB, T(-.5, .875, .1), Rx(-pi / 2)), (0, 0, 0), .12, .12)
    box(g, 'Pipe_Red', WB, (.55, .86, -.05), (.5, .2, .25)); cyl(g, 'Metal_Dark', WB, (.1, .79, .2), (.35, .79, .25), .01, 6)
    S_.add(g, 'Pipe_Red', torus_geom(.12, .025, 20, 6), C(WB, T(-.05, .8, -.15), Rx(pi / 2)))
    cb = W(8.2, y0 + .55, -2.2)
    for s_ in (-1, 1): S_.add(g, 'Olive_Drab', cyl_geom(.55, .55, .06, 24), C(T(*(cb + E[:3, 0] * .35 * s_)), align_y(E[:3, 0])))
    S_.add(g, 'Rubber_Black', cyl_geom(.36, .36, .64, 20), C(T(*cb), align_y(E[:3, 0])))
    crate(g, C(E, T(10.0, y0, -2.0), Ry(.3)), (.8, .45, .5)); crate(g, C(E, T(10.0, y0 + .45, -2.0), Ry(.2)), (.6, .3, .4))
    ex = W(U1 - .4, y0, -1.6)
    S_.add(g, 'Rouge_Extincteur', cyl_geom(.09, .09, .5, 14), T(*(ex + [0, .25, 0]))); S_.add(g, 'Rubber_Black', cyl_geom(.03, .03, .12, 8), T(*(ex + [0, .56, 0])))

# ================================================================= ZONE 5 — ARMURERIE (realistic weapons, racks, mesh lockers)
def _pegboard_plain(w=1024, h=512, seed=19):
    b, _, _ = TX.painted_metal(512, seed, paint=(74, 72, 64), chip=0.86, scratch=40)
    im = b.resize((w, h)); d = ImageDraw.Draw(im)
    for x in range(12, w, 24):
        for y in range(12, h, 24): d.ellipse([x, y, x + 6, y + 6], fill=(22, 22, 20))
    return im
S_.material('Pegboard', tex=tex('pegboard_plain', _pegboard_plain()), rough=.6, metal=.3)
S_.material('Arme_Metal', color=(.09, .09, .1), metal=.85, rough=.38)
S_.material('Arme_Polymere', color=(.05, .05, .05), metal=0, rough=.55)
S_.material('Arme_Bois', color=(.36, .18, .08), metal=0, rough=.45)
S_.material('Arme_Lentille', color=(.02, .05, .08), metal=.5, rough=.05)
S_.material('Arme_Tan', color=(.45, .38, .26), metal=0, rough=.6)

def gun(name, parent, B, kind='ar', sc=None, **extras):
    """realistic-ish firearm built from primitives; local x = muzzle direction, y up, z = side."""
    SC = {'ar': .75, 'ak': .78, 'shotgun': .85, 'smg': .72, 'sniper': .9, 'pistol': 1.0, 'rpg': 1.0}[kind] if sc is None else sc
    B = C(B, S(SC))
    g_ = grp(name, tuple(_W(B, (0, 0, 0))), parent, interactive='weapon', kind=kind, pickable=True, **extras)
    M, P, Wd = 'Arme_Metal', 'Arme_Polymere', 'Arme_Bois'
    if kind in ('ar', 'smg', 'sniper'):
        L = {'ar': .66, 'smg': .3, 'sniper': .98}[kind]
        stockm = 'Arme_Tan' if kind == 'sniper' else P
        box(g_, M, B, (0, 0, 0), (.34, .075, .036)); box(g_, M, B, (-.02, -.045, 0), (.2, .03, .03))
        if kind != 'smg':
            box(g_, P if kind == 'ar' else 'Arme_Tan', B, (.31, .005, 0), (.3, .06, .05))
            for k in range(6): box(g_, M, B, (.2 + k * .045, .04, 0), (.025, .012, .03))
        cyl(g_, M, B, (.17, .008, 0), (L, .008, 0), .009, 10); cyl(g_, M, B, (L, .008, 0), (L + .05, .008, 0), .014, 10)
        box(g_, M, B, (.04, .045, 0), (.34, .012, .022))
        cyl(g_, M, B, (-.17, .012, 0), (-.3, .012, 0), .014, 8)
        if kind == 'smg':
            cyl(g_, M, B, (-.17, .03, .015), (-.36, .02, .015), .006, 6); cyl(g_, M, B, (-.17, .03, -.015), (-.36, .02, -.015), .006, 6)
            box(g_, M, B, (-.37, .0, 0), (.015, .07, .04))
        else:
            box(g_, stockm, B, (-.38, -.005, 0), (.18, .075, .036), Rz(.04)); box(g_, 'Rubber_Black', B, (-.475, -.012, 0), (.014, .085, .04))
        box(g_, P, B, (-.075, -.085, 0), (.036, .1, .03), Rz(-.32))
        box(g_, M, B, (-.02, -.072, 0), (.06, .006, .012))
        mag_l = .2 if kind == 'smg' else .15
        box(g_, M, B, (.05, -.05 - mag_l / 2, 0), (.04, mag_l, .026), Rz(.15 if kind == 'ar' else 0))
        if kind in ('ar', 'sniper'):
            r_, l_ = (.02, .13) if kind == 'ar' else (.026, .32)
            cyl(g_, M, B, (-.03, .085, 0), (-.03 + l_, .085, 0), r_, 14)
            if kind == 'sniper': cyl(g_, M, B, (-.03 + l_, .085, 0), (-.03 + l_ + .07, .085, 0), r_ * 1.45, 14, r1=r_ * 1.6)
            for t in (0.02, l_ - .04): box(g_, M, B, (-.03 + t, .062, 0), (.02, .03, .02))
            S_.add(g_, 'Arme_Lentille', cyl_geom(r_ * .9, r_ * .9, .004, 12), C(B, T(-.031, .085, 0), Rz(pi / 2)))
        if kind == 'sniper':
            for s_ in (-1, 1): cyl(g_, M, B, (.5, -.02, 0), (.62, -.22, s_ * .07), .006, 6)
    elif kind == 'ak':
        box(g_, M, B, (0, 0, 0), (.38, .07, .034)); box(g_, M, B, (.0, .04, 0), (.36, .015, .03))
        box(g_, Wd, B, (.3, -.01, 0), (.22, .05, .05)); cyl(g_, Wd, B, (.2, .045, 0), (.4, .045, 0), .014, 10)
        cyl(g_, M, B, (.19, .005, 0), (.72, .005, 0), .009, 10); cyl(g_, M, B, (.72, .005, 0), (.78, .005, 0), .013, 10)
        box(g_, M, B, (.66, .03, 0), (.015, .04, .01)); box(g_, M, B, (.44, .03, 0), (.03, .03, .03))
        box(g_, Wd, B, (-.36, -.035, 0), (.27, .07, .04), Rz(.13)); box(g_, M, B, (-.495, -.06, 0), (.012, .085, .042), Rz(.13))
        box(g_, Wd, B, (-.08, -.085, 0), (.035, .1, .032), Rz(-.35))
        box(g_, M, B, (.06, -.1, 0), (.042, .1, .026), Rz(.3)); box(g_, M, B, (.1, -.18, 0), (.042, .09, .026), Rz(.62))
    elif kind == 'shotgun':
        box(g_, M, B, (0, 0, 0), (.26, .07, .038))
        cyl(g_, M, B, (.12, .015, 0), (.78, .015, 0), .012, 12); cyl(g_, M, B, (.12, -.018, 0), (.66, -.018, 0), .011, 10)
        box(g_, Wd, B, (.38, -.022, 0), (.2, .04, .05))
        box(g_, Wd, B, (-.32, -.03, 0), (.36, .07, .04), Rz(.12)); box(g_, 'Rubber_Black', B, (-.5, -.055, 0), (.014, .08, .045), Rz(.12))
        box(g_, M, B, (-.02, -.05, 0), (.06, .006, .012)); sph(g_, M, B, (.78, .03, 0), .004, 4, 3)
    elif kind == 'pistol':
        box(g_, M, B, (0, .02, 0), (.19, .033, .026)); box(g_, P, B, (-.005, -.005, 0), (.17, .022, .024))
        box(g_, P, B, (-.06, -.06, 0), (.036, .1, .03), Rz(-.22)); box(g_, M, B, (.01, -.032, 0), (.05, .006, .01))
        for k in range(5): box(g_, M, B, (-.07 + k * .01, .02, 0), (.003, .028, .027))
        cyl(g_, M, B, (.095, .02, 0), (.1, .02, 0), .006, 8)
    elif kind == 'rpg':
        cyl(g_, 'Olive_Drab', B, (-.5, 0, 0), (.45, 0, 0), .04, 16)
        cyl(g_, 'Olive_Drab', B, (.45, 0, 0), (.57, 0, 0), .025, 12, r1=.055)
        cyl(g_, 'Olive_Drab', B, (.57, 0, 0), (.77, 0, 0), .055, 12, r1=.0)
        S_.add(g_, 'Metal_Dark', cyl_geom(.06, .05, .08, 14), C(B, T(-.52, 0, 0), Rz(pi / 2)))
        for x in (-.05, .12): box(g_, P, B, (x, -.07, 0), (.035, .09, .03), Rz(-.2))
        box(g_, M, B, (.05, .06, -.03), (.06, .05, .02))
    return g_

def interior_armory2(F, g, u0, u1, y0, depth):
    W = lambda a, y, c: _W(F, (a, y, c))
    BK = lambda a: C(F, T(a, 0, -depth))                       # back wall face, z -> room
    SL = lambda c: C(F, T(u0, 0, c), Ry(pi / 2))               # side wall at u0, z -> room (+u)
    SR = lambda c: C(F, T(u1, 0, c), Ry(-pi / 2))              # side wall at u1, z -> room (-u)
    # ---- room dressing: floor marking, red neon, cool lights, cable tray
    box(g, 'Hazard_Stripes', F, ((u0 + u1) / 2, y0 + .012, -depth + 1.3), (u1 - u0 - 1.0, .015, .08))
    box(g, 'Light_Red', F, ((u0 + u1) / 2, y0 + 3.72, -depth + .4), (u1 - u0 - 2.0, .04, .05))
    for a in (u0 + 3.5, (u0 + u1) / 2 + 2, u1 - 3.0):
        for c in (-2.6, -6.0): box(g, 'Metal_Dark', F, (a, y0 + 3.74, c), (1.5, .06, .3)); box(g, 'Light_Cool', F, (a, y0 + 3.7, c), (1.35, .04, .16))
    box(g, 'Metal_Dark', F, ((u0 + u1) / 2, y0 + 3.45, -depth + .4), (u1 - u0 - .6, .05, .35))
    # ---- back wall: pegboard with hung rifles & pistols
    PU = u0 + 4.6
    pg = grp('Mur_Armes', tuple(W(PU, y0 + 1.7, -depth)), g, interactive='weapon_wall')
    box(pg, 'Metal_Dark', BK(PU), (0, y0 + 1.7, .025), (5.2, 2.0, .05)); quad(pg, 'Pegboard', BK(PU), (0, y0 + 1.7, .052), 5.1, 1.92)
    box(pg, 'Light_Red', BK(PU), (0, y0 + 2.78, .08), (4.8, .04, .04))
    kinds_ = ['ar', 'ak', 'ar', 'shotgun', 'sniper', 'ak', 'smg', 'ar']
    for i, kd in enumerate(kinds_):
        col_, row = i % 4, i // 4
        a = -1.9 + col_ * 1.27; y = y0 + 2.35 - row * .62
        for hx in (-.25, .2): cyl(pg, 'Metal_Steel', BK(PU), (a + hx, y - .05, .05), (a + hx, y - .05, .16), .006, 6)
        gun(f'Arme_Mur_{i + 1:02d}', pg, C(BK(PU), T(a, y, .11)), kd)
    for i in range(5):
        a = -2.0 + i * 1.0
        cyl(pg, 'Metal_Steel', BK(PU), (a, y0 + 1.0, .05), (a, y0 + 1.0, .14), .006, 6)
        gun(f'Arme_Pistolet_{i + 1:02d}', pg, C(BK(PU), T(a, y0 + .95, .1)), 'pistol')
    quad(pg, 'Danger_Sign', BK(PU), (2.35, y0 + 2.45, .056), .3, .3)
    # ---- back wall right part: 4 mesh (cage) lockers with vests & helmets
    for i in range(4):
        a = PU + 3.3 + i * 1.05
        lg = grp(f'Casier_Grillage_{i + 1:02d}', tuple(W(a, y0, -depth + .35)), g, interactive='locker')
        Bk = BK(a)
        box(lg, 'Door_Grey', Bk, (0, y0 + 1.1, .02), (1.0, 2.2, .04))
        for s_ in (-1, 1): box(lg, 'Door_Grey', Bk, (s_ * .49, y0 + 1.1, .32), (.03, 2.2, .62))
        box(lg, 'Door_Grey', Bk, (0, y0 + 2.2, .32), (1.0, .04, .62)); box(lg, 'Door_Grey', Bk, (0, y0 + .03, .32), (1.0, .06, .62))
        box(lg, 'Metal_Steel', Bk, (0, y0 + 1.75, .32), (.95, .025, .58))
        S_.add(lg, 'Olive_Drab', sphere_geom(1, 14, 10), C(Bk, T(-.15, y0 + 1.86, .32), S(.13, .1, .15)))
        S_.add(lg, 'Olive_Drab', torus_geom(.14, .012, 20, 4), C(Bk, T(-.15, y0 + 1.82, .32), Rx(pi / 2)))
        if i != 2:
            box(lg, 'Olive_Drab' if i % 2 else 'Arme_Tan', Bk, (0, y0 + 1.25, .3), (.46, .55, .12))
            for px in (-.13, .0, .13): box(lg, 'Arme_Polymere' if i % 2 == 0 else 'Olive_Drab', Bk, (px, y0 + 1.1, .38), (.11, .14, .05))
            for sx in (-.15, .15): box(lg, 'Olive_Drab', Bk, (sx, y0 + 1.58, .3), (.06, .12, .1))
            cyl(lg, 'Metal_Steel', Bk, (0, y0 + 1.55, .1), (0, y0 + 1.55, .3), .008, 6)
        else:
            gun(f'Arme_Casier_{i + 1:02d}', lg, C(Bk, T(.0, y0 + .9, .3), Rz(pi / 2)), 'ar')
        crate(lg, C(Bk, T(0, y0 + .06, .32)), (.6, .25, .4), False)
        dg = grp(f'Casier_Grillage_{i + 1:02d}_Porte', tuple(W(a - .5, y0, -depth + .64)), lg, interactive='door', mode='swing', axis='y', swing=-1.7, locked=i == 2)
        grid_bars(dg, C(Bk, T(-.5, 0, .64)), 1.0, y0 + .08, y0 + 2.18, .1, .012, .04)
        box(dg, 'Chrome', Bk, (.42, y0 + 1.1, .66), (.03, .16, .03))
        quad(dg, 'Crate_Stencil', Bk, (0, y0 + 2.0, .665), .3, .15)
        if i == 2: padlock('Cadenas_Casier_Grillage_03', dg, W(a + .42, y0 + .95, -depth + .7))
    # ---- two vertical weapon racks with a locking bar (centre back)
    for r in range(2):
        rc = PU - 1.2 + r * 2.6; RB = C(F, T(rc, y0, -depth + 2.6))
        rk = grp(f'Ratelier_Armes_{r + 1:02d}', tuple(W(rc, y0, -depth + 2.6)), g, interactive='weapon_rack')
        box(rk, 'Metal_Dark', RB, (0, .06, 0), (2.0, .12, .55)); box(rk, 'Metal_Dark', RB, (0, .14, 0), (1.9, .05, .45))
        for s_ in (-1, 1): box(rk, 'Metal_Dark', RB, (s_ * .97, .75, 0), (.06, 1.5, .5))
        box(rk, 'Metal_Dark', RB, (0, 1.45, -.18), (2.0, .06, .12))
        for k in range(6):
            x = -.8 + k * .32
            box(rk, 'Rubber_Black', RB, (x, .17, 0), (.07, .04, .3)); box(rk, 'Metal_Dark', RB, (x, 1.38, -.18), (.05, .08, .1))
            gun(f'Arme_Ratelier_{r + 1}_{k + 1:02d}', rk, C(RB, T(x, .62, .02), Rz(pi / 2), Rx(pi / 2)), ['ar', 'ak', 'ar', 'shotgun', 'ak', 'ar'][(k + r) % 6],
                locked_by=f'Barre_Ratelier_{r + 1:02d}', player_weapon=(r == 0 and k == 0))
        bar = grp(f'Barre_Ratelier_{r + 1:02d}', tuple(W(rc - .95, y0 + 1.1, -depth + 2.9)), rk, interactive='rack_lock', state='locked', axis='y', swing=-1.4)
        box(bar, 'Metal_Steel', RB, (0, 1.1, .3), (1.92, .04, .04))
        padlock(f'Cadenas_Ratelier_{r + 1:02d}', rk, W(rc + .97, y0 + 1.05, -depth + 2.95))
    # ---- left wall: steel shelving with ammo cans, magazines, helmets, grenades
    for k, cc in enumerate((-2.0, -4.6)):
        SB = C(SL(cc), T(0, y0, .3))
        sh_ = grp(f'Etagere_Munitions_{k + 1:02d}', tuple(_W(SB, (0, 0, 0))), g, interactive='shelf')
        for x in (-.9, .9):
            for z in (-.27, .27): box(sh_, 'Metal_Dark', SB, (x, 1.0, z), (.04, 2.0, .04))
        for lvl in range(4):
            y = .2 + lvl * .58
            box(sh_, 'Metal_Steel', SB, (0, y, 0), (1.84, .03, .56))
            for j in range(3):
                x = -.6 + j * .6
                if (lvl + j + k) % 3 == 0:
                    box(sh_, 'Olive_Drab', SB, (x, y + .1, 0), (.32, .18, .14)); box(sh_, 'Metal_Dark', SB, (x, y + .2, 0), (.12, .015, .02))
                elif (lvl + j + k) % 3 == 1:
                    for m in range(4): box(sh_, 'Arme_Metal', SB, (x - .12 + m * .08, y + .08, .05), (.026, .14, .04), Rz(.1))
                else:
                    S_.add(sh_, 'Olive_Drab', sphere_geom(1, 12, 8), C(SB, T(x, y + .08, 0), S(.13, .1, .15)))
        sph(sh_, 'Olive_Drab', SB, (.5, .2 + 3 * .58 + .05, .1), .04, 8, 6); sph(sh_, 'Olive_Drab', SB, (.62, .2 + 3 * .58 + .05, .05), .04, 8, 6)
    box(g, 'Light_Red', SL(-3.3), (0, y0 + 2.9, .08), (3.6, .04, .04))
    # ---- right wall: tactical vests on hooks + rocket launcher + explosives crate
    for k in range(3):
        cc = -2.4 - k * .75; VB = C(SR(cc), T(0, y0 + 1.45, .1))
        vg = grp(f'Gilet_Tactique_{k + 1:02d}', tuple(_W(VB, (0, 0, 0))), g, interactive='pickup', item='gilet_pare_balles')
        cyl(vg, 'Metal_Steel', SR(cc), (0, y0 + 1.75, .0), (0, y0 + 1.75, .12), .008, 6)
        box(vg, 'Olive_Drab' if k != 1 else 'Arme_Tan', VB, (0, 0, .06), (.46, .56, .12))
        for s_ in (-1, 1): box(vg, 'Olive_Drab', VB, (s_ * .15, .32, .04), (.08, .14, .08))
        for px in (-.14, 0, .14): box(vg, 'Arme_Polymere' if k != 1 else 'Olive_Drab', VB, (px, -.1, .14), (.11, .15, .05))
        box(vg, 'Rubber_Black', VB, (0, .12, .125), (.36, .03, .01))
    gun('Arme_Lance_Roquettes', g, C(SR(-5.2), T(0, y0 + 1.5, .12), Rz(.05)), 'rpg')
    for hx in (-.35, .35): cyl(g, 'Metal_Steel', SR(-5.2), (hx, y0 + 1.42, 0), (hx, y0 + 1.42, .14), .008, 6)
    EX = C(SR(-6.9), T(0, y0, .45))
    ex = grp('Caisse_Explosifs', tuple(_W(EX, (0, 0, 0))), g, interactive='chest', state='closed', contents='grenades')
    box(ex, 'Olive_Drab', EX, (0, .3, 0), (1.1, .6, .7)); quad(ex, 'Danger_Sign', EX, (0, .3, .352), .3, .3)
    lid = grp('Caisse_Explosifs_Couvercle', tuple(_W(EX, (0, .6, -.35))), ex, interactive='chest_lid', axis='x', swing=-1.8)
    box(lid, 'Olive_Drab', EX, (0, .64, 0), (1.13, .08, .73)); quad(lid, 'Crate_Stencil', C(EX, T(0, .681, 0), Rx(-pi / 2)), (0, 0, 0), .5, .3)
    for k in range(6): S_.add(ex, 'Olive_Drab', sphere_geom(1, 10, 8), C(EX, T(-.35 + (k % 3) * .35, .56, -.12 + (k // 3) * .25), S(.045, .055, .045)))
    # ---- centre: workbench with open rifle case, pistol, parts, lamp
    TBm = C(F, T(PU + .3, y0, -3.0))
    desk(g, TBm, 2.6, .9)
    case = grp('Mallette_Arme', tuple(_W(TBm, (-.4, .76, 0))), g, interactive='chest', state='closed', contents='arme')
    box(case, 'Olive_Drab', TBm, (-.4, .82, 0), (1.1, .1, .38)); box(case, 'Rubber_Black', TBm, (-.4, .875, 0), (1.04, .01, .32))
    gun('Arme_Mallette', case, C(TBm, T(-.42, .9, 0), Rx(-pi / 2)), 'ar', player_weapon=False)
    lid = grp('Mallette_Arme_Couvercle', tuple(_W(TBm, (-.4, .87, -.19))), case, interactive='chest_lid', axis='x', swing=1.4)
    box(lid, 'Olive_Drab', C(TBm, T(-.4, .87, -.19), Rx(-1.25)), (0, .0, .19), (1.1, .05, .38))
    gun('Arme_Etabli_Pistolet', g, C(TBm, T(.55, .79, .12), Rx(-pi / 2), Rz(.4)), 'pistol')
    for k in range(3): box(g, 'Arme_Metal', TBm, (.85 + k * .07, .79, -.1), (.026, .015, .14), Ry(.2))
    cyl(g, 'Arme_Metal', TBm, (.2, .78, -.2), (.55, .78, -.25), .009, 8)
    box(g, 'Arme_Polymere', TBm, (.7, .79, .25), (.18, .03, .06))
    desk_lamp(g, C(TBm, T(1.1, .76, -.3), Ry(2.4)))
    chair(g, C(TBm, T(0, 0, .95), Ry(pi)))
    # ---- front: ammo crates & a gun cleaning drum
    crate(g, C(F, T(u0 + 1.2, y0, -1.4), Ry(.2)), (1.0, .55, .6)); crate(g, C(F, T(u0 + 1.2, y0 + .55, -1.4), Ry(.05)), (.8, .4, .5))

# ================================================================= ARMURERIE — extension (glass cases, new weapon types, lighting, posters)
def _poster(kind, w=512, h=704, seed=7):
    im = Image.new('RGB', (w, h), (34, 38, 26) if kind == 'armurerie' else (16, 44, 86)); d = ImageDraw.Draw(im)
    if kind == 'armurerie':
        d.rectangle([14, 14, w - 15, h - 15], outline=(205, 170, 40), width=8)
        for i, t in enumerate(['ARMURERIE', 'Z-17']):
            f, b = TX.fit_font(d, t, TX.ANTON, w - 80, 120 if i == 0 else 160); d.text((w / 2 - (b[2] + b[0]) / 2, 40 + i * 140 - b[1]), t, font=f, fill=(225, 215, 190))
        y = 360
        d.polygon([(70, y), (440, y), (440, y + 14), (300, y + 18), (280, y + 60), (255, y + 60), (262, y + 22), (180, y + 24), (150, y + 50), (90, y + 50), (98, y + 22), (70, y + 26)], fill=(12, 12, 10))
        f, b = TX.fit_font(d, 'ACCÈS RESTREINT', TX.ANTON, w - 90, 60); d.text((w / 2 - (b[2] + b[0]) / 2, 480 - b[1]), 'ACCÈS RESTREINT', font=f, fill=(210, 40, 30))
        f, b = TX.fit_font(d, 'PERSONNEL AUTORISÉ UNIQUEMENT', TX.DJB, w - 70, 34); d.text((w / 2 - (b[2] + b[0]) / 2, 560 - b[1]), 'PERSONNEL AUTORISÉ UNIQUEMENT', font=f, fill=(225, 215, 190))
    else:
        for x in range(0, w, 32): d.line([(x, 0), (x, h)], fill=(40, 80, 130))
        for y in range(0, h, 32): d.line([(0, y), (w, y)], fill=(40, 80, 130))
        f, b = TX.fit_font(d, 'SCHÉMA FUSIL M4-Z17', TX.ANTON, w - 60, 54); d.text((30, 30 - b[1]), 'SCHÉMA FUSIL M4-Z17', font=f, fill=(230, 240, 255))
        for k, y in enumerate((200, 420)):
            pts = [(60, y), (450, y), (450, y + 12), (300, y + 16), (280, y + 60), (255, y + 60), (262, y + 20), (180, y + 22), (150, y + 48), (90, y + 48), (98, y + 20), (60, y + 24)]
            d.polygon(pts, outline=(230, 240, 255), width=3)
            for x in (120, 260, 400): d.line([(x, y - 40), (x, y - 8)], fill=(230, 240, 255), width=2); d.text((x - 20, y - 70), f'{x // 10}cm', font=TX.font(TX.MONO, 18), fill=(230, 240, 255))
        d.text((30, h - 80), 'CAL. 5.56 x 45   — MAJ. 2026', font=TX.font(TX.MONO, 22), fill=(230, 240, 255))
    return TX.grunge(im, seed, .3, .3)
S_.material('Affiche_Armurerie', tex=tex('poster_armory', _poster('armurerie')), rough=.85)
S_.material('Affiche_Schema', tex=tex('poster_blueprint', _poster('schema', seed=8)), rough=.85)
S_.material('Velours', tex=tex('velvet', TX.cloth(256, 77, (70, 14, 16))), rough=1.0)
S_.material('Lame', color=(.62, .63, .65), metal=1.0, rough=.18)

def gun2(name, parent, B, kind, sc=None, **ex):
    """extra weapon kinds; falls back to gun() for the base set"""
    if kind not in ('revolver', 'lmg', 'gl', 'knife', 'machete', 'flamethrower'): return gun(name, parent, B, kind, sc, **ex)
    SC = {'revolver': 1.0, 'lmg': .82, 'gl': .9, 'knife': 1.0, 'machete': 1.0, 'flamethrower': 1.0}[kind] if sc is None else sc
    B = C(B, S(SC))
    g_ = grp(name, tuple(_W(B, (0, 0, 0))), parent, interactive='weapon', kind=kind, pickable=True, **ex)
    M, P, Wd = 'Arme_Metal', 'Arme_Polymere', 'Arme_Bois'
    if kind == 'revolver':
        box(g_, M, B, (0, .0, 0), (.09, .055, .03)); cyl(g_, M, B, (.04, .01, 0), (.2, .01, 0), .011, 10)
        box(g_, M, B, (.12, .025, 0), (.16, .012, .016))
        S_.add(g_, M, cyl_geom(.02, .02, .045, 12), C(B, T(.0, .005, 0), Rz(pi / 2)))
        box(g_, Wd, B, (-.065, -.05, 0), (.035, .09, .03), Rz(-.35)); box(g_, M, B, (-.045, .03, 0), (.02, .02, .01), Rz(.6))
        box(g_, M, B, (.0, -.035, 0), (.04, .005, .01))
    elif kind == 'lmg':
        box(g_, M, B, (0, 0, 0), (.42, .1, .055)); box(g_, M, B, (.02, .06, 0), (.24, .025, .06))
        cyl(g_, M, B, (.21, .01, 0), (.78, .01, 0), .014, 12)
        box(g_, M, B, (.32, .01, 0), (.2, .045, .045))
        for k in range(5): box(g_, 'Arme_Polymere', B, (.25 + k * .035, .01, .023), (.015, .03, .002))
        cyl(g_, M, B, (.78, .01, 0), (.84, .01, 0), .018, 12)
        cyl(g_, M, B, (.05, .09, 0), (.05, .13, 0), .008, 6); cyl(g_, M, B, (.15, .09, 0), (.15, .13, 0), .008, 6); cyl(g_, M, B, (.05, .13, 0), (.15, .13, 0), .008, 6)
        box(g_, 'Olive_Drab', B, (.02, -.1, -.05), (.12, .1, .1))
        box(g_, P, B, (-.33, -.01, 0), (.24, .09, .045)); box(g_, P, B, (-.11, -.09, 0), (.04, .1, .035), Rz(-.3))
        for s_ in (-1, 1): cyl(g_, M, B, (.6, -.01, 0), (.66, -.25, s_ * .08), .007, 6)
        for k in range(8):
            p0 = np.array([.02 + k * .035, -.03 - .01 * k, .06]); cyl(g_, 'Brass', B, p0, p0 + [0, -.05, 0], .006, 6)
    elif kind == 'gl':
        S_.add(g_, M, cyl_geom(.065, .065, .15, 18), C(B, T(0, 0, 0), Rz(pi / 2)))
        for k in range(6):
            a = k * pi / 3; S_.add(g_, P, cyl_geom(.02, .02, .152, 8), C(B, T(0, math.cos(a) * .038, math.sin(a) * .038), Rz(pi / 2)))
        cyl(g_, M, B, (.075, .0, 0), (.36, .0, 0), .027, 14)
        box(g_, P, B, (.2, -.04, 0), (.14, .03, .05)); box(g_, M, B, (.05, .075, 0), (.36, .015, .025))
        box(g_, P, B, (-.13, -.02, 0), (.12, .06, .04)); cyl(g_, M, B, (-.19, .0, 0), (-.34, .0, 0), .012, 8)
        box(g_, P, B, (-.36, -.01, 0), (.05, .1, .04)); box(g_, P, B, (-.1, -.09, 0), (.035, .1, .03), Rz(-.3))
        cyl(g_, M, B, (.0, .1, 0), (.1, .1, 0), .018, 12)
    elif kind in ('knife', 'machete'):
        L = .2 if kind == 'knife' else .45
        S_.add(g_, 'Lame', extrude_geom([(0, -.013), (L * .85, -.01), (L, .0), (L * .8, .016), (0, .016)], .004), B)
        box(g_, M, B, (-.008, .0, 0), (.012, .05, .02)); box(g_, P if kind == 'knife' else Wd, B, (-.065, .0, 0), (.11, .028, .022))
        box(g_, M, B, (-.124, .0, 0), (.01, .03, .024))
    elif kind == 'flamethrower':
        for s_ in (-1, 1): cyl(g_, 'Pipe_Red', B, (s_ * .12, .15, 0), (s_ * .12, .75, 0), .1, 16); sph(g_, 'Pipe_Red', B, (s_ * .12, .75, 0), .1, 14, 8); sph(g_, 'Pipe_Red', B, (s_ * .12, .15, 0), .1, 14, 8)
        cyl(g_, 'Metal_Steel', B, (0, .3, .1), (0, .6, .1), .055, 12)
        box(g_, 'Metal_Dark', B, (0, .45, -.12), (.4, .7, .03)); for_ = None
        for y in (.3, .65): box(g_, 'Rubber_Black', B, (0, y, -.14), (.42, .04, .02))
        catenary(g_, _W(B, (.12, .15, .08)), _W(B, (.4, .55, .25)), .15, 'Rubber_Black', .02)
        cyl(g_, 'Metal_Dark', B, (.4, .55, .25), (.4, .55, .85), .025, 10); cyl(g_, 'Metal_Steel', B, (.4, .55, .85), (.4, .55, .92), .035, 10)
        box(g_, 'Arme_Polymere', B, (.4, .48, .4), (.03, .1, .03)); box(g_, 'Arme_Polymere', B, (.4, .48, .62), (.03, .1, .03))
    return g_

def armory_extras(F, g, u0, u1, y0, depth):
    W = lambda a, y, c: _W(F, (a, y, c))
    BK = lambda a: C(F, T(a, 0, -depth))
    SL = lambda c: C(F, T(u0, 0, c), Ry(pi / 2))
    SR = lambda c: C(F, T(u1, 0, c), Ry(-pi / 2))
    PU = u0 + 4.6
    # ---- rubber floor mats + diamond plate strip in front of the wall
    box(g, 'Rubber_Black', F, (-2.2, y0 + .008, -4.3), (5.2, .016, 3.4))
    box(g, 'Metal_Steel', F, (PU, y0 + .01, -depth + 1.0), (5.4, .02, .9))
    # ---- track lights over the weapon wall (+ one real spot)
    box(g, 'Metal_Dark', F, (PU, y0 + 3.62, -depth + 1.2), (5.0, .05, .06))
    for k in range(5):
        a = PU - 2.0 + k * 1.0
        cyl(g, 'Metal_Dark', F, (a, y0 + 3.6, -depth + 1.2), (a, y0 + 3.45, -depth + 1.1), .012, 6)
        S_.add(g, 'Metal_Dark', cyl_geom(.06, .045, .16, 12, False), C(F, T(a, y0 + 3.4, -depth + 1.02), Rx(.9)))
        S_.add(g, 'Light_Warm', cyl_geom(.045, .045, .01, 12), C(F, T(a, y0 + 3.35, -depth + .96), Rx(.9)))
    S_.light('Spot_Armurerie_Mur', 'spot', W(PU, y0 + 3.4, -depth + 1.6), (1, .88, .7), 26, 10, W(PU, y0 + 1.6, -depth), .5, 1.0)
    # ---- posters
    quad(g, 'Affiche_Armurerie', BK(-2.5), (0, y0 + 2.95, .03), .55, .75)
    quad(g, 'Affiche_Schema', SL(-3.3), (0, y0 + 3.0, .03), .55, .75)
    quad(g, 'Affiche_Armurerie', SR(-3.2), (0, y0 + 2.95, .03), .55, .75)
    # ---- 2 tall glass display cabinets (left wall, near the back)
    for k, cc in enumerate((-6.5, -7.85)):
        V = C(SL(cc), T(0, y0, .02))
        vg = grp(f'Vitrine_Armes_{k + 1:02d}', tuple(_W(V, (0, 0, .3))), g, interactive='display_case')
        box(vg, 'Metal_Dark', V, (0, .05, .3), (1.2, .1, .62)); box(vg, 'Metal_Dark', V, (0, 2.25, .3), (1.2, .1, .62))
        for x in (-.58, .58):
            for z in (.02, .59): box(vg, 'Metal_Dark', V, (x, 1.15, z), (.04, 2.2, .04))
        box(vg, 'Velours', V, (0, 1.15, .02), (1.12, 2.1, .02))
        for x in (-.58, .58): quad(vg, 'Glass', C(V, T(x, 1.15, .3), Ry(pi / 2)), (0, 0, 0), .56, 2.1)
        box(vg, 'Glass', V, (0, 1.75, .3), (1.1, .012, .54))
        box(vg, 'Light_Cool', V, (0, 2.18, .3), (1.0, .02, .03))
        dg = grp(f'Vitrine_Armes_{k + 1:02d}_Porte', tuple(_W(V, (-.58, 0, .6))), vg, interactive='door', mode='swing', axis='y', swing=-1.5, locked=True)
        quad(dg, 'Glass', C(V, T(0, 1.15, .61)), (0, 0, 0), 1.12, 2.1); box(dg, 'Chrome', V, (.5, 1.15, .63), (.02, .3, .02))
        box(dg, 'Metal_Dark', V, (.53, 1.1, .62), (.05, .08, .02)); led(f'LED_Vitrine_{k + 1:02d}', dg, _W(V, (.53, 1.17, .64)), 'red', .01)
        kinds_ = (['sniper', 'lmg'] if k == 0 else ['gl', 'shotgun'])
        for j, kd in enumerate(kinds_):
            gun2(f'Arme_Vitrine_{k + 1}_{j + 1}', vg, C(V, T(-.27 + j * .54, .62, .25), Rz(pi / 2), Rx(pi / 2)), kd, locked_by=f'Vitrine_Armes_{k + 1:02d}_Porte')
        for j, kd in enumerate(('revolver', 'pistol', 'revolver')): gun2(f'Arme_Vitrine_{k + 1}_P{j + 1}', vg, C(V, T(-.35 + j * .35, 1.775, .3), Rx(-pi / 2)), kd)
        for j in range(2): gun2(f'Arme_Vitrine_{k + 1}_C{j + 1}', vg, C(V, T(-.2 + j * .45, 2.0, .2), Rx(-pi / 2), Rz(.3)), 'knife')
        box(vg, 'Glass', V, (0, 1.98, .3), (1.1, .012, .54))
    # ---- 2 glass display counters (centre-right) with knives, pistols, grenades, attachments
    for k, cc in enumerate((-3.4, -5.4)):
        CT = C(F, T(-2.4, y0, cc))
        cg = grp(f'Vitrine_Comptoir_{k + 1:02d}', tuple(_W(CT, (0, .95, 0))), g, interactive='display_case')
        box(cg, 'Metal_Dark', CT, (0, .38, 0), (2.2, .76, .75)); box(cg, 'Velours', CT, (0, .775, 0), (2.1, .03, .66))
        for x in (-1.08, 1.08):
            for z in (-.355, .355): box(cg, 'Metal_Dark', CT, (x, .9, z), (.03, .28, .03))
        for z in (-.36, .36): quad(cg, 'Glass', C(CT, T(0, .9, z), Ry(0 if z > 0 else pi)), (0, 0, 0), 2.14, .26)
        for x in (-1.09, 1.09): quad(cg, 'Glass', C(CT, T(x, .9, 0), Ry(pi / 2)), (0, 0, 0), .7, .26)
        lid = grp(f'Vitrine_Comptoir_{k + 1:02d}_Vitre', tuple(_W(CT, (0, 1.04, -.36))), cg, interactive='chest_lid', axis='x', swing=-1.2, locked=True)
        box(lid, 'Glass', CT, (0, 1.045, 0), (2.18, .012, .73)); box(lid, 'Metal_Dark', CT, (0, 1.045, .37), (2.18, .02, .02))
        box(cg, 'Light_Cool', CT, (0, .79, .3), (2.0, .01, .02))
        for x in (-.7, .7): box(cg, 'Metal_Steel', CT, (x, .38, .38), (.3, .03, .01))
        items = (['pistol', 'revolver', 'pistol', 'knife', 'machete'] if k == 0 else ['knife', 'pistol', 'knife', 'revolver', 'smg'])
        for j, kd in enumerate(items):
            x = -.85 + j * .42
            gun2(f'Arme_Comptoir_{k + 1}_{j + 1}', cg, C(CT, T(x if kd != 'machete' else x - .1, .8, -.05), Rx(-pi / 2), Rz(.15 if kd in ('knife', 'machete') else -.1)), kd, locked_by=f'Vitrine_Comptoir_{k + 1:02d}_Vitre')
        if k == 1:
            for j in range(4): S_.add(cg, 'Olive_Drab', sphere_geom(1, 10, 8), C(CT, T(.2 + j * .12, .83, .18), S(.04, .05, .04)))
        for j in range(3): cyl(cg, 'Arme_Metal', CT, (-.8 + j * .3, .82, .2), (-.8 + j * .3 + .14, .82, .2), .018, 10)
    # ---- LMG on a display pedestal with ammo belt
    PD = C(F, T(.4, y0, -5.2))
    pd = grp('Socle_Mitrailleuse', tuple(_W(PD, (0, 0, 0))), g, interactive='display')
    box(pd, 'Metal_Dark', PD, (0, .45, 0), (1.3, .9, .7)); box(pd, 'Velours', PD, (0, .91, 0), (1.25, .02, .65))
    box(pd, 'Light_Cool', PD, (0, .88, .36), (1.2, .02, .01))
    gun2('Arme_Mitrailleuse', pd, C(PD, T(-.05, 1.12, 0), Ry(-.2)), 'lmg')
    for k in range(14):
        p0 = _W(PD, (-.5 + k * .055, .935, .25 - .02 * math.sin(k * .7))); cyl(pd, 'Brass', I4, p0, p0 + np.array([0, .0, 0]) + F[:3, 2] * .07, .008, 6)
    # ---- flamethrower on a stand (right wall front) + open weapons crate (front left)
    FT = C(SR(-1.3), T(0, y0, .35))
    gun2('Arme_Lance_Flammes', g, FT, 'flamethrower')
    box(g, 'Metal_Dark', FT, (0, .04, 0), (.7, .08, .5))
    OC = C(F, T(u0 + 2.6, y0, -1.4), Ry(.1))
    oc = grp('Caisse_Armes_Ouverte', tuple(_W(OC, (0, 0, 0))), g, interactive='chest', state='open')
    box(oc, 'Bois_Palette', OC, (0, .25, 0), (1.3, .5, .55)); box(oc, 'Sac_Sable', OC, (0, .46, 0), (1.22, .04, .48))
    box(oc, 'Bois_Palette', C(OC, T(0, .5, -.3), Rx(-1.2)), (0, .0, .27), (1.3, .04, .55))
    quad(oc, 'Crate_Stencil', OC, (0, .25, .28), .5, .25)
    for j, kd in enumerate(('ak', 'ar', 'ak')): gun2(f'Arme_Caisse_{j + 1}', oc, C(OC, T(-.1, .5, -.15 + j * .15), Rx(-pi / 2), Ry(.05 * j)), kd)

R = room(RIGHT, 'Zone_05_Armurerie', 5, -12, 2, B_, B_ + 3.2, 9, sign_k=4, light=((1, .8, .55), 14), facade_u=(-10, -2)); interior_armory2(RIGHT, R, -12, 2, B_, 9); armory_extras(RIGHT, R, -12, 2, B_, 9)

R = room(LEFT, 'Zone_06_Local_Electrique', 6, -4, 12, A, A + 3.2, 14, sign_k=5, light=((1, .75, .6), 14), facade_u=(2, 10)); interior_electrical(LEFT, R, -4, 12, A, 14)

# ---------------------------------------------------------------- vent tunnel (zone 9)
g = grp('Zone_09_Sas_Ventilation', zone=9)
# --- corridor volume (world coords): x 15 -> 33, z -10.8 -> -6.2, floor +0.35, ceiling 4.2
X0, X1, ZL, ZR, FY, CH = 15.0, 33.0, -10.8, -6.2, .35, 4.2
ZC = (ZL + ZR) / 2; LN = X1 - X0
sh = grp('Zone09_Structure', parent=g)
box(sh, 'Floor_Concrete', I4, ((X0 + X1) / 2, -.05, ZC), (LN, .1, ZR - ZL), world=4)
box(sh, 'Wall_Plates', I4, ((X0 + X1) / 2 + .3, CH / 2, ZL - .15), (LN + .6, CH, .3), world=4)
box(sh, 'Wall_Plates', I4, ((X0 + X1) / 2 + .3, CH / 2, ZR + .15), (LN + .6, CH, .3), world=4)
box(sh, 'Wall_Dark', I4, ((X0 + X1) / 2 + .3, CH + .15, ZC), (LN + .6, .3, ZR - ZL + .6), world=4)
# (mur du fond du sas remplacé par l'ouverture vers la caverne : voir nuke_block.py)
for x in np.arange(16.0, X1, 2.0):  # ceiling beams
    box(sh, 'Metal_Dark', I4, (x, CH - .12, ZC), (.16, .24, ZR - ZL))
for x in np.arange(17.0, X1, 4.0):  # wall ribs (both sides)
    for z in (ZL + .08, ZR - .08): box(sh, 'Rust', I4, (x, CH / 2, z), (.22, CH, .16))
# --- GrateFloor: raised walkway + side ledge, pipes underneath
gf = grp('GrateFloor', parent=g)
box(gf, 'Grating', I4, ((16.2 + X1) / 2, FY - .02, -8.5), (X1 - 16.2, .04, 2.2), world=.5)
box(gf, 'Grating', I4, ((16.2 + X1) / 2, FY - .02, -6.8), (X1 - 16.2, .04, 1.2), world=.5)
box(gf, 'Grating', I4, ((16.2 + X1) / 2, FY - .02, -10.2), (X1 - 16.2, .04, .8), world=.5)
for z in (-9.6, -7.4, -10.6, -6.25):
    box(gf, 'Metal_Dark', I4, ((16.2 + X1) / 2, FY - .12, z), (X1 - 16.2, .2, .08))
for z in (-9.6, -7.4): box(gf, 'Yellow_Paint', I4, ((16.2 + X1) / 2, FY + .005, z), (X1 - 16.2, .012, .1))
box(gf, 'Metal_Dark', I4, ((16.2 + X1) / 2, FY - .12, -8.5), (X1 - 16.2, .2, .06))
for x in np.arange(16.8, X1, 1.5): box(gf, 'Metal_Dark', I4, (x, FY / 2 - .04, ZC), (.08, FY - .1, ZR - ZL - .1))
for z, r in ((-9.9, .12), (-9.0, .08), (-7.9, .1), (-6.7, .06)):
    pipe_run(gf, 'Pipe_Black' if r != .1 else 'Rust', [(15.8, .14, z), (X1 - .1, .14, z)], r, 2.5)
# --- Marches d'accès : escalier métallique 3 marches (hall -> passerelle)
st = grp('Zone09_Marches', parent=g)
SX0, SX1, NST = 14.4, 15.45, 3
rise_, tread_ = FY / NST, (SX1 - SX0) / NST
for i in range(NST):
    xf = SX0 + i * tread_; top = rise_ * (i + 1)
    box(st, 'Metal_Dark', I4, ((xf + SX1) / 2, (top - .04) / 2, -8.5), (SX1 - xf, top - .04, 2.16))
    box(st, 'Grating', I4, (xf + tread_ / 2, top - .02, -8.5), (tread_ + .01, .04, 2.2), world=.5)
    box(st, 'Hazard_Stripes', I4, (xf + .035, top - .008, -8.5), (.07, .02, 2.2))
    box(st, 'Metal_Steel', I4, (xf + .006, (top - .02) / 2, -8.5), (.012, top - .02, 2.2))
ang_ = math.atan2(FY, SX1 - SX0); Ls = math.hypot(FY, SX1 - SX0)
for z in (-9.64, -7.36):
    box(st, 'Yellow_Paint', I4, ((SX0 + SX1) / 2 + .03, FY / 2 + .02, z), (Ls + .05, .2, .05), Rz(ang_))
    p0 = np.array([SX0 + .06, rise_, z]); p1 = np.array([16.4, FY, z])
    cyl(st, 'Yellow_Paint', I4, p0, p0 + [0, 1.0, 0], .024, 8)
    cyl(st, 'Yellow_Paint', I4, p0 + [0, 1.0, 0], p1 + [0, 1.1, 0], .028, 8)
    cyl(st, 'Yellow_Paint', I4, p0 + [0, .5, 0], p1 + [0, .55, 0], .02, 6)
    sph(st, 'Yellow_Paint', I4, p0 + [0, 1.0, 0], .03, 8, 6)
box(st, 'Grating', I4, ((SX1 + 16.2) / 2, FY - .02, -8.5), (16.2 - SX1 + .01, .04, 2.2), world=.5)
box(st, 'Metal_Dark', I4, ((SX1 + 16.2) / 2, (FY - .04) / 2, -8.5), (16.2 - SX1, FY - .04, 2.16))
box(st, 'Metal_Steel', I4, (SX0 - .12, .006, -8.5), (.24, .012, 2.6))
box(st, 'Hazard_Stripes', I4, (SX0 - .32, .004, -8.5), (.16, .008, 2.6))
for z0, z1 in ((ZL, -9.67), (-7.33, ZR)):
    box(st, 'Metal_Dark', I4, ((15.0 + 16.2) / 2, FY / 2, (z0 + z1) / 2), (1.2, FY, z1 - z0))
    box(st, 'Hazard_Stripes', I4, (15.0, FY / 2, (z0 + z1) / 2), (.03, FY, z1 - z0))
# --- VentilationFan_01..03 (left wall), caissons + static grilles, rotating blades
for k, xc in enumerate((18.6, 22.4, 26.2)):
    fc = np.array([xc, FY + 1.6, ZL + .75]); MV((xc, FY, ZL))
    cs = grp(f'VentilationCaisson_{k + 1:02d}', parent=g)
    box(cs, 'Metal_Dark', I4, (xc, FY + 1.6, ZL + .35), (3.4, 3.1, .7))
    box(cs, 'Rust', I4, (xc, FY + .06, ZL + .36), (3.5, .12, .74))
    for dx in (-1.62, 1.62): box(cs, 'Metal_Dark', I4, (xc + dx, FY + 1.6, ZL + .38), (.16, 3.12, .76))
    for dx in (-1.45, 1.45):
        for dy in (-1.4, 1.4): sph(cs, 'Chrome', I4, (xc + dx, fc[1] + dy, ZL + .71), .035, 6, 4)
    S_.add(cs, 'Rubber_Black', cyl_geom(1.35, 1.35, .05, 48), C(T(xc, fc[1], ZL + .42), Rx(pi / 2)))
    S_.add(cs, 'Metal_Steel', cyl_geom(1.42, 1.42, .32, 48, False, 1, inside=True), C(T(xc, fc[1], ZL + .56), Rx(pi / 2)))
    S_.add(cs, 'Metal_Dark', torus_geom(1.42, .07, 64, 8), C(T(xc, fc[1], ZL + .72)))
    for R_ in (.32, .58, .84, 1.1, 1.34): S_.add(cs, 'Chrome', torus_geom(R_, .011, 48, 4), C(T(xc, fc[1], ZL + .8)))
    for j in range(16):
        a = j * pi / 8; cyl(cs, 'Chrome', I4, (xc + .18 * math.cos(a), fc[1] + .18 * math.sin(a), ZL + .8), (xc + 1.36 * math.cos(a), fc[1] + 1.36 * math.sin(a), ZL + .8), .009, 4, False)
    fan_g = grp(f'VentilationFan_{k + 1:02d}', tuple(fc - [0, 0, .2]), g, interactive='fan', animated='rotate_z', speed=3.0 + k * .7)
    S_.add(fan_g, 'Metal_Steel', cyl_geom(.3, .3, .3, 24), C(T(*(fc - [0, 0, .2])), Rx(pi / 2)))
    sph(fan_g, 'Metal_Steel', I4, tuple(fc - [0, 0, .05]), .2, 16, 8)
    for b in range(5):
        box(fan_g, 'Metal_Dark', C(T(*(fc - [0, 0, .2])), Rz(b * 2 * pi / 5)), (0, .72, 0), (.42, .95, .03), Ry(.45))
    POP()
# --- YellowRailing
yr = grp('YellowRailing', parent=g)
railing(yr, (16.4, -9.6), (X1 - 1.7, -9.6), FY)
railing(yr, (16.4, -7.4), (21.0, -7.4), FY)
railing(yr, (29.6, -7.4), (X1 - 1.7, -7.4), FY)
# --- right wall: pipes, cabinets, electrical boxes
tw = grp('Zone09_Mur_Technique', parent=g)
for z, y, r, m in ((ZR - .18, 1.1, .06, 'Pipe_Black'), (ZR - .25, 2.55, .09, 'Rust'), (ZR - .2, 2.85, .05, 'Pipe_Red')):
    pipe_run(tw, m, [(15.7, y, z), (X1 + .25, y, z)], r, 2.2)
for x, r, m in ((16.9, .1, 'Rust'), (17.2, .06, 'Pipe_Black'), (20.6, .08, 'Pipe_Red'), (24.2, .12, 'Rust'), (30.6, .09, 'Pipe_Black'), (31.0, .05, 'Rust')):
    pipe_run(tw, m, [(x, FY, ZR - .22), (x, CH - .1, ZR - .22)], r, 1.6)
for x in (24.2, 30.6): S_.add(tw, 'Metal_Steel', cyl_geom(.1, .1, .04, 16), C(T(x, 1.6, ZR - .4), Rx(pi / 2))); sph(tw, 'Paper', I4, (x, 1.6, ZR - .43), .07, 10, 6)
for x, w, h in ((19.0, .95, 2.3), (22.3, .8, 1.9), (31.9, 1.0, 2.5)):
    MV((x, FY, ZR)); box(tw, 'Door_Grey', I4, (x, FY + h / 2, ZR - .3), (w, h, .55))
    quad(tw, 'Breaker_Cabinet', C(T(x, FY + h / 2, ZR - .576), Ry(pi)), (0, 0, 0), w - .06, h - .1); POP()
for x, y in ((21.3, 1.75), (25.3, 1.9), (25.9, 1.6), (29.0, 2.0)):
    box(tw, 'Door_Grey', I4, (x, y, ZR - .12), (.4, .5, .2)); sph(tw, 'Light_Red' if x < 25.5 else 'Light_Green', I4, (x + .12, y + .16, ZR - .225), .014, 6, 4)
    cyl(tw, 'Pipe_Black', I4, (x, y - .25, ZR - .12), (x, FY, ZR - .12), .025, 6)
quad(tw, 'Zone09_Stencil', C(T(23.3, 2.7, ZR - .02), Ry(pi)), (0, 0, 0), 1.1, .55)
quad(tw, 'Danger_Sign', C(T(19.0, FY + 2.6, ZR - .02), Ry(pi)), (0, 0, 0), .4, .4)
# --- DeskStation
ds = grp('DeskStation', parent=g, interactive='laptop'); MV((27.4, FY, ZR))
DB = C(T(27.4, FY, ZR - .42), Ry(pi))
desk(ds, DB, 2.4, .8)
box(ds, 'Metal_Dark', DB, (0, .45, -.39), (2.3, .7, .02))
LB = C(DB, T(.25, .76, .05), Ry(.25))
box(ds, 'Plastic_Dark', LB, (0, .012, 0), (.36, .024, .25)); box(ds, 'Plastic_Beige', LB, (0, .026, .03), (.3, .004, .12))
box(ds, 'Plastic_Dark', LB, (0, .16, -.13), (.36, .25, .012), Rx(-.22))
quad(ds, 'Laptop_Screen', LB, (0, .16, -.123), .32, .21, R=Rx(-.22))
box(ds, 'Metal_Steel', DB, (-.45, .84, -.1), (.35, .16, .25)); sph(ds, 'Light_Green', DB, (-.35, .88, .026), .01, 6, 4)
box(ds, 'Plastic_Dark', DB, (.9, .82, -.05), (.3, .12, .2)); cyl(ds, 'Chrome', DB, (.9, .88, -.05), (.95, 1.12, -.08), .006, 4)
S_.add(ds, 'Metal_Steel', cyl_geom(.08, .08, .03, 16), C(DB, T(-.8, 1.0, -.15), Rx(pi / 2))); cyl(ds, 'Metal_Dark', DB, (-.8, .78, -.15), (-.8, .92, -.15), .012, 6)
box(ds, 'Plastic_Dark', DB, (.6, .77, .2), (.06, .025, .09))
for k in range(4):
    a = np.array([-.3 + k * .25, .77, -.3]); b = a + [rng.random() * .2, -.55, -.08]
    cyl(ds, 'Rubber_Black', DB, a, (a + b) / 2 + [0, -.1, .05], .007, 4); cyl(ds, 'Rubber_Black', DB, (a + b) / 2 + [0, -.1, .05], b, .007, 4)
crate(ds, C(DB, T(.75, 0, .05), Ry(.1)), (.55, .3, .35), False)
POP()
box(ds, 'Light_Warm', I4, (28.6, 2.9, ZR - .12), (1.1, .1, .1)); box(ds, 'Metal_Dark', I4, (28.6, 2.9, ZR - .08), (1.25, .2, .12))
box(ds, 'Light_Warm', I4, (17.9, 2.9, ZR - .12), (1.1, .1, .1)); box(ds, 'Metal_Dark', I4, (17.9, 2.9, ZR - .08), (1.25, .2, .12))
# --- CeilingPipes: big ducts + cable bundles
cp = grp('CeilingPipes', parent=g)
for z, y, r in ((-9.6, 3.62, .38), (-6.95, 3.68, .32)):
    pipe_run(cp, 'Metal_Steel', [(15.7, y, z), (X1 - .2, y, z)], r, 1.8)
    for x in np.arange(17, X1, 2.0): box(cp, 'Metal_Dark', I4, (x, (y + CH) / 2 + r / 2, z), (.05, CH - y - r + .1, .05))
for zz in (-7.7, -7.55, -7.4, -9.2):
    for x in np.arange(15.8, X1 - 1, 2.0):
        a = np.array([x, 4.02, zz]); b = np.array([x + 2, 4.02, zz]); m = (a + b) / 2 - [0, .22, 0]
        cyl(cp, 'Rubber_Black', I4, a, m, .02, 4, False); cyl(cp, 'Rubber_Black', I4, m, b, .02, 4, False)
# --- neon fixtures (Lights) + real lights
lt = grp('Zone09_Lights', parent=g)
for x in (18.0, 22.5, 27.0, 31.5):
    box(lt, 'Metal_Dark', I4, (x, CH - .28, ZC), (1.4, .06, .3)); box(lt, 'Light_Cool', I4, (x, CH - .33, ZC), (1.25, .04, .14))
    for dx in np.linspace(-.6, .6, 6): box(lt, 'Metal_Dark', I4, (x + dx, CH - .37, ZC), (.01, .09, .3))
S_.light('Zone09_Light_Neon_1', 'point', (19.5, 3.5, ZC), (.78, .88, 1), 16, 10)
S_.light('Zone09_Light_Neon_2', 'point', (27.0, 3.5, ZC), (.78, .88, 1), 14, 10)
S_.light('Zone09_Light_Bureau', 'point', (28.2, 2.6, ZR - .6), (1, .62, .3), 8, 6)
S_.light('Zone09_Light_Porte', 'point', (31.5, 3.3, ZC), (.7, .85, 1), 8, 7)
# --- HeavyBlastDoor at the far end
hb = grp('HeavyBlastDoor', parent=g)
DX = X1 + .28
box(hb, 'Metal_Dark', I4, (DX - .1, 3.15, ZC), (.5, .5, 3.6)); box(hb, 'Metal_Dark', I4, (DX - .1, 1.6, -10.1), (.5, 3.2, .6)); box(hb, 'Metal_Dark', I4, (DX - .1, 1.6, -6.9), (.5, 3.2, .6))
for z in (-9.78, -7.22):
    for y in np.arange(.7, 3.0, .55): sph(hb, 'Chrome', I4, (DX - .36, y, z), .03, 6, 4)
quad(hb, 'Hazard_Stripes', C(T(DX - .36, 3.15, ZC), Ry(-pi / 2)), (0, 0, 0), 3.0, .2)
for side, hz, sgn in (('G', -9.75, -1.0), ('D', -7.25, 1.0)):
    lf = grp(f'HeavyBlastDoor_{side}', (DX - .25, FY, hz), hb, interactive='blast_door', swing=1.35 * (1 if side == 'D' else -1), locked=True)
    F9 = frame((DX - .25, 0, ZC), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    uh = hz - ZC
    door_leaf(lf, F9, uh, uh / 2, FY + .005, 1.23, 2.48, 0.0, .18, 'blast', 'Door_Blast', label=None)
ZW = ZC - .62                                                          # volant porté par le vantail G (ne bloque plus l'ouverture)
MV((DX - .5, FY + 1.45, ZW))
lk = grp('HeavyBlastDoor_Verrou', (DX - .5, FY + 1.45, ZW), 'HeavyBlastDoor_G', interactive='blast_lock', animated='rotate_x')
S_.add(lk, 'Brass', torus_geom(.22, .025, 32, 8), C(T(DX - .5, FY + 1.45, ZW), Ry(pi / 2)))
for k in range(4): box(lk, 'Brass', C(T(DX - .5, FY + 1.45, ZW), Rx(k * pi / 2)), (0, .11, 0), (.03, .22, .03))
cyl(lk, 'Brass', I4, (DX - .5, FY + 1.45, ZW), (DX - .36, FY + 1.45, ZW), .05, 10)
POP()
box(hb, 'Plastic_Dark', I4, (DX - .36, FY + 1.5, -6.55), (.06, .3, .2)); sph(hb, 'Light_Red', I4, (DX - .4, FY + 1.58, -6.55), .02, 6, 4)
red_beacon(hb, C(T(DX - .36, 3.75, ZC), Ry(-pi / 2)), 0, 0)
# --- collisions (invisible, Godot '-colonly' convention + extras.collider)
def collider(name, c, s):
    cg = grp(name + '-colonly', parent=g, collider=True)
    box(cg, 'Collider', I4, c, s)
collider('Zone09_Col_Sol', ((SX1 + X1) / 2, FY - .1, ZC), (X1 - SX1, .2, ZR - ZL))
cg_ = grp('Zone09_Col_Marches-colonly', parent=g, collider=True)
box(cg_, 'Collider', I4, ((SX0 + SX1) / 2, FY / 2 - .1, -8.5), (Ls, .2, 2.2), Rz(ang_))
collider('Zone09_Col_GardeCorps_G', ((16.4 + X1 - 1.7) / 2, FY + .6, -9.65), (X1 - 1.7 - 16.4, 1.2, .1))
collider('Zone09_Col_GardeCorps_D1', (18.7, FY + .6, -7.35), (4.6, 1.2, .1))
collider('Zone09_Col_GardeCorps_D2', ((29.6 + X1 - 1.7) / 2, FY + .6, -7.35), (X1 - 1.7 - 29.6, 1.2, .1))
collider('Zone09_Col_Mur_D', ((X0 + X1) / 2, 2, ZR - .3), (LN, 4, .6))
MV((27.4, FY, ZR)); collider('Zone09_Col_Bureau', (27.4, FY + .5, ZR - .45), (2.5, 1.0, .9)); POP()
collider('Zone09_Col_Porte', (X1 - .05, 2, ZC), (.3, 4, ZR - ZL))
for nm, p in (('Spawn_Zone09_Entree', (16.6, FY, ZC)), ('Spawn_Zone09_Bureau', (27.4, FY, -7.9)), ('Spawn_Zone09_Porte', (31.8, FY, ZC))):
    grp(nm, p, g, spawn=True)
for a in (-10.75, -6.25): box(g, 'Hazard_Stripes', RIGHT, (a, 1.6, .02), (.5, 3.2, .12))
cu = -8.5
box(g, 'Hazard_Stripes', RIGHT, (cu, 3.35, .02), (4.5, .3, .12))
sign(g, RIGHT, 8, cu, 3.62, 2.6, .5, .1)

# ---------------------------------------------------------------- vault (zone 10)
VU, VY = 4.5, 3.4
g = grp('Zone_10_Sortie_Vault', zone=10)
MV(_W(RIGHT, (VU, VY, 0)))
VB = C(RIGHT, T(VU, VY, 0))
S_.add(g, 'Hazard_Stripes', annulus_geom(3.05, 3.85, 72, 14), C(VB, T(0, 0, .03)))
S_.add(g, 'Metal_Dark', torus_geom(3.9, .12, 72, 8), C(VB, T(0, 0, .06)))
S_.add(g, 'Metal_Dark', torus_geom(3.05, .16, 72, 8), C(VB, T(0, 0, .1)))
S_.add(g, 'Metal_Dark', annulus_geom(2.9, 3.05, 72, 1), C(VB, T(0, 0, .01)))
for k in range(36):
    a = k * 2 * pi / 36; sph(g, 'Metal_Steel', VB, (math.cos(a) * 3.45, math.sin(a) * 3.45, .07), .05, 6, 4)
box(g, 'Metal_Dark', VB, (-3.25, 1.2, .35), (.45, .9, .6)); box(g, 'Metal_Dark', VB, (-3.25, -1.2, .35), (.45, .9, .6))
door = grp('Vault_Porte', tuple(C(VB, T(-2.95, 0, .3))[:3, 3]), g, interactive='vault_door', locked=True)
S_.add(door, 'Metal_Steel', cyl_geom(2.9, 2.9, .55, 64, True, 1), C(VB, T(0, 0, .3), Rx(pi / 2)))
S_.add(door, 'Metal_Dark', torus_geom(2.3, .1, 64, 8), C(VB, T(0, 0, .6)))
S_.add(door, 'Metal_Dark', torus_geom(1.25, .08, 48, 8), C(VB, T(0, 0, .6)))
for k in range(28):
    a = k * 2 * pi / 28; S_.add(door, 'Chrome', cyl_geom(.06, .06, .06, 8), C(VB, T(math.cos(a) * 2.65, math.sin(a) * 2.65, .6), Rx(pi / 2)))
for k in range(4):
    a = pi / 4 + k * pi / 2
    box(door, 'Metal_Dark', C(VB, Rz(a)), (1.85, 0, .62), (1.25, .38, .14))
    box(door, 'Metal_Steel', C(VB, Rz(a)), (3.1, 0, .45), (.6, .3, .2))
for k in range(4): box(door, 'Metal_Dark', C(VB, Rz(k * pi / 2)), (0, 1.75, .66), (.2, 1.0, .08))
S_.add(door, 'Metal_Dark', cyl_geom(.45, .45, .2, 24), C(VB, T(0, 0, .7), Rx(pi / 2)))
wheel = grp('Vault_Volant', tuple(C(VB, T(0, 0, 1.0))[:3, 3]), door, interactive='vault_wheel', animated='rotate')
S_.add(wheel, 'Brass', torus_geom(.85, .055, 48, 10), C(VB, T(0, 0, 1.0)))
for k in range(6):
    a = k * pi / 3; cyl(wheel, 'Brass', VB, (0, 0, 1.0), (math.cos(a) * .85, math.sin(a) * .85, 1.0), .03, 8)
    sph(wheel, 'Brass', VB, (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.0), .06, 8, 6)
    cyl(wheel, 'Brass', VB, (math.cos(a) * .85, math.sin(a) * .85, 1.0), (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.0), .025, 6)
S_.add(wheel, 'Brass', cyl_geom(.16, .16, .35, 16), C(VB, T(0, 0, .9), Rx(pi / 2)))
quad(g, 'Sign_Exit', RIGHT, (VU, 8.6, .12), 1.5, .56); box(g, 'Metal_Dark', RIGHT, (VU, 8.6, .05), (1.6, .66, .12))
sign(g, RIGHT, 9, VU, 7.75, 2.8, .7, .12)
for a in (VU - 4.3, VU + 4.3):
    red_beacon(g, RIGHT, a, 6.2, .05); red_beacon(g, RIGHT, a, 2.0, .05)
pg = grp('Vault_Panneau_Controle', parent=g, interactive='keypad')
box(pg, 'Metal_Dark', RIGHT, (VU + 4.9, 1.35, .1), (.62, .9, .2)); quad(pg, 'Vault_Panel', RIGHT, (VU + 4.9, 1.35, .205), .55, .82)
S_.light('Point_Zone_10_Vault', 'point', C(RIGHT, T(VU, 6.8, 1.5))[:3, 3], (1, .1, .06), 40, 14)
quad(g, 'Hazard_Stripes', I4, (13.4, .007, VU), 3.0, 7.0, R=Rx(-pi / 2))
gr = grp('Vault_Grille_Sol', parent=g)
box(gr, 'Metal_Dark', I4, (11.2, -.02, VU), (1.4, .05, 4.4)); box(gr, 'Grating', I4, (11.2, .01, VU), (1.3, .03, 4.3), world=.5)
POP()

# ---------------------------------------------------------------- right wall decor: banner
g = grp('Banniere_Quarantaine'); MV(_W(RIGHT, (4.5, 12.6, 0)))
quad(g, 'Banner_Quarantaine', RIGHT, (4.5, 12.6, .25), 4.2, 5.6)
cyl(g, 'Metal_Dark', RIGHT, (2.2, 15.45, .25), (6.8, 15.45, .25), .05, 8)
for a in (2.5, 6.5): cyl(g, 'Metal_Dark', RIGHT, (a, 15.45, .25), (a, 15.9, 0), .01, 4)
POP()

# ---------------------------------------------------------------- left wall stencil
g = grp('Marquage_Complexe_Z17')
quad(g, 'Stencil_Wall', LEFT, (1.5, 13.8, .02), 9.0, 4.5)

# ---------------------------------------------------------------- entrance (front wall)
g = grp('Entree_Principale', interactive='entrance')
box(g, 'Floor_Concrete', FRONT, (0, -.05, -2.5), (4.6, .1, 5), world=4)
box(g, 'Wall_Dark', FRONT, (0, 4.6, -2.5), (4.6, .2, 5), world=4)
for a in (-2.3, 2.3): box(g, 'Wall_Dark', FRONT, (a, 2.2, -2.5), (.2, 4.4, 5), world=4)
door_frame(g, FRONT, -2.2, 2.2, 0, 4.3, 0.0, -.6, jw=.1, trim=False)
for s_ in (-1, 1):
    door_unit(f'Porte_Blindee_{"G" if s_ < 0 else "D"}', g, FRONT, -2.2 if s_ < 0 else 0.0, 0.0 if s_ < 0 else 2.2, 0, 4.3, 0.0, -.6,
              hinge='L' if s_ < 0 else 'R', open_to='in', kind='blast', mat='Door_Blast', frame=False, keypad=False, t=.24, swing_ang=1.05, locked=True)
grp('Declencheur_Arene', (0, 2.2, 15.5), g, trigger='arene', half_extents=[2.1 * S_.K, 2.2 * S_.K, 1.0 * S_.K], note='franchir ce volume apres ouverture de la grande porte = chargement de l arene')
# ---- portes de niveaux : retour depuis l'arène + porte « niveau précédent » au fond du couloir des cellules
grp('Spawn_Retour_Arene', (0, 0, 9.0), g, spawn=True, yaw=0.0, note='arrivee quand le joueur revient de l arene (regard vers -Z, dos a la grande porte)')
# porte d'ENTRÉE du complexe (retour au niveau précédent) : cage d'accès autonome DERRIÈRE le poste de commande central
# (le demi-cercle), porte tournée vers le dos de la console. Plan : x -1.7..1.7, z -2.7..-5.1.
_npg = grp('Acces_Niveau_Precedent', zone=1)
_KZ0, _KZ1, _KH = -2.7, -5.1, 3.1
box(_npg, 'Wall_Plates', I4, (0, _KH / 2, (_KZ0 + _KZ1) / 2), (3.4, _KH, _KZ0 - _KZ1), world=2)
box(_npg, 'Metal_Dark', I4, (0, _KH + .08, (_KZ0 + _KZ1) / 2), (3.6, .16, _KZ0 - _KZ1 + .2))
for x_ in (-1.72, 1.72):
    box(_npg, 'Hazard_Stripes', I4, (x_, _KH / 2, _KZ0 + .02), (.1, _KH, .08))
    box(_npg, 'Metal_Dark', I4, (x_, _KH / 2, (_KZ0 + _KZ1) / 2), (.08, _KH, _KZ0 - _KZ1 + .02))
box(_npg, 'Hazard_Stripes', I4, (0, .06, _KZ0 + .5), (2.0, .02, .8))                      # bande au sol devant la porte
_FPN = frame((0, 0, _KZ0), (1, 0, 0), (0, 1, 0), (0, 0, 1))                                  # façade avant (vers +Z / console)
door_unit('Porte_Niveau_Precedent', _npg, _FPN, -.8, .8, 0, 2.5, .14, -.02, hinge='L', open_to='out', kind='steel', mat='Door_Grey',
          window=False, label=None, keypad=False, frame=True, leaf_c=.07, t=.07,
          interactive='level_door', level='previous', target='niveau_precedent', locked=False, label_txt='Retour au niveau précédent')
box(_npg, 'Sign_Exit', _FPN, (0, 2.72, .03), (.6, .2, .04))
S_.material('Mot_Retour', tex=tex('mot_retour', TX.stencil_text('RETOUR', 1024, 256, (225, 215, 185))), rough=.85, alpha='BLEND'); TEXT_MATS.add('Mot_Retour')
quad(_npg, 'Mot_Retour', _FPN, (0, 2.95, .02), 1.2, .28)
sph(_npg, 'Light_Red', I4, (0, _KH + .3, (_KZ0 + _KZ1) / 2), .14, 8, 6)
_cc = grp('Acces_Niveau_Precedent_Col-colonly', parent=_npg, collider=True); box(_cc, 'Collider', I4, (0, _KH / 2, (_KZ0 + _KZ1) / 2), (3.5, _KH, _KZ0 - _KZ1 + .1))
grp('Spawn_Depuis_Niveau_Precedent', (0, 0, _KZ0 + 1.0), _npg, spawn=True, yaw=pi / 2, note='arrivee depuis le niveau precedent (devant la porte, regard vers -X pour contourner la console)')
S_.camera('Vue_49_Porte_Niveau_Precedent', (-5.5, 1.75, 2.2), (0, 1.3, _KZ0))
S_.camera('Vue_50_Retour_Arene', (0, 1.75, 9.0), (0, 1.5, 2.0))
kp = grp('Porte_Entree_Clavier', tuple(_W(FRONT, (-2.95, 1.35, .03))), g, interactive='keypad', door='Porte_Blindee_G')
box(kp, 'Metal_Dark', FRONT, (-2.95, 1.35, .03), (.3, .42, .06)); box(kp, 'Plastic_Dark', FRONT, (-2.95, 1.32, .061), (.22, .26, .006))
for i_ in range(3):
    for j_ in range(4): box(kp, 'Metal_Steel', FRONT, (-3.015 + i_ * .065, 1.22 + j_ * .06, .066), (.05, .045, .01))
sph(kp, 'LED_Red', FRONT, (-2.95, 1.5, .062), .02, 6, 4)
for a in (-2.45, 2.45): box(g, 'Hazard_Stripes', FRONT, (a, 2.2, .05), (.3, 4.4, .14))
box(g, 'Hazard_Stripes', FRONT, (0, 4.55, .05), (5.2, .3, .14))
sign(g, FRONT, 10, 0, 5.2, 3.6, .8)
red_beacon(g, FRONT, -3.0, 4.9); red_beacon(g, FRONT, 3.0, 4.9)
S_.light('Point_Entree', 'point', (0, 4.8, 11.2), (1, .12, .06), 14, 10)
quad(g, 'Floor_Decal_Q', FRONT, (7.5, 9.5, .02), 4.5, 4.5)

# ================================================================= FLOOR MARKINGS
print('floor...')
g = grp('Marquage_Sol')
quad(g, 'Floor_Decal', I4, (0, .008, 8.0), 5.2, 5.2, R=Rx(-pi / 2))
def dash(x0, z0, x1, z1, w=.22):
    L = math.hypot(x1 - x0, z1 - z0); yaw = math.atan2(x1 - x0, z1 - z0)
    quad(g, 'Floor_Dash', C(T((x0 + x1) / 2, .006, (z0 + z1) / 2), Ry(yaw - pi / 2), Rx(-pi / 2)), (0, 0, 0), L, w, (0, 0, L / 1.0, 1))
for (a, b) in (((-6.5, -2), (6.5, -2)), ((-6.5, -2), (-6.5, 11)), ((6.5, -2), (6.5, 11)), ((-9.8, -8.6), (9.8, -8.6)), ((-9.8, -8.6), (-9.8, 11)), ((9.8, -8.6), (9.8, 11))):
    dash(a[0], a[1], b[0], b[1])
quad(g, 'Hazard_Stripes', I4, (0, .007, -11.4), 3.8, 1.0, (0, 0, 3.8, 1), R=Rx(-pi / 2))
quad(g, 'Blood', I4, (9.0, .009, 6.5), 1.6, 1.1, R=C(Rx(-pi / 2), Rz(.6)))
quad(g, 'Blood', I4, (-8.5, .009, -6.0), .9, .7, R=C(Rx(-pi / 2), Rz(1.2)))
g = grp('Caniveaux')
for x, zc, zl in ((-12.9, 6.5, 9.0), (12.9, 9.9, 3.4)):
    box(g, 'Metal_Dark', I4, (x, -.03, zc), (.6, .05, zl)); box(g, 'Grating', I4, (x, .005, zc), (.5, .02, zl - .1), world=.5)
box(g, 'Metal_Dark', I4, (0, -.03, -8.0), (8, .05, .5)); box(g, 'Grating', I4, (0, .005, -8.0), (7.9, .02, .4), world=.5)

# ================================================================= CENTRAL CONSOLE
print('console...')
g = grp('Poste_Commande_Central', interactive='console')
MV((0, 0, 4.2))
CC = np.array([0, 0, 4.2]); RAD = 4.2
segs = []
angs = np.linspace(-1.25, 1.25, 11)
for i in range(len(angs) - 1):
    t = (angs[i] + angs[i + 1]) / 2; segs.append((CC + RAD * np.array([math.sin(t), 0, -math.cos(t)]), -t, 2 * RAD * math.sin((angs[1] - angs[0]) / 2)))
for s_ in (-1, 1):
    e = CC + RAD * np.array([math.sin(s_ * 1.25), 0, -math.cos(s_ * 1.25)])
    d = np.array([math.sin(s_ * 1.25 + s_ * pi / 2 * 0), 0, 0])
    for j in range(2):
        segs.append((np.array([e[0] + s_ * .1, 0, e[2] + .55 + j * 1.0]), -s_ * pi / 2, 1.0))
screen_i = 0
for i, (p, yaw, w) in enumerate(segs):
    B = C(T(*p), Ry(yaw))
    box(g, 'Metal_Dark', B, (0, .38, -.08), (w + .01, .76, .66))
    for y in (.22, .52): box(g, 'Metal_Steel', B, (0, y, .26), (w - .16, .24, .02)); box(g, 'Chrome', B, (0, y + .05, .275), (.18, .025, .02))
    box(g, 'Metal_Steel', B, (0, .785, .05), (w + .02, .05, .95))
    box(g, 'Metal_Dark', B, (0, 1.0, -.33), (w, .42, .3))
    S_.add(g, 'Panel_Buttons', plane_geom(w - .06, .36, (0, 0, 1, 1)), C(B, T(0, 1.0, -.17), Rx(-.5)))
    if i % 2 == 0 or i >= 10:
        crt(g, C(B, T(0, 1.22, -.32)), screen_i % 8, flat=(i % 4 == 2)); screen_i += 1
    else:
        box(g, 'Plastic_Dark', B, (0, 1.4, -.33), (w * .7, .36, .22)); quad(g, 'Panel_Buttons', B, (0, 1.4, -.219), w * .68, .34)
    box(g, 'Plastic_Dark', B, (0, .82, .18), (.44, .025, .16))
    for kx in range(10): box(g, 'Plastic_Beige', B, (-.19 + kx * .042, .838, .18), (.03, .01, .12))
    r_ = rng.random()
    if r_ < .35: mug(g, C(B, T(w * .35, .81, .25)))
    if r_ > .55: quad(g, 'Paper', C(B, T(-w * .25, .812, .3), Rx(-pi / 2), Rz(rng.random() - .5)), (0, 0, 0), .21, .3)
    if i in (0, 5, 11): desk_lamp(g, C(B, T(w * .35, .81, -.05), Ry(.6)))
S_.light('Point_Console_Lampe', 'point', (0, 1.9, 1.2), (1, .72, .45), 8, 8)
ch = grp('Chaises_Console', parent=g)
for p in ((0, 0, 1.3), (-2.4, 0, 2.3), (2.5, 0, 2.4)):
    dv = np.array(p) - CC; t = math.atan2(dv[0], -dv[2]); tg = CC + RAD * np.array([math.sin(t), 0, -math.cos(t)])
    chair(ch, C(T(*p), Ry(math.atan2(tg[0] - p[0], tg[2] - p[2]))))
rb = grp('Gyrophare_Console', tuple(segs[9][0] + np.array([0, .81, 0])), g, animated='beacon')
cyl(rb, 'Metal_Dark', T(*segs[9][0]), (0, .81, 0), (0, .9, 0), .09, 12)
S_.add(rb, 'Light_Red', cyl_geom(.08, .06, .16, 12), C(T(*segs[9][0]), T(0, .98, 0)))

POP()
# ================================================================= CRATES & CLUTTER
print('crates...')
g = grp('Caisses_Militaires')
def stack(x, z, yaw, layout):
    B = C(T(x, 0, z), Ry(yaw)); y = 0
    for sz, dx, dz, dyaw in layout:
        crate(g, C(B, T(dx, y, dz), Ry(dyaw)), sz); y += sz[1]
big, med, small = (1.2, .6, .7), (1.0, .5, .6), (.6, .35, .4)
stack(-9.0, -10.6, 0, [(big, 0, 0, 0), (big, 0, 0, .05)]); stack(-8.6, -9.2, .3, [(med, 0, 0, 0)])
stack(9.0, -10.6, 0, [(big, 0, 0, 0), (med, 0, 0, .1)]); stack(8.4, -9.4, -.4, [(small, 0, 0, 0)])
stack(10.2, -5.8, .15, [(big, 0, 0, 0), (med, 0, 0, -.1), (small, 0, 0, .2)])
stack(13.8, 10.6, 0, [(big, 0, 0, pi / 2), (med, 0, 0, pi / 2)]); stack(12.6, 10.9, .3, [(small, 0, 0, 0)])
stack(-13.4, 2.0, pi / 2, [(med, 0, 0, 0)])
stack(13.4, -4.6, pi / 2, [(big, 0, 0, 0), (small, 0, 0, 0)])
stack(-11.5, -10.3, .1, [(med, 0, 0, 0), (small, 0, 0, .2)]); stack(3.3, -9.8, -.1, [(small, 0, 0, 0)])
# barrels
for x, z, m in ((14.1, -1.2, 'Rust'), (13.9, -.5, 'Olive_Drab')):
    MV((x, 0, z)); S_.add(g, m, cyl_geom(.3, .3, .88, 32, False), T(x, .45, z))
    S_.add(g, m, cyl_geom(.285, .285, .02, 32, True), T(x, .875, z))
    S_.add(g, m, cyl_geom(.285, .285, .02, 32, True), T(x, .025, z))
    for y in (.3, .6): S_.add(g, m, torus_geom(.3, .022, 32, 8), C(T(x, y, z), Rx(pi / 2)))
    for y in (.012, .89): S_.add(g, m, torus_geom(.29, .018, 32, 8), C(T(x, y, z), Rx(pi / 2)))
    for dx, rr in ((.16, .045), (-.17, .03)): S_.add(g, 'Metal_Dark', cyl_geom(rr, rr, .025, 12), T(x + dx, .895, z + .05))
    POP()

# ================================================================= PUDDLES (scattered decals, no tiling) + NEW HALL PROPS
print('puddles & props...')
_pa = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
for k_ in range(4): _pa.paste(TX.puddle_decal(512, 11 + k_), ((k_ % 2) * 512, (k_ // 2) * 512))
_pt = tex('puddle_atlas', _pa, 'PNG')
S_.material('Flaque_Eau', tex=_pt, rough=.03, metal=0.0, alpha='BLEND')
S_.material('Flaque_Huile', color=(.55, .42, .3, 1), tex=_pt, rough=.08, metal=0.0, alpha='BLEND')
def _wood_tex(n=512, seed=91):
    a = TX.pnoise(n, 2.0, seed); yy = np.linspace(0, 1, n)[:, None] * np.ones((1, n))
    g_ = .5 + .5 * np.sin(yy * 90 + a * 9)
    c = np.dstack([.47 + .1 * g_, .35 + .08 * g_, .22 + .05 * g_]) * (.75 + .35 * TX.pnoise(n, 1.0, seed + 1)[..., None])
    return TX.to_img(np.clip(c, 0, 1))
S_.material('Bois_Palette', tex=tex('wood', _wood_tex()), rough=.85)
S_.material('Sac_Sable', tex=tex('sandbag', TX.cloth(256, 81, (150, 132, 95))), rough=.95)
S_.material('Carton', tex=tex('carton', TX.cloth(256, 82, (150, 112, 70))), rough=.9)
S_.material('Plastique_Orange', color=(.85, .3, .04), rough=.5)
S_.material('Beton_Barriere', color=(1.6, 1.58, 1.5, 1), tex=t_floor, normal=t_floor_n, rough=.85)

PZ = grp('Flaques_Eau')
_pr = np.random.default_rng(404)
def puddle(x, z, s, mat='Flaque_Eau', y=.008, k=None):
    k = int(_pr.integers(4)) if k is None else k
    r_ = ((k % 2) * .5, (k // 2) * .5, (k % 2) * .5 + .5, (k // 2) * .5 + .5)
    quad(PZ, mat, C(T(x, y, z), Rx(-pi / 2), Rz(_pr.random() * 6.28)), (0, 0, 0), s, s * (.7 + _pr.random() * .5), r_)
n_ = 0
while n_ < 34:                                   # main hall, random but away from the console centre
    x, z = _pr.uniform(-13.5, 13.5), _pr.uniform(-11, 11)
    if (x ** 2 + (z - 2.5) ** 2) < 26: continue
    puddle(x, z, _pr.uniform(1.6, 4.2)); n_ += 1
for z in (-16.5, -20.0, -24.8, -29.0, -31.0): puddle(_pr.uniform(-.6, .6), z, _pr.uniform(1.2, 2.4))    # cells aisle
for x, z in ((12.2, 5.5), (10.8, 2.2), (-11.5, -9.5), (-13.0, 2.5), (6.5, 10.5), (-6.5, -10.5)): puddle(x, z, _pr.uniform(2.0, 3.5))
puddle(13.5, -.9, 1.5, 'Flaque_Huile')

HP = grp('Props_Hall')
# ---- sandbag walls
def sandbags(name, p0, p1, rows=3):
    g_ = grp(name, parent=HP, interactive='cover')
    p0 = np.array([p0[0], 0, p0[1]], float); p1 = np.array([p1[0], 0, p1[1]], float); d = p1 - p0; L = np.linalg.norm(d); yaw = math.atan2(d[0], d[2])
    for r in range(rows):
        n = int(L / .52); off = (.26 if r % 2 else 0)
        for i in range(n - (r % 2)):
            p = p0 + d * ((i * .52 + .26 + off) / L)
            S_.add(g_, 'Sac_Sable', sphere_geom(1, 12, 8), C(T(p[0], .1 + r * .19, p[2]), Ry(yaw + _pr.normal(0, .06)), S(.17, .11, .29)))
# ---- concrete jersey barriers
def jersey(name, x, z, yaw, L=2.0):
    g_ = grp(name, (x, 0, z), HP, interactive='cover')
    prof = [(-.3, 0), (.3, 0), (.3, .1), (.1, .8), (-.1, .8), (-.3, .1)]
    S_.add(g_, 'Beton_Barriere', extrude_geom(prof, L), C(T(x, 0, z), Ry(yaw)))
    box(g_, 'Hazard_Stripes', C(T(x, 0, z), Ry(yaw)), (0, .81, 0), (.21, .02, L - .1))
    for e in (-L / 2 + .25, L / 2 - .25): box(g_, 'Rust', C(T(x, 0, z), Ry(yaw)), (0, .55, e), (.24, .06, .06))
for i, (x, z, yw) in enumerate(((9.3, 2.6, 0), (9.3, 4.7, 0), (9.3, 6.8, .06))):
    jersey(f'Barriere_Beton_{i + 1:02d}', x, z, yw)
# ---- traffic cones
def cone(i, x, z):
    g_ = grp(f'Cone_{i + 1:02d}', (x, 0, z), HP, interactive='prop')
    box(g_, 'Plastique_Orange', I4, (x, .015, z), (.36, .03, .36))
    S_.add(g_, 'Plastique_Orange', cyl_geom(.16, .03, .5, 14, False), T(x, .28, z))
    S_.add(g_, 'Plastic_Beige', cyl_geom(.105, .085, .08, 14, False), T(x, .33, z))
# ---- pallets + cardboard boxes
def pallet(name, x, z, yaw, load=3):
    g_ = grp(name, (x, 0, z), HP, interactive='prop'); B = C(T(x, 0, z), Ry(yaw))
    for e in (-.45, 0, .45): box(g_, 'Bois_Palette', B, (0, .06, e), (1.2, .1, .1))
    for k in range(7): box(g_, 'Bois_Palette', B, (-.54 + k * .18, .125, 0), (.14, .025, 1.0))
    for k in range(3): box(g_, 'Bois_Palette', B, (-.5 + k * .5, .01, 0), (.14, .02, 1.0))
    for k in range(load):
        w_, h_, d_ = _pr.uniform(.4, .6), _pr.uniform(.3, .5), _pr.uniform(.35, .5)
        px, pz = (-.28 if k % 2 == 0 else .28), (-.22 if k < 2 else .22)
        y_ = .14 + (h_ if k >= 4 else 0)
        box(g_, 'Carton', B, (px, y_ + h_ / 2, pz), (w_, h_, d_), Ry(_pr.normal(0, .08)))
        box(g_, 'Plastic_Beige', B, (px, y_ + h_ + .003, pz), (.06, .005, d_ * .98))
# ---- forklift
def forklift(x, z, yaw):
    g_ = grp('Chariot_Elevateur', (x, 0, z), HP, interactive='vehicle', state='off'); B = C(T(x, 0, z), Ry(yaw))
    box(g_, 'Yellow_Paint', B, (0, .55, 0), (1.15, .6, 1.9)); box(g_, 'Metal_Dark', B, (0, .7, -.95), (1.1, .75, .45))
    box(g_, 'Leather', B, (0, 1.0, -.35), (.5, .12, .45)); box(g_, 'Leather', B, (0, 1.3, -.58), (.5, .5, .1))
    S_.add(g_, 'Rubber_Black', torus_geom(.17, .02, 20, 6), C(B, T(0, 1.35, .25), Rx(-1.0)))
    cyl(g_, 'Metal_Dark', B, (0, .9, .35), (0, 1.3, .25), .02, 6)
    for sx in (-.52, .52):
        for sz in (-.75, .45): cyl(g_, 'Metal_Dark', B, (sx, .85, sz), (sx, 2.15, sz), .035, 8)
        box(g_, 'Metal_Dark', B, (sx, 2.17, -.15), (.06, .06, 1.3))
    for k in range(5): box(g_, 'Metal_Dark', B, (0, 2.17, -.7 + k * .28), (1.1, .04, .04))
    for sx in (-.4, .4): box(g_, 'Metal_Dark', B, (sx, 1.3, 1.05), (.1, 2.6, .12))
    box(g_, 'Metal_Dark', B, (0, 2.5, 1.05), (.9, .1, .12))
    car = grp('Chariot_Elevateur_Fourches', tuple(_W(B, (0, .1, 1.15))), g_, interactive='fork', axis='y', travel=1.6)
    box(car, 'Metal_Dark', B, (0, .55, 1.15), (.9, .8, .06))
    for sx in (-.25, .25): box(car, 'Metal_Dark', B, (sx, .1, 1.7), (.12, .05, 1.1)); box(car, 'Metal_Dark', B, (sx, .45, 1.17), (.12, .75, .06))
    for sx, sz, r in ((-.55, .6, .3), (.55, .6, .3), (-.55, -.75, .24), (.55, -.75, .24)):
        S_.add(g_, 'Rubber_Black', cyl_geom(r, r, .22, 18), C(B, T(sx, r, sz), Rz(pi / 2)))
    for sx in (-.35, .35): sph(g_, 'Light_Warm', B, (sx, .75, .96), .05)
    box(g_, 'Light_Red', B, (0, 2.25, -.8), (.12, .08, .12))
forklift(8.4, 9.4, -2.3)
# ---- scaffolding tower
def scaffold(x, z, yaw, w=2.6, d=1.3, lv=2, h=2.0):
    g_ = grp('Echafaudage', (x, 0, z), HP, interactive='climbable'); B = C(T(x, 0, z), Ry(yaw))
    H = lv * h + 1.0
    for sx in (-w / 2, w / 2):
        for sz in (-d / 2, d / 2): cyl(g_, 'Metal_Steel', B, (sx, 0, sz), (sx, H, sz), .03, 8); box(g_, 'Metal_Dark', B, (sx, .02, sz), (.16, .04, .16))
    for l in range(lv + 1):
        y = .2 + l * h
        for sz in (-d / 2, d / 2): cyl(g_, 'Metal_Steel', B, (-w / 2, y, sz), (w / 2, y, sz), .022, 6)
        for sx in (-w / 2, w / 2): cyl(g_, 'Metal_Steel', B, (sx, y, -d / 2), (sx, y, d / 2), .022, 6)
        if l > 0:
            for k in range(4): box(g_, 'Bois_Palette', B, (0, y + .03, -d / 2 + .16 + k * (d - .3) / 3), (w - .1, .04, .24))
            for sz in (-d / 2, d / 2): cyl(g_, 'Metal_Steel', B, (-w / 2, y + 1.0, sz), (w / 2, y + 1.0, sz), .02, 6)
        if l < lv:
            for sz in (-d / 2, d / 2): cyl(g_, 'Metal_Steel', B, (-w / 2, y, sz), (w / 2, y + h, sz), .018, 6)
    for k in range(int(H / .3)): cyl(g_, 'Metal_Dark', B, (w / 2 - .02, .3 + k * .3, -.2), (w / 2 - .02, .3 + k * .3, .2), .014, 6)
    crate(g_, C(B, T(-.6, .2 + h + .05, 0)), (.6, .35, .4), False)
scaffold(-9.2, 9.8, .15)
# ---- lockers along the front wall (doors open)
def lockers(x0, z, n=5):
    g_ = grp('Casiers_Hall', (x0, 0, z), HP)
    for i in range(n):
        x = x0 + i * .48; B = C(T(x, 0, z), Ry(pi))
        box(g_, 'Door_Grey', B, (0, .95, -.27), (.46, 1.9, .5))
        dg = grp(f'Casier_Hall_{i + 1:02d}_Porte', tuple(_W(B, (-.22, 0, .0))), g_, interactive='door', mode='swing', axis='y', swing=-1.6 if i != 2 else -1.6, locked=i == 3)
        box(dg, 'Door_Grey', B, (0, .95, 0), (.44, 1.86, .02))
        for y in (1.6, 1.65, 1.7): box(dg, 'Metal_Dark', B, (0, y, .012), (.3, .015, .005))
        box(dg, 'Chrome', B, (.17, 1.0, .02), (.03, .12, .02))
        if i == 3: padlock('Cadenas_Casier_Hall_04', dg, _W(B, (.17, .85, .045)))
lockers(-9.0, 11.45)
# ---- stretcher with body bag
def stretcher(x, z, yaw):
    g_ = grp('Brancard', (x, 0, z), HP, interactive='prop'); B = C(T(x, 0, z), Ry(yaw))
    for sx in (-.28, .28): cyl(g_, 'Chrome', B, (sx, .7, -1.0), (sx, .7, 1.0), .02, 8)
    for sx in (-.28, .28):
        for sz in (-.8, .8): cyl(g_, 'Chrome', B, (sx, .12, sz), (sx, .7, sz), .018, 6); sph(g_, 'Rubber_Black', B, (sx, .07, sz), .06, 8, 6)
    box(g_, 'Mattress_Blood', B, (0, .72, 0), (.56, .03, 1.85))
    S_.add(g_, 'Rubber_Black', sphere_geom(1, 16, 10), C(B, T(0, .85, 0), S(.24, .12, .85)))
# ---- rolling tool cart, cable spools, A-frame signs, fire hose boxes, extra drums
def tool_cart(x, z, yaw):
    g_ = grp('Chariot_Outils', (x, 0, z), HP, interactive='container', state='closed'); B = C(T(x, 0, z), Ry(yaw))
    box(g_, 'Pipe_Red', B, (0, .55, 0), (.9, .85, .5))
    for k in range(5): box(g_, 'Metal_Dark', B, (0, .25 + k * .15, .252), (.8, .01, .01)); box(g_, 'Chrome', B, (0, .3 + k * .15, .26), (.3, .02, .02))
    for sx in (-.38, .38):
        for sz in (-.18, .18): S_.add(g_, 'Rubber_Black', cyl_geom(.06, .06, .04, 10), C(B, T(sx, .06, sz), Rz(pi / 2)))
    cyl(g_, 'Chrome', B, (.46, .95, -.15), (.46, .95, .15), .015, 6)
    box(g_, 'Metal_Dark', B, (-.2, 1.0, 0), (.3, .05, .05)); box(g_, 'Yellow_Paint', B, (.15, 1.02, .05), (.15, .08, .1))
def spool(name, x, z, yaw, r=.6):
    g_ = grp(name, (x, 0, z), HP, interactive='prop'); B = C(T(x, r, z), Ry(yaw))
    for s_ in (-1, 1): S_.add(g_, 'Bois_Palette', cyl_geom(r, r, .06, 24), C(B, T(s_ * .4, 0, 0), Rz(pi / 2)))
    S_.add(g_, 'Rubber_Black', cyl_geom(r * .7, r * .7, .74, 20), C(B, Rz(pi / 2)))
def aframe(name, x, z, yaw):
    g_ = grp(name, (x, 0, z), HP, interactive='prop'); B = C(T(x, 0, z), Ry(yaw))
    for s_ in (-1, 1):
        Bf = C(B, T(0, 0, s_ * .18), Rx(s_ * .2))
        box(g_, 'Metal_Dark', Bf, (0, .55, 0), (.6, 1.05, .02)); quad(g_, 'Danger_Sign', C(Bf, Ry(0 if s_ > 0 else pi)), (0, .7, .012), .42, .42)
for i, (F_, a_) in enumerate(((FRONT, -8.0), (FRONT, 8.0), (BACK, -10.6), (BACK, 10.6))):
    hb = grp(f'Lance_Incendie_{i + 1:02d}', tuple(_W(F_, (a_, 1.4, 0))), HP, interactive='container', state='closed')
    box(hb, 'Rouge_Extincteur', F_, (a_, 1.4, .12), (.65, .65, .24))
    S_.add(hb, 'Pipe_Red', torus_geom(.2, .04, 20, 6), C(F_, T(a_, 1.4, .26)))
    box(hb, 'Plastic_Beige', F_, (a_, 1.82, .1), (.5, .1, .02))


# ================================================================= CANNONS (field guns) — interactive: traverse + elevation
def cannon(name, x, z, yaw, elev=.12):
    B = C(T(x, 0, z), Ry(yaw))                       # forward = local +z
    g_ = grp(name, (x, 0, z), HP, interactive='cannon', state='idle', yaw_axis='y', traverse_range=[-.8, .8], loaded=False)
    cyl(g_, 'Metal_Dark', B, (-.8, .55, 0), (.8, .55, 0), .06, 10)
    for sx in (-.88, .88):
        S_.add(g_, 'Rubber_Black', cyl_geom(.55, .55, .18, 24), C(B, T(sx, .55, 0), Rz(pi / 2)))
        S_.add(g_, 'Olive_Drab', cyl_geom(.36, .36, .2, 20), C(B, T(sx, .55, 0), Rz(pi / 2)))
        S_.add(g_, 'Metal_Dark', cyl_geom(.1, .1, .26, 12), C(B, T(sx, .55, 0), Rz(pi / 2)))
        for k in range(6): box(g_, 'Olive_Drab', C(B, T(sx, .55, 0), Rx(k * pi / 3)), (0, .2, 0), (.06, .32, .05))
    for sx in (-1, 1):
        a = np.array([sx * .18, .5, -.1]); b = np.array([sx * 1.0, .1, -2.7])
        cyl(g_, 'Olive_Drab', B, a, b, .075, 10)
        box(g_, 'Metal_Dark', C(B, T(*b), Ry(-sx * .3)), (0, .05, -.05), (.5, .3, .06), Rx(.4))
        cyl(g_, 'Metal_Dark', B, b + [0, .05, .25], b + [0, .05, .45], .04, 8)
    box(g_, 'Olive_Drab', B, (0, .72, .05), (.5, .25, 1.1))
    for sx in (-1, 1):
        box(g_, 'Olive_Drab', B, (sx * .45, 1.15, .62), (.78, 1.15, .035), Ry(sx * .18) @ Rx(-.12))
    box(g_, 'Olive_Drab', B, (0, 1.68, .55), (1.55, .08, .04), Rx(-.12))
    box(g_, 'Olive_Drab', B, (0, .72, .58), (.55, .3, .035))
    quad(g_, 'Crate_Stencil', C(B, T(-.45, 1.25, .66), Ry(.18)), (0, 0, 0), .45, .22)
    piv = _W(B, (0, 1.0, .1))
    tb = grp(name + '_Tube', tuple(piv), g_, interactive='cannon_barrel', axis_vec=[round(float(v), 4) for v in B[:3, 0]],
             elevation=elev, elevation_range=[-.05, .7], recoil=.35)
    Bt = C(B, T(0, 1.0, .1), Rx(-elev))
    cyl(tb, 'Metal_Dark', Bt, (0, 0, -.75), (0, 0, .45), .17, 18)
    S_.add(tb, 'Metal_Dark', cyl_geom(.19, .19, .1, 18), C(Bt, T(0, 0, -.78), Rx(pi / 2)))
    cyl(tb, 'Olive_Drab', Bt, (0, 0, .45), (0, 0, 3.0), .1, 18)
    cyl(tb, 'Olive_Drab', Bt, (0, 0, .45), (0, 0, 1.1), .125, 18)
    for dy in (.2, -.17): cyl(tb, 'Metal_Steel', Bt, (0, dy, -.4), (0, dy, 1.0), .05, 10)
    cyl(tb, 'Metal_Dark', Bt, (0, 0, 3.0), (0, 0, 3.38), .15, 16)
    for sx in (-1, 1): box(tb, 'Rubber_Black', Bt, (sx * .14, 0, 3.2), (.04, .12, .18))
    box(tb, 'Metal_Dark', Bt, (-.26, .12, .0), (.1, .14, .3))
    cyl(tb, 'Metal_Dark', Bt, (-.26, .22, -.12), (-.26, .22, .14), .035, 8)
    # ammo crate + shells
    for k in range(3):
        p = _W(B, (1.25 + k * .17, .06, -.3 - k * .05))
        d_ = B[:3, 2] * .45
        cyl(g_, 'Brass', I4, p, p + d_, .055, 12)
        S_.add(g_, 'Metal_Dark', cyl_geom(.055, .012, .16, 12), C(T(*(p + d_ + B[:3, 2] * .08)), align_y(B[:3, 2])))
cannon('Canon_01', -6.0, 8.4, .05)
cannon('Canon_02', 6.0, 8.4, -.08)

# misc wall lamps around hall
g = grp('Eclairage_Mural')
for a in (-13, -11, 11, 13): wall_lamp(g, BACK, a, 2.8)
for a in (-6.5, 6.5): wall_lamp(g, FRONT, a, 3.2)
for a in (-11.5, -.5): wall_lamp(g, LEFT, a, 2.8); red_beacon(g, LEFT, a, 3.5)
for a in (-11.6, -.6): wall_lamp(g, RIGHT, a, 2.8)
for a in (-12, 12): red_beacon(g, FRONT, a, 8.0)

# COMMS_BLOCK
exec(open('comms_block.py').read())
exec(open('nuke_block.py').read())
exec(open('infirm_block.py').read())
exec(open('power_block.py').read())
exec(open('interact_block.py').read())

# ================================================================= CAMERAS
S_.camera('Vue_1_Entree', (0, 1.75, 10.6), (0, 5.0, -12))
S_.camera('Vue_2_Poste_Commande', (0, 1.6, 2.9), (0, 5.4, -12))
S_.camera('Vue_3_Passerelle_Gauche', (-13.4, 10.15, -.6), (4, 2.0, -4.5))
S_.camera('Vue_4_Passerelle_Droite', (13.4, 10.15, -.6), (-4, 2.0, -4.5))
S_.camera('Vue_5_Cellules', (-4.5, 1.75, -5.0), (0, 1.8, -18))
S_.camera('Vue_6_Panoramique', (10.5, 6.5, 11), (-4, 3.0, -6))
S_.camera('Vue_7_Sas_Entree', (15.6, 2.05, -8.5), (33, 1.5, -8.5))
S_.camera('Vue_8_Sas_Turbines', (31.4, 2.05, -7.0), (17, 1.4, -10.4))
S_.camera('Vue_9_Sas_Bureau', (24.3, 2.15, -8.9), (28.2, .9, -6.3))
S_.camera('Vue_10_Couloir_Cellules', (0, 1.7, -13.0), (0, 1.5, -32))
S_.camera('Vue_11_Cellule_C05', (-1.75, 1.7, -24.45), (-4.4, .85, -25.5))
S_.camera('Vue_12_Postes_Observation', (0, 6.2, 3.5), (0, 11.2, -11))
S_.camera('Vue_13_Poste_Obs_Central', (0, 10.15, -14.9), (0, 9.6, -6))
S_.camera('Vue_14_Poste_Obs_A', (-11.7, 12.5, -11.0), (-6, 9.4, -2))
S_.camera('Vue_15_Poste_Commande_x2', (-11.0, 12.0, -23.4), (4, 8.6, -14))
S_.camera('Vue_16_Local_Electrique', (-15.9, 6.0, -6.0), (-24, 5.0, 0.5))
S_.camera('Vue_17_Generateur', (-17.0, 6.0, -8.8), (-21.9, 4.8, -3.4))
S_.camera('Vue_18_Armurerie', (16.0, 10.2, -5.5), (22.5, 9.4, -8.5))

out = sys.argv[1] if len(sys.argv) > 1 else 'hall_principal.glb'
# ================================================================= OPTIMISATION (PC peu puissants)
LIGHT_DROP = {'Spot_Pendant_2', 'Spot_Pendant_4', 'Spot_Pendant_6', 'Spot_Skylight_1', 'Spot_Skylight_3', 'Point_Couloir_Cellules_1',
              'Point_Couloir_Cellules_2', 'Point_Obs_Central_Fond', 'Spot_Table_Tactique', 'Point_Salle_Serveurs', 'Point_Obs_G', 'Point_Obs_D',
              'Projecteur_Obs_G_Light', 'Projecteur_Obs_D_Light', 'Spot_Armurerie_Mur', 'Zone09_Light_Neon_2', 'Zone09_Light_Porte', 'Zone09_Light_Bureau',
              'Point_Console_Lampe', 'Point_Couloir_T_2', 'Point_Serveurs_T02', 'Point_Poste_Radio', 'Point_Carte_Comms', 'Point_Atelier',
              'Point_Dortoir', 'Point_Centre_Controle_2', 'Point_Balise_Tour'}
LIGHT_BOOST = {'Spot_Pendant_1': 1.4, 'Spot_Pendant_3': 1.4, 'Spot_Pendant_5': 1.4, 'Spot_Skylight_2': 1.6, 'Point_Couloir_Cellules_Fond': 1.6,
               'Point_Obs_Central': 1.3, 'Zone09_Light_Neon_1': 1.6, 'Point_Couloir_T_1': 2.2, 'Point_Centre_Controle_1': 1.8}
S_.lights = [L for L in S_.lights if L['name'] not in LIGHT_DROP]
for L in S_.lights:
    if L['name'] in LIGHT_BOOST: L['intensity'] *= LIGHT_BOOST[L['name']]; L['range'] = (L['range'] or 20) * 1.4
S_.lights.append(dict(name='Point_Zone10_Pieces_Nord', kind='point', pos=S_.mapP((-50.0, A + 3.0, 12.6)), color=(1, .82, .62), intensity=90 * 4, range=24 * 2, target=None, inner=.3, outer=.7, parent=None))
S_.lights.append(dict(name='Point_Zone10_Pieces_Sud', kind='point', pos=S_.mapP((-52.0, A + 3.0, 1.5)), color=(1, .82, .62), intensity=80 * 4, range=24 * 2, target=None, inner=.3, outer=.7, parent=None))
import re as _re
_refs = set(_re.findall(r"[A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+", open('z17_interactions.js').read() + open('site/index.html').read()))
S_.MERGE_STATIC = True
S_.KEEP = _refs | {n for n in S_.groups if n.startswith(('VentilationFan_', 'Spawn_'))}
assert len(S_.ctxs) == 1, ('unbalanced layout contexts', S_.ctxs)
gl = S_.write(out, 'Z17_Hall_Principal')
print('triangles', S_.tri, 'nodes', len(gl['nodes']), 'materials', len(gl['materials']), 'lights', len(S_.lights))
import os; print('size MB', os.path.getsize(out) / 1e6)
