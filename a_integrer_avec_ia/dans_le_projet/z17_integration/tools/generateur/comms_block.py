
# =====================================================================================================
#  ZONE 10 — COMPLEXE DE COMMUNICATIONS « TRANS-COM » (1er étage, niveau A)  + EXTÉRIEUR SAT-1
#  Accès : portes blindées dans le mur GAUCHE du hall (passerelle A) -> tunnel à câbles -> couloir T
#  Coordonnées en unités "plan" (x2 appliqué par Scene.UNIFORM comme le reste de la carte)
# =====================================================================================================
print('comms complex...')
import comms_tex as CT

# ---------------------------------------------------------------- materials
_c, _m, _n = CT.rock_tex(); S_.material('Roche', tex=tex('roche', _c), mr=tex('roche_mr', _m), normal=tex('roche_n', _n), metal=1, rough=1)
_c, _m, _n = CT.ash_ground(); S_.material('Terre_Cendre', tex=tex('terre_cendre', _c), mr=tex('terre_cendre_mr', _m), normal=tex('terre_cendre_n', _n), metal=1, rough=1)
S_.material('Ciel_Apocalyptique', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('ciel_apocalyptique', CT.sky_storm()), emis_strength=1.0, rough=1, double=True)
S_.material('Comms_Plaques', tex=tex('comms_plaques', CT.comms_plates()), rough=.85, metal=.2)
S_.material('Screen_K_commstatus', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_commstatus', CT.comms_status()), emis_strength=1.6, rough=.2)
S_.material('Screen_K_monderouge', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_monderouge', CT.world_red()), emis_strength=1.5, rough=.2)
S_.material('Carte_Strategique', tex=tex('carte_strategique', CT.strategic_map()), rough=.9)
S_.material('Pegboard_Outils', tex=tex('pegboard_outils', CT.pegboard_tools()), rough=.7, metal=.2)
S_.material('Croix_Rouge', tex=tex('croix_rouge', CT.red_cross()), rough=.6)
S_.material('Couverture_Olive', tex=tex('couverture_olive', TX.cloth(256, 171, (78, 84, 52))), rough=1)
S_.material('Couverture_Bleue', tex=tex('couverture_bleue', TX.cloth(256, 172, (52, 62, 84))), rough=1)
S_.material('Oreiller', tex=tex('oreiller', TX.cloth(256, 173, (170, 165, 150))), rough=1)
pm('Antenne_Blanc', seed=174, paint=(176, 174, 166), under=(80, 70, 60), chip=0.82)
S_.mats['Antenne_Parabole'] = dict(S_.mats['Antenne_Blanc'], double=True)
pm('Rouge_Outils', seed=175, paint=(150, 24, 18), chip=0.8)
pm('Gris_Radio', seed=176, paint=(84, 86, 78), chip=0.8)
S_.material('Cable_Rouge', color=(.32, .03, .02), rough=.6)
S_.material('Cable_Jaune', color=(.6, .45, .05), rough=.6)
S_.material('Bocal_Verre', color=(.55, .6, .5, .55), rough=.1, alpha='BLEND')
for nm_ in ('Comms_Plaques', 'Carte_Strategique', 'Pegboard_Outils', 'Croix_Rouge'): TEXT_MATS.add(nm_)

def plate(g, B, k, w, h):
    """stencil plate k (CT.STENCIL_CELLS) on frame B (z = wall normal)"""
    u0, v0 = (k % 4) / 4, (k // 4) / 2
    box(g, 'Metal_Dark', B, (0, 0, .01), (w + .06, h + .06, .02))
    quad(g, 'Comms_Plaques', B, (0, 0, .022), w, h, (u0, v0, u0 + .25, v0 + .5))

# frames for walls (z local = wall normal pointing INTO the space you stand in)
def FS(z, x=0, y=0): return frame((x, y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1))       # faces +z
def FN(z, x=0, y=0): return frame((x, y, z), (-1, 0, 0), (0, 1, 0), (0, 0, -1))     # faces -z
def FE(x, z=0, y=0): return frame((x, y, z), (0, 0, 1), (0, 1, 0), (-1, 0, 0))      # faces -x
def FW(x, z=0, y=0): return frame((x, y, z), (0, 0, -1), (0, 1, 0), (1, 0, 0))      # faces +x
def at(x, y, z, yaw=0.0): return C(T(x, y, z), Ry(yaw))

TZ = 7.3                    # axis of tunnel / corridor
YT = A + 3.4                # ceiling of the complex
CY, RT = A + 1.5, 2.8       # tunnel centre height, radius
XT0, XT1 = -15.6, -33.0     # tunnel x range
XC1, XA1 = -63.0, -82.0     # corridor end (vault) / airlock end (exterior wall)

# ---------------------------------------------------------------- hall: opening in LEFT wall + catwalk extension
HW = grp('Zone_10_Acces_Hall', zone=10)
deck(HW, -15, -12, 0, 9.9, A)
for z in (4.9, 9.75): post(HW, -12.15, z, 0, A - .3)
railing(HW, (-12, 0), (-12, 9.9), A); railing(HW, (-15, 9.9), (-12, 9.9), A)
door_frame(HW, LEFT, -9.3, -5.3, A, 3.2, 0.0, -.6, jw=.1, trim=True)
for s_ in (-1, 1):
    door_unit(f'Porte_Tunnel_Hall_{"G" if s_ < 0 else "D"}', HW, LEFT, -9.3 if s_ < 0 else -7.3, -7.3 if s_ < 0 else -5.3, A, 3.2, 0.0, -.6,
              hinge='L' if s_ < 0 else 'R', open_to='in', kind='blast', mat='Door_Blast', frame=False, keypad=False, t=.22, swing_ang=1.38, locked=True, zone=10)
kp = grp('Porte_Tunnel_Hall_Clavier', tuple(_W(LEFT, (-4.75, A + 1.35, .03))), HW, interactive='keypad', door='Porte_Tunnel_Hall_G')
box(kp, 'Metal_Dark', LEFT, (-4.75, A + 1.35, .03), (.3, .42, .06)); box(kp, 'Plastic_Dark', LEFT, (-4.75, A + 1.32, .061), (.22, .26, .006))
for i_ in range(3):
    for j_ in range(4): box(kp, 'Metal_Steel', LEFT, (-4.815 + i_ * .065, A + 1.22 + j_ * .06, .066), (.05, .045, .01))
led('LED_Porte_Tunnel_Hall', HW, _W(LEFT, (-4.75, A + 1.5, .07)), 'red', .02)
plate(HW, C(LEFT, T(-10.35, A + 2.2, .0)), 0, .9, 1.12)
red_beacon(HW, LEFT, -7.3, A + 3.75)

# ---------------------------------------------------------------- tunnel
print('  tunnel...')
TG = grp('Zone_10_Tunnel_Cables', zone=10)
LT = XT0 - XT1; XM = (XT0 + XT1) / 2
S_.add(TG, 'Wall_Dark', cyl_geom(RT, RT, LT, 32, False, 2.0, inside=True), C(T(XM, CY, TZ), Rz(pi / 2)))
for x in np.arange(XT0 - .6, XT1, -1.6):                                   # ribs
    S_.add(TG, 'Metal_Dark', torus_geom(RT - .06, .09, 32, 6), C(T(x, CY, TZ), Ry(pi / 2)))
    for s_ in (-1, 1):                                                         # cable brackets
        for ang in (-1.15, -.75, -.35, .1):
            p = np.array([x, CY + math.sin(ang) * (RT - .35), TZ + s_ * math.cos(ang) * (RT - .35)])
            q = np.array([x, CY + math.sin(ang) * (RT - .05), TZ + s_ * math.cos(ang) * (RT - .05)])
            cyl(TG, 'Metal_Dark', I4, p, q, .025, 6)
            box(TG, 'Metal_Dark', I4, tuple(p), (.08, .03, .5), Rx(-s_ * (pi / 2 - ang) + pi / 2))
# walkway
XL = XT0 - 2.6                                                            # end of the entrance landing (door swing)
box(TG, 'Grating', I4, ((XL + XT1) / 2, A - .02, TZ), (XL - XT1, .04, 3.0), world=.5)
box(TG, 'Grating', I4, ((XT0 + XL) / 2, A - .02, TZ), (XT0 - XL, .04, 4.5), world=.5)          # landing (full width)
box(TG, 'Hazard_Stripes', I4, (XL + .1, A + .002, TZ), (.15, .01, 4.4), world=1)
for s_ in (-1, 1):
    box(TG, 'Metal_Dark', I4, ((XL + XT1) / 2, A - .14, TZ + s_ * 1.47), (XL - XT1, .24, .06))
    box(TG, 'Metal_Dark', I4, ((XT0 + XL) / 2, A - .14, TZ + s_ * 2.22), (XT0 - XL, .24, .06))
    railing(TG, (XL, TZ + s_ * 1.45), (XT1 + .3, TZ + s_ * 1.45), A)
    railing(TG, (XL, TZ + s_ * 1.45), (XL, TZ + s_ * 2.2), A)
for x in np.arange(XT0 - .8, XT1, -2.4):
    for s_ in (-1, 1): cyl(TG, 'Metal_Dark', I4, (x, A - .25, TZ + s_ * 1.3), (x, CY - RT * .9, TZ + s_ * .9), .04, 6)
    box(TG, 'Metal_Dark', I4, (x, A - .12, TZ), (.08, .2, 2.9))
box(TG, 'Floor_Concrete', I4, (XM, CY - RT + .25, TZ), (LT, .1, 1.8), world=4)
# cable bundles along both sides + pipes on top
rng_c = np.random.default_rng(10)
for s_ in (-1, 1):
    for ang in (-1.15, -.75, -.35, .1):
        r0 = RT - .22
        for k in range(6):
            off = np.array([0, rng_c.normal(0, .06), rng_c.normal(0, .06)])
            p = np.array([XT0 - .2, CY + math.sin(ang) * r0, TZ + s_ * math.cos(ang) * r0]) + off
            q = np.array([XT1 + .2, p[1], p[2]])
            mat = ['Rubber_Black'] * 3 + ['Cable_Rouge'] * 3 + ['Cable_Jaune']
            cyl(TG, mat[int(rng_c.integers(0, 7))], I4, p, q, float(rng_c.uniform(.025, .055)), 6, False)
ribs_x = list(np.arange(XT0 - .6, XT1, -1.6))
for s_ in (-1, 1):                                                         # red power cables draped from rib to rib
    for k, ang in enumerate((.55, .8, 1.05)):
        r0 = RT - .14
        y_, z_ = CY + math.sin(ang) * r0, TZ + s_ * math.cos(ang) * r0
        for xa, xb in zip(ribs_x[:-1], ribs_x[1:]):
            catenary(TG, (xa, y_, z_), (xb, y_, z_), .14 + .05 * k, 'Cable_Rouge', .045 - k * .006)
        for xa in ribs_x: S_.add(TG, 'Metal_Dark', cyl_geom(.06, .06, .08, 8), C(T(xa, y_, z_), Rz(pi / 2)))
for k in range(6):                                                          # loose red cables hanging down the walls
    xa = ribs_x[1 + k * 1]; s_ = 1 if k % 2 else -1; ang = .9
    p = (xa - .8, CY + math.sin(ang) * (RT - .14), TZ + s_ * math.cos(ang) * (RT - .14)); q = (xa - .8, A + .4, TZ + s_ * (RT * .82))
    catenary(TG, p, q, .25, 'Cable_Rouge', .03)
for s_, mat in ((-1, 'Pipe_Black'), (1, 'Pipe_Red')):
    a_ = pi / 2 - s_ * .45
    y_, z_ = CY + math.sin(a_) * (RT - .3), TZ + math.cos(a_) * (RT - .3)
    pipe_run(TG, mat, [(XT0 - .2, y_, z_), (XT1 + .2, y_, z_)], .11, 3.2)
# lamps
for x in np.arange(XT0 - 1.8, XT1, -3.2):
    box(TG, 'Metal_Dark', I4, (x, CY + RT - .12, TZ), (.5, .12, .25))
    box(TG, 'Light_Warm', I4, (x, CY + RT - .2, TZ), (.4, .04, .16))
    for k in (-1, 1): box(TG, 'Metal_Dark', I4, (x + k * .12, CY + RT - .24, TZ), (.012, .06, .2))
S_.light('Point_Tunnel_Cables_1', 'point', (XT0 - 5, CY + 2.0, TZ), (1, .78, .5), 30, 12)
S_.light('Point_Tunnel_Cables_2', 'point', (XT1 + 4, CY + 2.0, TZ), (1, .18, .08), 26, 10)
# end bulkhead (square plate with door hole) + red lamp
FB = frame((XT1, 0, 0), (0, 0, -1), (0, 1, 0), (1, 0, 0))     # u = -z, faces the tunnel (+x)
wall_rect(TG, 'Wall_Plates', FB, -TZ - 3.0, -TZ + 3.0, A - 1.5, CY + RT + .2, [(-TZ - 1.6, -TZ + 1.6, A, A + 3.1)], thick=.4)
door_frame(TG, FB, -TZ - 1.5, -TZ + 1.5, A, 3.0, 0.0, -.4, jw=.1, trim=True)
for s_ in (-1, 1):
    door_unit(f'Porte_Tunnel_Comms_{"G" if s_ < 0 else "D"}', TG, FB, -TZ - 1.5 if s_ < 0 else -TZ, -TZ if s_ < 0 else -TZ + 1.5, A, 3.0, 0.0, -.4,
              hinge='L' if s_ < 0 else 'R', open_to='in', kind='blast', mat='Door_Blast', frame=False, keypad=False, t=.2, swing_ang=1.15, locked=True, zone=10)
red_beacon(TG, FB, -TZ, A + 3.45); wall_lamp(TG, FB, -TZ - 2.2, A + 2.6, kind='red'); wall_lamp(TG, FB, -TZ + 2.2, A + 2.6, kind='red')
plate(TG, C(FB, T(-TZ + 2.25, A + 1.4, 0)), 1, .8, 1.0)
cg_ = grp('Zone10_Col_Passerelle_Tunnel-colonly', parent=TG, collider=True); box(cg_, 'Collider', I4, (XM, A - .1, TZ), (LT + .6, .2, 3.0)); box(cg_, 'Collider', I4, ((XT0 + XL) / 2, A - .1, TZ), (XT0 - XL + .3, .2, 4.5))
for s_ in (-1, 1):
    cg_ = grp(f'Zone10_Col_GardeCorps_Tunnel_{"G" if s_ < 0 else "D"}-colonly', parent=TG, collider=True); box(cg_, 'Collider', I4, ((XL + XT1) / 2, A + .6, TZ + s_ * 1.45), (XL - XT1, 1.2, .1)); box(cg_, 'Collider', I4, (XL, A + .6, TZ + s_ * 1.82), (.1, 1.2, .75))

# ---------------------------------------------------------------- complex shell
print('  complex shell...')
CG = grp('Zone_10_Complexe_TransCom', zone=10)
ZN0, ZN1, ZS0, ZS1 = 9.1, 16.5, -2.5, 5.5        # north rooms z range, south rooms z range (inner faces)
box(CG, 'Floor_Concrete', I4, ((XT1 + XC1) / 2 - .25, A - .1, (ZS0 + ZN1) / 2), (XT1 - XC1 + .9, .2, ZN1 - ZS0 + .7), world=4)
box(CG, 'Wall_Dark', I4, ((XT1 + XC1) / 2 - .25, YT + .15, (ZS0 + ZN1) / 2), (XT1 - XC1 + .9, .3, ZN1 - ZS0 + .7), world=4)
cg_ = grp('Zone10_Col_Sol-colonly', parent=CG, collider=True); box(cg_, 'Collider', I4, ((XT1 + XC1) / 2, A - .1, (ZS0 + ZN1) / 2), (XT1 - XC1, .2, ZN1 - ZS0))

def WZ(g, zf, nz, x0, x1, holes=(), y0=A, y1=YT, t=.3, col=True):
    F = FS(zf) if nz > 0 else FN(zf); sg = 1 if nz > 0 else -1
    U = sorted((sg * x0, sg * x1)); H = [(*sorted((sg * a, sg * b)), ya, yb) for a, b, ya, yb in holes]
    wall_rect(g, 'Wall_Plates', F, U[0], U[1], y0, y1, H, thick=t, tile=4.0)
    for a0 in (U[0] + .02, ):
        box(g, 'Metal_Dark', F, ((U[0] + U[1]) / 2, y0 + .12, .02), (U[1] - U[0], .24, .04))    # skirting
    if col:
        nm = f'Zone10_Col_MurZ_{len(S_.groups)}-colonly'; cg = grp(nm, parent=g, collider=True)
        box(cg, 'Collider', F, ((U[0] + U[1]) / 2, (y0 + y1) / 2, -t / 2), (U[1] - U[0], y1 - y0, t))
    return F
def WX(g, xf, nx, z0, z1, holes=(), y0=A, y1=YT, t=.3, col=True):
    F = FW(xf) if nx > 0 else FE(xf); sg = -1 if nx > 0 else 1
    U = sorted((sg * z0, sg * z1)); H = [(*sorted((sg * a, sg * b)), ya, yb) for a, b, ya, yb in holes]
    wall_rect(g, 'Wall_Plates', F, U[0], U[1], y0, y1, H, thick=t, tile=4.0)
    box(g, 'Metal_Dark', F, ((U[0] + U[1]) / 2, y0 + .12, .02), (U[1] - U[0], .24, .04))
    if col:
        nm = f'Zone10_Col_MurX_{len(S_.groups)}-colonly'; cg = grp(nm, parent=g, collider=True)
        box(cg, 'Collider', F, ((U[0] + U[1]) / 2, (y0 + y1) / 2, -t / 2), (U[1] - U[0], y1 - y0, t))
    return F

# doorways: (x0, x1) on corridor walls
D_R1, D_R2, D_R3 = (-41.0, -38.0), (-50.8, -49.6), (-59.4, -58.2)
D_R4, D_R5, D_R6 = (-40.4, -38.0), (-48.2, -47.0), (-58.2, -57.0)
def hole(d, h): return (d[0] - .1, d[1] + .1, A, A + h + .1)
# corridor walls
FNc = WZ(CG, 8.8, -1, XT1 - .4, XC1 - .5, [hole(D_R1, 2.6), hole(D_R2, 2.2), hole(D_R3, 2.2)])
FSc = WZ(CG, 5.8, 1, XT1 - .4, XC1 - .5, [hole(D_R4, 2.6), hole(D_R5, 2.2), hole(D_R6, 2.2)])
# outer walls
WZ(CG, ZN1, -1, XT1 - .4, XC1 - .3); WZ(CG, ZS0, 1, XT1 - .4, XC1 - .3)
WX(CG, XT1 - .7, -1, ZN0, ZN1); WX(CG, XT1 - .7, -1, ZS0, ZS1)
WX(CG, XC1, 1, ZN0, ZN1); WX(CG, XC1, 1, ZS0, ZS1)
# partitions
WX(CG, -45.85, 1, ZN0, ZN1); WX(CG, -54.85, 1, ZN0, ZN1); WX(CG, -43.85, 1, ZS0, ZS1); WX(CG, -53.35, 1, ZS0, ZS1)
# corridor east closure (between bulkhead plate and rooms)


# doors + frames
door_frame(CG, FNc, -D_R1[1], -D_R1[0], A, 2.6, 0.0, -.3, trim=True)
door_frame(CG, FSc, D_R4[0], D_R4[1], A, 2.6, 0.0, -.3, trim=True)
for nm, F, d, sg, lab in (('Porte_T02_Serveurs', FNc, D_R2, -1, 'T-02'), ('Porte_Radio_Comms', FNc, D_R3, -1, 'RADIO'),
                          ('Porte_Atelier', FSc, D_R5, 1, 'ATELIER'), ('Porte_Dortoir', FSc, D_R6, 1, 'DORTOIR')):
    u0, u1 = sorted((sg * d[0], sg * d[1]))
    door_unit(nm, CG, F, u0, u1, A, 2.2, 0.0, -.3, hinge='L', open_to='in', mat='Door_Olive', label=lab, locked=False, zone=10)

# corridor dressing
COR = grp('Couloir_T', parent=CG, zone=10)
box(COR, 'Grating', I4, ((XT1 + XC1) / 2, A + .012, TZ), (XT1 - XC1 - .5, .025, 1.4), world=.5)
for s_ in (-1, 1): box(COR, 'Metal_Steel', I4, ((XT1 + XC1) / 2, A + .015, TZ + s_ * .72), (XT1 - XC1 - .5, .03, .06))
for s_, mat in ((-1, 'Pipe_Black'), (1, 'Pipe_Red')):
    pipe_run(COR, mat, [(XT1 - .5, YT - .25, TZ + s_ * 1.25), (XC1 + .3, YT - .25, TZ + s_ * 1.25)], .09, 3.0)
pipe_run(COR, 'Metal_Steel', [(XT1 - .5, YT - .5, TZ + 1.32), (XC1 + .3, YT - .5, TZ + 1.32)], .05, 2.5)
box(COR, 'Metal_Dark', I4, ((XT1 + XC1) / 2, YT - .12, TZ - .7), (XT1 - XC1, .05, .45))         # cable tray
for k in range(5):
    cyl(COR, 'Rubber_Black' if k % 2 else 'Cable_Rouge', I4, (XT1 - .5, YT - .08, TZ - .85 + k * .07), (XC1 + .3, YT - .08, TZ - .85 + k * .07), .025, 5, False)
for x in np.arange(XT1 - 2.0, XC1, -4.0):
    box(COR, 'Metal_Dark', I4, (x, YT - .06, TZ + .2), (1.3, .08, .22)); box(COR, 'Light_Cool', I4, (x, YT - .11, TZ + .2), (1.2, .03, .14))
for d, F, sg in ((D_R1, FNc, -1), (D_R2, FNc, -1), (D_R3, FNc, -1), (D_R4, FSc, 1), (D_R5, FSc, 1), (D_R6, FSc, 1)):
    red_beacon(COR, F, sg * (d[0] + d[1]) / 2, A + (2.95 if d in (D_R1, D_R4) else 2.6))
for x, F, k in ((-37.2, FNc, 1), (-52.2, FSc, 2), (-61.6, FNc, 3)):
    plate(COR, C(F, T(-x if F is FNc else x, A + 1.65, 0)), k, .95, 1.2)
# fire extinguishers, lockers, small desk near T-01, crates
for x, F, sg in ((-43.0, FNc, -1), (-55.5, FSc, 1)):
    B = C(F, T(sg * x, A + .9, .12))
    cyl(COR, 'Rouge_Extincteur', B, (0, -.3, 0), (0, .2, 0), .09, 12); cyl(COR, 'Metal_Dark', B, (0, .2, 0), (0, .3, 0), .03, 8)
    box(COR, 'Metal_Dark', B, (0, 0, -.1), (.22, .08, .05))
for i in range(3):
    B = C(FSc, T(-42.6 - i * .55, A, .25))
    box(COR, 'Metal_Steel', B, (0, .95, 0), (.5, 1.9, .45)); box(COR, 'Metal_Dark', B, (0, 1.6, .23), (.3, .2, .01))
    box(COR, 'Chrome', B, (.18, 1.0, .235), (.03, .12, .02))
B = C(FNc, T(36.2, A, .45)); desk(COR, B, 1.2, .6)
desk_lamp(COR, C(B, T(-.4, .76, 0))); crt(COR, C(B, T(.2, .76, -.05)), 3, flat=True); mug(COR, C(B, T(-.1, .76, .15)))
crate(COR, at(-45.0, A, 6.35, .1), (.9, .5, .6)); crate(COR, at(-45.0, A + .5, 6.35, -.05), (.7, .4, .5))
crate(COR, at(-53.0, A, 8.3, .3), (.8, .55, .55))
S_.light('Point_Couloir_T_1', 'point', (-40, YT - .4, TZ), (.82, .9, 1), 14, 10)
S_.light('Point_Couloir_T_2', 'point', (-55, YT - .4, TZ), (.82, .9, 1), 12, 10)

# ---------------------------------------------------------------- vault door (T-03) at corridor end
print('  vault + airlock...')
def plate_hole_geom(s, r, t, seg=32):
    P, N, U, I = [], [], [], []
    def sq(a):
        c, s_ = math.cos(a), math.sin(a); k = (s / 2) / max(abs(c), abs(s_)); return c * k, s_ * k
    for face, z in ((1, t / 2), (-1, -t / 2)):
        b = len(P)
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; ox, oy = sq(a)
            P += [(math.cos(a) * r, math.sin(a) * r, z), (ox, oy, z)]; N += [(0, 0, face)] * 2
            U += [(.5 + math.cos(a) * r / s, .5 + math.sin(a) * r / s), (.5 + ox / s, .5 + oy / s)]
        for i in range(seg):
            a0, a1 = b + 2 * i, b + 2 * i + 2
            I += ([a0, a0 + 1, a1 + 1, a0, a1 + 1, a1] if face > 0 else [a0, a1 + 1, a0 + 1, a0, a1, a1 + 1])
    b = len(P)
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg; c, s_ = math.cos(a), math.sin(a)
        P += [(c * r, s_ * r, t / 2), (c * r, s_ * r, -t / 2)]; N += [(-c, -s_, 0)] * 2; U += [(i / seg * 4, 0), (i / seg * 4, t)]
    for i in range(seg):
        a0, a1 = b + 2 * i, b + 2 * i + 2; I += [a0, a1, a1 + 1, a0, a1 + 1, a0 + 1]
    # corners: add square corner gaps (rays at 45deg reach corners exactly when seg % 8 == 0)
    return Geom(P, N, U, I)

VG = grp('Porte_Coffre_T03_Cadre', parent=CG, zone=10)
VR, VYC = 1.3, A + 1.7
S_.add(VG, 'Wall_Plates', plate_hole_geom(3.4, VR + .02, .5, 48), C(T(XC1 - .25, VYC, TZ), Ry(pi / 2)))
S_.add(VG, 'Metal_Dark', torus_geom(VR + .16, .08, 48, 8), C(T(XC1 + .02, VYC, TZ), Ry(pi / 2)))
for k in range(16):
    a = k * pi / 8; sph(VG, 'Chrome', I4, (XC1 + .05, VYC + math.sin(a) * (VR + .2), TZ + math.cos(a) * (VR + .2)), .03, 6, 4)
FV = FW(XC1)
box(VG, 'Metal_Steel', I4, (XC1 + .3, A + .2, TZ), (.6, .4, 1.6))                                   # step
vp = grp('Panneau_Porte_Coffre', tuple(_W(FNc, (62.0, A + 1.4, .05))), CG, interactive='keypad', door='Porte_Coffre_T03')
box(vp, 'Metal_Dark', FNc, (62.0, A + 1.4, .05), (.32, .5, .1)); quad(vp, 'Vault_Panel', FNc, (62.0, A + 1.45, .101), .26, .36)
led('LED_Porte_Coffre_T03', CG, _W(FNc, (62.0, A + 1.72, .11)), 'red', .022)
hz_ = TZ - VR                                                                    # hinge on the south side
VD = grp('Porte_Coffre_T03', (XC1 + .2, VYC, hz_ - .05), CG, interactive='vault_door', mode='swing', axis='y', swing=1.42, state='closed', locked=True, zone=10)
Mv = C(T(XC1 + .02, VYC, TZ), Rz(pi / 2))
S_.add(VD, 'Door_Blast', cyl_geom(VR - .03, VR - .03, .34, 48, True, 1.0), Mv)
S_.add(VD, 'Metal_Dark', torus_geom(VR - .12, .05, 48, 6), C(T(XC1 + .2, VYC, TZ), Ry(pi / 2)))
S_.add(VD, 'Metal_Dark', torus_geom(VR * .55, .04, 40, 6), C(T(XC1 + .2, VYC, TZ), Ry(pi / 2)))
for k in range(12):
    a = k * pi / 6
    sph(VD, 'Chrome', I4, (XC1 + .2, VYC + math.sin(a) * (VR - .22), TZ + math.cos(a) * (VR - .22)), .035, 6, 4)
for k in range(8):                                                               # locking bolts (radial)
    a = k * pi / 4 + pi / 8
    cyl(VD, 'Metal_Steel', I4, (XC1 + .02, VYC + math.sin(a) * (VR - .3), TZ + math.cos(a) * (VR - .3)), (XC1 + .02, VYC + math.sin(a) * (VR - .08), TZ + math.cos(a) * (VR - .08)), .05, 8)
VW = grp('Porte_Coffre_T03_Volant', (XC1 + .38, VYC, TZ), VD, interactive='wheel', axis_vec=[1, 0, 0], turns=2)
S_.add(VW, 'Brass', torus_geom(.42, .035, 32, 8), C(T(XC1 + .38, VYC, TZ), Ry(pi / 2)))
for k in range(4): cyl(VW, 'Brass', I4, (XC1 + .38, VYC, TZ), (XC1 + .38, VYC + math.sin(k * pi / 2 + .4) * .42, TZ + math.cos(k * pi / 2 + .4) * .42), .025, 8)
cyl(VW, 'Metal_Dark', I4, (XC1 + .2, VYC, TZ), (XC1 + .42, VYC, TZ), .08, 12)
cyl(VD, 'Metal_Steel', I4, (XC1 + .2, VYC + .6, hz_ - .05), (XC1 + .2, VYC + .9, hz_ - .05), .07, 10)           # hinges
cyl(VD, 'Metal_Steel', I4, (XC1 + .2, VYC - .9, hz_ - .05), (XC1 + .2, VYC - .6, hz_ - .05), .07, 10)
for y in (VYC + .75, VYC - .75): box(VD, 'Metal_Steel', I4, (XC1 + .2, y, hz_ + .25), (.08, .2, .6))

# ---------------------------------------------------------------- ROOM R1 : TRANS-COM (monitor wall)
print('  rooms...')
R1 = grp('Salle_TransCom', parent=CG, zone=10)
FB1 = FN(ZN1)                                         # back wall faces -z ; u = -x
# monitor wall
box(R1, 'Metal_Dark', FB1, (40.0, A + 2.15, .06), (7.4, 2.5, .12))
screen('Ecran_Carte_Menaces', R1, C(FB1, T(40.0, A + 2.3, .13)), 3.6, 1.8, 'monderouge')
k = 0
for side in (-1, 1):
    for r in range(3):
        for c_ in range(2):
            cctv_monitor(R1, FB1, 40.0 + side * (2.35 + c_ * .7), A + 1.55 + r * .55, .12, k + 3, .66, .5); k += 1
for a in (36.0, 44.1): cctv_monitor(R1, FB1, a, A + 2.1, .05, k + 1, .9, .62); k += 1
for a in (37.5, 40.0, 42.5): box(R1, 'Light_Cool', FB1, (a, A + 3.36, .5), (1.4, .04, .1))
plate(R1, C(FB1, T(35.0, A + 1.9, 0)), 0, .9, 1.12)
# U-shaped desk with consoles
def console_row(g, B, n, name):
    for i in range(n):
        Bi = C(B, T(-(n - 1) * .55 + i * 1.1, 0, 0))
        box(g, 'Metal_Dark', Bi, (0, .38, 0), (1.06, .76, .8)); box(g, 'Bois_Palette', Bi, (0, .78, .05), (1.08, .04, .9))
        box(g, 'Metal_Dark', Bi, (0, 1.0, -.3), (1.0, .42, .2), Rx(-.35))
        quad(g, 'Panel_Buttons', Bi, (0, 1.0, -.195), .9, .32, R=Rx(-.35))
        crt(g, C(Bi, T(-.22, .8, -.05)), (i * 3 + 1) % 8, flat=True)
        box(g, 'Plastic_Dark', Bi, (.18, .81, .22), (.42, .02, .14))                              # keyboard
        if i % 2 == 0: desk_lamp(g, C(Bi, T(.38, .8, -.25)))
        if i % 3 == 1: mug(g, C(Bi, T(.4, .8, .2)))
        # radio set
        Br = C(Bi, T(.28, .8, -.18))
        box(g, 'Gris_Radio', Br, (0, .1, 0), (.36, .2, .26)); quad(g, 'Screen_K_wave', Br, (-.06, .12, .131), .14, .07)
        for kx in (.06, .13): S_.add(g, 'Plastic_Dark', cyl_geom(.022, .022, .03, 10), C(Br, T(kx, .1, .14), Rx(pi / 2)))
        rotary(f'{name}_Frequence_{i + 1:02d}', g, C(Bi, T(-.35, 1.0, -.19), Rx(-.35)), 0)
        led(f'LED_{name}_{i + 1:02d}', g, _W(Bi, (.42, 1.13, -.19)), 'green' if i % 3 else 'amber', .015)
console_row(R1, C(FN(15.4), T(40.0, A, 0)), 5, 'Console_TransCom')
console_row(R1, C(T(-35.2, A, 12.6), Ry(-pi / 2)), 3, 'Console_TransCom_E')
console_row(R1, C(T(-44.8, A, 12.6), Ry(pi / 2)), 3, 'Console_TransCom_O')
for i, (x, z, yw) in enumerate(((-38.6, 14.1, 0.0), (-41.2, 14.1, .3), (-36.3, 12.0, pi / 2 - .2), (-43.8, 12.6, -pi / 2))):
    chair(R1, at(x, A, z, yw))
for i in range(3): lever(f'Levier_Emission_{i + 1:02d}', R1, C(FN(15.4), T(37.6 - i * .22, A + .8, .3)), 'off')
button('Bouton_Transmission_Urgence', R1, C(FN(15.4), T(42.6, A + .8, .3)), 'red')
# headphones + papers
for x in (-38.0, -42.3):
    S_.add(R1, 'Plastic_Dark', torus_geom(.09, .012, 16, 6, pi), C(T(x, A + .86, 14.9), Rx(pi / 2)))
    for s_ in (-1, 1): S_.add(R1, 'Rubber_Black', cyl_geom(.045, .045, .04, 10), C(T(x + s_ * .09, A + .83, 14.9), Rz(pi / 2)))
for k_ in range(5): quad(R1, 'Paper', C(T(-36.0 - k_ * 1.6, A + .805, 14.6), Rx(-pi / 2), Rz(k_ * .4)), (0, 0, 0), .21, .3)
# pendant shades + crates
for x in (-37.2, -42.8):
    cyl(R1, 'Metal_Dark', I4, (x, YT, 12.4), (x, YT - .8, 12.4), .01, 4)
    S_.add(R1, 'Metal_Dark', cyl_geom(.32, .06, .25, 16, False), T(x, YT - .9, 12.4)); S_.add(R1, 'Light_Warm', cyl_geom(.1, .1, .02, 12), T(x, YT - 1.0, 12.4))
crate(R1, at(-34.6, A, 10.0, .2), (.9, .55, .6)); crate(R1, at(-45.0, A, 9.9, -.1), (.8, .5, .55))
S_.light('Point_TransCom', 'point', (-40, YT - .5, 12.6), (1, .78, .55), 16, 12)

# ---------------------------------------------------------------- ROOM R2 : SERVEURS + PARABOLE (T-02)
R2 = grp('Salle_Serveurs_T02', parent=CG, zone=10)
def rack(g, B, k):
    box(g, 'Plastic_Dark', B, (0, 1.0, 0), (.62, 2.0, .9)); quad(g, 'Server_Rack', B, (0, 1.0, .451), .58, 1.9)
    for s_ in (-1, 1): box(g, 'Metal_Dark', B, (s_ * .3, 1.0, .46), (.03, 2.0, .03))
    box(g, 'Metal_Dark', B, (0, 2.03, 0), (.64, .06, .92))
for i in range(5): rack(R2, C(FE(-46.15), T(10.4 + i * .68, A, .45)), i)          # along east partition, facing -x
for i in range(4): rack(R2, C(FN(ZN1), T(47.6 + i * .68, A, .45)), i)             # along back wall, facing -z
# small dish on tripod
DG = grp('Parabole_Labo', (-51.8, A + 1.4, 12.6), R2, interactive='dish', yaw=0.0, elev=.6)
for k in range(3):
    a = k * 2 * pi / 3; cyl(DG, 'Metal_Dark', I4, (-51.8, A + 1.3, 12.6), (-51.8 + math.cos(a) * .7, A, 12.6 + math.sin(a) * .7), .03, 6)
box(DG, 'Metal_Dark', I4, (-51.8, A + 1.38, 12.6), (.25, .16, .25))
def dish_geom(Rd, depth, seg=40, rings=8, back=0.0):
    f = Rd * Rd / (4 * depth); P, N, U, I = [], [], [], []
    for j in range(rings + 1):
        r = Rd * j / rings; y = r * r / (4 * f) + back
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; nn = np.array([-r / (2 * f) * math.cos(a), 1, -r / (2 * f) * math.sin(a)]); nn /= np.linalg.norm(nn)
            P.append((math.cos(a) * r, y, math.sin(a) * r)); N.append(tuple(nn)); U.append((.5 + .5 * math.cos(a) * j / rings, .5 + .5 * math.sin(a) * j / rings))
    for j in range(rings):
        for i in range(seg):
            a_ = j * (seg + 1) + i; b_ = a_ + seg + 1; I += [a_, b_, a_ + 1, a_ + 1, b_, b_ + 1]
    return Geom(P, N, U, I), f
Md = C(T(-51.8, A + 1.5, 12.6), Rz(.9), Ry(.3))
g_, f_ = dish_geom(.85, .22, 32, 6); S_.add(DG, 'Antenne_Parabole', g_, Md)
S_.add(DG, 'Metal_Dark', torus_geom(.85, .025, 32, 6), C(Md, T(0, .22, 0), Rx(pi / 2)))
for k in range(3):
    a = k * 2 * pi / 3; cyl(DG, 'Metal_Dark', Md, (math.cos(a) * .82, .21, math.sin(a) * .82), (0, f_, 0), .012, 5)
cyl(DG, 'Plastic_Dark', Md, (0, f_ - .05, 0), (0, f_ + .1, 0), .05, 10)
# workbench + instruments
B = C(FW(-54.85), T(-13.6, A, .45)); desk(R2, B, 1.8, .75)
crt(R2, C(B, T(-.4, .76, -.1)), 5, flat=True); desk_lamp(R2, C(B, T(.6, .76, -.2)))
box(R2, 'Gris_Radio', B, (.2, .88, -.05), (.5, .24, .35)); quad(R2, 'Screen_K_radar', B, (.1, .9, .126), .18, .14)
for x in (.36, .42): S_.add(R2, 'Plastic_Dark', cyl_geom(.025, .025, .03, 10), C(B, T(x, .88, .14), Rx(pi / 2)))
S_.add(R2, 'Metal_Dark', cyl_geom(.35, .35, .5, 18), at(-48.2, A + .25, 10.0)); S_.add(R2, 'Rubber_Black', cyl_geom(.3, .3, .51, 18), at(-48.2, A + .25, 10.0))  # cable spool
crate(R2, at(-53.6, A, 15.5, .2), (.8, .5, .6)); crate(R2, at(-47.0, A, 9.6, -.1), (.7, .45, .5))
for k in range(6): cyl(R2, 'Rubber_Black', I4, (-46.6 + k * .1, YT, 10.4), (-46.6 + k * .1, A + 2.1, 10.4 + k * .05), .02, 5, False)
S_.light('Point_Serveurs_T02', 'point', (-50.4, YT - .5, 12.8), (.55, .8, 1), 12, 10)
box(R2, 'Light_Cool', I4, (-50.4, YT - .04, 12.8), (1.4, .04, .16))

# ---------------------------------------------------------------- ROOM R3 : POSTE RADIO
R3 = grp('Poste_Radio_Comms', parent=CG, zone=10)
FB3 = FN(ZN1)
B = C(FN(15.6), T(59.0, A, 0)); desk(R3, B, 3.6, .85)
for i in range(3):
    Bs = C(B, T(-1.2 + i * 1.2, .76, -.2))
    for lv in range(2):
        Bl = C(Bs, T(0, lv * .27, 0)); box(R3, 'Gris_Radio' if (i + lv) % 2 else 'Olive_Drab', Bl, (0, .13, 0), (.7, .26, .38))
        quad(R3, 'Panel_Buttons', Bl, (.12, .13, .191), .4, .2); quad(R3, f'Screen_K_{["wave", "bars", "text"][(i + lv) % 3]}', Bl, (-.22, .14, .191), .18, .1)
        for kx in (-.3, .3): box(R3, 'Chrome', Bl, (kx, .14, .2), (.03, .16, .03))
screen('Ecran_Poste_Radio', R3, C(FB3, T(59.0, A + 2.1, .1)), 1.5, .85, 'monderouge')
box(R3, 'Metal_Dark', FB3, (59.0, A + 2.1, .05), (1.6, .95, .08))
plate(R3, C(FB3, T(61.9, A + 2.0, 0)), 5, .9, 1.12)
plate(R3, C(FB3, T(56.2, A + 2.0, 0)), 7, .8, 1.0)
chair(R3, at(-58.6, A, 14.4, 0)); chair(R3, at(-60.0, A, 14.1, .4))
for i in range(2):                                                                     # filing cabinets
    B = C(FE(-55.15), T(10.0 + i * .6, A, .3)); box(R3, 'Olive_Drab', B, (0, .66, 0), (.5, 1.32, .6))
    for j in range(4): box(R3, 'Chrome', B, (0, .2 + j * .32, .305), (.16, .03, .02))
Bq = C(FN(15.6), T(59.0, A, 0)); box(R3, 'Gris_Radio', Bq, (1.55, .86, .0), (.3, .2, .3))
rotary('Selecteur_Bande_Radio', R3, C(Bq, T(1.55, .86, .151)), 0)
led('LED_Liaison_Radio', R3, _W(Bq, (1.66, .93, .155)), 'green', .016)
wall_lamp(R3, FW(XC1), -12.8, A + 2.5); wall_lamp(R3, FE(-55.15), 14.5, A + 2.5)
S_.light('Point_Poste_Radio', 'point', (-59, YT - .5, 12.6), (1, .75, .5), 12, 10)

# ---------------------------------------------------------------- ROOM R4 : CARTE + COMMS STATUS
R4 = grp('Salle_Carte_Comms', parent=CG, zone=10)
FB4 = FS(ZS0)                                         # faces +z ; u = x
box(R4, 'Metal_Dark', FB4, (-38.8, A + 2.05, .04), (4.3, 2.0, .08)); quad(R4, 'Carte_Strategique', FB4, (-38.8, A + 2.05, .081), 4.1, 1.85)
B = C(FS(ZS0 + .45), T(-38.8, A, 0)); desk(R4, B, 4.2, .8)
for i, a in enumerate((-1.4, 0, 1.4)):
    cctv_monitor(R4, C(B, T(a, .76, -.15)), 0, .32, 0, i + 6, .62, .44); box(R4, 'Plastic_Dark', B, (a, .8, -.2), (.1, .1, .1))
    box(R4, 'Plastic_Dark', B, (a, .77, .18), (.45, .02, .14))
chair(R4, at(-38.2, A, -.5, pi)); chair(R4, at(-40.2, A, -.3, pi - .3))
FE4 = FE(XT1 - .7)
box(R4, 'Metal_Dark', FE4, (1.6, A + 2.0, .05), (2.5, 1.7, .1))
screen('Ecran_Comms_Status', R4, C(FE4, T(1.6, A + 2.0, .11)), 2.3, 1.5, 'commstatus')
for i in range(3):
    led(f'LED_Comms_Status_{i + 1:02d}', R4, _W(FE4, (.55 + i * .2, A + 1.05, .1)), ['green', 'green', 'red'][i], .02)
for i in range(2):                                                                        # binder shelves
    B = C(FW(-43.85), T(-3.0 + i * 1.1, A, .25)); box(R4, 'Metal_Dark', B, (0, 1.0, 0), (1.0, 2.0, .04))
    for lv in range(4):
        box(R4, 'Metal_Steel', B, (0, .3 + lv * .5, .18), (1.0, .03, .36))
        for b_ in range(7): box(R4, ['Olive_Drab', 'Pipe_Red', 'Plastic_Beige', 'Metal_Dark'][(b_ + lv + i) % 4], B, (-.4 + b_ * .13, .45 + lv * .5, .18), (.08, .28, .3))
wall_lamp(R4, FB4, -35.2, A + 2.7); wall_lamp(R4, FB4, -42.4, A + 2.7)
S_.light('Point_Carte_Comms', 'point', (-38.8, YT - .5, 1.5), (1, .8, .6), 13, 10)

# ---------------------------------------------------------------- ROOM R5 : ATELIER (outils + étagères)
R5 = grp('Atelier_Comms', parent=CG, zone=10)
FB5 = FS(ZS0)
box(R5, 'Metal_Dark', FB5, (-47.0, A + 1.9, .03), (4.1, 1.5, .06)); quad(R5, 'Pegboard_Outils', FB5, (-47.0, A + 1.9, .061), 4.0, 1.4)
B = C(FS(ZS0 + .45), T(-47.0, A, 0))
box(R5, 'Bois_Palette', B, (0, .88, 0), (3.6, .06, .8));
for sx in (-1.7, 1.7):
    for sz in (-.33, .33): box(R5, 'Metal_Dark', B, (sx, .43, sz), (.06, .86, .06))
box(R5, 'Metal_Dark', B, (0, .25, 0), (3.5, .04, .7))
box(R5, 'Metal_Dark', B, (1.3, .98, .2), (.2, .14, .12)); box(R5, 'Metal_Steel', B, (1.3, 1.07, .2), (.24, .05, .14))         # vice
for k in range(4): box(R5, 'Metal_Steel', C(B, T(-1.2 + k * .25, .92, .1), Ry(k * .7)), (0, 0, 0), (.22, .02, .04))
desk_lamp(R5, C(B, T(-1.5, .91, -.2))); crt(R5, C(B, T(.4, .91, -.15)), 2, flat=True)
B = C(FE(-44.15), T(-1.6, A, .4))                                                          # red tool chest
box(R5, 'Rouge_Outils', B, (0, .5, 0), (.9, 1.0, .55))
for j in range(6): box(R5, 'Metal_Dark', B, (0, .12 + j * .15, .278), (.86, .008, .01)); box(R5, 'Chrome', B, (0, .16 + j * .15, .29), (.5, .02, .02))
for s_ in (-1, 1): sph(R5, 'Rubber_Black', B, (s_ * .38, .04, .2), .04, 6, 4)
box(R5, 'Rouge_Outils', B, (0, 1.13, 0), (.9, .26, .5))
def shelf(g, B, w=1.4, d=.45, h=2.0, lv=5, seed=0):
    r_ = np.random.default_rng(seed)
    for sx in (-w / 2, w / 2):
        for sz in (-d / 2, d / 2): box(g, 'Metal_Dark', B, (sx, h / 2, sz), (.04, h, .04))
    for l in range(lv):
        y = .1 + l * (h - .15) / (lv - 1); box(g, 'Metal_Steel', B, (0, y, 0), (w, .025, d))
        if l == lv - 1: continue
        x = -w / 2 + .1
        while x < w / 2 - .1:
            t_ = r_.integers(0, 4); hh = r_.uniform(.12, .26)
            if t_ == 0: S_.add(g, 'Bocal_Verre', cyl_geom(.06, .06, hh, 10), C(B, T(x, y + hh / 2 + .015, 0))); S_.add(g, 'Brass', cyl_geom(.062, .062, .03, 10), C(B, T(x, y + hh + .03, 0)))
            elif t_ == 1: S_.add(g, ['Olive_Drab', 'Pipe_Red', 'Metal_Steel'][int(r_.integers(0, 3))], cyl_geom(.055, .055, hh, 10), C(B, T(x, y + hh / 2 + .015, 0)))
            elif t_ == 2: box(g, 'Carton', B, (x + .04, y + hh / 2 + .015, 0), (.2, hh, .3))
            else: box(g, 'Olive_Drab', B, (x + .03, y + .08, 0), (.18, .14, .28))
            x += .16 if t_ < 2 else .26
for i in range(2): shelf(R5, C(FW(-53.35), T(-.8 + i * 1.5, A, .3)), seed=20 + i)
shelf(R5, C(FN(ZS1), T(51.2, A, .3)), seed=23)
B = C(FN(ZS1), T(45.2, A + 1.4, 0)); box(R5, 'Croix_Rouge', B, (0, 0, .1), (.4, .3, .18))
crate(R5, at(-45.0, A, 3.8, .3), (.8, .5, .6)); crate(R5, at(-52.4, A, -1.3, .1), (.7, .45, .5))
S_.light('Point_Atelier', 'point', (-48.5, YT - .5, 1.5), (1, .85, .65), 12, 10)
box(R5, 'Light_Cool', I4, (-48.5, YT - .04, 1.5), (1.4, .04, .16))

# ---------------------------------------------------------------- ROOM R6 : DORTOIR (lits superposés, STAY ALIVE)
R6 = grp('Dortoir_Comms', parent=CG, zone=10)
def bunk(g, B, blanket='Couverture_Olive'):
    for sx in (-.48, .48):
        for sz in (-1.0, 1.0): cyl(g, 'Olive_Drab', B, (sx, 0, sz), (sx, 1.75, sz), .03, 8)
    for y in (.42, 1.32):
        for sx in (-.48, .48): box(g, 'Olive_Drab', B, (sx, y, 0), (.04, .06, 2.0))
        for sz in (-1.0, 1.0): box(g, 'Olive_Drab', B, (0, y, sz), (.96, .06, .04))
        box(g, 'Mattress', B, (0, y + .1, 0), (.9, .14, 1.94))
        box(g, blanket, B, (0, y + .18, .25), (.94, .04, 1.3))
        box(g, 'Oreiller', B, (0, y + .22, -.75), (.6, .1, .32))
    for y in (1.6, 1.75): box(g, 'Olive_Drab', B, (0, y, 1.0), (.96, .04, .04))
    for k in range(4): cyl(g, 'Olive_Drab', B, (.48, .6 + k * .25, 1.02), (.48, .6 + k * .25, .82), .015, 6)
bunk(R6, at(-55.0, A, 1.2)); bunk(R6, at(-56.4, A, 1.2), 'Couverture_Bleue'); bunk(R6, at(-61.9, A, 2.9, pi / 2))
for i in range(4):                                                                       # lockers
    B = C(FS(ZS0), T(-58.2 - i * .55, A, .25))
    box(R6, 'Olive_Drab', B, (0, .95, 0), (.5, 1.9, .45))
    for j in range(5): box(R6, 'Metal_Dark', B, (0, 1.55 + j * .04, .227), (.3, .012, .01))
    box(R6, 'Chrome', B, (.18, 1.0, .235), (.03, .12, .02))
plate(R6, C(FS(ZS0), T(-55.6, A + 2.1, 0)), 6, 1.4, 1.75)
B = C(FN(ZS1), T(60.3, A, .45)); box(R6, 'Bois_Palette', B, (0, .74, 0), (1.0, .04, .6))
for sx in (-.45, .45):
    for sz in (-.25, .25): box(R6, 'Metal_Dark', B, (sx, .36, sz), (.04, .72, .04))
box(R6, 'Croix_Rouge', B, (-.2, .86, 0), (.38, .2, .26)); box(R6, 'Gris_Radio', B, (.28, .84, 0), (.3, .16, .2))
for x in (-55.0, -56.4): crate(R6, at(x, A, 2.75, 0), (.7, .35, .4))
wall_lamp(R6, FW(XC1), -1.0, A + 2.5)
S_.light('Point_Dortoir', 'point', (-58.5, YT - .5, 1.5), (1, .7, .45), 9, 10)

# ---------------------------------------------------------------- CENTRE DE CONTRÔLE SATELLITE (grande salle vitrée face à la parabole)
print('  control hall...')
S_.material('Sol_Mouille', color=(.62, .63, .68), tex=t_floor, mr=t_floor_mr, normal=t_floor_n, metal=1, rough=.32)
S_.material('Vitre_Pluie', color=(1, 1, 1, 1), tex=tex('vitre_pluie', CT.rain_glass(), 'PNG'), rough=.05, metal=.1, alpha='BLEND', double=True)
S_.material('Screen_K_mondebleu', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_mondebleu', CT.world_blue()), emis_strength=1.5, rough=.2)
S_.material('Mot_Satellite', tex=tex('mot_satellite', CT.wall_words(['SATELLITE', 'COMMUNICATION'])), rough=.9, alpha='BLEND')
S_.material('Mot_Radio', tex=tex('mot_radio', CT.wall_words(['RADIO', 'COMMUNICATION'], seed=212)), rough=.9, alpha='BLEND')
S_.material('Caisse_Noire', color=(.035, .037, .04), metal=.2, rough=.45)
HX0, HX1, HZ0, HZ1, HY1 = XC1 - .5, XA1 + .4, -6.0, 20.6, A + 7.2      # inner faces
HC = grp('Centre_Controle_Satellite', parent=CG, zone=10)
box(HC, 'Sol_Mouille', I4, ((HX0 + HX1) / 2, A - .1, (HZ0 + HZ1) / 2), (HX0 - HX1 + .8, .2, HZ1 - HZ0 + .6), world=4)
box(HC, 'Wall_Dark', I4, ((HX0 + HX1) / 2, HY1 + .15, (HZ0 + HZ1) / 2), (HX0 - HX1 + .8, .3, HZ1 - HZ0 + .6), world=4)
cg_ = grp('Zone10_Col_Sol_Centre-colonly', parent=HC, collider=True); box(cg_, 'Collider', I4, ((HX0 + HX1) / 2, A - .1, (HZ0 + HZ1) / 2), (HX0 - HX1, .2, HZ1 - HZ0))
WZ(HC, HZ0, 1, HX0 + .3, HX1 - .4, y1=HY1); WZ(HC, HZ1, -1, HX0 + .3, HX1 - .4, y1=HY1)
WX(HC, HX0, -1, HZ0 - .3, HZ1 + .3, [(5.6, 9.0, A, A + 3.4)], y1=HY1)
# west wall: giant window + exterior door (in the cliff)
FXo = frame((XA1, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))            # u = z, faces outside (-x)
WIN = (-1.2, 18.0, A + 1.0, A + 5.6); DOOR = (-5.2, -2.2)
wall_rect(HC, 'Wall_Plates', FXo, HZ0 - .3, HZ1 + .3, A - 1.0, HY1 + .3, [WIN, (DOOR[0] - .1, DOOR[1] + .1, A, A + 3.1)], thick=.4)
cg_ = grp('Zone10_Col_Vitrage-colonly', parent=HC, collider=True); box(cg_, 'Collider', FXo, ((WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2, -.2), (WIN[1] - WIN[0], WIN[3] - WIN[2], .4))
VT = grp('Baie_Vitree_Centre_Controle', parent=HC, interactive='window')
quad(VT, 'Vitre_Pluie', FXo, ((WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2, -.2), WIN[1] - WIN[0], WIN[3] - WIN[2], (0, 0, (WIN[1] - WIN[0]) / 4, (WIN[3] - WIN[2]) / 4))
for k in range(7):                                                      # mullions
    u = WIN[0] + (WIN[1] - WIN[0]) * k / 6; box(VT, 'Metal_Dark', FXo, (u, (WIN[2] + WIN[3]) / 2, -.2), (.22, WIN[3] - WIN[2], .5))
for y in (WIN[2], WIN[3], A + 3.3): box(VT, 'Metal_Dark', FXo, ((WIN[0] + WIN[1]) / 2, y, -.2), (WIN[1] - WIN[0] + .2, .2 if y != A + 3.3 else .1, .5))
box(VT, 'Metal_Dark', FXo, ((WIN[0] + WIN[1]) / 2, WIN[2] - .05, -.65), (WIN[1] - WIN[0], .1, .5))     # inner sill
for k in range(7):
    u = WIN[0] + (WIN[1] - WIN[0]) * k / 6
    for y in np.linspace(WIN[2] + .2, WIN[3] - .2, 6): sph(VT, 'Chrome', FXo, (u, y, -.46), .025, 6, 4)
door_frame(HC, FXo, DOOR[0], DOOR[1], A, 3.0, 0.0, -.4, jw=.1, trim=False)
for s_ in (-1, 1):
    door_unit(f'Porte_Exterieur_SAT1_{"G" if s_ < 0 else "D"}', HC, FXo, DOOR[0] if s_ < 0 else (DOOR[0] + DOOR[1]) / 2, (DOOR[0] + DOOR[1]) / 2 if s_ < 0 else DOOR[1], A, 3.0, 0.0, -.4,
              hinge='L' if s_ < 0 else 'R', open_to='out', kind='blast', mat='Door_Blast', frame=False, keypad=False, t=.2, swing_ang=1.45, locked=True, zone=10)
red_beacon(HC, FE(HX1), -3.7, A + 3.5)
FAC = grp('Facade_Beton_Centre', parent=HC)                              # concrete frame set into the cliff
box(FAC, 'Beton_Barriere', I4, (XA1 - .75, HY1 + .7, (HZ0 + HZ1) / 2), (1.5, 2.0, HZ1 - HZ0 + 3.0))
for z in (HZ0 - .6, HZ1 + .6): box(FAC, 'Beton_Barriere', I4, (XA1 - .75, (A - 1.2 + HY1 + 1.7) / 2, z), (1.5, HY1 + 2.9 - A, 1.4))
box(FAC, 'Hazard_Stripes', I4, (XA1 - 1.51, HY1 - .15, (HZ0 + HZ1) / 2), (.02, .3, HZ1 - HZ0), world=1)
for z in (HZ0 + 1.0, 7.3, HZ1 - 1.0): sph(FAC, 'Light_Red', I4, (XA1 - 1.6, HY1 + .3, z), .12)
# ceiling beams, pipes, lights
for z in np.arange(HZ0 + 1.5, HZ1, 3.0):
    box(HC, 'Metal_Dark', I4, ((HX0 + HX1) / 2, HY1 - .25, z), (HX0 - HX1, .5, .14)); box(HC, 'Metal_Dark', I4, ((HX0 + HX1) / 2, HY1 - .48, z), (HX0 - HX1, .04, .32))
for x in np.arange(HX0 - 2.0, HX1, -4.2):
    for z in (0.5, 6.5, 12.5):
        box(HC, 'Metal_Dark', I4, (x, HY1 - .62, z), (1.4, .08, .25)); box(HC, 'Light_Cool', I4, (x, HY1 - .67, z), (1.3, .03, .16))
for z, mat in ((HZ0 + .6, 'Pipe_Black'), (HZ0 + 1.0, 'Pipe_Red'), (HZ1 - 3.6, 'Pipe_Black')):
    pipe_run(HC, mat, [(HX0 - .2, HY1 - .9, z), (HX1 + .3, HY1 - .9, z)], .11, 3.0)
rc_ = np.random.default_rng(31)
for k in range(10):                                                     # hanging cables
    x = rc_.uniform(HX1 + 2, HX0 - 2); z = rc_.uniform(HZ0 + 1, HZ1 - 4)
    catenary(HC, (x, HY1 - .5, z), (x + rc_.uniform(-3, 3), HY1 - .5, z + rc_.uniform(-2, 2)), rc_.uniform(.4, 1.2), 'Rubber_Black', .02)
S_.light('Point_Centre_Controle_1', 'point', (-70.0, HY1 - 1.0, 2.0), (.7, .82, 1), 26, 16)
S_.light('Point_Centre_Controle_2', 'point', (-74.0, HY1 - 1.0, 14.0), (.7, .82, 1), 24, 16)
S_.light('Spot_Baie_Vitree', 'spot', (XA1 - 6.0, A + 9.0, 8.0), (.6, .68, 1), 160, 30, (-72.0, A, 8.0), .5, 1.0)
# mezzanine (north) with racks + stair
deck(HC, HX1 + .2, HX0 - .2, HZ1 - 3.4, HZ1, A + 3.4)
for x in np.arange(HX1 + 1.0, HX0, 3.4): post(HC, x, HZ1 - 3.3, 0 + A, A + 3.1)
railing(HC, (HX1 + .2, HZ1 - 3.4), (HX0 - 1.6, HZ1 - 3.4), A + 3.4); railing(HC, (HX1 + .2, HZ1 - 3.4), (HX1 + .2, HZ1), A + 3.4)
stair(HC, HX0 - 1.5, HX0 - .2, HZ1 - 8.0, HZ1 - 3.4, A, A + 3.4)
cg_ = grp('Zone10_Col_Mezzanine-colonly', parent=HC, collider=True); box(cg_, 'Collider', I4, ((HX0 + HX1) / 2, A + 3.3, HZ1 - 1.7), (HX0 - HX1, .2, 3.4))
for i in range(10): rack(HC, C(FN(HZ1), T(-HX1 - 1.2 - i * .68 - (1.6 if i > 4 else 0), A + 3.4, .45)), i)
# under the mezzanine : radio communication desks
console_row(HC, C(FN(HZ1 - .9), T(-(HX1 + HX0) / 2 - 1.0, A, 0)), 7, 'Console_Radio_Comm')
for k in range(4): chair(HC, at(-80.0 + k * 2.6, A, HZ1 - 2.6, rc_.normal(0, .3)))
quad(HC, 'Mot_Radio', C(FE(HX0), T(13.6, A + 5.5, .02)), (0, 0, 0), 4.6, 1.5)
quad(HC, 'Mot_Satellite', C(FE(HX0), T(1.0, A + 5.0, .02)), (0, 0, 0), 5.2, 1.7)
# south wall : giant world map + monitor clusters + desk row
FSw = FS(HZ0)
box(HC, 'Metal_Dark', FSw, (-72.6, A + 3.4, .06), (9.6, 4.0, .12))
screen('Ecran_Carte_Mondiale_Satellite', HC, C(FSw, T(-72.6, A + 3.6, .13)), 6.4, 3.2, 'mondebleu')
k = 0
for side in (-1, 1):
    for r in range(4):
        cctv_monitor(HC, FSw, -72.6 + side * 4.0, A + 2.0 + r * .62, .12, k + 2, .9, .56); k += 1
console_row(HC, C(FS(HZ0 + .9), T(-72.6, A, 0)), 6, 'Console_Satellite_Sud')
for k in range(3): chair(HC, at(-75.0 + k * 2.4, A, HZ0 + 2.2, pi + rc_.normal(0, .3)))
# consoles facing the window (two rows)
for rx, n, nm in ((XA1 + 4.6, 7, 'Console_Fenetre_A'), (XA1 + 8.8, 6, 'Console_Fenetre_B')):
    console_row(HC, C(T(rx, A, 8.0), Ry(pi / 2)), n, nm)
    for k in range(n // 2 + 1): chair(HC, at(rx + 1.2, A, 8.0 - (n - 1) * .55 + k * 2.2, -pi / 2 + rc_.normal(0, .25)))
B = C(T(XA1 + 4.6, A, 8.0), Ry(pi / 2), T(0, .8, .05))
MIC = grp('Micro_Transmission', tuple(_W(B, (0, 0, 0))), HC, interactive='microphone')
cyl(MIC, 'Metal_Dark', B, (0, 0, 0), (0, .01, 0), .09, 14); cyl(MIC, 'Chrome', B, (0, .01, 0), (0, .32, 0), .012, 6)
cyl(MIC, 'Chrome', B, (0, .32, 0), (0, .45, -.18), .01, 6); S_.add(MIC, 'Plastic_Dark', cyl_geom(.028, .028, .11, 12), C(B, T(0, .47, -.22), Rx(-.9)))
for s_ in (-1, 1): S_.add(HC, 'Rubber_Black', cyl_geom(.05, .05, .05, 10), C(B, T(.3 + s_ * .1, .02, .15), Rz(pi / 2)))
# holographic map table
HT = grp('Table_Holographique', (-70.0, A, 13.0), HC, interactive='holo_table', state='on')
box(HT, 'Metal_Dark', I4, (-70.0, A + .45, 13.0), (3.4, .9, 2.0)); box(HT, 'Metal_Steel', I4, (-70.0, A + .92, 13.0), (3.6, .06, 2.2))
quad(HT, 'Screen_K_mondebleu', C(T(-70.0, A + .955, 13.0), Rx(-pi / 2)), (0, 0, 0), 3.3, 1.9)
for sx in (-1, 1):
    for sz in (-1, 1): box(HT, 'Light_Cool', I4, (-70.0 + sx * 1.75, A + .5, 13.0 + sz * 1.05), (.05, .7, .05))
# server rack island (two facing rows)
for i in range(5):
    rack(HC, C(T(-66.0 - i * .68, A, 1.0), Ry(0)), i)                       # faces +z
    rack(HC, C(T(-66.0 - i * .68, A, 3.6), Ry(pi)), i)                      # faces -z
box(HC, 'Grating', I4, (-67.4, A + .012, 2.3), (3.6, .025, 1.6), world=.5)
for z in (0.5, 4.1): box(HC, 'Yellow_Paint', I4, (-67.4, A + .006, z + (.6 if z < 1 else -.6)), (3.8, .01, .06))
# floor gratings + puddles + black cases + crates
for (x, z, w, d) in ((-72.0, 8.0, 1.6, 13.0), (-76.6, -1.5, 9.0, 1.4), (-66.5, 10.5, 1.4, 6.0)):
    box(HC, 'Grating', I4, (x, A + .012, z), (w, .025, d), world=.5)
for k in range(9):
    x, z = rc_.uniform(HX1 + 2, HX0 - 1), rc_.uniform(HZ0 + 1, HZ1 - 4)
    quad(HC, 'Flaque_Eau', C(T(x, A + .009, z), Rx(-pi / 2), Rz(rc_.random() * 6.28)), (0, 0, 0), rc_.uniform(1.2, 3.0), rc_.uniform(.8, 2.0), ((k % 2) * .5, ((k // 2) % 2) * .5, (k % 2) * .5 + .5, ((k // 2) % 2) * .5 + .5))
def flight_case(g, B, w=.9, h=.55, d=.6):
    box(g, 'Caisse_Noire', B, (0, h / 2, 0), (w, h, d))
    for sx in (-1, 1):
        for sz in (-1, 1): box(g, 'Metal_Steel', B, (sx * (w / 2 - .02), h / 2, sz * (d / 2 - .02)), (.05, h + .01, .05))
    for sx in (-.3, .3): box(g, 'Chrome', B, (sx * w, h * .75, d / 2 + .01), (.07, .06, .02))
    box(g, 'Metal_Dark', B, (0, h + .01, 0), (.25, .03, .05))
for (x, z, yw, st) in ((-64.6, -4.6, .2, 2), (-65.6, -4.9, -.1, 1), (-80.2, 3.0, .4, 1), (-64.5, 15.6, .1, 2), (-79.6, 14.5, -.3, 1), (-68.5, 6.6, .6, 1)):
    for s in range(st): flight_case(HC, at(x, A + s * .56, z, yw + s * .2), .9 - s * .15, .55, .6)
crate(HC, at(-66.0, A, -5.0, .2), (1.0, .55, .6))
for z in (5.0, 9.6): red_beacon(HC, FE(HX0), z, A + 3.6)
plate(HC, C(FE(HX0), T(3.6, A + 1.7, 0)), 3, .9, 1.1)
for k in range(3): S_.add(HC, 'Rouge_Extincteur', cyl_geom(.09, .09, .5, 12), T(HX0 - .2, A + .6, -1.0 - k * .3))

# ---------------------------------------------------------------- EXTÉRIEUR : plateforme SAT-1, parabole, tour, falaise, terrain, ciel
print('  exterior...')
EX = grp('Zone_10_Exterieur_SAT1', zone=10)
PX0, PX1, PZ0, PZ1 = -110, XA1 - .4, -12.0, 26.0              # platform
box(EX, 'Floor_Concrete', I4, ((PX0 + PX1) / 2, A - 3.0, (PZ0 + PZ1) / 2), (PX1 - PX0, 6.0, PZ1 - PZ0), world=6)
cg_ = grp('Zone10_Col_Plateforme-colonly', parent=EX, collider=True); box(cg_, 'Collider', I4, ((PX0 + PX1) / 2, A - .1, (PZ0 + PZ1) / 2), (PX1 - PX0, .2, PZ1 - PZ0))
for (p0, p1) in (((PX0 + .3, PZ0 + .3), (PX0 + .3, PZ1 - .3)), ((PX0 + .3, PZ0 + .3), (PX1, PZ0 + .3)), ((PX0 + .3, PZ1 - .3), (PX1, PZ1 - .3))):
    railing(EX, p0, p1, A, h=1.1)
for nm, a, b in (('O', (PX0 + .3, (PZ0 + PZ1) / 2), (.1, PZ1 - PZ0)), ('S', ((PX0 + PX1) / 2, PZ0 + .3), (PX1 - PX0, .1)), ('N', ((PX0 + PX1) / 2, PZ1 - .3), (PX1 - PX0, .1))):
    cg_ = grp(f'Zone10_Col_GardeCorps_Ext_{nm}-colonly', parent=EX, collider=True); box(cg_, 'Collider', I4, (a[0], A + .6, a[1]), (b[0], 1.2, b[1]))
# painted lines + portal around the exterior door
box(EX, 'Yellow_Paint', I4, (-86, A + .005, -3.7), (.15, .01, 6.0)); box(EX, 'Hazard_Stripes', I4, (-83.2, A + .006, -3.7), (1.6, .01, 4.0), world=1)
# SAT-1 stencil wall (blast wall) + sandbags
FSW = FE(-88)
box(EX, 'Beton_Barriere', I4, (-87.8, A + 1.4, -4.5), (.5, 2.8, 5.0))
plate(EX, C(FW(-87.53), T(4.5, A + 1.7, 0)), 4, 1.3, 1.6)
plate(EX, C(FW(-87.53), T(2.6, A + 1.7, 0)), 5, 1.1, 1.36)
rs_ = np.random.default_rng(55)
def bags(x0, z0, x1, z1, rows=3):
    p0 = np.array([x0, z0]); p1 = np.array([x1, z1]); L = np.linalg.norm(p1 - p0); yaw = math.atan2(p1[0] - p0[0], p1[1] - p0[1])
    for r in range(rows):
        n = int(L / .52)
        for i in range(n - (r % 2)):
            t_ = (i * .52 + .26 + (.26 if r % 2 else 0)) / L; p = p0 + (p1 - p0) * t_
            S_.add(EX, 'Sac_Sable', sphere_geom(1, 10, 6), C(T(p[0], A + .1 + r * .19, p[1]), Ry(yaw + rs_.normal(0, .06)), S(.17, .11, .29)))
bags(-88, -9, -82, -9.5); bags(-93, 20, -93, 14)
for x, z, yw in ((-85, -9.0, .2), (-86.3, -9.6, 1.1), (-90, 23.5, -.3), (-84.4, 22.0, 0)):
    crate(EX, at(x, A, z, yw), (1.0, .55, .6))
crate(EX, at(-85, A + .55, -9.0, .35), (.8, .45, .5))
# generator
GN = grp('Groupe_Electrogene_SAT1', (-89, A, 18.0), EX, interactive='generator', state='on')
box(GN, 'Olive_Drab', I4, (-89, A + .65, 18.0), (2.4, 1.2, 1.1)); box(GN, 'Metal_Dark', I4, (-89, A + .06, 18.0), (2.6, .12, 1.3))
for k in range(8): box(GN, 'Metal_Dark', I4, (-89.9 + k * .22, A + .7, 18.56), (.06, .8, .02))
pipe_run(GN, 'Pipe_Black', [(-88.1, A + 1.25, 18.2), (-88.1, A + 1.9, 18.2)], .07, 5)
quad(GN, 'Panel_Buttons', C(T(-90.21, A + .8, 18.0), Ry(-pi / 2)), (0, 0, 0), .6, .3)
led('LED_Groupe_Electrogene', GN, (-90.22, A + 1.05, 18.3), 'green', .03)
catenary(EX, (-89, A + .2, 17.4), (-93.5, A + .2, 3.0), .0, 'Rubber_Black', .04)

# ---- big satellite dish SAT-1 (azimuth + elevation pivots)
DX0, DZ0 = -97, 2.5
box(EX, 'Beton_Barriere', I4, (DX0, A + .4, DZ0), (3.6, .8, 3.6))
SAT = grp('Antenne_Satellite_SAT1', (DX0, A + .8, DZ0), EX, interactive='dish', yaw=0.0, yaw_range=[-2.5, 2.5])
S_.add(SAT, 'Metal_Dark', cyl_geom(.75, .6, 2.6, 24), T(DX0, A + 2.1, DZ0))
S_.add(SAT, 'Antenne_Blanc', cyl_geom(.95, .95, .3, 24), T(DX0, A + 3.45, DZ0))
box(SAT, 'Antenne_Blanc', I4, (DX0, A + 4.1, DZ0), (1.5, 1.0, 1.4))
for s_ in (-1, 1): box(SAT, 'Metal_Dark', I4, (DX0, A + 4.7, DZ0 + s_ * .75), (.5, 1.4, .14))
EL = grp('Antenne_Satellite_SAT1_Elevation', (DX0, A + 5.2, DZ0), SAT, interactive='dish_elevation', axis_vec=[0, 0, 1], elev=.62, elev_range=[.1, 1.4])
cyl(EL, 'Metal_Steel', I4, (DX0, A + 5.2, DZ0 - .9), (DX0, A + 5.2, DZ0 + .9), .14, 14)
Md = C(T(DX0, A + 5.2, DZ0), Rz(.95), T(0, .6, 0))
g_, f_ = dish_geom(3.6, .95, 56, 12); S_.add(EL, 'Antenne_Parabole', g_, Md)
S_.add(EL, 'Antenne_Blanc', torus_geom(3.6, .06, 64, 6), C(Md, T(0, .95, 0), Rx(pi / 2)))
for k in range(12):                                                                     # back ribs
    a = k * pi / 6; pts = [(math.cos(a) * r, r * r / (4 * f_) - .12, math.sin(a) * r) for r in np.linspace(.4, 3.5, 5)]
    for p, q in zip(pts[:-1], pts[1:]): cyl(EL, 'Metal_Steel', Md, p, q, .04, 5)
for k in range(4):                                                                      # feed struts
    a = k * pi / 2 + pi / 4; cyl(EL, 'Metal_Steel', Md, (math.cos(a) * 3.3, .8, math.sin(a) * 3.3), (0, f_ - .2, 0), .045, 6)
S_.add(EL, 'Metal_Dark', cyl_geom(.18, .3, .55, 14), C(Md, T(0, f_ - .1, 0)))
box(EL, 'Metal_Dark', Md, (0, -.15, 0), (.9, .3, .9))
box(EL, 'Metal_Steel', I4, (DX0 + 1.3, A + 4.4, DZ0), (.7, .7, .7))                       # counterweight
S_.light('Spot_SAT1_Projecteur', 'spot', (-90, A + 6.5, 10.0), (1, .85, .65), 260, 40, (DX0, A + 4, DZ0), .35, .75)
for (x, z) in ((-90, 10.0), (-104, -6.0)):                                             # floodlight poles
    cyl(EX, 'Metal_Dark', I4, (x, A, z), (x, A + 6.6, z), .09, 10)
    box(EX, 'Metal_Dark', I4, (x, A + 6.6, z), (.8, .1, .1))
    for s_ in (-1, 1): S_.add(EX, 'Light_Warm', cyl_geom(.16, .2, .25, 12), C(T(x + s_ * .3, A + 6.45, z), Rx(.5)))

# ---- lattice transmission tower
TX0, TZ0, TH = -102, 16.0, 24.0
TW = grp('Tour_Transmission', (TX0, A, TZ0), EX, interactive='tower')
def tw_half(y): return 1.7 + (0.35 - 1.7) * (y - A) / TH
lv = np.linspace(A, A + TH, 13)
for sx in (-1, 1):
    for sz in (-1, 1):
        pts = [(TX0 + sx * tw_half(y), y, TZ0 + sz * tw_half(y)) for y in lv]
        for p, q in zip(pts[:-1], pts[1:]): cyl(TW, 'Metal_Steel', I4, p, q, .07, 6, False)
for i in range(len(lv) - 1):
    y0, y1 = lv[i], lv[i + 1]; h0, h1 = tw_half(y0), tw_half(y1)
    for (ax, s_) in (('x', -1), ('x', 1), ('z', -1), ('z', 1)):
        if ax == 'x':
            a0, b0 = (TX0 + s_ * h0, y0, TZ0 - h0), (TX0 + s_ * h0, y0, TZ0 + h0); a1, b1 = (TX0 + s_ * h1, y1, TZ0 - h1), (TX0 + s_ * h1, y1, TZ0 + h1)
        else:
            a0, b0 = (TX0 - h0, y0, TZ0 + s_ * h0), (TX0 + h0, y0, TZ0 + s_ * h0); a1, b1 = (TX0 - h1, y1, TZ0 + s_ * h1), (TX0 + h1, y1, TZ0 + s_ * h1)
        cyl(TW, 'Metal_Steel', I4, a0, b0, .035, 5, False); cyl(TW, 'Metal_Steel', I4, a0, b1, .03, 5, False); cyl(TW, 'Metal_Steel', I4, b0, a1, .03, 5, False)
for s_ in (-1, 1):                                                                          # ladder
    cyl(TW, 'Metal_Dark', I4, (TX0 + 1.75 + .02 + s_ * .0, A, TZ0 + s_ * .25), (TX0 + .5, A + TH * .9, TZ0 + s_ * .25), .025, 5, False)
yP = A + TH * .62; hP = tw_half(yP) + .5
box(TW, 'Grating', I4, (TX0, yP, TZ0), (2 * hP, .05, 2 * hP), world=.5)
cyl(TW, 'Metal_Steel', I4, (TX0, A + TH, TZ0), (TX0, A + TH + 4.5, TZ0), .08, 8)
for k, y in enumerate((A + TH + 1.2, A + TH + 2.4, A + TH + 3.6)):
    cyl(TW, 'Metal_Steel', I4, (TX0 - .9 + k * .15, y, TZ0), (TX0 + .9 - k * .15, y, TZ0), .03, 5); cyl(TW, 'Metal_Steel', I4, (TX0, y, TZ0 - .9 + k * .15), (TX0, y, TZ0 + .9 - k * .15), .03, 5)
for yy, a in ((A + TH - 2, 0.0), (A + TH - 5, pi / 2), (A + TH * .62 + 1.2, pi)):
    S_.add(TW, 'Antenne_Blanc', cyl_geom(.55, .55, .3, 20), C(T(TX0 + math.cos(a) * .75, yy, TZ0 + math.sin(a) * .75), Ry(-a), Rz(pi / 2)))
for k in range(4):                                                                          # panel antennas
    a = k * pi / 2; box(TW, 'Antenne_Blanc', I4, (TX0 + math.cos(a) * .55, A + TH - .6, TZ0 + math.sin(a) * .55), (.12, 1.4, .3), Ry(-a))
sph(TW, 'Light_Red', I4, (TX0, A + TH + 4.6, TZ0), .16)
sph(TW, 'Light_Red', I4, (TX0 + .5, A + TH * .62 + .3, TZ0 + .5), .1)
S_.light('Point_Balise_Tour', 'point', (TX0, A + TH + 4.3, TZ0), (1, .08, .04), 60, 28)
for (ax_, az_) in ((-94, 25.5), (-109.5, 25.5), (-109.5, 7.0), (-94, 7.5)):                     # guy wires
    cyl(TW, 'Metal_Steel', I4, (TX0, A + TH * .75, TZ0), (ax_, A + .1, az_), .012, 4, False); box(TW, 'Metal_Dark', I4, (ax_, A + .08, az_), (.3, .16, .3))
box(TW, 'Beton_Barriere', I4, (TX0, A + .2, TZ0), (4.0, .4, 4.0))

# ---- cliff (vertical rocky face with the bunker portal) + terrain + sky dome
print('  terrain & sky...')
TR = grp('Terrain_Exterieur', zone=10)
_nz = TX.pnoise(256, 2.2, 301); _nz2 = TX.pnoise(256, 1.5, 302)
def nzs(a, b, s=1 / 90.0, arr=None):
    arr = _nz if arr is None else arr; u = (a * s) % 1 * 255; v = (b * s) % 1 * 255; i, j = int(u), int(v)
    fu, fv = u - i, v - j; i1, j1 = (i + 1) % 256, (j + 1) % 256
    return (arr[j, i] * (1 - fu) + arr[j, i1] * fu) * (1 - fv) + (arr[j1, i] * (1 - fu) + arr[j1, i1] * fu) * fv
def grid_geom(nu, nv, fn, tile, skip=None):
    P, U, I = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            p, uv = fn(i / nu, j / nv); P.append(p); U.append(uv)
    P = np.array(P, float); Nn = np.zeros_like(P); idx = []
    for j in range(nv):
        for i in range(nu):
            if skip and skip(i, j): continue
            a = j * (nu + 1) + i; b = a + nu + 1; idx += [a, b, a + 1, a + 1, b, b + 1]
    tri = np.array(idx).reshape(-1, 3)
    fnrm = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3): np.add.at(Nn, tri[:, k], fnrm)
    Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9
    return Geom([tuple(p) for p in P], [tuple(n) for n in Nn], U, idx)
# cliff: x ~ XA1 face, z -140..150, y A-30 .. jagged top
CZ0, CZ1, CY0 = -140.0, 150.0, A - 34.0
def cliff_fn(s, t):
    z = CZ1 - (CZ1 - CZ0) * s
    ytop = A + 26 + 16 * nzs(z, 7.0, 1 / 60.0)
    y = CY0 + (ytop - CY0) * t
    near = math.hypot((z - 7.3) / 16.0, (y - (A + 3.6)) / 7.0)
    amp = 3.2 * min(1.0, max(0.0, near - 1.0) / 1.5)
    x = XA1 - .3 - amp * nzs(z, y, 1 / 25.0) - 1.2 * amp * nzs(z, y, 1 / 70.0, _nz2) + t * t * 4.0
    return (x, y, z), (z / 6.0, y / 6.0)
NU, NV = 96, 26
def cliff_skip(i, j):
    z = CZ1 - (CZ1 - CZ0) * (i + .5) / NU
    ytop = A + 26 + 16 * nzs(z, 7.0, 1 / 60.0); y = CY0 + (ytop - CY0) * (j + .5) / NV
    return HZ0 - .8 < z < HZ1 + .8 and A - 1.4 < y < HY1 + .7
S_.add(TR, 'Roche', grid_geom(NU, NV, cliff_fn, 6.0, cliff_skip))
# terrain heightfield west of the cliff
GX0, GX1, GZ0, GZ1 = -300.0, XA1 + 1.0, -170.0, 185.0
PCX, PCZ = (PX0 + PX1) / 2, (PZ0 + PZ1) / 2
def terr_h(x, z):
    dx = max(PX0 - x, 0.0, x - PX1); dz = max(PZ0 - z, 0.0, z - PZ1); d = math.hypot(dx, dz)
    if d == 0: return A - 6.5
    r = math.hypot(x - PCX, z - PCZ); ang = math.atan2(z - PCZ, x - PCX)                  # ang = pi -> west
    west = math.exp(-((abs(ang) - pi) / .7) ** 2)                                         # open valley to the west
    h = A - 7.0 - 14.0 * (1 - math.exp(-d / 30.0)) + 3.0 * nzs(x, z, 1 / 40.0)
    h += (1 - .82 * west) * 62.0 * max(0.0, min(1.0, (r - 85.0) / 110.0)) ** 1.6 * (.55 + .7 * nzs(x, z, 1 / 120.0, _nz2))
    if x > XA1 - 25: h += (x - (XA1 - 25)) * 1.6 * (1 if abs(z - TZ) > 30 else max(0.0, (abs(z - TZ) - 18) / 12))
    return h
def terr_fn(s, t):
    x = GX0 + (GX1 - GX0) * s; z = GZ0 + (GZ1 - GZ0) * t
    return (x, terr_h(x, z), z), (x / 8.0, z / 8.0)
S_.add(TR, 'Terre_Cendre', grid_geom(58, 66, terr_fn, 8.0))
# scattered rocks + dead trees + ruined pylons
rr_ = np.random.default_rng(77)
for k in range(46):
    for _t in range(20):
        x = rr_.uniform(-230, -84); z = rr_.uniform(-120, 140)
        if not (PX0 - 4 < x < PX1 + 4 and PZ0 - 4 < z < PZ1 + 4): break
    sz_ = rr_.uniform(.8, 3.5)
    S_.add(TR, 'Roche', sphere_geom(1, 7, 5), C(T(x, terr_h(x, z) + sz_ * .2, z), Ry(rr_.uniform(0, 6)), S(sz_ * rr_.uniform(.8, 1.6), sz_ * rr_.uniform(.5, .9), sz_)))
for k in range(14):
    x = rr_.uniform(-170, -100); z = rr_.uniform(-90, 110); y0 = terr_h(x, z); hgt = rr_.uniform(4, 8)
    cyl(TR, 'Bois_Palette', I4, (x, y0 - .3, z), (x + rr_.normal(0, .4), y0 + hgt, z + rr_.normal(0, .4)), .18, 6, True, .06)
    for b_ in range(3):
        a = rr_.uniform(0, 6.28); yb = y0 + hgt * rr_.uniform(.45, .85)
        cyl(TR, 'Bois_Palette', I4, (x, yb, z), (x + math.cos(a) * 1.8, yb + 1.2, z + math.sin(a) * 1.8), .06, 5, True, .02)
for k, (x, z) in enumerate(((-140, -40), (-175, 30), (-150, 95))):                                    # broken power pylons
    y0 = terr_h(x, z); tilt = (.0, .22, -.15)[k]
    M = C(T(x, y0, z), Rz(tilt))
    for sx in (-1, 1):
        for sz in (-1, 1): cyl(TR, 'Rust', M, (sx * 1.4, 0, sz * 1.4), (sx * .3, 14, sz * .3), .12, 5, False)
    for y in (5, 9, 13): box(TR, 'Rust', M, (0, y, 0), (5.0 - y * .25, .2, .2))
# sky dome
S_.add(TR, 'Ciel_Apocalyptique', sphere_geom(260.0, 48, 24), C(T(-94.0, -20.0, TZ), Ry(0.0)))

# ---------------------------------------------------------------- spawns
for nm, p in (('Spawn_Zone10_Tunnel', (-17.5, A, TZ)), ('Spawn_Zone10_Couloir_T01', (-35.0, A, TZ)), ('Spawn_Zone10_TransCom', (-40.0, A, 11.0)),
              ('Spawn_Zone10_Exterieur_SAT1', (-85.5, A, -3.7)), ('Spawn_Zone10_Centre_Controle', (-66.0, A, 7.3))):
    grp(nm, p, CG, spawn=True)

# ---------------------------------------------------------------- cameras (points de vue de la planche de référence)
S_.camera('Vue_19_Tunnel_Acces', (-12.3, A + 1.75, 2.6), (-15.2, A + 1.7, 7.6))
S_.camera('Vue_20_Tunnel_Cables', (-16.6, A + 1.7, 7.3), (-33, A + 1.3, 7.3))
S_.camera('Vue_21_TransCom', (-40.0, A + 1.75, 9.9), (-40.0, A + 1.45, 16.5))
S_.camera('Vue_22_Couloir_T01', (-34.4, A + 1.7, 7.0), (-63, A + 1.3, 7.3))
S_.camera('Vue_23_Serveurs_T02', (-54.2, A + 1.75, 9.8), (-47.4, A + 1.0, 14.8))
S_.camera('Vue_24_Poste_Radio', (-56.2, A + 1.75, 9.8), (-61.5, A + 1.2, 16.0))
S_.camera('Vue_25_Atelier', (-48.6, A + 1.7, 5.0), (-47.5, A + 1.15, -2.5))
S_.camera('Vue_26_Carte_Comms_Status', (-41.8, A + 1.75, 4.9), (-34.0, A + 1.4, -.5))
S_.camera('Vue_27_Dortoir', (-54.0, A + 1.7, 4.9), (-61.0, A + .9, -1.2))
S_.camera('Vue_28_Porte_Coffre_T03', (-56.5, A + 1.7, 7.3), (-63.0, A + 1.6, 7.3))
S_.camera('Vue_29_Exterieur_SAT1', (-85.0, A + 2.2, 1.5), (-98.0, A + 4.8, 7.0))
S_.camera('Vue_30_Tour_Panorama', (-108.0, A + 2.5, -9.0), (-94.0, A + 7.0, 12.0))
S_.camera('Vue_31_Centre_Controle', (-64.6, A + 4.6, 7.5), (-82.0, A + 2.6, 8.0))
S_.camera('Vue_32_Porte_Coffre_Satellite', (-73.0, A + 2.0, 3.0), (-63.5, A + 2.2, 6.0))
S_.camera('Vue_33_Baies_Serveurs', (-71.5, A + 1.7, 2.3), (-63.5, A + 1.2, 2.3))
S_.camera('Vue_34_Poste_Micro_Baie', (-75.0, A + 1.9, 11.5), (-82.0, A + 2.4, 5.5))
S_.camera('Vue_35_Table_Holo_Carte', (-65.5, A + 2.6, 15.6), (-73.0, A + 2.2, -6.0))
S_.camera('Vue_36_Radio_Communication', (-80.2, A + 5.0, 18.4), (-64.0, A + 3.4, 6.0))
