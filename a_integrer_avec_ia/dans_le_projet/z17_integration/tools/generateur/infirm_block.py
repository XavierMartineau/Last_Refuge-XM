
# =====================================================================================================
#  ZONE 8 — INFIRMERIE / DÉCONTAMINATION D-1 / QUARANTAINE  (rez-de-chaussée, sous le local électrique et TRANS-COM)
#  Accès : ancienne ouverture du mur GAUCHE du hall (z -2..-10)
# =====================================================================================================
print('infirmary complex...')
S_.material('Croix_Rouge_Decal', tex=tex('croix_rouge_decal', CT.red_cross_decal()), rough=.8, alpha='BLEND')
S_.material('Vapeur', color=(1, 1, 1, 1), tex=tex('vapeur', CT.steam_tex()), emis=(.18, .2, .24), rough=1, alpha='BLEND', double=True)
S_.material('Screen_K_biohazard', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_biohazard', CT.bio_screen()), emis_strength=1.6, rough=.2)
S_.material('Screen_K_vitals', color=(0, 0, 0), emis=(1, 1, 1), emis_tex=tex('screen_vitals', CT.vitals_screen()), emis_strength=1.6, rough=.2)
for nm_, lines_, col_ in (('Mot_Infirmerie', ['INFIRMARY'], (205, 200, 188)), ('Mot_Decontamination', ['DECONTAMINATION'], (225, 222, 210)),
                          ('Mot_Zone_D1', ['ZONE', 'D-1'], (30, 28, 26)), ('Mot_Zone_B1', ['ZONE', 'B-1'], (30, 28, 26)),
                          ('Mot_Medical', ['MEDICAL', 'SUPPLIES'], (30, 28, 26)), ('Mot_Decon_D1', ['DECONTAMINATION', 'D-1'], (30, 28, 26))):
    S_.material(nm_, tex=tex(nm_.lower(), CT.wall_words(lines_, 1536, 256 * len(lines_), col_)), rough=.85, alpha='BLEND')
S_.material('Mot_Quarantaine', color=(0, 0, 0, 1), tex=tex('mot_quarantaine', CT.wall_words(['QUARANTINE'], 1536, 256, (255, 40, 30))),
            emis=(1, 1, 1), emis_tex=tex('mot_quarantaine', CT.wall_words(['QUARANTINE'], 1536, 256, (255, 40, 30))), emis_strength=2.5, alpha='BLEND')
S_.material('Rideau_Medical', tex=tex('rideau_medical', TX.cloth(256, 251, (120, 140, 155))), rough=1, double=True)
S_.material('Verre_Cellule', color=(.75, .85, .95, .22), rough=.05, metal=.2, alpha='BLEND', double=True)
S_.material('Peau_Infectee', color=(.24, .26, .2), rough=.7)
S_.material('Blanc_Medical', color=(.78, .78, .75), rough=.45)
S_.material('Vert_Oxygene', color=(.08, .35, .18), metal=.6, rough=.35)
for nm_ in ('Mot_Infirmerie', 'Mot_Decontamination', 'Mot_Zone_D1', 'Mot_Zone_B1', 'Mot_Medical', 'Mot_Decon_D1', 'Mot_Quarantaine', 'Croix_Rouge_Decal'): TEXT_MATS.add(nm_)

IG = grp('Zone_08_Infirmerie', zone=8)
HI = 3.6                                     # ceiling height
XE, XW, ZS_, ZN_ = -15.6, -56.0, -12.0, 4.0  # complex bounds (inner faces)
XD, XQ = -28.0, -44.0                        # decon/ward wall, ward/quarantine wall
box(IG, 'Sol_Mouille', I4, ((XE + XW) / 2, -.1, (ZS_ + ZN_) / 2), (XE - XW + .6, .2, ZN_ - ZS_ + .6), world=4)
box(IG, 'Wall_Dark', I4, ((XE + XW) / 2, HI + .1, (ZS_ + ZN_) / 2), (XE - XW + .6, .2, ZN_ - ZS_ + .6), world=4)
cg_ = grp('Zone08_Col_Sol-colonly', parent=IG, collider=True); box(cg_, 'Collider', I4, ((XE + XW) / 2, -.1, (ZS_ + ZN_) / 2), (XE - XW, .2, ZN_ - ZS_))
WZ(IG, ZS_, 1, XE, XW - .3, y0=0, y1=HI); WZ(IG, ZN_, -1, XE, XW - .3, y0=0, y1=HI); WX(IG, XW, 1, ZS_, ZN_, y0=0, y1=HI)
WZ(IG, -4.5, -1, XE, XD, y0=0, y1=HI)                                                     # decon | monitoring
WZ(IG, -7.5, 1, XE, XD, [(-18.8, -17.2, 0, 2.5)], y0=0, y1=HI)                            # decon | lockers (doorway)
FWD = WX(IG, XD, -1, ZS_, ZN_, [(-7.5, -4.5, 0, 2.8), (0.0, 1.6, 0, 2.5)], y0=0, y1=HI)   # ward east wall (faces ward)
FWQ = WX(IG, XQ, 1, ZS_, ZN_, [(-7.3, -5.3, 0, 2.5), (0.9, 2.3, 0, 2.3)], y0=0, y1=HI)    # ward west wall (faces ward)
WZ(IG, -1.5, 1, XQ - .3, XW, y0=0, y1=HI)                                                   # quarantine | storage
for x_ in np.arange(XE - 2.0, XW, -4.0):
    for z_ in (-10.0, -6.0, -1.0, 2.6):
        box(IG, 'Metal_Dark', I4, (x_, HI - .04, z_), (1.3, .06, .2)); box(IG, 'Light_Cool', I4, (x_, HI - .08, z_), (1.2, .03, .14))
for z_, mat in ((ZS_ + .4, 'Pipe_Black'), (ZN_ - .4, 'Pipe_Red')):
    pipe_run(IG, mat, [(XE, HI - .3, z_), (XW, HI - .3, z_)], .08, 2.6)

# ---------------------------------------------------------------- facade on the hall (old opening u 2..10)
FC = grp('Infirmerie_Facade', parent=IG)
DO = (4.5, 7.5)                                                       # decon door (u = -z)
wall_rect(FC, 'Wall_Plates', LEFT, 2.0, 10.0, 0, 3.2, [(DO[0] - .1, DO[1] + .1, 0, 2.8), (2.2, 4.0, .9, 2.6), (8.0, 9.8, .9, 2.6)], thick=.6)
for (u0_, u1_) in ((2.2, 4.0), (8.0, 9.8)):
    quad(FC, 'Glass', LEFT, ((u0_ + u1_) / 2, 1.75, -.3), u1_ - u0_, 1.7)
    for y_ in (.88, 2.62): box(FC, 'Metal_Steel', LEFT, ((u0_ + u1_) / 2, y_, -.02), (u1_ - u0_ + .1, .06, .08))
door_frame(FC, LEFT, DO[0], DO[1], 0, 2.7, 0.0, -.6, jw=.1, trim=True)
for s_ in (-1, 1):
    door_unit(f'Porte_Decontamination_Hall_{"G" if s_ < 0 else "D"}', FC, LEFT, DO[0] if s_ < 0 else 6.0, 6.0 if s_ < 0 else DO[1], 0, 2.7, 0.0, -.6,
              hinge='L' if s_ < 0 else 'R', open_to='in', mat='Door_Grey', label=None, keypad=False, frame=False, swing_ang=1.4, locked=True, zone=8)
for a_ in (DO[0] - .35, DO[1] + .35): quad(FC, 'Hazard_Stripes', C(LEFT, T(a_, 1.4, .02)), (0, 0, 0), .32, 2.8, (0, 0, .5, 4.4))
quad(FC, 'Mot_Decontamination', C(LEFT, T(6.0, 3.0, .03)), (0, 0, 0), 3.0, .38)
quad(FC, 'Croix_Rouge_Decal', C(LEFT, T(3.1, 2.95, .03)), (0, 0, 0), .4, .4)
quad(FC, 'Biohazard_Yellow', C(LEFT, T(8.9, 2.95, .03)), (0, 0, 0), .4, .4)
kp = grp('Porte_Decontamination_Clavier', tuple(_W(LEFT, (DO[1] + .75, 1.35, .03))), FC, interactive='keypad', door='Porte_Decontamination_Hall_G')
box(kp, 'Metal_Dark', LEFT, (DO[1] + .75, 1.35, .03), (.22, .32, .06)); quad(kp, 'Screen_K_biohazard', LEFT, (DO[1] + .75, 1.42, .061), .16, .1)
led('LED_Porte_Decontamination', FC, _W(LEFT, (DO[1] + .75, 1.22, .07)), 'red', .015)
red_beacon(FC, LEFT, 6.0, 3.45)

# ---------------------------------------------------------------- decontamination corridor D-1 (showers + steam)
DC = grp('Sas_Decontamination_D1', parent=IG)
box(DC, 'Grating', I4, ((XE + XD) / 2, .015, -6.0), (XE - XD - .4, .03, 2.6), world=.5)
for x_ in (-18.6, -21.6, -24.6):
    for z_ in (-7.35, -4.65): box(DC, 'Metal_Steel', I4, (x_, 1.5, z_), (.25, 3.0, .2))
    box(DC, 'Metal_Steel', I4, (x_, 3.0, -6.0), (.25, .25, 3.0))
    for z_ in (-6.6, -5.4):
        cyl(DC, 'Chrome', I4, (x_, 3.0, z_), (x_, 2.75, z_), .02, 6); S_.add(DC, 'Chrome', cyl_geom(.18, .06, .12, 12), T(x_, 2.68, z_))
    for z_ in (-7.2, -4.8):
        for y_ in (.8, 1.5, 2.2): S_.add(DC, 'Chrome', cyl_geom(.035, .035, .1, 8), C(T(x_, y_, z_ + (.08 if z_ < -6 else -.08)), Rx(pi / 2)))
    sh = grp(f'Douche_Decon_{int(-x_):02d}', (x_, 2.7, -6.0), DC, interactive='shower', state='on')
    for k in range(3):
        a_ = k * pi / 3; quad(sh, 'Vapeur', C(T(x_, 1.35, -6.0), Ry(a_)), (0, 0, 0), 1.9, 2.7)
    quad(sh, 'Vapeur', C(T(x_, .25, -6.0), Rx(-pi / 2)), (0, 0, 0), 2.6, 2.4)
    box(DC, 'Metal_Dark', I4, (x_, .02, -6.0), (1.0, .03, 1.0))
quad(DC, 'Mot_Decon_D1', C(FN(-4.5), T(22.0, 2.6, .02)), (0, 0, 0), 3.0, .8)
quad(DC, 'Biohazard_Black', C(FN(-4.5), T(19.6, 2.6, .02)), (0, 0, 0), .8, .8)
for x_ in (-17.0, -27.0): box(DC, 'Light_Cool', I4, (x_, HI - .1, -6.0), (.2, .04, 2.4))
S_.light('Point_Decontamination', 'point', (-22.0, HI - .5, -6.0), (.6, .8, 1), 40, 14)
door_frame(DC, FWD, -7.5, -4.5, 0, 2.7, 0.0, -.3, trim=True)
for s_ in (-1, 1):
    door_unit(f'Porte_Decontamination_Salle_{"G" if s_ < 0 else "D"}', DC, FWD, -7.5 if s_ < 0 else -6.0, -6.0 if s_ < 0 else -4.5, 0, 2.7, 0.0, -.3,
              hinge='L' if s_ < 0 else 'R', open_to='out', mat='Door_Olive', label=None, keypad=False, frame=False, swing_ang=1.35, locked=False, zone=8)

# ---------------------------------------------------------------- hazmat locker room
def hazmat_suit(g, B):
    for dx in (-.11, .11): cyl(g, 'Hazmat_Yellow', B, (dx, .05, 0), (dx, .85, 0), .09, 10)
    cyl(g, 'Hazmat_Yellow', B, (0, .8, 0), (0, 1.5, 0), .2, 12); sph(g, 'Hazmat_Yellow', B, (0, 1.5, 0), .2, 10, 6)
    sph(g, 'Hazmat_Yellow', B, (0, 1.75, 0), .15, 10, 6); quad(g, 'Visor', B, (0, 1.76, .14), .16, .1)
    for dx in (-.26, .26): cyl(g, 'Hazmat_Yellow', B, (dx, 1.5, 0), (dx * 1.1, .85, .05), .07, 8)
    for dx in (-.11, .11): box(g, 'Rubber_Black', B, (dx, .06, .04), (.14, .12, .26))
    cyl(g, 'Metal_Dark', B, (0, 1.95, -.05), (0, 2.1, -.05), .015, 4)
LR = grp('Vestiaire_Hazmat', parent=IG)
cyl(LR, 'Chrome', I4, (-19.6, 2.12, -11.5), (-27.4, 2.12, -11.5), .025, 8)
for x_ in (-19.6, -27.4): cyl(LR, 'Chrome', I4, (x_, 0, -11.5), (x_, 2.12, -11.5), .025, 8)
for i in range(7): hazmat_suit(LR, C(T(-20.2 - i * 1.05, 0, -11.45), Ry(rng.normal(0, .15))))
for i in range(5):
    B = C(FW(XD + .3), T(9.6 + i * .55, 0, .25)); box(LR, 'Metal_Steel', B, (0, .95, 0), (.5, 1.9, .45))
    for j in range(5): box(LR, 'Metal_Dark', B, (0, 1.55 + j * .04, .227), (.3, .012, .01))
    box(LR, 'Chrome', B, (.18, 1.0, .235), (.03, .12, .02))
box(LR, 'Bois_Palette', I4, (-22.5, .45, -9.0), (3.0, .06, .45))
for x_ in (-21.3, -23.7): box(LR, 'Metal_Dark', I4, (x_, .22, -9.0), (.06, .44, .4))
for i in range(4): sph(LR, 'Plastic_Dark', I4, (-21.6 + i * .5, .6, -9.0), .12, 8, 6)          # gas masks on the bench
box(LR, 'Metal_Dark', FS(ZS_), (-16.8, 1.0, .25), (1.2, 2.0, .45))
shelf(LR, C(FE(XE), T(-9.0, 0, .3)), seed=61)
S_.light('Point_Vestiaire_Hazmat', 'point', (-23.0, HI - .5, -9.8), (1, .9, .7), 26, 12)

# ---------------------------------------------------------------- medical monitoring room
MR = grp('Salle_Surveillance_Medicale', parent=IG)
FB_ = FN(ZN_)
box(MR, 'Metal_Dark', FB_, (21.8, 2.0, .05), (6.0, 2.2, .1))
screen('Ecran_Biohazard', MR, C(FB_, T(21.8, 2.15, .11)), 2.0, 1.15, 'biohazard')
k = 0
for side in (-1, 1):
    for r in range(2):
        for c_ in range(2): cctv_monitor(MR, FB_, 21.8 + side * (1.6 + c_ * .75), 1.55 + r * .6, .1, k + 5, .7, .5); k += 1
console_row(MR, C(FN(ZN_ - .8), T(21.8, 0, 0)), 4, 'Console_Medicale')
for i in range(3): chair(MR, at(-20.2 - i * 1.4, 0, 2.2, rng.normal(0, .3)))
for i in range(3): rack(MR, C(FE(XE), T(-3.6 + i * .68, 0, .45)), i)
B = C(FS(-4.2), T(-25.4, 0, .4)); desk(MR, B, 1.6, .7); crt(MR, C(B, T(-.3, .76, -.05)), 2, flat=True); desk_lamp(MR, C(B, T(.5, .76, -.2)))
quad(MR, 'Biohazard_Black', C(FS(-4.2), T(-19.0, 2.3, .02)), (0, 0, 0), .8, .8)
S_.light('Point_Surveillance_Medicale', 'point', (-21.8, HI - .5, 0.0), (.55, .75, 1), 30, 12)
door_frame(MR, FWD, 0.0, 1.6, 0, 2.5, 0.0, -.3, trim=True)

# ---------------------------------------------------------------- ward (beds, curtains, vitals)
WD = grp('Infirmerie_Salle', parent=IG)
def hosp_bed(g, B, blood=False):
    box(g, 'Metal_Steel', B, (0, .5, 0), (.95, .1, 2.0)); box(g, 'Mattress_Blood' if blood else 'Couverture_Bleue', B, (0, .62, .1), (.88, .14, 1.75))
    box(g, 'Oreiller', B, (0, .74, -.75), (.6, .1, .32))
    for dx in (-.45, .45):
        for dz in (-.92, .92): cyl(g, 'Chrome', B, (dx, .1, dz), (dx, .5, dz), .022, 6); sph(g, 'Rubber_Black', B, (dx, .06, dz), .06, 6, 4)
        cyl(g, 'Chrome', B, (dx * 1.08, .78, -.6), (dx * 1.08, .78, .5), .015, 6)
        for dz in (-.6, .5): cyl(g, 'Chrome', B, (dx * 1.08, .55, dz), (dx * 1.08, .78, dz), .012, 4)
    box(g, 'Metal_Steel', B, (0, .85, -1.0), (1.0, .7, .05)); box(g, 'Metal_Steel', B, (0, .7, 1.0), (1.0, .4, .05))
def vitals(g, B, name):
    cyl(g, 'Chrome', B, (0, 0, 0), (0, 1.3, 0), .02, 6)
    for k in range(4): a = k * pi / 2; cyl(g, 'Chrome', B, (0, .05, 0), (math.cos(a) * .25, .02, math.sin(a) * .25), .015, 4)
    screen(name, g, C(B, T(0, 1.45, 0)), .42, .26, 'vitals')
def iv_pole(g, B):
    cyl(g, 'Chrome', B, (0, 0, 0), (0, 2.0, 0), .015, 6); cyl(g, 'Chrome', B, (-.15, 1.95, 0), (.15, 1.95, 0), .01, 4)
    box(g, 'Verre_Cellule', B, (.12, 1.75, 0), (.12, .2, .05)); cyl(g, 'Rubber_Black', B, (.12, 1.65, 0), (.3, .7, .2), .006, 4)
bi = 0
for zside, yaw, zb in ((ZS_, 0.0, ZS_ + 1.15), (ZN_, pi, ZN_ - 1.15)):
    for i in range(5):
        x_ = XD - 1.6 - i * 2.9
        hosp_bed(WD, at(x_, 0, zb, yaw), blood=(bi in (2, 6)))
        vitals(WD, at(x_ + .8, 0, zb - (.7 if yaw == 0 else -.7), yaw), f'Moniteur_Vital_{bi + 1:02d}')
        if i % 2 == 0: iv_pole(WD, at(x_ - .75, 0, zb + (-.6 if yaw == 0 else .6), yaw))
        bi += 1
        # curtain between bays
        if i < 4:
            xc = x_ - 1.45; zc0 = zside + (.2 if yaw == 0 else -.2); zc1 = zside + (2.6 if yaw == 0 else -2.6)
            cyl(WD, 'Chrome', I4, (xc, 2.4, zc0), (xc, 2.4, zc1), .015, 6)
            cv = grp(f'Rideau_Box_{bi:02d}', (xc, 1.35, (zc0 + zc1) / 2), WD, interactive='curtain', state='closed')
            for kk in range(5):
                zz = zc0 + (zc1 - zc0) * (kk + .5) / 5
                quad(cv, 'Rideau_Medical', C(T(xc + (.04 if kk % 2 else -.04), 1.35, zz), Ry(pi / 2 + (.25 if kk % 2 else -.25))), (0, 0, 0), abs(zc1 - zc0) / 5 + .1, 2.1)
quad(WD, 'Mot_Infirmerie', C(FN(ZN_), T(36.0, 2.95, .02)), (0, 0, 0), 3.4, .55)
quad(WD, 'Croix_Rouge_Decal', C(FN(ZN_), T(32.6, 2.95, .02)), (0, 0, 0), .9, .9)
quad(WD, 'Mot_Zone_B1', C(FW(XQ), T(-3.2, 2.7, .02)), (0, 0, 0), 1.4, .8)
for i in range(3):                                                           # medical carts + cabinets
    B = at(-31.0 - i * 4.4, 0, -4.0, rng.normal(0, .3))
    box(WD, 'Blanc_Medical', B, (0, .45, 0), (.7, .8, .45)); box(WD, 'Metal_Steel', B, (0, .88, 0), (.75, .04, .5))
    for j in range(3): box(WD, 'Chrome', B, (0, .2 + j * .25, .23), (.4, .02, .02))
    for dx in (-.3, .3):
        for dz in (-.18, .18): sph(WD, 'Rubber_Black', B, (dx, .04, dz), .04, 6, 4)
    tk = grp(f'Trousse_Soin_{i + 1:02d}', tuple(_W(B, (0, .95, 0))), WD, interactive='pickup', kind='medkit', pickable=True)
    box(tk, 'Croix_Rouge', B, (0, .97, 0), (.32, .12, .22))
for i in range(3):
    B = C(FE(XD), T(-10.8 + i * .95, 0, .3)); box(WD, 'Metal_Steel', B, (0, 1.0, 0), (.85, 2.0, .5)); quad(WD, 'Glass', B, (0, 1.3, .26), .7, 1.0)
    for y_ in (.95, 1.35, 1.75): box(WD, 'Plastic_Beige', B, (0, y_, 0), (.7, .02, .4))
for z_ in (-2.6, -1.6):
    cyl(WD, 'Vert_Oxygene', I4, (-43.4, 0, z_), (-43.4, 1.3, z_), .11, 12); sph(WD, 'Vert_Oxygene', I4, (-43.4, 1.3, z_), .11, 10, 6)
    cyl(WD, 'Chrome', I4, (-43.4, 1.4, z_), (-43.4, 1.55, z_), .03, 6)
for k in range(5): quad(WD, 'Blood', C(T(-30.0 - k * 2.7, .007, -4.0 + (k % 2) * 3.0), Rx(-pi / 2), Rz(k)), (0, 0, 0), .8 + .3 * (k % 2), .5)
S_.light('Point_Infirmerie_Salle', 'point', (-36.0, HI - .5, -4.0), (.9, .95, 1), 60, 18)

# ---------------------------------------------------------------- quarantine (glass cell + infected subject)
QZ = grp('Quarantaine', parent=IG)
door_unit('Porte_Quarantaine', QZ, FWQ, 5.3, 7.3, 0, 2.4, 0.0, -.3, hinge='L', open_to='out', kind='blast', mat='Door_Blast', keypad=True, t=.18, swing_ang=1.3, locked=True, zone=8)
quad(QZ, 'Mot_Quarantaine', C(FWQ, T(6.3, 2.85, .03)), (0, 0, 0), 2.3, .4)
for u_ in (5.0, 7.6): sph(QZ, 'Light_Red', FWQ, (u_, 2.85, .08), .07)
CX, CZ, CW, CD, CH_ = -50.5, -7.0, 5.0, 4.2, 3.0
for sx in (-1, 1):
    for sz in (-1, 1): box(QZ, 'Metal_Dark', I4, (CX + sx * CW / 2, CH_ / 2, CZ + sz * CD / 2), (.16, CH_, .16))
for y_ in (.05, CH_):
    for sz in (-1, 1): box(QZ, 'Metal_Dark', I4, (CX, y_, CZ + sz * CD / 2), (CW, .14, .14))
    for sx in (-1, 1): box(QZ, 'Metal_Dark', I4, (CX + sx * CW / 2, y_, CZ), (.14, .14, CD))
box(QZ, 'Metal_Dark', I4, (CX, CH_ + .1, CZ), (CW, .06, CD))
quad(QZ, 'Verre_Cellule', C(T(CX, CH_ / 2, CZ + CD / 2)), (0, 0, 0), CW - .16, CH_ - .1)
quad(QZ, 'Verre_Cellule', C(T(CX, CH_ / 2, CZ - CD / 2)), (0, 0, 0), CW - .16, CH_ - .1)
quad(QZ, 'Verre_Cellule', C(T(CX - CW / 2, CH_ / 2, CZ), Ry(pi / 2)), (0, 0, 0), CD - .16, CH_ - .1)
GD = grp('Porte_Cellule_Quarantaine', (CX + CW / 2, 0, CZ - .9), QZ, interactive='door', mode='slide', slide=[0, 0, 3.6], locked=True, state='closed')
quad(GD, 'Verre_Cellule', C(T(CX + CW / 2, CH_ / 2, CZ), Ry(pi / 2)), (0, 0, 0), CD - .16, CH_ - .1)
for z_ in (CZ - 1.0, CZ + 1.0): box(GD, 'Metal_Steel', I4, (CX + CW / 2 + .02, 1.1, z_), (.05, .5, .05))
for k in range(4):                                                            # floor fog inside the cell
    quad(QZ, 'Vapeur', C(T(CX, .45, CZ), Ry(k * pi / 4)), (0, 0, 0), CW - .3, .9)
quad(QZ, 'Vapeur', C(T(CX, .08, CZ), Rx(-pi / 2)), (0, 0, 0), CW - .3, CD - .3)
SUB = grp('Sujet_Infecte', (CX + 1.2, 0, CZ + .4), QZ, interactive='creature', state='idle')
Bs = C(T(CX + 1.6, 0, CZ + .4), Ry(pi / 2 - .2))
for dx in (-.13, .13): cyl(SUB, 'Peau_Infectee', Bs, (dx, 0, 0), (dx * 1.2, .9, .05), .08, 8)
box(SUB, 'Rideau_Medical', Bs, (0, 1.25, .05), (.46, .7, .26), Rx(.25))
sph(SUB, 'Peau_Infectee', Bs, (0, 1.78, .3), .14, 10, 8)
for dx in (-.28, .28): cyl(SUB, 'Peau_Infectee', Bs, (dx, 1.5, .15), (dx * .8, 1.62, .78), .055, 8)
sph(SUB, 'Light_Red', Bs, (-.05, 1.8, .43), .018, 6, 4); sph(SUB, 'Light_Red', Bs, (.05, 1.8, .43), .018, 6, 4)
for k in range(3): quad(QZ, 'Blood', C(T(CX + CW / 2 - .03, 1.2 + k * .35, CZ + .2 + k * .3), Ry(pi / 2)), (0, 0, 0), .35, .25)
railing(QZ, (CX - CW / 2 - 1.0, CZ + CD / 2 + 1.0), (CX + CW / 2 + .6, CZ + CD / 2 + 1.0), 0)
for i in range(2):
    B = C(FN(-1.8), T(48.0 + i * 3.2, 0, .45)); desk(QZ, B, 1.6, .7)
    crt(QZ, C(B, T(-.3, .76, -.05)), 4 + i, flat=True); screen(f'Ecran_Quarantaine_{i + 1:02d}', QZ, C(B, T(.4, 1.15, -.2)), .5, .3, 'vitals')
for z_ in (-10.6, -3.2): sph(QZ, 'Light_Red', I4, (XW + .12, 2.9, z_), .1)
S_.light('Point_Quarantaine', 'point', (CX, HI - .4, CZ), (1, .12, .08), 50, 14)
cg_ = grp('Zone08_Col_Cellule_Quarantaine-colonly', parent=QZ, collider=True); box(cg_, 'Collider', I4, (CX, CH_ / 2, CZ), (CW, CH_, CD))

# ---------------------------------------------------------------- medical supplies storage
SR = grp('Reserve_Medicale', parent=IG)
door_unit('Porte_Reserve_Medicale', SR, FWQ, -2.3, -.9, 0, 2.2, 0.0, -.3, hinge='L', open_to='out', mat='Door_Olive', label=None, locked=False, zone=8)
quad(SR, 'Mot_Medical', C(FS(-1.5), T(-53.0, 2.4, .02)), (0, 0, 0), 2.2, .75)
quad(SR, 'Croix_Rouge_Decal', C(FS(-1.5), T(-50.9, 2.4, .02)), (0, 0, 0), .8, .8)
for i in range(3): shelf(SR, C(FN(ZN_), T(46.0 + i * 1.6, 0, .3)), seed=70 + i)
for i in range(2): shelf(SR, C(FW(XW), T(-.2 - i * 1.6, 0, .3)), seed=75 + i)
for (x_, z_, st) in ((-46.0, -.6, 3), (-47.0, -.6, 2), (-54.8, -.4, 2)):
    for s in range(st): flight_case(SR, at(x_, s * .56, z_, rng.normal(0, .1)), .9, .55, .6)
B = C(FW(XW), T(-2.8, 0, .45)); desk(SR, B, 1.4, .7); crt(SR, C(B, T(-.2, .76, -.05)), 6, flat=True)
S_.light('Point_Reserve_Medicale', 'point', (-50.0, HI - .5, 1.3), (1, .85, .7), 24, 10)

# ---------------------------------------------------------------- spawn + cameras
grp('Spawn_Zone08_Infirmerie', (-13.5, 0, -6.0), IG, spawn=True)
S_.camera('Vue_41_Infirmerie_Salle', (-29.0, 1.75, 2.6), (-42.0, 1.0, -8.0))
S_.camera('Vue_42_Decontamination_Entree', (-9.5, 1.7, -6.0), (-15.6, 1.6, -6.0))
S_.camera('Vue_43_Surveillance_Medicale', (-26.8, 1.75, -3.4), (-19.0, 1.4, 4.0))
S_.camera('Vue_44_Boxes_Rideaux', (-42.6, 1.7, -3.0), (-30.0, 1.0, 3.0))
S_.camera('Vue_45_Quarantaine', (-45.0, 1.8, -2.6), (-50.5, 1.4, -7.0))
S_.camera('Vue_46_Reserve_Medicale', (-45.2, 1.7, 3.2), (-55.0, 1.2, 0.5))
S_.camera('Vue_47_Vestiaire_Hazmat', (-17.5, 1.7, -8.3), (-26.0, 1.2, -11.6))
S_.camera('Vue_48_Douches_Decontamination', (-16.6, 1.7, -6.0), (-28.0, 1.4, -6.0))
