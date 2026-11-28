// =====================================================================================
//  Z-17 ARÈNE — transition depuis le complexe + chargement de la dernière zone
//
//  • watchArenaExit()  : surveille le volume « Declencheur_Arene » (devant la grande porte du hall).
//                         Quand la grande porte est OUVERTE et que le joueur entre dans le volume → onEnter().
//  • runTransition()   : écran noir + texte + barre de chargement (DOM), puis callback.
//  • loadArena()       : charge arene_finale.glb dans une scène NEUVE (indépendante), place le joueur dans
//                         l'armurerie, montre l'arme ACTUELLE du joueur sur le râtelier (hooks vers TON inventaire),
//                         gère le bouton de porte, et crée la horde de 75 zombies.
//
//  RIEN ici ne crée d'arme, ne tire, ni ne gère la vie du joueur : tout passe par les hooks
//  (à brancher sur les systèmes existants du projet — voir CLAUDE.md, section « Arène finale »).
// =====================================================================================
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { NoBlobTextures, shrinkTexture } from '../z17_scene.js';
import { ZombieHorde } from './z17_zombies.js';
import { optimizeScene } from '../z17_optim.js';

// ---------------------------------------------------------------- 1. surveillance de la sortie
/**
 * @param {object} o
 * @param {object} o.z17                 objet retourné par loadZ17()
 * @param {() => THREE.Vector3} o.getPlayerPosition   position des PIEDS du joueur (monde)
 * @param {() => void} o.onEnter         appelé une seule fois
 * @param {string[]} [o.doorIds]         portes qui doivent être ouvertes (par défaut la grande porte du hall)
 * @returns {{update(): void, box: THREE.Box3, stop(): void}}
 */
export function watchArenaExit({ z17, getPlayerPosition, onEnter, doorIds = ['porte_entree_g', 'porte_entree_d'] }) {
  const node = z17.root.getObjectByName('Declencheur_Arene');
  if (!node) { console.warn('[Z17 arène] Declencheur_Arene introuvable dans hall_principal.glb'); return { update() {}, stop() {}, box: new THREE.Box3() }; }
  node.updateWorldMatrix(true, false);
  const c = node.getWorldPosition(new THREE.Vector3()), h = node.userData.half_extents || [4, 4, 2];
  const box = new THREE.Box3(new THREE.Vector3(c.x - h[0], c.y - h[1] - 1, c.z - h[2]), new THREE.Vector3(c.x + h[0], c.y + h[1], c.z + h[2]));
  let done = false;
  const doorOpen = () => doorIds.some(id => z17.im.entries.get(id)?.state === 'open');
  return {
    box,
    update() {
      if (done) return;
      const p = getPlayerPosition(); if (!p || !box.containsPoint(p) || !doorOpen()) return;
      done = true; onEnter();
    },
    stop() { done = true; },
  };
}

// ---------------------------------------------------------------- 2. écran de transition
export function runTransition({ title = 'SORTIE DU COMPLEXE Z-17', subtitle = 'Zone de quarantaine extérieure — Camp militaire Delta', work }) {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;inset:0;z-index:9999;background:#000;opacity:0;transition:opacity .9s;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#e8d9b0;font:600 14px monospace;letter-spacing:.25em;pointer-events:all';
  el.innerHTML = `<div style="font-size:30px;letter-spacing:.35em;color:#f0c050;text-shadow:0 0 18px #a06010">${title}</div>
    <div style="margin-top:14px;opacity:.8">${subtitle}</div>
    <div style="margin-top:40px;width:340px;height:6px;background:#221a10;border:1px solid #6a5020"><div class="bar" style="height:100%;width:0;background:#e0a030;transition:width .2s"></div></div>
    <div class="st" style="margin-top:12px;font-size:11px;opacity:.6">CHARGEMENT…</div>`;
  document.body.appendChild(el);
  const bar = el.querySelector('.bar'), st = el.querySelector('.st');
  const progress = (k, text) => { bar.style.width = `${Math.round(k * 100)}%`; if (text) st.textContent = text; };
  return new Promise(res => requestAnimationFrame(() => { el.style.opacity = '1'; setTimeout(async () => {
    let out; try { out = await work(progress); } catch (e) { st.textContent = 'ERREUR : ' + e.message; console.error(e); throw e; }
    progress(1, 'PRÊT'); setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 950); }, 450); res(out);
  }, 950); }));
}

/** Libère la mémoire GPU de l'ancienne map (géométries, matériaux, textures). */
export function disposeObject(root) {
  const tex = new Set();
  root.traverse(o => {
    o.geometry?.dispose();
    for (const m of [].concat(o.material || [])) { for (const k in m) if (m[k]?.isTexture) tex.add(m[k]); m.dispose(); }
  });
  tex.forEach(t => t.dispose()); root.parent?.remove(root);
}

// ---------------------------------------------------------------- 3. chargement de l'arène
/**
 * @param {object} o
 * @param {string} o.url                        '/assets/arene_finale.glb'
 * @param {THREE.Scene} o.scene                 scène (neuve de préférence) qui recevra l'arène
 * @param {THREE.Camera} o.camera  @param {THREE.WebGLRenderer} o.renderer
 * @param {boolean} [o.perfTextures]
 * @param {function} [o.onProgress]
 * @param {object} o.player   hooks vers les systèmes EXISTANTS :
 *   getPosition()            -> THREE.Vector3 (pieds, monde)        [obligatoire]
 *   teleport(pos, yaw)       place le joueur (spawn armurerie)       [obligatoire]
 *   damage(amount, source)   inflige des dégâts via le système de vie existant  [obligatoire]
 *   isAlive()                -> bool
 * @param {object} o.weapon   hooks vers l'inventaire/armes EXISTANTS (aucune arme n'est créée ici) :
 *   getEquipped()            -> {id, object3D?} arme choisie au début de la partie
 *   showOnRack(anchor)       optionnel : afficher le modèle de l'arme sur le râtelier (anchor = Object3D)
 *   equip()                  ré-équipe cette même arme (munitions / stats conservées)
 *   getDamage(w)             -> dégâts d'UN tir de cette arme (lus dans les stats EXISTANTES). Sert à régler les PV des zombies.
 *                            (par défaut : w.damage ?? w.stats?.damage)
 * @param {object} [o.ui]     { message(titre, texte), onZombieKilled(z, stats), onArenaCleared(stats), onAlert(z) }
 * @param {string} [o.spawnName]  'Spawn_Armurerie_Arene' (venant du complexe) ou 'Spawn_Retour_Niveau_Suivant' (retour du niveau suivant)
 * @param {object} [o.state]      état sauvegardé par arena.getState() (retour dans l'arène : zombies morts restent morts, etc.)
 * @param {function} [o.onLevelDoor]  (kind) => …   kind = 'previous' (porte « Retour au complexe ») | 'next' (portail de sortie)
 * @param {object|false} [o.optimize] voir z17_optim.js
 */
export async function loadArena({ url, scene, camera, renderer, perfTextures = false, onProgress, player, weapon = {}, ui = {},
  spawnName = 'Spawn_Armurerie_Arene', state = null, onLevelDoor = null, optimize = {} }) {
  const loader = new GLTFLoader(); loader.register(p => new NoBlobTextures(p, renderer));
  const gltf = await loader.loadAsync(url, e => e.total && onProgress?.(e.loaded / e.total * .85));
  const root = gltf.scene; root.name = 'Arene_Finale'; scene.add(root);

  const colliders = [], spawns = {}, zspawns = [], levelDoors = [];
  root.traverse(o => {
    const u = o.userData || {};
    if (o.isLight) { o.castShadow = false; }
    if (u.collider) { o.visible = false; colliders.push(o); }
    if (u.spawn) spawns[o.name] = o;
    if (u.zombie_spawn) zspawns.push(o);
    if (u.interactive === 'level_door') levelDoors.push(o);
    if (o.isMesh && !u.interactive) { o.matrixAutoUpdate = false; }
  });
  root.updateMatrixWorld(true);
  root.traverse(o => { if (o.isMesh && o.material?.name?.startsWith('Ciel')) { o.material.fog = false; o.frustumCulled = false; } });
  if (perfTextures) { const done = new Set(); root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) { shrinkTexture(m.map, 512, done); shrinkTexture(m.emissiveMap, 512, done); if (m.normalMap) { m.normalMap = null; m.needsUpdate = true; } } }); }
  if (!scene.fog) scene.fog = new THREE.Fog(0xc89a5a, 60, 230);                    // brume dorée (photo de référence)
  onProgress?.(.9);

  // obstacles 2D pour l'IA (AABB monde des colliders, sol exclu)
  const obstacles = []; const b = new THREE.Box3();
  for (const c of colliders) { b.setFromObject(c, true); if (b.max.y < .6 || /Sol/.test(c.name)) continue;
    obstacles.push({ name: c.name, minX: b.min.x, minZ: b.min.z, maxX: b.max.x, maxZ: b.max.z }); }
  const fence = root.getObjectByName('Arene_Col_Sol'); const fb = fence ? new THREE.Box3().setFromObject(fence, true) : null;
  const bounds = fb ? { minX: fb.min.x + 4, minZ: fb.min.z + 4, maxX: fb.max.x - 4, maxZ: fb.max.z - 4 } : null;

  // joueur dans l'armurerie
  // convention : yaw = rotation.y de la caméra (0 = regard vers -Z), lu sur le nœud Spawn_*
  const sp = spawns[spawnName] || spawns['Spawn_Armurerie_Arene']; const spawnPos = sp ? sp.getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(0, 0, 80);
  player.teleport(spawnPos, sp?.userData.yaw ?? 0);

  // arme actuelle sur le râtelier — l'arme vient de l'inventaire existant, on ne fait que l'afficher / ré-équiper
  const anchor = root.getObjectByName('Point_Arme_Joueur'), rack = root.getObjectByName('Ratelier_Arme_Joueur');
  let weaponTaken = false;
  const eq = weapon.getEquipped?.();
  if (anchor && weapon.showOnRack) weapon.showOnRack(anchor, eq);
  const takeWeapon = () => { if (weaponTaken) return; weaponTaken = true; weapon.equip?.(eq); ui.message?.('Armurerie', 'Arme récupérée'); };

  // porte de l'arène + bouton
  const door = root.getObjectByName('Porte_Armurerie_Arene'), button = root.getObjectByName('Bouton_Porte_Arene');
  const doorBase = door?.position.clone(); const slide = new THREE.Vector3(...(door?.userData.slide || [6.4, 0, 0]));
  let doorT = 0, doorOpening = false;

  // horde
  const weaponDamage = Number(weapon.getDamage ? weapon.getDamage(eq) : (eq?.damage ?? eq?.stats?.damage)) || null;
  if (!weaponDamage) console.warn('[Z17 arène] dégâts de l\'arme inconnus → PV fixes de ZOMBIE_TYPES (brancher weapon.getDamage)');
  const horde = new ZombieHorde({
    scene, camera, obstacles, bounds, weaponDamage,
    spawns: zspawns.map(o => { const p = o.getWorldPosition(new THREE.Vector3()); return { x: p.x, z: p.z, type: o.userData.type, yaw: o.userData.yaw || 0 }; }),
    hooks: {
      getPlayerPosition: () => player.getPosition(),
      damagePlayer: (amount, z) => player.damage(amount, { source: 'zombie', type: z.type, zombieId: z.id }),
      isPlayerAlive: () => (player.isAlive ? player.isAlive() : true),
      onKill: z => ui.onZombieKilled?.(z, horde.stats),
      onAllDead: () => { unlockExit(); ui.onArenaCleared?.(horde.stats); },
      onAlert: z => ui.onAlert?.(z),
    },
  });
  // portail de sortie (niveau suivant) : verrouillé tant que la horde n'est pas éliminée
  const exitGate = root.getObjectByName('Portail_Sortie_Arene'), backDoor = root.getObjectByName('Porte_Retour_Complexe');
  let exitUnlocked = false;
  const gateLight = root.getObjectByName('Point_Portail_Sortie');
  function unlockExit() {
    if (exitUnlocked) return; exitUnlocked = true;
    if (gateLight) gateLight.color.setRGB(.15, 1, .3);
    ui.message?.('Portail de sortie', 'DÉVERROUILLÉ — zone nettoyée');
  }
  const opt = optimize === false ? null : optimizeScene(root, scene, camera, optimize);
  onProgress?.(1);

  const openDoor = () => {
    if (doorOpening) return; doorOpening = true;
    ui.message?.('Porte de l\'arène', 'OUVERTURE — préparez-vous'); horde.activate();
  };
  if (state) {                                                 // retour dans l'arène : on reprend où on en était
    weaponTaken = !!state.weaponTaken;
    (state.zombies || []).forEach((st, i) => { const z = horde.sim.zombies[i]; if (!z) return;
      z.maxHp = st.maxHp; z.hp = st.hp; z.x = st.x; z.z = st.z; z.yaw = st.yaw; z.aggro = !!st.aggro;
      if (st.dead) { z.state = 'dead'; z.deadT = 999; z.hp = 0; horde.sim.alive--; } z.dirty = true; horde.writeText(z); });
    if (state.doorOpen && door) { doorOpening = true; doorT = 1; door.position.copy(doorBase).add(slide); door.updateMatrixWorld(true);
      const c = colliders.find(c => /Porte_Armurerie_Arene_Col/.test(c.name)); if (c) { c.position.y -= 100; c.updateMatrixWorld(true); }
      horde.sim.obstacles = horde.sim.obstacles.filter(o => !/Porte_Armurerie_Arene_Col/.test(o.name || '')); horde.activate(); }
    if (state.exitUnlocked || horde.sim.alive <= 0) unlockExit();
  }
  const ray = new THREE.Raycaster();
  /** Clic / touche d'action. Retourne true si un élément de l'arène a été utilisé. */
  const useObject = obj => {
    for (let o = obj; o; o = o.parent) {
      if (o === button) { if (!weaponTaken && weapon.equip) { ui.message?.('Armurerie', 'Récupère ton arme sur le râtelier d\'abord'); return true; } openDoor(); return true; }
      if (o === rack) { takeWeapon(); return true; }
      if (o === backDoor) { onLevelDoor?.('previous'); return true; }
      if (o === exitGate) { if (!exitUnlocked) { ui.message?.('Portail de sortie', `Verrouillé — encore ${horde.stats.alive} créatures`); return true; } onLevelDoor?.('next'); return true; }
    }
    return false;
  };

  return {
    gltf, root, horde, colliders, obstacles, spawn: spawnPos, levelDoors, optim: opt,
    get exitUnlocked() { return exitUnlocked; },
    /** état à garder en mémoire quand on quitte l'arène (retour plus tard) */
    getState() {
      return { doorOpen: doorOpening, weaponTaken, exitUnlocked,
        zombies: horde.sim.zombies.map(z => ({ hp: z.hp, maxHp: z.maxHp, dead: z.state === 'dead', x: z.x, z: z.z, yaw: z.yaw, aggro: z.aggro })) };
    },
    /** tir : origin/direction monde — retourne le zombie touché ou null (le système d'armes existant décide des dégâts) */
    raycastZombies: (origin, direction, maxDist) => horde.raycast(origin, direction, maxDist),
    damageZombie: (z, amount, opts) => horde.damage(z, amount, opts),
    explosion: (point, radius, amount) => horde.damageRadius(point, radius, amount),
    click(ndc, maxDist = 8) {
      ray.setFromCamera(ndc, camera); ray.far = maxDist;
      const hit = ray.intersectObjects([button, rack, backDoor, exitGate].filter(Boolean), true)[0]; return hit ? useObject(hit.object) : false;
    },
    useObject, openDoor, takeWeapon,
    /** si le joueur change d'arme pendant l'arène : arena.setWeaponDamage(nouveauxDegats) */
    setWeaponDamage: d => horde.setWeaponDamage(d),
    update(dt) {
      if (doorOpening && door && doorT < 1) { doorT = Math.min(1, doorT + dt / 2.4); const k = doorT * doorT * (3 - 2 * doorT);
        door.position.copy(doorBase).addScaledVector(slide, k); door.updateMatrixWorld(true);
        if (doorT === 1) {                                                  // passage libre : collider joueur + obstacle IA retirés
          const c = colliders.find(c => /Porte_Armurerie_Arene_Col/.test(c.name)); if (c) { c.position.y -= 100; c.updateMatrixWorld(true); }
          horde.sim.obstacles = horde.sim.obstacles.filter(o => !/Porte_Armurerie_Arene_Col/.test(o.name || '')); } }
      horde.update(dt);
      opt?.update(dt);
    },
    dispose() { opt?.dispose(); horde.dispose(); disposeObject(root); },
  };
}

// ---------------------------------------------------------------- 4. tout-en-un
/**
 * Enchaîne : surveillance de la sortie → transition → déchargement du complexe → arène.
 * @param {object} o   mêmes champs que loadArena + { z17, hallScene, arenaUrl, onArenaReady(arena, scene) }
 *   Si tu passes `arenaScene`, l'arène y est chargée ; sinon une nouvelle THREE.Scene est créée et
 *   onArenaReady(arena, scene) te la donne pour que TA boucle de rendu change de scène.
 */
export function setupArenaTransition({ z17, arenaUrl = '/assets/arene_finale.glb', arenaScene = null, camera, renderer, player, weapon, ui, perfTextures, onArenaReady, unloadHall = true }) {
  const watcher = watchArenaExit({ z17, getPlayerPosition: () => player.getPosition(), onEnter: async () => {
    player.freeze?.(true);
    const arena = await runTransition({ work: async progress => {
      progress(.05, 'FERMETURE DU COMPLEXE…');
      if (unloadHall) { z17.root.traverse(o => { if (o.isLight) o.intensity = 0; }); disposeObject(z17.root); }
      const scene = arenaScene || new THREE.Scene();
      progress(.1, 'CHARGEMENT DE LA ZONE EXTÉRIEURE…');
      const a = await loadArena({ url: arenaUrl, scene, camera, renderer, player, weapon, ui, perfTextures, onProgress: k => progress(.1 + k * .85) });
      a.scene = scene; renderer.compile?.(scene, camera); return a;
    } });
    player.freeze?.(false);
    onArenaReady?.(arena, arena.scene);
  } });
  return watcher;
}
