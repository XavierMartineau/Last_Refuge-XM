
# =====================================================================================================
#  BOÎTIERS ÉLECTRIQUES — chaque boîtier alimente un groupe de portes (barrées tant que le levier est bas)
#  Départ : seules les cellules (+ grilles du couloir) et le local électrique sont ouverts.
# =====================================================================================================
print('power boxes...')
POWER_BOXES = [
    # id, label, frame, u, y, c, controlled door NODES
    ('Tunnel_TransCom', 'TUNNEL T-01', FS(-11.9), -26.7, A + 1.55, 0.0,
     ['Porte_Tunnel_Hall_G', 'Porte_Tunnel_Hall_D', 'Porte_Tunnel_Comms_G', 'Porte_Tunnel_Comms_D']),
    ('Salles_TransCom', 'SALLES T', FSc, -50.5, A + 1.3, 0.0,
     ['Porte_T02_Serveurs', 'Porte_Radio_Comms', 'Porte_Atelier', 'Porte_Dortoir', 'Porte_Coffre_T03']),
    ('Sortie_SAT1', 'SORTIE SAT-1', FE(-44.15), 2.5, A + 1.3, 0.0, ['Porte_Exterieur_SAT1_G', 'Porte_Exterieur_SAT1_D']),
    ('Infirmerie', 'INFIRMERIE', None, 0, 0, 0,
     ['Porte_Decontamination_Hall_G', 'Porte_Decontamination_Hall_D', 'Porte_Decontamination_Salle_G', 'Porte_Decontamination_Salle_D',
      'Porte_Reserve_Medicale', 'Porte_Quarantaine', 'Porte_Cellule_Quarantaine']),
    ('Postes_Armurerie', 'POSTES + ARMURERIE', FS(-4.2), -17.2, 1.3, 0.0,
     ['Zone_05_Armurerie_Porte', 'Zone_04_Poste_Commande_2_Porte', 'Zone_07_Salle_Radio_Porte', 'Porte_Obs_Central']),
    ('Sas_Ventilation', 'SAS V-09', FE(24.0), -9.0, B_ + 1.3, 0.0, ['HeavyBlastDoor_G', 'HeavyBlastDoor_D']),
    ('Sortie_Principale', 'SORTIE PRINCIPALE', FS(-12.6), 43.8, FY + 1.3, 0.0, ['Porte_Blindee_G', 'Porte_Blindee_D']),
]
PG = grp('Boitiers_Electriques')
for bid, lab, F, u, y, c, doors in POWER_BOXES:
    if F is None:                                   # infirmary box : free-standing on the radio tower base (exterior SAT-1)
        x0_, z0_ = TX0 + 2.6, TZ0 - 2.6
        F = C(T(x0_, 0, z0_), Ry(pi / 2 + .5)); u, y, c = 0.0, A + 1.3, 0.0
        for dx in (-.3, .3): cyl(PG, 'Metal_Dark', F, (dx, A, -.15), (dx, A + 1.9, -.15), .05, 8)
        box(PG, 'Beton_Barriere', F, (0, A + .1, -.15), (1.0, .2, .5))
        pipe_run(PG, 'Pipe_Black', [_W(F, (0, A + 1.8, -.2)), _W(F, (0, A + 2.4, -.2)), (TX0 + 1.5, A + 2.4, TZ0 - 1.5), (TX0 + 1.5, A + 6.0, TZ0 - 1.5)], .05, 2.0)
    nm = f'Boitier_{bid}'
    g_ = grp(nm, tuple(_W(F, (u, y, c + .15))), PG, interactive='power_box', state='off', label=lab, controls=doors)
    box(g_, 'Door_Grey', F, (u, y, c + .14), (.72, .95, .26))
    quad(g_, 'Breaker_Cabinet', F, (u - .1, y, c + .272), .42, .85)
    box(g_, 'Metal_Dark', F, (u, y + .5, c + .16), (.78, .05, .3))
    quad(g_, door_txt(lab), F, (u, y + .62, c + .02), .78, .2)
    quad(g_, 'Danger_Sign', F, (u + .23, y - .3, c + .273), .16, .16)
    lever(f'{nm}_Levier', g_, C(F, T(u + .23, y + .05, c + .27), Rx(pi / 2)), 'off')
    led(f'LED_{nm}', g_, _W(F, (u + .23, y + .32, c + .28)), 'red', .022)
    cyl(g_, 'Pipe_Black', F, (u - .25, y + .48, c + .1), (u - .25, y + 1.6, c + .1), .035, 8)
    for d_ in doors:
        if d_ in S_.groups: S_.groups[d_]['extras'].update(power_box=nm, locked=True)
for d_ in ('Zone_06_Local_Electrique_Porte',):
    if d_ in S_.groups: S_.groups[d_]['extras'].update(locked=False)
