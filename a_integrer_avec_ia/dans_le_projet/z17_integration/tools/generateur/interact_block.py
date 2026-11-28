
# =====================================================================================================
#  INTERACTIONS SUPPLÉMENTAIRES : notes/codes, tiroirs, caméras + pupitres, interrupteurs, alarmes, clés
#  (géométrie très légère ; la logique est dans z17_interactions.js — enregistrement automatique par extras)
# =====================================================================================================
print('extra interactives...')
XG = grp('Interactions_Supplementaires')
WS = S_.K                                                     # extras de déplacement exprimés en unités .glb

def note(name, B, title, text, item=None, w=.21, h=.29, wall=False, parent=None):
    """feuille de papier (posée à plat sur B, ou épinglée au mur si wall=True). B : y local = haut, z = vers le joueur"""
    p = _W(B, (0, 0, 0))
    ex = dict(interactive='note', title=title, text=text)
    if item: ex['item'] = item
    g_ = grp(name, tuple(p), parent or XG, **ex)
    if wall:
        quad(g_, 'Paper', B, (0, 0, .006), w, h); sph(g_, 'Pipe_Red', B, (0, h / 2 - .03, .012), .012)
    else:
        box(g_, 'Plastic_Dark', B, (0, .003, 0), (w + .04, .006, h + .05))
        quad(g_, 'Paper', C(B, T(0, .008, 0), Rx(-pi / 2), Rz(.12)), (0, 0, 0), w, h)
    return g_

def drawer(name, B, w=.42, h=.16, d=.5, pull=.38, parent=None):
    """tiroir : B = centre de la face avant, z local = vers le joueur. Renvoie (groupe, repère intérieur)"""
    sl = [round(float(v), 4) for v in (np.asarray(B, float)[:3, :3] @ np.array([0, 0, pull])) * WS]
    g_ = grp(name, tuple(_W(B, (0, 0, 0))), parent or XG, interactive='drawer', slide=sl, state='closed')
    box(g_, 'Metal_Steel', B, (0, 0, -.01), (w, h, .02)); box(g_, 'Chrome', B, (0, 0, .015), (.16, .025, .025))
    box(g_, 'Metal_Dark', B, (0, -h / 2 + .01, -d / 2), (w - .04, .02, d))
    for s_ in (-1, 1): box(g_, 'Metal_Dark', B, (s_ * (w / 2 - .02), -.02, -d / 2), (.02, h - .05, d))
    box(g_, 'Metal_Dark', B, (0, -.02, -d + .01), (w - .04, h - .05, .02))
    return g_, C(B, T(0, -h / 2 + .022, -d / 2))

def switch(name, B, lights, label):
    g_ = grp(name, tuple(_W(B, (0, 0, .03))), XG, interactive='switch', lights=lights, state='on', label=label)
    box(XG, 'Plastic_Beige', B, (0, 0, .01), (.1, .16, .02))
    box(g_, 'Plastic_Dark', B, (0, .02, .03), (.03, .05, .03), Rx(-.4))
    quad(XG, 'Hazard_Stripes', B, (0, -.11, .006), .1, .03)
    return g_

# ---------------------------------------------------------------- notes & clés (indices de codes)
note('Note_Cellule_C05', C(T(-3.6, .012, -24.9), Ry(.4)), 'Griffonné sur un papier',
     '« Le gardien tape toujours 0-4-1-7 sur le cadenas des serveurs… »')
note('Note_Local_Electrique', C(FS(-11.9), T(-25.6, A + 1.55, 0)), 'Rapport de maintenance',
     'Boîtier TUNNEL T-01 : mur nord du local. Ne pas couper pendant une transmission.', wall=True)
note('Note_Poste_Commande_2', C(FS(-10.0), T(17.6, A + 1.5, 0)), 'Post-it du commandant',
     'Coffre de commandement : 8-4-2-7. Brûler après lecture.', wall=True)
B = C(FN(ZS1), T(60.3, A, .45))
note('Note_Dortoir', C(B, T(-.05, .765, .2), Ry(.3)), 'Journal du Sgt. Moreau',
     'Code de l\'armurerie : le jour de mon anniversaire, 09/05. Personne ne le devinera.')
note('Note_TransCom', C(T(-39.55, A + .805, 15.05), Ry(.2)), 'Consigne radio',
     'En cas de perte des codes de secours, régler le sélecteur du poste radio sur la BANDE 3.')
note('Note_Infirmerie', C(T(-38.3, .83, -10.2), Ry(-.3)), 'Dossier patient n°7',
     'Morsure au bras. Fièvre 41°. Le sujet ne répond plus aux stimuli. Transfert en quarantaine.')
note('Note_Silo', C(T(41.5, FY + .765, -4.85), Ry(.1)), 'Procédure d\'armement W-17',
     '1. Clé A  2. Clé B  3. Lever le capot  4. Bouton de mise à feu. Les deux clés sont gardées séparément.')
# Cle A : sur le bureau de la quarantaine
Bq = C(FN(-1.8), T(48.0, 0, .45))
kA = grp('Cle_Armement_A_Objet', tuple(_W(Bq, (.6, .77, .1))), XG, interactive='pickup', item='cle_a', label='Clé d\'armement A', pickable=True)
cyl(kA, 'Brass', Bq, (.5, .775, .1), (.66, .775, .1), .012, 6); S_.add(kA, 'Brass', torus_geom(.03, .008, 10, 4), C(Bq, T(.48, .775, .1), Rx(pi / 2)))
# ---------------------------------------------------------------- tiroirs
Bt = C(FS(ZS0 + .45), T(-47.0, A, 0))                                         # établi de l'atelier (zone 10)
dg, Bin = drawer('Tiroir_Atelier', C(Bt, T(-1.0, .74, .4)))
kB = grp('Cle_Armement_B_Objet', tuple(_W(Bin, (0, 0, 0))), dg, interactive='pickup', item='cle_b', label='Clé d\'armement B', pickable=True)
cyl(kB, 'Brass', Bin, (-.08, .012, 0), (.08, .012, 0), .012, 6); S_.add(kB, 'Brass', torus_geom(.03, .008, 10, 4), C(Bin, T(-.1, .012, 0), Rx(pi / 2)))
Bd = C(FS(-4.2), T(-25.4, 0, .4))                                              # bureau surveillance médicale
dg, Bin = drawer('Tiroir_Surveillance_Medicale', C(Bd, T(.55, .55, .36)))
note('Note_Protocole_Q', Bin, 'Protocole Q', 'Accès quarantaine — code 2-7-4-1. Combinaison obligatoire.', parent=dg)
Bs_ = C(FN(RZ1), T(-40.3, FY, .45))                                             # bureau salle du silo
dg, Bin = drawer('Tiroir_Salle_Silo', C(Bs_, T(1.45, .55, .36)))
note('Note_Silo_Ordre', Bin, 'Ordre de mission', 'Si la base tombe : déverrouiller la sortie principale depuis le boîtier de cette salle.', parent=dg)
Br3 = C(FN(15.6), T(59.0, A, 0))                                               # bureau du poste radio
dg, Bin = drawer('Tiroir_Poste_Radio', C(Br3, T(-1.55, .55, .43)))
note('Note_Frequences', Bin, 'Carnet de fréquences', 'B1 : 121.500 · B2 : 243.000 · B3 : boucle de secours (codes).', parent=dg)

# ---------------------------------------------------------------- caméras de surveillance supplémentaires + pupitres
NEWCAMS = [('CamSurv_07_Tunnel', (-16.8, A + 4.0, 8.4), (-33, A + .5, 7.3), (0, -1, 0)),
           ('CamSurv_08_Couloir_T', (-33.9, YT - .05, 6.2), (-63, A, 7.3), (0, -1, 0)),
           ('CamSurv_09_Centre_Controle', (-64.2, A + 7.12, -5.4), (-80, A, 10), (0, -1, 0)),
           ('CamSurv_10_Exterieur_SAT1', (-82.05, A + 5.4, 1.5), (-97, A + 1, 6), (-1, 0, 0)),
           ('CamSurv_11_Silo', (SCX - 5.6, 9.0, ZC + .8), (SCX, -4.0, ZC), (1, 0, 0)),
           ('CamSurv_12_Infirmerie', (-28.4, 3.55, 3.6), (-42, 0, -8), (0, -1, 0)),
           ('CamSurv_13_Quarantaine', (-44.5, 3.55, -11.6), (-50.5, .8, -7), (0, -1, 0)),
           ('CamSurv_14_Decontamination', (-16.1, 3.55, -4.8), (-28, .4, -6), (0, -1, 0)),
           ('CamSurv_15_Vestiaire', (-16.1, 3.55, -11.6), (-27, .4, -10.5), (0, -1, 0))]
for nm, mnt, aim, n_ in NEWCAMS:
    cctv_cam(nm.replace('CamSurv', 'Camera'), XG, mnt, aim, n_)
    eye = np.asarray(mnt, float) + np.asarray(n_, float) * .4
    S_.camera(nm, tuple(eye), aim, .95)
# pupitre TRANS-COM : 5 boutons sur la console (flux sur l'écran carte des menaces)
for i in range(5):
    Bb = C(T(-37.95 - i * .2, A + .8, 15.02))
    button(f'Bouton_Cam_TC_0{i + 1}', XG, Bb, 'green'); led(f'LED_Cam_TC_0{i + 1}', XG, _W(Bb, (0, .005, -.07)), 'off', .012)
# pupitre médical : 4 boutons (flux sur l'écran biohazard)
for i in range(4):
    Bb = C(T(-20.2 - i * .2, .8, 2.82))
    button(f'Bouton_Cam_MED_0{i + 1}', XG, Bb, 'green'); led(f'LED_Cam_MED_0{i + 1}', XG, _W(Bb, (0, .005, -.07)), 'off', .012)

# ---------------------------------------------------------------- interrupteurs (même éclairage, juste on/off)
switch('Interrupteur_TransCom', C(FE(-33.7), T(10.1, A + 1.3, 0)), ['Point_TransCom'], 'Éclairage TRANS-COM')
switch('Interrupteur_Centre_Controle', C(FE(-63.5), T(-3.2, A + 1.3, 0)), ['Point_Centre_Controle_1', 'Spot_Baie_Vitree'], 'Éclairage centre de contrôle')
switch('Interrupteur_Infirmerie', C(FE(-28.0), T(2.3, 1.3, 0)), ['Point_Infirmerie_Salle'], 'Éclairage infirmerie')
switch('Interrupteur_Decontamination', C(FS(-7.5), T(-26.6, 1.3, 0)), ['Point_Decontamination'], 'Éclairage décontamination')
switch('Interrupteur_Quarantaine', C(FW(-56.0), T(10.3, 1.3, 0)), ['Point_Quarantaine'], 'Éclairage quarantaine')
switch('Interrupteur_Salle_Silo', C(FN(-4.4), T(-44.0, FY + 1.3, 0)), ['Point_Salle_Controle_Silo', 'Spot_Silo_1', 'Spot_Silo_2'], 'Éclairage silo')
switch('Interrupteur_Tunnel', C(LEFT, T(-4.3, A + 1.3, 0)), ['Point_Tunnel_Cables_1', 'Point_Tunnel_Cables_2'], 'Éclairage tunnel')
# ---------------------------------------------------------------- boutons d'alarme
for nm, B in (('Bouton_Alarme_Infirmerie', C(T(-23.3, .8, 2.82))), ('Bouton_Alarme_Silo', C(T(39.0, FY + .76, -4.75)))):
    box(XG, 'Hazard_Stripes', B, (0, .003, 0), (.16, .006, .16)); button(nm, XG, B, 'red')
    S_.groups[nm]['extras'].update(interactive='alarm_button', label='Alarme générale')
if 'Bouton_Transmission_Urgence' in S_.groups: S_.groups['Bouton_Transmission_Urgence']['extras'].update(interactive='alarm_button', label='Alarme générale')
# ---------------------------------------------------------------- extras pour les objets déjà présents
for nm, ex in (('Selecteur_Bande_Radio', dict(secret_index=2, secret_text='« … boucle de secours … code un-neuf-huit-trois … »', labels=['BANDE 1 — 121.500', 'BANDE 2 — 243.000', 'BANDE 3 — secours'])),
               ('Groupe_Electrogene_SAT1', dict(lights=['Spot_SAT1_Projecteur'], label='Groupe électrogène SAT-1')),
               ('Table_Holographique', dict(label='Table holographique')),
               ('Sujet_Infecte', dict(label='Sujet infecté', text='Il frappe contre la vitre en grognant…')),
               ('Antenne_Satellite_SAT1', dict(step=.45, label='Parabole SAT-1')),
               ('Parabole_Labo', dict(step=.6, label='Parabole de labo'))):
    if nm in S_.groups: S_.groups[nm]['extras'].update(ex)
for i in range(1, 4):
    nm = f'Trousse_Soin_{i:02d}'
    if nm in S_.groups: S_.groups[nm]['extras'].update(item='trousse_soin', label='Trousse de soin')
