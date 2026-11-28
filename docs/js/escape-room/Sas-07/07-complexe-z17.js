/* LAST REFUGE · XM — Escape room « Sas 07 » · Salle 7 : complexe Z-17.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers.

   La porte du fond de la salle 6 mène au complexe Z-17 (docs/assets/z17/complexe/hall_principal.glb).
   Le complexe est chargé à la demande dans un conteneur placé loin du bunker (z = -2000) et ramené
   à l’échelle du joueur (le .glb est à l’échelle ×2). Ses énigmes (boîtiers électriques, codes, clés,
   caméras, silo) sont gérées par docs/js/escape-room/Sas-07/z17/z17_interactions.js, branché ici sur
   l’interface du jeu : survol / clic / touche E, pavé numérique, messages, inventaire, objectifs, sons.
   Déplacement : collisions 3D sur la géométrie de la carte (three-mesh-bvh), gravité, marches.
   Guide complet : docs/assets/z17/GUIDE-INTEGRATION.md */
'use strict';
const Z17W = (() => {
  const OFFSET = new THREE.Vector3(0, 0, -2000), // le complexe est loin du bunker : les deux ne se voient jamais
    SCALE = 0.5, // .glb à l’échelle ×2 → ramené à l’échelle réelle du joueur
    EYE = 1.6,
    RADIUS = CONTROLS.walk.radius,
    HEIGHT = 1.75,
    STEP = 0.32, // hauteur de marche franchissable
    GRAVITY = -20,
    URL_GLB = new URL('../../../assets/z17/complexe/hall_principal.glb', location.href).href,
    DRACO_PATH = 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/',
    START = 'Spawn_Depuis_Niveau_Precedent';
  // lieux des boîtiers électriques, dans l’ordre de la progression (voir le guide, § 5.1)
  const BOX_PLACES = {
    boitier_tunnel_transcom: 'local électrique (passerelle A, côté gauche du hall)',
    boitier_salles_transcom: 'couloir T du complexe TRANS-COM',
    boitier_sortie_sat1: 'atelier TRANS-COM',
    boitier_infirmerie: 'pied de la tour radio, à l’extérieur SAT-1',
    boitier_postes_armurerie: 'surveillance médicale de l’infirmerie',
    boitier_sas_ventilation: 'armurerie',
    boitier_sortie_principale: 'salle de contrôle du silo'
  };
  const ITEM_NAMES = {
    cle_archives: 'Clé des archives',
    fusible_30a: 'Fusible 30 A'
  };
  const api = { active: false, loaded: false, loading: false, z17: null, items: [] };
  let lib = null,
    container = null,
    bvh = null,
    hemi = null,
    hidden = null,
    savedFog = null,
    trigger = null,
    launchAt = 0,
    finished = false,
    prefetched = false;
  const feet = new THREE.Vector3(),
    doorBoxes = [],
    passages = [];
  let velY = 0,
    onGround = true,
    eyeY = EYE;

  /* ── préchargement discret du fichier (cache du navigateur) pendant qu’on joue les salles 1 à 6 ── */
  api.prefetch = () => {
    if (prefetched) return;
    prefetched = true;
    fetch(URL_GLB, { priority: 'low' }).catch(() => {});
  };

  /* ── écran de chargement (celui du jeu, réutilisé) ── */
  const ld = () => ({
    box: document.getElementById('game-loading'),
    title: document.querySelector('#game-loading h1'),
    small: document.querySelector('#game-loading small'),
    status: document.getElementById('game-load-status'),
    bar: document.getElementById('game-load-progress'),
    hint: document.querySelector('#game-loading .game-loading__hint')
  });
  function overlay(on, status, k) {
    const L = ld();
    if (!L.box) return;
    if (on) {
      L.small.textContent = 'LAST REFUGE · SECTEUR 07';
      L.title.textContent = 'Complexe Z-17';
      L.hint.textContent = 'Rétablissez le courant boîtier par boîtier pour rouvrir les portes du complexe.';
      L.box.hidden = false;
    } else L.box.hidden = true;
    if (status) L.status.textContent = status;
    if (Number.isFinite(k)) {
      L.bar.max = 1;
      L.bar.value = k;
    } else L.bar.removeAttribute('value');
  }
  const frame = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));

  /* ── interface du jeu branchée sur le gestionnaire d’interactions Z-17 ── */
  const BLOCK_RE = /barrée|Verrouillé|Pas d'alimentation|Il faut|Il manque|Code incorrect|fermé$/i;
  const ui = {
    message(title, text) {
      if (!api.active) return;
      if (text === 'Clic' || (!text && !title)) return;
      if (BLOCK_RE.test(text || '')) SND.play('locked');
      const long = (text || '').length > 60;
      say(text ? title + ' — ' + text : title, long ? 9000 : 3500);
    },
    askCode(label) {
      const e = [...api.z17.im.entries.values()].find((x) => x.label === label && x.unlock && x.unlock.code);
      if (!e) return Promise.resolve(null);
      const code = e.unlock.code;
      return askCode(label.toUpperCase(), code.length, code).then((ok) => (ok ? code : null));
    },
    onInventory(items) {
      api.items = items.slice();
      renderInv();
      setObjective(objectiveNow());
    }
  };
  api.invList = () => (api.loaded ? api.items.map((i) => ITEM_NAMES[i] || Z17Q.ITEMS[i] || prettify(i)) : []);
  const prettify = (s) => String(s).replace(/_Objet$/, '').replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());

  /* ── chargement du complexe ── */
  async function load() {
    overlay(true, 'Chargement du moteur du complexe…');
    lib = await window.loadZ17Lib();
    container = new THREE.Group();
    container.name = 'Complexe_Z17';
    container.position.copy(OFFSET);
    container.scale.setScalar(SCALE);
    scene.add(container);
    container.updateMatrixWorld(true);
    const draco = new lib.DRACOLoader().setDecoderPath(DRACO_PATH);
    overlay(true, 'Téléchargement de la carte du complexe…', 0);
    api.z17 = await lib.loadZ17({
      url: URL_GLB,
      scene: container,
      camera,
      renderer,
      ui,
      dracoLoader: draco,
      worldScale: SCALE,
      debug: false,
      perfTextures: !!perf.lowEnd,
      // distances du masquage divisées par 2 (carte ramenée à l’échelle 0,5)
      optimize: { lights: { point: 14, spot: 8 }, culling: { zoneDistance: 75, detailRadius: 0.225, detailDistance: 27.5 } },
      onProgress: (k) => overlay(true, 'Téléchargement de la carte du complexe…', k * 0.8)
    });
    draco.dispose();
    overlay(true, 'Préparation des collisions et des objets…', 0.85);
    await frame();
    stripInert();
    setupObjects();
    Z17Q.setup(api.z17.im, container);
    buildCollision();
    const t = container.getObjectByName('Declencheur_Arene');
    if (t) {
      const h = t.userData.half_extents || [4.2, 4.4, 2];
      trigger = new THREE.Box3().setFromCenterAndSize(
        t.getWorldPosition(new THREE.Vector3()),
        new THREE.Vector3(h[0] * 2 * SCALE, h[1] * 2 * SCALE, h[2] * 2 * SCALE)
      );
    }
    hemi = new THREE.HemisphereLight(0x8899aa, 0x221a14, 0.35);
    hemi.visible = false;
    container.add(hemi);
    api.z17.im.on('change', onChange);
    api.z17.im.on('launch', (e) => {
      launchAt = clock.elapsedTime + (e && e.seconds ? e.seconds : 60);
      SND.play('power');
    });
    api.loaded = true;
  }

  // objets cliquables : les déclencheurs du gestionnaire Z-17 reçoivent une infobulle dans le style du jeu ;
  // les nœuds « interactifs » purement décoratifs (projecteurs, caméras, écrans…) ne sont pas survolables
  // décor rendu inerte : ni survol, ni clic, et solide (les objets interactifs mobiles sont exclus des collisions)
  const INERT = /^Barriere_Beton_\d+$/;
  function stripInert() {
    const im = api.z17.im;
    container.traverse((o) => {
      if (INERT.test(o.name) && o.userData) delete o.userData.interactive;
    });
    im.entries.forEach((e, id) => {
      if (e.object && INERT.test(e.object.name)) im.entries.delete(id);
    });
    im.triggers.forEach((list, name) => {
      const keep = list.filter((t) => im.entries.has(t.id));
      if (keep.length) im.triggers.set(name, keep);
      else im.triggers.delete(name);
    });
  }
  function setupObjects() {
    const im = api.z17.im,
      triggerNames = new Set(im.triggers.keys());
    container.traverse((o) => {
      const u = o.userData;
      if (!u) return;
      if (Z17Q.handles(o.name)) {
        // objet du parcours de quêtes (07b-quetes-z17.js) : leviers, écrans, générateur…
        u.z17 = true;
        u.interactive = u.interactive || true;
        u.actionType = 'use';
        delete u.noPick;
        Object.defineProperty(u, 'hint', { configurable: true, get: () => Z17Q.hint(o.name) });
        return;
      }
      if (triggerNames.has(o.name)) {
        const list = im.triggers.get(o.name),
          e = im.entries.get(list[0].id),
          action = list[0].action;
        u.z17 = true;
        if (!u.interactive) u.interactive = true;
        u.actionType = e.type === 'pickup' ? 'pickup' : e.type === 'lock' && e.unlock && e.unlock.by === 'code' ? 'keypad' : 'use';
        Object.defineProperty(u, 'hint', { configurable: true, get: () => hintOf(e, action) });
      } else if (u.interactive === 'level_door') {
        u.z17Level = u.level || 'previous';
        Object.defineProperty(u, 'hint', { configurable: true, get: () => 'Retour au hangar sud (salle 6)' });
        u.actionType = 'use';
      } else if (u.interactive) u.noPick = true;
    });
  }
  function hintOf(e, action) {
    const L = e.label || e.id;
    if (action === 'remote') return 'Commande à distance : ' + L;
    if (action === 'select') return 'Afficher : ' + L;
    switch (e.type) {
      case 'door':
      case 'chest':
        return (e.state === 'open' ? 'Fermer : ' : 'Ouvrir : ') + L;
      case 'lock':
        return e.state === 'unlocked'
          ? L + ' (ouvert)'
          : e.unlock && e.unlock.by === 'code'
            ? 'Entrer le code : ' + L
            : 'Déverrouiller : ' + L;
      case 'lever':
        return (e.state === 'on' ? 'Couper : ' : 'Actionner : ') + L;
      case 'note':
        return 'Lire : ' + L;
      case 'pickup':
        return 'Prendre : ' + L;
      default:
        return 'Utiliser : ' + L;
    }
  }
  function onChange({ type, state }) {
    const s = {
      door: 'door',
      chest: 'locker',
      lock: 'unlock',
      lever: 'lever',
      drawer: 'latch',
      pickup: 'click',
      note: 'paper',
      button: 'click',
      key_switch: 'latch',
      cover: 'latch',
      rotary: 'key'
    }[type];
    if (s) SND.play(s);
    if (type === 'lever' && state === 'on') gameTimeout(() => SND.play('power'), 250);
    setObjective(objectiveNow());
  }

  /* ── collisions : géométrie fixe de la carte fusionnée dans un BVH (+ portes fermées gérées à part) ── */
  function buildCollision() {
    const im = api.z17.im,
      moving = new Set();
    im.entries.forEach((e) => {
      if (['door', 'drawer', 'pickup', 'curtain', 'cover'].includes(e.type) && e.object) moving.add(e.object);
      if (e.type === 'lock' && !e.keep && e.object) moving.add(e.object);
      if (e.lid) moving.add(e.lid);
    });
    container.traverse((o) => {
      if (o.userData && o.userData.interactive === 'level_door') moving.add(o);
      if (INERT.test(o.name)) moving.add(o); // barrières en béton : bloquées par leur boîte (flancs inclinés = on y grimperait)
    });
    const isMoving = (o) => {
      for (let p = o; p && p !== container; p = p.parent) if (moving.has(p)) return true;
      return false;
    };
    const doorCol = /(_Porte_Col|Porte_Entree_[GD]_Col|Zone09_Col_Porte)-colonly$/;
    container.updateMatrixWorld(true);
    const geos = [];
    // ouvertures des portes (volume fermé) : certains murs de collision du .glb sont une seule boîte qui bouche la baie
    const holes = [];
    im.entries.forEach((e) => {
      if (e.type !== 'door' || !e.object || !e.base) return;
      const o = e.object,
        q = o.quaternion.clone(),
        p = o.position.clone();
      o.quaternion.copy(e.base.quat);
      o.position.copy(e.base.pos);
      o.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(o);
      o.quaternion.copy(q);
      o.position.copy(p);
      o.updateMatrixWorld(true);
      if (!b.isEmpty()) {
        holes.push(b);
        // passage de la porte : quand elle est ouverte, la géométrie fixe restée dans l’encadrement est ignorée
        const p = b.clone(),
          thinX = b.max.x - b.min.x < b.max.z - b.min.z;
        if (thinX) {
          p.min.x -= 1.0;
          p.max.x += 1.0;
          p.min.z += 0.03;
          p.max.z -= 0.03;
        } else {
          p.min.z -= 1.0;
          p.max.z += 1.0;
          p.min.x += 0.03;
          p.max.x -= 0.03;
        }
        p.min.y += 0.05; // le sol reste solide (seuils surélevés inclus)
        passages.push({ e, p });
      }
    });
    const pushBox = (x0, x1, y0, y1, z0, z1) => {
      if (x1 - x0 < 1e-3 || y1 - y0 < 1e-3 || z1 - z0 < 1e-3) return;
      const box3 = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).toNonIndexed(),
        g = new THREE.BufferGeometry(); // positions seules : même format que les autres géométries fusionnées
      g.setAttribute('position', box3.attributes.position.clone());
      box3.dispose();
      g.translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
      geos.push(g);
    };
    // découpe une boîte de mur autour des baies qu’elle recouvre (morceaux pleins + linteaux)
    const carveWall = (wb) => {
      const hit = holes.filter(
        (h) => h.max.x > wb.min.x && h.min.x < wb.max.x && h.max.z > wb.min.z && h.min.z < wb.max.z && h.max.y > wb.min.y + 0.2 && h.min.y < wb.min.y + 0.5
      );
      if (!hit.length) return false;
      const alongX = wb.max.x - wb.min.x >= wb.max.z - wb.min.z,
        lo = alongX ? wb.min.x : wb.min.z,
        hi = alongX ? wb.max.x : wb.max.z,
        span = hit.map((h) => [Math.max(lo, (alongX ? h.min.x : h.min.z) - 0.02), Math.min(hi, (alongX ? h.max.x : h.max.z) + 0.02), h.max.y]).sort((a, b) => a[0] - b[0]);
      const piece = (a, b, y0, y1) =>
        alongX ? pushBox(a, b, y0, y1, wb.min.z, wb.max.z) : pushBox(wb.min.x, wb.max.x, y0, y1, a, b);
      let cur = lo;
      for (const [a, b, top] of span) {
        if (a > cur) piece(cur, a, wb.min.y, wb.max.y);
        if (top < wb.max.y) piece(a, b, top, wb.max.y);
        cur = Math.max(cur, b);
      }
      if (cur < hi) piece(cur, hi, wb.min.y, wb.max.y);
      return true;
    };
    container.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh) return;
      const m = Array.isArray(o.material) ? o.material[0] : o.material,
        col = !!(o.userData.collider || /-colonly$/.test(o.name) || (o.parent && /-colonly$/.test(o.parent.name)));
      // collisions propres aux portes (enfants de la porte ou nommées « …Porte_Col ») : gérées par doorBoxes, retirées du BVH
      if (col && (isMoving(o) || doorCol.test(o.name) || (o.parent && doorCol.test(o.parent.name)))) return;
      if (!col) {
        if (/Ciel/.test(m.name) || isMoving(o)) return;
        if (m.transparent && m.depthWrite === false) return; // faisceaux, halos, vapeur
      }
      if (col && (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) === 36) {
        if (carveWall(new THREE.Box3().setFromObject(o))) return; // boîte simple (12 triangles) qui bouchait une porte
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', o.geometry.attributes.position.clone());
      if (o.geometry.index) g.setIndex(o.geometry.index.clone());
      g.applyMatrix4(o.matrixWorld);
      geos.push(g.index ? g.toNonIndexed() : g);
    });
    const merged = lib.mergeGeometries(geos, false);
    geos.forEach((g) => g.dispose());
    bvh = new lib.MeshBVH(merged, { maxLeafTris: 10 });
    // portes : leur volume fermé bloque le passage tant qu’elles ne sont pas ouvertes
    im.entries.forEach((e) => {
      if (e.type !== 'door' || !e.object) return;
      const b = new THREE.Box3().setFromObject(e.object);
      if (!b.isEmpty()) doorBoxes.push({ e, b });
    });
    container.traverse((o) => {
      if (!INERT.test(o.name)) return;
      const b = new THREE.Box3().setFromObject(o);
      if (!b.isEmpty()) doorBoxes.push({ e: { state: 'closed' }, b });
    });
  }

  const seg = new THREE.Line3(),
    triPoint = new THREE.Vector3(),
    capPoint = new THREE.Vector3(),
    tmpBox = new THREE.Box3(),
    tmpV = new THREE.Vector3();
  // pousse la capsule hors de la géométrie ; renvoie le déplacement appliqué
  const _open = [];
  function collide(pos) {
    seg.start.set(pos.x, pos.y + RADIUS, pos.z);
    seg.end.set(pos.x, pos.y + HEIGHT - RADIUS, pos.z);
    tmpBox.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end);
    tmpBox.min.addScalar(-RADIUS);
    tmpBox.max.addScalar(RADIUS);
    _open.length = 0;
    for (const P of passages) if (P.e.state === 'open' && P.p.intersectsBox(tmpBox)) _open.push(P.p);
    bvh.shapecast({
      intersectsBounds: (box) => box.intersectsBox(tmpBox),
      intersectsTriangle: (tri) => {
        const d = tri.closestPointToSegment(seg, triPoint, capPoint);
        if (d < RADIUS) {
          if (_open.length && _open.some((p) => p.containsPoint(triPoint))) return; // contact dans une porte ouverte
          const depth = RADIUS - d,
            dir = capPoint.sub(triPoint).normalize();
          seg.start.addScaledVector(dir, depth);
          seg.end.addScaledVector(dir, depth);
        }
      }
    });
    // portes fermées : boîtes poussées à l’horizontale
    for (const { e, b } of doorBoxes) {
      if (e.state === 'open') continue;
      const y0 = seg.start.y - RADIUS;
      if (y0 > b.max.y - 0.1 || y0 + HEIGHT < b.min.y) continue;
      const x = seg.start.x,
        z = seg.start.z;
      if (x < b.min.x - RADIUS || x > b.max.x + RADIUS || z < b.min.z - RADIUS || z > b.max.z + RADIUS) continue;
      const px = Math.min(x - (b.min.x - RADIUS), b.max.x + RADIUS - x),
        pz = Math.min(z - (b.min.z - RADIUS), b.max.z + RADIUS - z);
      if (px < pz) {
        const s = x - (b.min.x - RADIUS) < b.max.x + RADIUS - x ? -px : px;
        seg.start.x += s;
        seg.end.x += s;
      } else {
        const s = z - (b.min.z - RADIUS) < b.max.z + RADIUS - z ? -pz : pz;
        seg.start.z += s;
        seg.end.z += s;
      }
    }
    return tmpV.set(seg.start.x - pos.x, seg.start.y - RADIUS - pos.y, seg.start.z - pos.z);
  }
  // déplacement d’un pas : glisse sur les murs, monte les marches, gravité
  const _try = new THREE.Vector3();
  api.walk = (dx, dz, dt) => {
    velY = onGround ? -1 : velY + GRAVITY * dt;
    velY = Math.max(velY, -30);
    const start = feet.clone();
    _try.set(feet.x + dx, feet.y + velY * dt, feet.z + dz);
    const push = collide(_try);
    _try.add(push);
    // marche : si l’avancée horizontale est fortement freinée, on réessaie en montant d’une marche
    const want = Math.hypot(dx, dz);
    if (want > 1e-4 && onGround && Math.hypot(_try.x - start.x, _try.z - start.z) < want * 0.5) {
      const up = start.clone().add(new THREE.Vector3(dx, STEP, dz));
      const p2 = collide(up);
      if (Math.hypot(p2.x, p2.z) < want * 0.25 && p2.y >= -1e-3) {
        up.add(p2);
        _try.copy(up);
      }
    }
    onGround = push.y > Math.abs(velY * dt) * 0.25 || (velY <= 0 && push.y > 1e-4);
    if (onGround) velY = 0;
    feet.copy(_try);
    // tombé hors de la carte : retour au point de départ
    if (feet.y < OFFSET.y - 40) placeAt(START);
    return Math.hypot(feet.x - start.x, feet.z - start.z);
  };
  api.feet = () => feet;
  // hauteur des yeux (lissée dans les escaliers)
  api.eyeY = (dip, dt) => {
    const target = feet.y + EYE - dip;
    eyeY += (target - eyeY) * Math.min(1, dt * 14);
    if (Math.abs(target - eyeY) > 1.2) eyeY = target;
    return eyeY;
  };
  // caméra 3e personne : distance libre avant un obstacle
  const _ray = new THREE.Ray();
  api.cameraFree = (from, to) => {
    const dir = tmpV.copy(to).sub(from),
      len = dir.length();
    if (!bvh || len < 1e-4) return 1;
    _ray.set(from, dir.normalize());
    const hit = bvh.raycastFirst(_ray, THREE.DoubleSide);
    return hit && hit.distance < len ? Math.max(0, (hit.distance - 0.2) / len) : 1;
  };

  function placeAt(name) {
    const p = api.z17.spawn(name);
    if (!p) return;
    feet.copy(p);
    feet.y += 0.05;
    velY = 0;
    onGround = true;
    eyeY = feet.y + EYE;
    rig.pos.set(feet.x, eyeY, feet.z);
    rig.yaw = api.z17.spawnYaw(name);
    rig.pitch = 0;
    rig.vy = rig.vp = 0;
  }

  /* ── ambiance : lumières du bunker masquées dans le complexe, brouillard et éclairage du complexe ── */
  function setWorld(inside) {
    if (inside) {
      const keep = new Set([flash, flashFill]);
      hidden = [];
      scene.traverse((o) => {
        if (!o.isLight || !o.visible || keep.has(o)) return;
        for (let p = o.parent; p; p = p.parent) if (p === container) return;
        hidden.push(o);
        o.visible = false;
      });
      savedFog = scene.fog;
      scene.fog = new THREE.FogExp2(0x0a0908, 0.009);
      hemi.visible = true;
      container.visible = true;
    } else {
      (hidden || []).forEach((o) => (o.visible = true));
      hidden = null;
      if (savedFog) scene.fog = savedFog;
      hemi.visible = false;
      container.visible = false;
    }
  }

  /* ── entrée depuis la salle 6 / sortie vers la salle 6 ── */
  api.enter = async () => {
    if (api.active || api.loading) return;
    api.loading = true;
    const wasModal = modalOpen;
    modalOpen = true;
    keysDown.clear();
    if (document.pointerLockElement) document.exitPointerLock();
    try {
      if (!api.loaded) await load();
      overlay(true, 'Préparation de l’éclairage et des matériaux…', 0.92);
      setWorld(true);
      placeAt(START);
      api.active = true;
      State.room = 7;
      await frame();
      await renderer.compileAsync(scene, camera); // shaders compilés avant d’entrer : pas de saccade
      overlay(true, 'Entrée dans le complexe…', 1);
      await frame();
      say('Complexe Z-17. Le courant est coupé partout : seules les cellules et le local électrique sont ouverts.', 8000);
      setObjective(objectiveNow());
    } catch (error) {
      console.error('Complexe Z-17 : chargement impossible', error);
      if (api.active) setWorld(false);
      api.active = false;
      rig.pos.set(0, 1.6, -99);
      say('Le complexe Z-17 n’a pas pu être chargé. Vérifiez la connexion puis réessayez.', 7000);
    } finally {
      overlay(false);
      modalOpen = wasModal && document.getElementById('menu').classList.contains('on');
      api.loading = false;
    }
  };
  api.leave = () => {
    if (!api.active) return;
    api.active = false;
    setWorld(false);
    rig.pos.set(0, 1.6, -99);
    rig.yaw = Math.PI;
    rig.pitch = 0;
    State.room = 6;
    say('Retour au hangar sud.', 3000);
    setObjective(objectiveNow());
  };

  /* ── clic / touche E sur un objet du complexe ── */
  api.use = (o) => {
    if (o.userData.z17Level) return api.leave();
    if (Z17Q.use(o)) return true;
    for (let p = o; p; p = p.parent) if (p.userData && p.userData.z17) return api.z17.useObject(p, 0);
    return false;
  };

  /* ── objectif courant ── */
  api.objective = () => {
    if (launchAt) {
      const s = Math.max(0, Math.ceil(launchAt - clock.elapsedTime));
      return 'OGIVE W-17 ARMÉE — lancement dans ' + s + ' s.';
    }
    const im = api.z17 && api.z17.im;
    if (!im) return 'Entrez dans le complexe Z-17.';
    const q = Z17Q.objective();
    if (q) return q;
    for (const [id] of Object.entries(BOX_PLACES)) {
      const e = im.entries.get(id);
      if (e && e.state !== 'on') return 'Rétablissez le courant : ' + e.label.replace(/^Boîtier — /, '') + ' — ' + BOX_PLACES[id] + '.';
    }
    const g = im.entries.get('porte_entree_g'),
      d = im.entries.get('porte_entree_d');
    if (!(g && g.state === 'open') && !(d && d.state === 'open')) return 'Le courant est rétabli : ouvrez la grande porte blindée de l’entrée.';
    return 'Franchissez la grande porte pour quitter le complexe Z-17.';
  };

  /* ── fin : grande porte franchie, ou ogive lancée ── */
  function finish(title, text) {
    if (finished) return;
    finished = true;
    State.doorExit = true;
    document.getElementById('endt').textContent = title;
    document.getElementById('endp').textContent = text;
    SND.play('success');
    gameTimeout(() => {
      document.getElementById('end').classList.add('on');
      modalOpen = true;
    }, 900);
  }
  let _objT = 0;
  api.musicMood = () => (finished ? 'victory' : launchAt ? 'z17alarm' : 'z17'); // musique du niveau 7 (09-son.js)
  api.update = (dt, t) => {
    if (!api.active || !api.z17) return;
    api.z17.update(dt);
    if (launchAt) {
      if (t - _objT > 0.5) {
        _objT = t;
        setObjective(objectiveNow());
      }
      if (t >= launchAt)
        finish('OGIVE LANCÉE', 'Le silo W-17 s’ouvre dans un grondement. Le complexe ne sera plus jamais une menace.');
    }
    if (trigger && !finished) {
      const im = api.z17.im,
        open = ['porte_entree_g', 'porte_entree_d'].some((id) => (im.entries.get(id) || {}).state === 'open');
      tmpV.set(feet.x, feet.y + 1, feet.z);
      if (open && trigger.containsPoint(tmpV)) finish(TEXTS.ui.endTitle, 'Vous franchissez la grande porte du complexe Z-17. La lumière du jour… enfin.');
    }
  };

  /* ── outil de développement : tout alimenter / tout déverrouiller ── */
  api.devUnlockAll = () => {
    if (!api.z17) return;
    const im = api.z17.im;
    Z17Q.devSolve();
    ['fusible_30a', 'cle_archives'].forEach((i) => im.inventory.add(i));
    im.entries.forEach((e, id) => {
      if (e.type === 'lever' && e.state !== 'on') im.toggleLever(e);
      if (e.type === 'lock' && e.state !== 'unlocked') im.unlock(id);
    });
    ui.onInventory([...im.inventory]);
  };
  api.devOpenExit = () => {
    if (!api.z17) return;
    api.devUnlockAll();
    ['porte_entree_g', 'porte_entree_d'].forEach((id) => api.z17.im.activate(id));
  };
  // diagnostic (tests et console) : structure de collision et fonction de collision
  api.debug = { get bvh() { return bvh; }, collide, get container() { return container; }, doorBoxes, passages };
  return api;
})();
