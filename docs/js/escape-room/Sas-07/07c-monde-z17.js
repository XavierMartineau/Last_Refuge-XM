/* LAST REFUGE · XM — Escape room « Sas 07 » · Niveau de départ : monde Z-17 (lobby Gate 4 + bunker souterrain).
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers.

   Carte : docs/assets/z17/monde/z17_monde.glb (lobby en surface et bunker déjà raccordés, voir README-generateur.md).
   Parcours : le joueur part du portail du lobby, ouvre le porte-coffre (volant, pavé ou mécanisme), traverse le tunnel,
   passe la porte automatique du fond, descend l’escalier du bunker (45 m) jusqu’à la salle mère, puis suit le couloir
   principal : derrière la porte du fond, le déclencheur « Declencheur_Complexe » charge le complexe Z-17 (07-complexe-z17.js).
   Même interface que le complexe : HUD, personnage, survol / clic, messages, carnet, menu, dev mode.
   Déplacement : collisions 3D (three-mesh-bvh) avec gravité et marches ; les pièces mobiles (portes coulissantes,
   portes-coffres, portillons, barrière) ont leurs propres collisions qui suivent leur mouvement. */
'use strict';
const MONDE = (() => {
  const URL_GLB = new URL('../../../assets/z17/monde/z17_monde.glb', location.href).href,
    DRACO_PATH = 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/',
    EYE = 1.6,
    RADIUS = CONTROLS.walk.radius,
    HEIGHT = 1.75,
    STEP = 0.32, // hauteur de marche franchissable
    GRAVITY = -20,
    START = 'Spawn_Lobby',
    SECTEUR = 6; // numéro affiché dans le HUD (le complexe Z-17 est le secteur 7)
  // matériaux transparents ou décoratifs : jamais dans les collisions (comme la visionneuse d’origine)
  const NO_COLLIDE = /^(Glass|Ciel_Orage|Brume|Holo|Vitre|Givre|Scan_Faisceau|Trace|Huile|Flaque|Mot_|Sign|Danger|Light|LED|Etincelle|UV_|Lampe|Feu|Panneau|Screen|Cell_Numbers|Blood|Floor_Decal|Floor_Dash|Stencil|Zone09|Banner)/;
  // pièces mobiles : collisions propres, recalculées selon leur position
  const MOBILE = new Set(['auto_door', 'vault_door', 'door', 'gate_swing', 'boom_barrier']);
  const api = { active: false, loaded: false, loading: false, items: [] };
  let lib = null,
    container = null,
    bvh = null,
    doors = null,
    hemi = null,
    sky = [],
    suns = [],
    envMode = '',
    trigComplexe = null,
    trigBunker = null,
    inBunker = false,
    vaultOpen = false,
    leaving = false;
  const mobiles = []; // { mesh, bvh } : maillages des pièces mobiles
  const pool = { point: [], spot: [] };
  const fx = { beacons: [], gears: [], dishes: [], spinning: [], spin: [], fan: [], sparks: [], arm: [], idle: [], turret: [], beams: [], scanners: [], mist: [], lights: {}, mats: {} };
  const feet = new THREE.Vector3();
  let velY = 0,
    onGround = true,
    eyeY = EYE;

  /* ── écran de chargement (celui du jeu, réutilisé) ── */
  function overlay(on, status, k) {
    const box = document.getElementById('game-loading');
    if (!box) return;
    if (on) {
      document.querySelector('#game-loading small').textContent = 'LAST REFUGE · SECTEUR Z-17';
      document.querySelector('#game-loading h1').textContent = 'Gate 4';
      document.querySelector('#game-loading .game-loading__hint').textContent =
        'Ouvrez le porte-coffre de la Gate 4, puis descendez dans le bunker.';
      box.hidden = false;
    } else box.hidden = true;
    const bar = document.getElementById('game-load-progress');
    if (status) document.getElementById('game-load-status').textContent = status;
    if (Number.isFinite(k)) {
      bar.max = 1;
      bar.value = k;
    } else bar.removeAttribute('value');
  }
  const frame = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
  const label = (o) => o.name.replace(/_/g, ' ');
  const inside = (o, n) => {
    for (let p = o; p; p = p.parent) if (p === n) return true;
    return false;
  };

  /* ── chargement ── */
  async function load() {
    overlay(true, 'Chargement du moteur 3D…');
    lib = await window.loadZ17Lib();
    container = new THREE.Group();
    container.name = 'Monde_Z17';
    scene.add(container);
    const loader = new lib.GLTFLoader(),
      draco = new lib.DRACOLoader().setDecoderPath(DRACO_PATH);
    loader.setDRACOLoader(draco);
    const gltf = await new Promise((res, rej) =>
      loader.load(URL_GLB, res, (e) => e.total && overlay(true, 'Téléchargement de la Gate 4 et du bunker…', (e.loaded / e.total) * 0.8), rej)
    );
    draco.dispose();
    overlay(true, 'Préparation des collisions et des objets…', 0.85);
    await frame();
    container.add(gltf.scene);
    container.updateMatrixWorld(true);
    const env = typeof charEnv === 'function' ? charEnv() : null;
    container.traverse((o) => {
      const u = o.userData || {};
      if (o.isMesh && o.material) {
        for (const m of [].concat(o.material)) {
          fx.mats[m.name] = m;
          if (env && m.isMeshStandardMaterial && !m.envMap) {
            m.envMap = env; // reflets doux (comme l’environnement de la visionneuse d’origine)
            m.envMapIntensity = 0.14;
          }
        }
        if (o.material.name === 'Ciel_Orage') {
          o.material.fog = false;
          o.material.depthWrite = false;
          o.renderOrder = -10;
          o.frustumCulled = false;
          sky.push(o);
        }
      }
      if (o.isLight) {
        o.decay = 2;
        o.castShadow = false;
        fx.lights[o.name] = o;
        if (o.isPointLight) pool.point.push(o);
        if (o.isSpotLight) pool.spot.push(o);
        if (o.isDirectionalLight) suns.push(o);
      }
      if (u.collider) o.visible = false;
      if (u.interactive === 'beacon') fx.beacons.push(o);
      if (u.animated === 'gear') fx.gears.push(o);
      if (u.animated === 'bolt') u.p0 = o.position.clone();
      if (u.interactive === 'dish') {
        u.phase = Math.random() * 6;
        fx.dishes.push(o);
      }
      if (u.animated === 'holo_spin') fx.spin.push(o);
      if (u.animated === 'fan') fx.fan.push(o);
      if (u.animated === 'sparks') fx.sparks.push(o);
      if (u.animated === 'robot_arm') fx.arm.push(o);
      if (u.animated === 'robot_idle') {
        u.p0 = o.position.clone();
        fx.idle.push(o);
      }
      if (u.animated === 'turret') fx.turret.push(o);
      if (u.animated === 'scan_beam') {
        u.p0 = o.position.clone();
        fx.beams.push(o);
      }
      if (u.interactive === 'scanner') fx.scanners.push(o);
      if (u.animated === 'mist') {
        u.p0 = o.position.clone();
        fx.mist.push(o);
      }
    });
    setupObjects();
    buildCollision();
    doors = new lib.AutoDoors(container);
    doors.onChange = (d, open) => SND.play(open ? 'latch' : 'lockerdoor');
    trigComplexe = trigger('Declencheur_Complexe');
    trigBunker = trigger('Declencheur_Bunker');
    hemi = new THREE.HemisphereLight(0x8a96ab, 0x1a1612, 0.38);
    container.add(hemi);
    api.loaded = true;
  }
  // déclencheur = boîte orientée (repère du nœud), demi-tailles dans extras.half / half_extents
  function trigger(name) {
    const n = container.getObjectByName(name);
    if (!n) return null;
    const h = n.userData.half || n.userData.half_extents || [1, 1, 1];
    n.updateWorldMatrix(true, false);
    return { inv: n.matrixWorld.clone().invert(), h };
  }
  const _tp = new THREE.Vector3();
  function inTrigger(t, p) {
    if (!t) return false;
    _tp.copy(p).applyMatrix4(t.inv);
    return Math.abs(_tp.x) <= t.h[0] && Math.abs(_tp.y) <= t.h[1] + 0.5 && Math.abs(_tp.z) <= t.h[2];
  }

  /* ── objets cliquables (infobulle et action dans le style du jeu) ── */
  const ACT = {
    vault_door: (o) => vault(o),
    vault_wheel: (o) => vault(doorOf(o)),
    vault_mechanism: () => vault(container.getObjectByName('Vault_Gate4_Porte')),
    keypad: (o) => vault(container.getObjectByName(o.userData.door)),
    boom_barrier: (o) => {
      const u = o.userData;
      u.open = !u.open;
      const a = o.rotation.z;
      tween(1.2, (k) => (o.rotation.z = a + ((u.open ? u.open_angle : 0) - a) * k));
      SND.play('lever');
      say('Barrière Gate 4 ' + (u.open ? 'levée.' : 'baissée.'), 2200);
    },
    door: (o) => swing(o, o.userData.swing),
    gate_swing: (o) => swing(o, -o.userData.swing),
    vault: () => say('Porte du coffre intérieur : derrière, le sas et la décontamination du bunker.', 4000)
  };
  const HINT = {
    vault_door: (o) => (o.userData.open ? 'Refermer : ' : 'Ouvrir : ') + label(o),
    vault_wheel: (o) => 'Tourner le volant',
    vault_mechanism: () => 'Actionner le mécanisme du coffre',
    keypad: () => 'Utiliser le pavé du coffre',
    boom_barrier: (o) => (o.userData.open ? 'Baisser la barrière' : 'Lever la barrière'),
    door: (o) => (o.userData.open ? 'Fermer : ' : 'Ouvrir : ') + label(o),
    gate_swing: (o) => (o.userData.open ? 'Fermer : ' : 'Ouvrir : ') + label(o),
    vault: () => 'Examiner la porte ronde'
  };
  const doorOf = (o) => {
    let d = o;
    while (d && d.userData.interactive !== 'vault_door') d = d.parent;
    return d || container.getObjectByName(o.name.replace(/_Volant$/, '_Porte'));
  };
  function setupObjects() {
    container.traverse((o) => {
      const u = o.userData;
      if (!u || !u.interactive) return;
      if (ACT[u.interactive]) {
        u.monde = true;
        u.actionType = 'use';
        const kind = u.interactive;
        u.interactive = true; // l’infobulle et le cadre de sélection du jeu reconnaissent l’objet
        u.kind = kind;
        Object.defineProperty(u, 'hint', { configurable: true, get: () => HINT[kind](o) });
      } else u.noPick = true; // décor animé (gyrophares, paraboles, portes automatiques…) : pas survolable
    });
  }
  function swing(o, angle) {
    const u = o.userData;
    if (u.busy) return;
    u.busy = true;
    u.open = !u.open;
    const base = u._r0 ?? (u._r0 = o.rotation.y),
      a = o.rotation.y,
      b = base + (u.open ? angle : 0);
    SND.play('door');
    tween(1.2, (k) => (o.rotation.y = a + (b - a) * k)).then(() => (u.busy = false));
  }
  // porte-coffre : volant qui tourne, verrous qui se rétractent, puis le battant pivote
  function vault(door) {
    if (!door) return;
    const u = door.userData;
    if (u.busy) return;
    u.busy = true;
    fx.spinning = fx.gears.slice();
    if (u.open) {
      say(label(door) + ' : fermeture…', 2500);
      SND.play('door');
      const a = door.rotation.y;
      tween(2.6, (k) => (door.rotation.y = a * (1 - k))).then(() => {
        const bolts = [];
        door.traverse((b) => b.userData.animated === 'bolt' && bolts.push(b));
        bolts.forEach((b) => {
          const p = b.position.clone();
          tween(0.8, (k) => b.position.lerpVectors(p, b.userData.p0, k));
        });
        fx.spinning = [];
        u.open = false;
        u.busy = false;
        if (door.name === 'Vault_Gate4_Porte') vaultOpen = false;
        setObjective(objectiveNow());
      });
      return;
    }
    say(label(door) + ' : déverrouillage…', 2500);
    SND.play('unlock');
    const wheel = u.wheel && container.getObjectByName(u.wheel);
    const go = () => {
      SND.play('door');
      const a = door.rotation.y,
        b = u.swing || -1.6;
      tween(3.2, (k) => (door.rotation.y = a + (b - a) * k)).then(() => {
        u.open = true;
        u.busy = false;
        fx.spinning = [];
        if (door.name === 'Vault_Gate4_Porte') {
          vaultOpen = true;
          say('Le porte-coffre est ouvert. Traversez le tunnel : la porte automatique du fond s’ouvre à votre approche.', 6000);
        } else say(label(door) + ' : ouvert.', 2500);
        setObjective(objectiveNow());
      });
    };
    const retract = () => {
      const bolts = [];
      door.traverse((b) => b.userData.animated === 'bolt' && bolts.push(b));
      if (!bolts.length) return go();
      SND.play('clank');
      bolts.forEach((b, i) => {
        const d = b.userData.dir || [0, 0, 0],
          c = b.userData.course || 0,
          p = b.position.clone(),
          to = b.userData.p0.clone().add(new THREE.Vector3(-d[0] * c, -d[1] * c, 0));
        tween(1.1, (k) => b.position.lerpVectors(p, to, k)).then(() => i === 0 && gameTimeout(go, 150));
      });
    };
    if (wheel) {
      const z = wheel.rotation.z;
      tween(2.4, (k) => (wheel.rotation.z = z + Math.PI * 4 * k)).then(retract);
    } else retract();
  }

  /* ── collisions : décor fixe fusionné dans un BVH ; pièces mobiles testées une par une dans leur repère ── */
  const isMobile = (o) => {
    for (let p = o; p && p !== container; p = p.parent) if (p.userData && (MOBILE.has(p.userData.kind || p.userData.interactive) || p.userData.leaf)) return true;
    return false;
  };
  function worldPositions(m) {
    const a = m.geometry.attributes.position,
      out = new Float32Array(a.count * 3),
      v = new THREE.Vector3();
    for (let i = 0; i < a.count; i++) {
      v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld);
      out[i * 3] = v.x;
      out[i * 3 + 1] = v.y;
      out[i * 3 + 2] = v.z;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(out, 3));
    if (m.geometry.index) g.setIndex(m.geometry.index.clone());
    return g.index ? g.toNonIndexed() : g;
  }
  function buildCollision() {
    container.updateMatrixWorld(true);
    const geos = [];
    container.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh || !o.geometry) return;
      let hidden = false,
        dedicated = false;
      for (let p = o; p && p !== container; p = p.parent) {
        if (p.userData && p.userData.collider) {
          if (/^Bunker_Collisions/.test(p.name)) dedicated = true;
          else hidden = true;
        }
        if (!p.visible && !(p.userData && p.userData.collider)) hidden = true;
      }
      if (hidden && !dedicated) return; // collisions du lobby : le décor visible suffit
      if (!dedicated) {
        const m = Array.isArray(o.material) ? o.material[0] : o.material;
        if (NO_COLLIDE.test(m.name || '')) return;
        if (m.transparent && m.opacity < 0.6) return;
      }
      if (isMobile(o)) {
        mobiles.push({ mesh: o, bvh: new lib.MeshBVH(o.geometry) });
        return;
      }
      geos.push(worldPositions(o));
    });
    const merged = lib.mergeGeometries(geos, false);
    geos.forEach((g) => g.dispose());
    bvh = new lib.MeshBVH(merged, { maxLeafTris: 10 });
  }
  const seg = new THREE.Line3(),
    lseg = new THREE.Line3(),
    triPoint = new THREE.Vector3(),
    capPoint = new THREE.Vector3(),
    tmpBox = new THREE.Box3(),
    lbox = new THREE.Box3(),
    tmpV = new THREE.Vector3(),
    inv = new THREE.Matrix4(),
    sph = new THREE.Sphere();
  function collide(pos) {
    seg.start.set(pos.x, pos.y + RADIUS, pos.z);
    seg.end.set(pos.x, pos.y + HEIGHT - RADIUS, pos.z);
    tmpBox.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end);
    tmpBox.min.addScalar(-RADIUS);
    tmpBox.max.addScalar(RADIUS);
    bvh.shapecast({
      intersectsBounds: (box) => box.intersectsBox(tmpBox),
      intersectsTriangle: (tri) => {
        const d = tri.closestPointToSegment(seg, triPoint, capPoint);
        if (d < RADIUS) {
          const dir = capPoint.sub(triPoint).normalize();
          seg.start.addScaledVector(dir, RADIUS - d);
          seg.end.addScaledVector(dir, RADIUS - d);
        }
      }
    });
    // pièces mobiles : la capsule est ramenée dans le repère du maillage
    for (const M of mobiles) {
      const m = M.mesh;
      if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
      sph.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
      if (!sph.intersectsBox(tmpBox)) continue;
      const s = m.matrixWorld.getMaxScaleOnAxis(),
        r = RADIUS / s;
      inv.copy(m.matrixWorld).invert();
      lseg.start.copy(seg.start).applyMatrix4(inv);
      lseg.end.copy(seg.end).applyMatrix4(inv);
      lbox.makeEmpty().expandByPoint(lseg.start).expandByPoint(lseg.end);
      lbox.min.addScalar(-r);
      lbox.max.addScalar(r);
      let hit = false;
      M.bvh.shapecast({
        intersectsBounds: (box) => box.intersectsBox(lbox),
        intersectsTriangle: (tri) => {
          const d = tri.closestPointToSegment(lseg, triPoint, capPoint);
          if (d < r) {
            const dir = capPoint.sub(triPoint).normalize();
            lseg.start.addScaledVector(dir, r - d);
            lseg.end.addScaledVector(dir, r - d);
            hit = true;
          }
        }
      });
      if (hit) {
        seg.start.copy(lseg.start).applyMatrix4(m.matrixWorld);
        seg.end.copy(lseg.end).applyMatrix4(m.matrixWorld);
      }
    }
    return tmpV.set(seg.start.x - pos.x, seg.start.y - RADIUS - pos.y, seg.start.z - pos.z);
  }
  const _try = new THREE.Vector3();
  api.walk = (dx, dz, dt) => {
    if (!bvh) return 0;
    velY = onGround ? -1 : velY + GRAVITY * dt;
    velY = Math.max(velY, -30);
    const start = feet.clone();
    _try.set(feet.x + dx, feet.y + velY * dt, feet.z + dz);
    const push = collide(_try);
    _try.add(push);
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
    if (feet.y < -80) placeAt(inBunker ? 'Spawn_Depuis_Lobby' : START); // tombé hors de la carte
    return Math.hypot(feet.x - start.x, feet.z - start.z);
  };
  api.feet = () => feet;
  api.eyeY = (dip, dt) => {
    const target = feet.y + EYE - dip;
    eyeY += (target - eyeY) * Math.min(1, dt * 14);
    if (Math.abs(target - eyeY) > 1.2) eyeY = target;
    return eyeY;
  };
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
    const s = container.getObjectByName(name);
    if (!s) return;
    s.getWorldPosition(feet);
    feet.y += 0.05;
    velY = 0;
    onGround = true;
    eyeY = feet.y + EYE;
    rig.pos.set(feet.x, eyeY, feet.z);
    const e = new THREE.Euler().setFromQuaternion(s.getWorldQuaternion(new THREE.Quaternion()), 'YXZ');
    rig.yaw = (s.userData.yaw || 0) + e.y;
    rig.pitch = 0;
    rig.vy = rig.vp = 0;
  }

  /* ── ambiance : surface (ciel d’orage) ou souterrain ── */
  const ENV = {
    out: { bg: 0x0c1018, fog: 0x1a2230, d: 0.012, hemi: 0.38 },
    under: { bg: 0x07090b, fog: 0x0b1016, d: 0.02, hemi: 0.32 }
  };
  function setEnv(force) {
    const c = camera.position,
      under = (c.z < -15.5 && c.y < 9) || c.y < -1,
      m = under ? 'under' : 'out';
    if (m === envMode && !force) return;
    envMode = m;
    const E = ENV[m];
    scene.background = new THREE.Color(E.bg);
    scene.fog = new THREE.FogExp2(E.fog, E.d);
    hemi.intensity = E.hemi;
    sky.forEach((o) => (o.visible = !under));
    suns.forEach((l) => (l.visible = !under));
  }
  function setWorld() {
    const keep = new Set([flash, flashFill]);
    scene.traverse((o) => {
      if (!o.isLight || keep.has(o) || inside(o, container)) return;
      o.visible = false; // seules les lumières du niveau et la lampe éclairent
    });
    container.visible = true;
    setEnv(true);
  }
  // au plus 8 lampes ponctuelles et 6 projecteurs allumés : les plus proches du joueur
  const POOL_MAX = { point: 8, spot: 6 },
    _lp = new THREE.Vector3();
  function updatePool() {
    for (const k of ['point', 'spot']) {
      const L = pool[k];
      if (L.length <= POOL_MAX[k]) continue;
      L.forEach((l) => {
        l.getWorldPosition(_lp);
        l.userData._s = _lp.distanceTo(camera.position) - (l.distance || 20) * 0.6;
      });
      L.slice()
        .sort((a, b) => a.userData._s - b.userData._s)
        .forEach((l, i) => (l.visible = i < POOL_MAX[k]));
    }
  }

  /* ── entrée dans le niveau (au lancement du jeu) ── */
  api.enter = async () => {
    if (api.active || api.loading) return;
    api.loading = true;
    const wasModal = modalOpen;
    modalOpen = true;
    keysDown.clear();
    try {
      if (!api.loaded) await load();
      overlay(true, 'Préparation de l’éclairage et des matériaux…', 0.92);
      setWorld();
      placeAt(START);
      api.active = true;
      State.room = SECTEUR;
      updatePool();
      await frame();
      await renderer.compileAsync(scene, camera);
      overlay(true, 'Arrivée à la Gate 4…', 1);
      await frame();
      say('Gate 4 · Z-17. Un orage gronde au-dessus de l’aérodrome. Le porte-coffre au fond mène au bunker souterrain.', 8000);
      setObjective(objectiveNow());
    } catch (error) {
      console.error('Gate 4 : chargement impossible', error);
      api.active = false;
      throw error;
    } finally {
      overlay(false);
      modalOpen = wasModal && document.getElementById('menu').classList.contains('on');
      api.loading = false;
    }
  };
  // fond du bunker : on quitte ce niveau (mémoire libérée) et on charge le complexe Z-17
  api.toComplex = async () => {
    if (leaving || !api.active) return;
    leaving = true;
    say('La porte du fond s’ouvre sur le complexe Z-17…', 4000);
    api.active = false;
    scene.remove(container);
    container.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      for (const m of [].concat(o.material || []))
        for (const v of Object.values(m)) if (v && v.isTexture && v !== m.envMap) v.dispose();
      for (const m of [].concat(o.material || [])) m.dispose && m.dispose();
    });
    bvh = null;
    mobiles.length = 0;
    try {
      await Z17W.enter();
    } catch (error) {
      window.reportGameCrash && window.reportGameCrash(error, 'Chargement du complexe Z-17');
      say('Le complexe Z-17 n’a pas pu être chargé. Rechargez la page pour réessayer.', 9000);
    }
  };
  api.toStart = () => api.active && placeAt(START); // dev mode
  api.devOpen = () => {
    const v = container && container.getObjectByName('Vault_Gate4_Porte');
    if (v && !v.userData.open && !v.userData.busy) vault(v);
  };

  /* ── clic / touche E ── */
  api.use = (o) => {
    for (let p = o; p; p = p.parent)
      if (p.userData && p.userData.monde) {
        ACT[p.userData.kind](p);
        return true;
      }
    return false;
  };

  /* ── objectif courant ── */
  api.objective = () => {
    if (!api.loaded) return 'Rejoignez la Gate 4.';
    if (inBunker)
      return 'Bunker Z-17 : descendez l’escalier jusqu’à la salle mère, puis suivez le couloir principal jusqu’à la porte du fond (vers le complexe Z-17).';
    if (!vaultOpen) return 'Gate 4 : ouvrez le porte-coffre au fond du lobby (volant, pavé numérique ou mécanisme).';
    return 'Traversez le tunnel du coffre : la porte automatique du fond mène au bunker.';
  };
  api.invList = () => [];
  api.musicMood = () => 'z17';

  /* ── à chaque image ── */
  let poolT = 0,
    zoneT = 0;
  const _fp = new THREE.Vector3();
  api.update = (dt, t) => {
    if (!api.active) return;
    doors.update(dt, [feet]);
    for (const d of doors.doors) if (d.k > 0 || d._kWas) { d._kWas = d.k > 0; d.group.updateMatrixWorld(true); } // battants à jour pour les collisions
    if ((poolT -= dt) <= 0) {
      poolT = 0.25;
      updatePool();
      setEnv(false);
    }
    // entrée dans le bunker (passage de la porte du fond du tunnel ou descente sous la surface)
    if ((zoneT -= dt) <= 0) {
      zoneT = 0.2;
      _fp.set(feet.x, feet.y + 1, feet.z);
      if (!inBunker && (inTrigger(trigBunker, _fp) || feet.y < -2)) {
        inBunker = true;
        say('Bunker Z-17. Un escalier de 250 marches descend jusqu’à la salle mère.', 6000);
        setObjective(objectiveNow());
      }
      if (inTrigger(trigComplexe, _fp)) api.toComplex();
    }
    // animations d’ambiance (comme la visionneuse d’origine)
    fx.beacons.forEach((b) => (b.rotation.y = t * 4));
    fx.spinning.forEach((g, i) => (g.rotation.z += dt * (i % 2 ? -1.6 : 1.0) * (g.userData.teeth ? 24 / g.userData.teeth : 1)));
    fx.dishes.forEach((d) => (d.rotation.y = Math.sin(t * 0.15 + d.userData.phase) * 0.04));
    fx.spin.forEach((o) => (o.rotation.y += dt * (o.userData.speed || 0.2)));
    fx.fan.forEach((o) => o.rotateOnAxis(tmpV.set(...o.userData.axis), dt * (o.userData.speed || 3)));
    const fl = Math.random();
    fx.sparks.forEach((o) => (o.visible = fl > 0.45));
    if (fx.lights.Point_Etincelles) fx.lights.Point_Etincelles.intensity = fl > 0.45 ? 5 + fl * 6 : 0.5;
    fx.arm.forEach((o) => (o.rotation.y = Math.sin(t * 0.6) * 0.7));
    fx.idle.forEach((o) => {
      o.position.y = o.userData.p0.y + Math.sin(t * 2.2) * 0.012;
      o.rotation.y = Math.sin(t * 0.25) * 0.5;
    });
    fx.turret.forEach((o) => (o.rotation.y = Math.sin(t * 0.45) * 0.8));
    fx.mist.forEach((o) => {
      o.position.y = o.userData.p0.y + Math.sin(t * 0.6) * 0.12;
      const k = 1 + 0.05 * Math.sin(t * 0.9);
      o.scale.set(k, 1, k);
    });
    fx.beams.forEach((o) => (o.position.y = o.userData.p0.y + Math.sin(t * 2.4) * 1.05));
    fx.scanners.forEach((o) => {
      const u = o.userData;
      if (!u.c) {
        u.c = o.getWorldPosition(new THREE.Vector3());
        u.ax = new THREE.Vector3(...u.axis).applyQuaternion(o.parent.getWorldQuaternion(new THREE.Quaternion())).normalize();
      }
      const dx = feet.x - u.c.x,
        dz = feet.z - u.c.z,
        s = dx * u.ax.x + dz * u.ax.z,
        lat = Math.hypot(dx - s * u.ax.x, dz - s * u.ax.z),
        inPortique = Math.abs(s) < 0.45 && lat < u.width / 2 + 0.1 && Math.abs(feet.y - (u.c.y - 1.25)) < 1;
      if (inPortique && !u.hot) {
        u.hot = 2.2;
        SND.play('success');
        say('Portique scanner : scan OK — accès autorisé.', 2600);
      }
      if (u.hot > 0) {
        u.hot -= dt;
        const g = u.hot > 0;
        ['Scan_Lampe', 'Scan_Faisceau'].forEach((n) => {
          const m = fx.mats[n];
          if (!m) return;
          m.emissive.setRGB(g ? 0.15 : 1, g ? 1 : 0.15, g ? 0.3 : 0.08);
          if (n === 'Scan_Faisceau') m.color.setRGB(g ? 0.2 : 1, g ? 1 : 0.2, g ? 0.35 : 0.1);
        });
        if (!g) u.hot = 0;
      }
    });
    const M = fx.mats;
    if (M.Givre_Capsule) M.Givre_Capsule.emissiveIntensity = 0.5 + 0.15 * Math.sin(t * 1.3);
    if (M.Holo_Cyan) M.Holo_Cyan.emissiveIntensity = 1.6 + 0.4 * Math.sin(t * 3);
    if (M.Holo_Voile) M.Holo_Voile.emissiveIntensity = 0.45 + 0.2 * Math.sin(t * 2.1);
    if (M.Holo_Carte) M.Holo_Carte.emissiveIntensity = 1.4 + 0.25 * Math.sin(t * 1.7);
    if (M.UV_Bleu) M.UV_Bleu.emissiveIntensity = 2.2 + 0.4 * Math.sin(t * 9) * Math.sin(t * 2.3);
  };
  // diagnostic (tests et console)
  api.debug = { collide, get bvh() { return bvh; }, get container() { return container; }, mobiles, get doors() { return doors; }, placeAt };
  return api;
})();
// niveau courant : la Gate 4 et son bunker, puis le complexe Z-17
const LVL = () => (MONDE.active || MONDE.loading ? MONDE : Z17W);
