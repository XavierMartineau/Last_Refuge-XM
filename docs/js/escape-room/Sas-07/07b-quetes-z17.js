/* LAST REFUGE · XM — Escape room « Sas 07 » · Complexe Z-17 : parcours de quêtes.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers.

   Couche posée par-dessus le gestionnaire d’interactions du complexe (z17/z17_interactions.js) :
   chacun des 7 boîtiers électriques n’accepte d’être levé qu’une fois sa chaîne d’énigmes résolue,
   et les indices renvoient d’une zone à l’autre (« le code est là-bas… mais il faut d’abord… »).

   1. Local électrique : générateur (starter → bouton vert) · disjoncteurs (écran de distribution) · courant général
   2. TRANS-COM        : transmission en cours → couper les leviers d’émission dans l’ordre (écran d’état des communications)
   3. Atelier          : batterie de secours → salle forte T-03 (code sur la bande de secours de la radio)
   4. Extérieur SAT-1  : réaligner la parabole (cran donné par la carte satellite du TRANS-COM)
   5. Infirmerie       : badge du Dr Varga → sur le sujet infecté (quarantaine, code dans le tiroir de la surveillance médicale)
   6. Armurerie        : journal de Moreau (dortoir) → plaque dans le tiroir du poste radio → leviers du terminal central
                         → session MOREAU sur l’ordinateur central → code de l’armurerie
   7. Sas V-09         : carte SILO → armoire des archives (clé dans le coffre du commandement, code sur un post-it du poste 2) */
'use strict';
const Z17Q = (() => {
  const Q = {
    starter: false,
    gen: false,
    brk: [true, true, true, false], // disjoncteurs D1..D4 au départ (D1-D3 levés, D4 baissé)
    main: false,
    emis: [true, true, true], // leviers d’émission E-1..E-3 (transmission en cours)
    emisNext: 3,
    batIn: false,
    sat: 0,
    satOk: false,
    obs: [false, false, false, false], // leviers du pupitre central L1..L4
    termOk: false,
    readMoreau: false
  };
  const BRK_OK = [true, false, false, true];
  const OBS_OK = [true, true, false, true];
  const SAT_OK = 5; // cran de la parabole SAT-1 (sur 8)
  const MATRICULE = '5162';
  const ITEMS = {
    batterie_secours: 'Batterie de secours 24 V',
    plaque_moreau: 'Plaque de Moreau (matricule 5162)',
    badge_varga: 'Badge médical du Dr Varga',
    carte_silo: 'Carte d’accès SILO'
  };
  let im = null,
    root = null;
  const base = new Map(); // orientation de repos des leviers animés ici
  const has = (i) => !!(im && im.inventory.has(i));
  const box = (id) => !!(im && (im.entries.get(id) || {}).state === 'on');
  const doorOpen = (id) => !!(im && (im.entries.get(id) || {}).state === 'open');
  const lockOpen = (id) => !!(im && (im.entries.get(id) || {}).state === 'unlocked');
  const eq = (a, b) => a.every((v, i) => v === b[i]);
  const node = (n) => root && root.getObjectByName(n);
  const brkOk = () => eq(Q.brk, BRK_OK);
  const obsOk = () => eq(Q.obs, OBS_OK);

  /* ── visuels ── */
  function lever(n, on, instant) {
    const o = node(n);
    if (!o) return;
    const u = o.userData;
    if (!base.has(n)) {
      const a0 = (u.state === 'on' ? u.angle_on : u.angle_off) || 0;
      base.set(n, o.quaternion.clone().premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...(u.axis_vec || [1, 0, 0])), -a0)));
    }
    const ang = on ? (u.angle_on ?? -0.9) : (u.angle_off ?? 0);
    const q = base.get(n).clone().premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...(u.axis_vec || [1, 0, 0])), ang));
    if (instant) o.quaternion.copy(q);
    else im.tween(o, 'quaternion', q, 0.35);
  }
  function gauge(n, v) {
    const o = node(n);
    if (!o) return;
    const u = o.userData;
    if (!base.has(n)) base.set(n, o.quaternion.clone());
    const ang = (u.angle_min ?? 1) + ((u.angle_max ?? -1) - (u.angle_min ?? 1)) * v;
    im.tween(o, 'quaternion', base.get(n).clone().premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...(u.axis_vec || [1, 0, 0])), ang)), 1.4);
  }
  const led = (n, c) => im && im.led(n, c);
  const tell = (t, ms) => say(t, ms || Math.max(4200, Math.min(9500, t.length * 70)));
  const nope = (t, ms) => {
    SND.play('locked');
    tell(t, ms);
    return true;
  };
  const give = (item) => {
    if (has(item)) return;
    im.inventory.add(item);
    im.ui.onInventory && im.ui.onInventory([...im.inventory]);
    SND.play('success');
  };

  /* ── textes des notes réécrits pour le parcours ── */
  const NOTES = {
    Note_Local_Electrique: [
      'Procédure de redémarrage',
      '1) Tirer le levier du starter du générateur diesel. 2) Bouton vert de démarrage. 3) Régler les disjoncteurs D1 à D4 comme indiqué sur l’écran de distribution. 4) Lever le courant général. Ensuite seulement : boîtier TUNNEL T-01, mur nord.'
    ],
    Note_Dortoir: [
      'Journal du Sgt. Moreau',
      '« J’ai changé le code de l’armurerie et je l’ai retiré du carnet. Il est dans ma session, sur l’ordinateur central du poste de commande. Le mot de passe, c’est mon matricule. Ma plaque ? Oubliée dans le tiroir du poste radio, comme d’habitude. »'
    ],
    Note_Infirmerie: [
      'Dossier patient n°7',
      'Morsure au bras. Fièvre 41°. Le sujet ne répond plus aux stimuli. Transfert en quarantaine. NB : le Dr Varga a été mordu pendant le transfert — son badge d’accès est resté accroché à la blouse du sujet.'
    ]
  };

  /* ── objets gérés ici : action + infobulle ── */
  const R = {};
  const H = {};
  // 1 · local électrique
  H.Levier_Starter_Generateur = () => (Q.starter ? 'Starter tiré' : 'Tirer le starter du générateur');
  R.Levier_Starter_Generateur = () => {
    if (Q.gen) return tell('Le générateur tourne : inutile de toucher au starter.');
    Q.starter = !Q.starter;
    lever('Levier_Starter_Generateur', Q.starter);
    SND.play('lever');
    tell(Q.starter ? 'Starter tiré. Reste à appuyer sur le bouton vert de démarrage.' : 'Starter repoussé.');
  };
  H.Bouton_Demarrage_Generateur = () => (Q.gen ? 'Générateur en marche' : 'Démarrer le générateur');
  R.Bouton_Demarrage_Generateur = (o) => {
    im.press(o);
    if (Q.gen) return tell('Le générateur diesel tourne déjà.');
    if (!Q.starter) return nope('Le moteur tousse, crache… et cale. Il faut d’abord tirer le levier du starter.');
    Q.gen = true;
    SND.play('genstart');
    led('LED_Generateur', 'green');
    ['Aiguille_Carburant_Generateur', 'Aiguille_General_01', 'Aiguille_General_02', 'Aiguille_General_03'].forEach((g, i) => gauge(g, [0.72, 0.6, 0.66, 0.58][i]));
    tell('Le générateur diesel démarre dans un vacarme. Les aiguilles se lèvent. Réglez maintenant les disjoncteurs.');
  };
  H.Bouton_Arret_Generateur = () => 'Arrêter le générateur';
  R.Bouton_Arret_Generateur = (o) => {
    im.press(o);
    tell(Q.gen ? 'Mieux vaut le laisser tourner : tout le complexe en dépend.' : 'Le générateur est déjà à l’arrêt.');
  };
  for (let i = 1; i <= 4; i++) {
    const n = 'Levier_Elec_0' + i;
    H[n] = () => 'Disjoncteur D' + i + ' (' + (Q.brk[i - 1] ? 'levé' : 'baissé') + ')';
    R[n] = () => {
      if (Q.main) return tell('Le réseau est stable : ne touchez plus aux disjoncteurs.');
      Q.brk[i - 1] = !Q.brk[i - 1];
      lever(n, Q.brk[i - 1]);
      SND.play('lever');
      tell('Disjoncteur D' + i + ' ' + (Q.brk[i - 1] ? 'levé.' : 'baissé.'), 2200);
    };
  }
  H.Ecran_Distribution = () => 'Lire l’écran de distribution';
  R.Ecran_Distribution = () => {
    SND.play('click');
    tell('Écran de distribution — avant de lever le courant général : D1 LEVÉ · D2 BAISSÉ · D3 BAISSÉ · D4 LEVÉ. Toute autre configuration provoque une surcharge.', 8500);
  };
  H.Tableau_Statut_Elec = () => 'Lire le tableau de statut';
  R.Tableau_Statut_Elec = () => {
    SND.play('click');
    tell('Statut : générateur ' + (Q.gen ? 'EN MARCHE' : 'À L’ARRÊT') + ' · ' + Q.brk.map((b, i) => 'D' + (i + 1) + (b ? ' ▲' : ' ▼')).join(' · ') + ' · courant général ' + (Q.main ? 'ÉTABLI' : 'COUPÉ') + '.', 7000);
  };
  H.Levier_Principal_Elec = () => (Q.main ? 'Courant général établi' : 'Lever le courant général');
  R.Levier_Principal_Elec = () => {
    if (Q.main) return tell('Le courant général est déjà établi.');
    if (!Q.gen) return nope('Le levier monte dans le vide : aucune tension. Le générateur diesel est à l’arrêt.');
    if (!brkOk()) {
      lever('Levier_Principal_Elec', true);
      gameTimeout(() => lever('Levier_Principal_Elec', false), 450);
      SND.play('error');
      return nope('SURCHARGE ! Un claquement sec et le levier retombe. Les disjoncteurs ne sont pas dans la bonne configuration (écran de distribution).', 7000);
    }
    Q.main = true;
    lever('Levier_Principal_Elec', true);
    SND.play('lever');
    gameTimeout(() => SND.play('power'), 300);
    led('LED_General_01', 'green');
    led('LED_General_02', 'green');
    tell('Le courant général est rétabli. Le boîtier TUNNEL T-01 peut maintenant être levé.');
  };
  // 2 · TRANS-COM : transmission automatique à couper dans l’ordre E-3, E-2, E-1
  for (let i = 1; i <= 3; i++) {
    const n = 'Levier_Emission_0' + i;
    H[n] = () => 'Levier d’émission E-' + i + (Q.emis[i - 1] ? ' (émet)' : ' (coupé)');
    R[n] = () => {
      if (Q.emisNext === 0) return tell('L’émission est coupée.');
      if (!Q.emis[i - 1]) return tell('Le levier E-' + i + ' est déjà coupé.');
      if (i !== Q.emisNext) {
        Q.emis = [true, true, true];
        Q.emisNext = 3;
        [1, 2, 3].forEach((k) => lever('Levier_Emission_0' + k, true));
        SND.play('error');
        return nope('Mauvais ordre : le système relance la transmission et tous les leviers remontent !');
      }
      Q.emis[i - 1] = false;
      Q.emisNext--;
      lever(n, false);
      SND.play('lever');
      if (Q.emisNext === 0) {
        SND.play('success');
        tell('La transmission s’interrompt. Le boîtier SALLES T du couloir peut être levé.');
      } else tell('Levier E-' + i + ' coupé.', 2200);
    };
  }
  H.Ecran_Comms_Status = () => 'Lire l’écran d’état des communications';
  R.Ecran_Comms_Status = () => {
    SND.play('click');
    tell(Q.emisNext === 0 ? 'Communications : émission ARRÊTÉE.' : 'TRANSMISSION AUTOMATIQUE EN COURS — les boîtiers du secteur sont verrouillés. Arrêt manuel : couper E-3, puis E-2, puis E-1.', 8000);
  };
  // 3 · carte satellite (TRANS-COM) et parabole extérieure
  H.Ecran_Carte_Mondiale_Satellite = () => 'Lire la carte satellite';
  R.Ecran_Carte_Mondiale_Satellite = () => {
    SND.play('click');
    tell('Relais satellite PERDU. Réalignement : parabole extérieure SAT-1 sur le cran ' + SAT_OK + ' (sur 8). Le boîtier INFIRMERIE ne s’arme qu’avec le signal du relais.', 8500);
  };
  H.Antenne_Satellite_SAT1 = () => (Q.satOk ? 'Parabole alignée' : 'Tourner la parabole (cran ' + Q.sat + '/8)');
  R.Antenne_Satellite_SAT1 = (o) => {
    if (Q.satOk) return tell('Le signal du relais est acquis.');
    if (!base.has('sat')) base.set('sat', o.rotation.y);
    Q.sat = (Q.sat + 1) % 9;
    im.tween(o.rotation, 'y', base.get('sat') + Q.sat * 0.45 - 1.8, 0.9);
    SND.play('lever');
    if (Q.sat === SAT_OK) {
      Q.satOk = true;
      gameTimeout(() => SND.play('success'), 500);
      tell('Cran ' + Q.sat + ' : un bip continu… signal du satellite relais acquis !');
    } else tell('Cran ' + Q.sat + ' sur 8 : grésillement, signal trop faible.', 2600);
  };
  // 5 · sujet infecté : le badge du Dr Varga
  H.Sujet_Infecte = () => (has('badge_varga') ? 'Sujet infecté' : 'Examiner le sujet infecté');
  R.Sujet_Infecte = (o) => {
    im.shake(o);
    if (has('badge_varga')) return tell('Il grogne et se jette contre vous. Mieux vaut s’éloigner.');
    if (!doorOpen('porte_cellule_quarantaine'))
      return tell('Il frappe contre la vitre en grognant… un badge pend à sa blouse : « Dr VARGA — surveillance médicale ». Il faudrait ouvrir la cellule vitrée.', 7500);
    give('badge_varga');
    tell('Vous arrachez le badge de la blouse pendant qu’il se débat ! Le boîtier POSTES + ARMURERIE devrait l’accepter.');
  };
  // 6 · poste de commande central : leviers du pupitre et session MOREAU
  for (let i = 1; i <= 4; i++) {
    const n = 'Levier_Obs_Central_0' + i;
    H[n] = () => 'Levier L' + i + ' du pupitre (' + (Q.obs[i - 1] ? 'levé' : 'baissé') + ')';
    R[n] = () => {
      Q.obs[i - 1] = !Q.obs[i - 1];
      lever(n, Q.obs[i - 1]);
      SND.play('lever');
      tell('Levier L' + i + ' ' + (Q.obs[i - 1] ? 'levé.' : 'baissé.') + (obsOk() ? ' L’ordinateur central s’allume.' : ''), 2600);
      if (obsOk()) SND.play('power');
    };
  }
  H.Ecran_Statut_Secteurs = () => 'Lire l’écran de statut';
  R.Ecran_Statut_Secteurs = () => {
    SND.play('click');
    tell('Statut : ordinateur central HORS TENSION. Alimentation du terminal : leviers L1, L2 et L4 levés, L3 baissé.', 7500);
  };
  H.Ecran_Obs_Central_03 = () => (Q.termOk ? 'Ordinateur central (session MOREAU)' : 'Utiliser l’ordinateur central');
  R.Ecran_Obs_Central_03 = async () => {
    if (!obsOk()) return nope('Écran noir : l’ordinateur central n’est pas alimenté (leviers du pupitre, voir l’écran de statut).');
    if (!Q.termOk) {
      const ok = await askCode('SESSION MOREAU — MATRICULE', MATRICULE.length, MATRICULE);
      if (!ok) return nope('« Matricule refusé. »', 3000);
      Q.termOk = true;
      SND.play('success');
    }
    tell('Session MOREAU — dernière note : « Armurerie : nouveau code 0-9-0-5. Mon anniversaire, personne ne trouvera. »', 9000);
  };
  ['Ecran_Obs_Central_01', 'Ecran_Obs_Central_02', 'Ecran_Obs_Central_04', 'Ecran_Obs_Central_05'].forEach((n) => {
    H[n] = () => 'Lire l’écran';
    R[n] = () => tell('Un écran de surveillance. L’ordinateur central est l’écran du milieu du pupitre.', 4000);
  });

  /* ── boîtiers : chacun attend sa chaîne d’énigmes ── */
  const GATES = {
    Boitier_Tunnel_TransCom: () =>
      !Q.main && 'Le boîtier est mort : rétablissez d’abord le courant général du local électrique (générateur, disjoncteurs, levier principal).',
    Boitier_Salles_TransCom: () =>
      Q.emisNext > 0 && 'Verrouillage : une transmission automatique est en cours et le boîtier refuse de basculer. Voir l’écran d’état des communications du TRANS-COM.',
    Boitier_Sortie_SAT1: () => {
      if (Q.batIn) return false;
      if (!has('batterie_secours'))
        return 'Le boîtier SORTIE SAT-1 n’a plus de batterie. Une batterie de secours est stockée dans la salle forte T-03 — le code passe en boucle sur la bande de secours de la radio.';
      Q.batIn = true;
      im.inventory.delete('batterie_secours');
      im.ui.onInventory && im.ui.onInventory([...im.inventory]);
      tell('Vous branchez la batterie de secours dans le boîtier.', 3000);
      return false;
    },
    Boitier_Infirmerie: () =>
      !Q.satOk && 'Le boîtier attend le signal du satellite relais : réalignez la parabole SAT-1 (consigne sur la grande carte satellite du TRANS-COM).',
    Boitier_Postes_Armurerie: () => !has('badge_varga') && 'Lecteur de badge : « accès réservé au personnel médical ». Le dossier patient n°7 de l’infirmerie parle d’un badge…',
    Boitier_Sas_Ventilation: () =>
      !has('carte_silo') && 'Lecteur de carte : « Sas V-09 — carte d’accès SILO requise ». Le commandement range ses cartes dans l’armoire des archives du poste central.'
  };
  function gate(name) {
    const n = name.replace(/_Levier$/, '');
    if (!GATES[n]) return false;
    const e = [...im.entries.values()].find((x) => x.type === 'lever' && x.object && x.object.name === n + '_Levier');
    if (e && e.state === 'on') return false; // déjà levé : on laisse le gestionnaire (le couper / le relever)
    const why = GATES[n]();
    return why ? nope(why) : false;
  }

  /* ── branchement ── */
  const api = { state: Q, ITEMS };
  api.setup = (manager, container) => {
    im = manager;
    root = container;
    for (const [n, [title, text]] of Object.entries(NOTES)) {
      const o = node(n);
      if (o) Object.assign(o.userData, { title, text });
    }
    [1, 2, 3].forEach((k) => lever('Levier_Emission_0' + k, true, true)); // la transmission tourne au départ
    led('LED_Generateur', 'red');
    im.on('note', (e) => {
      if (e && e.title === NOTES.Note_Dortoir[0]) Q.readMoreau = true;
      setObjective(objectiveNow());
    });
    im.on('change', (e) => {
      const x = im.entries.get(e.id);
      if (!x || !x.object) return;
      if (x.object.name === 'Tiroir_Poste_Radio' && e.state === 'open' && !has('plaque_moreau')) {
        give('plaque_moreau');
        tell('Au fond du tiroir : la plaque d’identité du Sgt. Moreau. Matricule 5162.');
      }
      if (e.id === 'porte_coffre_t03' && e.state === 'open' && !has('batterie_secours') && !Q.batIn) {
        give('batterie_secours');
        tell('Salle forte T-03 : sur un rayonnage, une batterie de secours 24 V. Exactement ce qu’il faut au boîtier SORTIE SAT-1 de l’atelier.');
      }
      if (e.id === 'porte_archives' && e.state === 'open' && !has('carte_silo')) {
        give('carte_silo');
        tell('Dans l’armoire des archives, sous une pile de dossiers : la carte d’accès SILO.');
      }
    });
  };
  api.handles = (n) => !!R[n];
  api.hint = (n) => (H[n] ? H[n]() : null);
  // retourne true si l’action est prise en charge ici (le gestionnaire du complexe n’est alors pas appelé)
  api.use = (o) => {
    if (!im) return false;
    for (let p = o; p && p !== root; p = p.parent) {
      if (R[p.name]) {
        Promise.resolve(R[p.name](p)).then(() => setObjective(objectiveNow())); // certaines actions attendent un code
        return true;
      }
      if (GATES[p.name.replace(/_Levier$/, '')]) return gate(p.name);
    }
    return false;
  };

  /* ── objectif affiché : la prochaine étape du parcours ── */
  api.objective = () => {
    if (!im) return null;
    if (!Q.main) {
      if (!Q.gen) return 'Local électrique : démarrez le générateur diesel (starter, puis bouton vert). La note de maintenance donne la procédure.';
      return 'Local électrique : réglez les disjoncteurs selon l’écran de distribution, puis levez le courant général.';
    }
    if (!box('boitier_tunnel_transcom')) return 'Levez le boîtier TUNNEL T-01 (mur nord du local électrique).';
    if (!box('boitier_salles_transcom'))
      return Q.emisNext > 0
        ? 'TRANS-COM : une transmission bloque le boîtier SALLES T. Coupez les leviers d’émission (écran d’état des communications).'
        : 'Levez le boîtier SALLES T, dans le couloir T.';
    if (!box('boitier_sortie_sat1'))
      return Q.batIn || has('batterie_secours')
        ? 'Atelier : branchez la batterie de secours et levez le boîtier SORTIE SAT-1.'
        : 'Le boîtier SORTIE SAT-1 (atelier) est sans batterie : il y en a une dans la salle forte T-03. Son code passe sur la bande de secours de la radio.';
    if (!box('boitier_infirmerie'))
      return Q.satOk ? 'Levez le boîtier INFIRMERIE, au pied de la tour radio.' : 'Extérieur SAT-1 : réalignez la parabole (cran indiqué sur la carte satellite du TRANS-COM).';
    if (!box('boitier_postes_armurerie'))
      return has('badge_varga')
        ? 'Levez le boîtier POSTES + ARMURERIE (surveillance médicale) avec le badge du Dr Varga.'
        : 'Infirmerie : le boîtier des postes exige un badge médical. Lisez le dossier patient n°7 (code de la quarantaine : tiroir de la surveillance médicale).';
    if (!lockOpen('code_armurerie')) {
      if (Q.termOk) return 'Armurerie : entrez le code de la session MOREAU sur le clavier de la porte.';
      if (!Q.readMoreau && !has('plaque_moreau')) return 'Armurerie : le code a été changé. Le journal du Sgt. Moreau (dortoir TRANS-COM) dit où il est.';
      if (!has('plaque_moreau')) return 'Récupérez la plaque de Moreau dans le tiroir du poste radio (TRANS-COM) : son matricule ouvre sa session.';
      if (!obsOk()) return 'Poste de commande central : alimentez l’ordinateur central avec les leviers du pupitre (voir l’écran de statut).';
      return 'Ouvrez la session MOREAU sur l’ordinateur central (écran du milieu) avec son matricule.';
    }
    if (!box('boitier_sas_ventilation'))
      return has('carte_silo')
        ? 'Armurerie : levez le boîtier SAS V-09 avec la carte SILO.'
        : 'Le sas V-09 exige une carte SILO : post-it du poste 2 → coffre du commandement → clé des archives → armoire des archives.';
    if (!box('boitier_sortie_principale')) return 'Salle du silo : levez le boîtier SORTIE PRINCIPALE.';
    return null;
  };
  api.devSolve = () => {
    Object.assign(Q, { starter: true, gen: true, brk: BRK_OK.slice(), main: true, emis: [false, false, false], emisNext: 0, batIn: true, sat: SAT_OK, satOk: true, obs: OBS_OK.slice(), termOk: true, readMoreau: true });
    if (im) ['badge_varga', 'carte_silo', 'plaque_moreau'].forEach((i) => im.inventory.add(i));
  };
  return api;
})();
