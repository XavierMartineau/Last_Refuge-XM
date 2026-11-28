// =====================================================================================
//  Z-17 — gestion des niveaux : complexe  ⇄  arène  (+ niveau précédent / suivant du jeu)
//
//  Chaque map a une porte d'ENTRÉE (retour au niveau précédent) et une SORTIE (niveau suivant) :
//
//   COMPLEXE (hall_principal.glb)
//     • Porte_Niveau_Precedent  (cage d'accès derrière le poste de commande central en demi-cercle) → hooks.onPreviousLevel()
//     • Grande porte + Declencheur_Arene (sortie)                                         → ARÈNE (Spawn_Armurerie_Arene)
//     • arrivée depuis l'arène : Spawn_Retour_Arene ; depuis le niveau précédent : Spawn_Depuis_Niveau_Precedent
//   ARÈNE (arene_finale.glb)
//     • Porte_Retour_Complexe   (mur sud de l'armurerie)                                  → COMPLEXE (Spawn_Retour_Arene)
//     • Portail_Sortie_Arene    (mur nord, verrouillé tant qu'il reste des créatures)    → hooks.onNextLevel()
//     • arrivée depuis le complexe : Spawn_Armurerie_Arene ; retour du niveau suivant : Spawn_Retour_Niveau_Suivant
//
//  Une seule map est en mémoire à la fois (PC peu puissants). L'état de chaque map est sauvegardé quand on la quitte
//  (portes, codes, inventaire du complexe ; zombies morts / PV / portes de l'arène) et restauré au retour.
// =====================================================================================
import * as THREE from 'three';
import { loadZ17 } from './z17_scene.js';
import { loadArena, runTransition, disposeObject } from './arena/z17_arena.js';

export class Z17Levels {
  /**
   * @param {object} o
   * @param {THREE.WebGLRenderer} o.renderer  @param {THREE.Camera} o.camera
   * @param {object} o.player   { getPosition(), teleport(pos, yaw), damage(n, info), isAlive(), freeze?(on) }   ← systèmes EXISTANTS
   * @param {object} o.weapon   { getEquipped(), getDamage?(w), showOnRack?(anchor, w), equip(w) }               ← inventaire EXISTANT
   * @param {object} [o.ui]     { message, onInventory, askCode, onZombieKilled, onArenaCleared, onAlert }
   * @param {object} [o.hooks]  { onSceneChange(scene, level, map), onPreviousLevel(), onNextLevel(), onLevelLoaded(level, map) }
   * @param {object} [o.urls]   { complexe: '/assets/hall_principal.glb', arene: '/assets/arene_finale.glb' }
   * @param {boolean} [o.perfTextures]  @param {object|false} [o.optimize]
   */
  constructor({ renderer, camera, player, weapon = {}, ui = {}, hooks = {}, urls = {}, perfTextures = false, optimize = {}, debug = false }) {
    Object.assign(this, { renderer, camera, player, weapon, ui, hooks, perfTextures, optimize, debug });
    this.urls = { complexe: '/assets/hall_principal.glb', arene: '/assets/arene_finale.glb', ...urls };
    this.level = null; this.map = null; this.scene = null; this.saved = {}; this.busy = false;
    this.ray = new THREE.Raycaster(); this.trigger = null; this.triggerArmed = false;
  }

  /** premier chargement. level = 'complexe' | 'arene' ; spawnName optionnel */
  start(level = 'complexe', spawnName = null) { return this.goTo(level, spawnName, { fade: false }); }

  async goTo(level, spawnName = null, { fade = true } = {}) {
    if (this.busy) return; this.busy = true; this.player.freeze?.(true);
    const work = async progress => {
      progress?.(.05, 'SAUVEGARDE…');
      this.unload();
      progress?.(.1, level === 'arene' ? 'CHARGEMENT DE LA ZONE EXTÉRIEURE…' : 'CHARGEMENT DU COMPLEXE Z-17…');
      const scene = new THREE.Scene(); const onProgress = k => progress?.(.1 + k * .85);
      if (level === 'complexe') {
        const map = await loadZ17({ url: this.urls.complexe, scene, camera: this.camera, renderer: this.renderer, perfTextures: this.perfTextures, ui: this.ui, debug: this.debug, onProgress, optimize: this.optimize });
        if (this.saved.complexe) map.im.setState(this.saved.complexe);
        const sp = spawnName || 'Spawn_Cellules_Entree'; const pos = map.spawn(sp);
        if (pos) this.player.teleport(pos, map.spawnYaw(sp));
        this.armTrigger(map);
        this.map = map;
      } else {
        this.map = await loadArena({ url: this.urls.arene, scene, camera: this.camera, renderer: this.renderer, perfTextures: this.perfTextures,
          player: this.player, weapon: this.weapon, ui: this.ui, onProgress, optimize: this.optimize,
          spawnName: spawnName || 'Spawn_Armurerie_Arene', state: this.saved.arene || null,
          onLevelDoor: kind => kind === 'previous' ? this.goTo('complexe', 'Spawn_Retour_Arene') : this.hooks.onNextLevel?.() });
        this.trigger = null;
      }
      this.renderer.compile?.(scene, this.camera);
      this.level = level; this.scene = scene;
      this.hooks.onSceneChange?.(scene, level, this.map);
      this.hooks.onLevelLoaded?.(level, this.map);
    };
    try {
      if (fade) await runTransition({ title: level === 'arene' ? 'SORTIE DU COMPLEXE Z-17' : 'RETOUR AU COMPLEXE Z-17',
        subtitle: level === 'arene' ? 'Aérodrome avancé Écho-9 — zone infestée' : 'Hall principal', work });
      else await work(null);
    } finally { this.player.freeze?.(false); this.busy = false; }
  }

  unload() {
    if (!this.map) return;
    if (this.level === 'complexe') { this.saved.complexe = this.map.im.getState(); this.map.dispose?.(); disposeObject(this.map.root); }
    else { this.saved.arene = this.map.getState(); this.map.dispose(); }
    this.map = null; this.scene = null;
  }

  // ---- déclencheur de sortie du complexe (grande porte ouverte + volume Declencheur_Arene)
  armTrigger(map) {
    const node = map.root.getObjectByName('Declencheur_Arene'); if (!node) { this.trigger = null; return; }
    const c = node.getWorldPosition(new THREE.Vector3()), h = node.userData.half_extents || [4, 4, 2];
    this.trigger = new THREE.Box3(new THREE.Vector3(c.x - h[0], c.y - h[1] - 1, c.z - h[2]), new THREE.Vector3(c.x + h[0], c.y + h[1], c.z + h[2]));
    this.triggerArmed = false;                       // ne s'arme qu'une fois le joueur sorti du volume (évite un aller-retour immédiat)
  }

  update(dt) {
    if (!this.map || this.busy) return;
    this.map.update(dt);
    if (this.level === 'complexe' && this.trigger) {
      const p = this.player.getPosition(), inside = p && this.trigger.containsPoint(p);
      if (!inside) this.triggerArmed = true;
      else if (this.triggerArmed && ['porte_entree_g', 'porte_entree_d'].some(id => this.map.im.entries.get(id)?.state === 'open')) this.goTo('arene', 'Spawn_Armurerie_Arene');
    }
  }

  /** action / clic (ndc = centre de l'écran en général). Gère les portes de niveaux puis délègue à la map. */
  click(ndc = new THREE.Vector2(0, 0), maxDist = 10) {
    if (!this.map || this.busy) return false;
    if (this.level === 'complexe') {
      this.ray.setFromCamera(ndc, this.camera); this.ray.far = maxDist;
      const hit = this.ray.intersectObjects(this.map.levelDoors, true)[0];
      if (hit) {
        let o = hit.object; while (o && o.userData?.interactive !== 'level_door') o = o.parent;
        if (o?.userData.level === 'previous') {
          if (this.hooks.onPreviousLevel) this.hooks.onPreviousLevel(); else this.ui.message?.('Porte', 'Pas de niveau précédent');
          return true;
        }
      }
      return this.map.click(ndc, maxDist);
    }
    return this.map.click(ndc, maxDist);
  }

  // raccourcis pour le système d'armes existant (arène uniquement)
  raycastZombies(origin, dir, maxDist) { return this.level === 'arene' ? this.map.raycastZombies(origin, dir, maxDist) : null; }
  damageZombie(z, amount, opts) { return this.level === 'arene' ? this.map.damageZombie(z, amount, opts) : false; }
  explosion(point, radius, amount) { return this.level === 'arene' ? this.map.explosion(point, radius, amount) : []; }
  get colliders() { return this.map?.colliders || []; }
}
