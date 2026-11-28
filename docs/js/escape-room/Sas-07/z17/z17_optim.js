// =====================================================================================
//  Z-17 — optimisations d'exécution, communes aux 2 maps (complexe + arène)
//
//  1. LightPool      : les lumières du .glb restent dans la scène (le gameplay continue de modifier leur intensité :
//                      alarme, boîtiers électriques…) mais elles sont rendues par un « réservoir » fixe de N lumières
//                      réelles, réaffectées aux lumières les plus proches de la caméra. Même couleur, même intensité,
//                      même portée → identique autour du joueur, mais le coût GPU par pixel ne dépend plus des 33 lumières.
//                      Le nombre de lumières ne change jamais → aucune recompilation de shader (pas de saccade).
//  2. ZoneCuller     : cache les zones entières (groupes avec userData.zone) trop loin de la caméra,
//                      et les petits objets de détail au-delà d'une distance (vis, LED, papiers, câbles…).
//  3. freezeStatic   : matrices figées pour tout ce qui ne bouge pas (déjà fait dans loadZ17 / loadArena).
//
//  Tout est réglable / désactivable : optimizeScene(root, camera, { lights: false }) etc.
// =====================================================================================
import * as THREE from 'three';

const _v = new THREE.Vector3(), _t = new THREE.Vector3(), _box = new THREE.Box3();

export class LightPool {
  /**
   * @param {THREE.Object3D} root   racine de la map
   * @param {THREE.Scene} scene     @param {THREE.Camera} camera
   * @param {{point?:number, spot?:number, interval?:number, fade?:number}} [o]
   */
  constructor(root, scene, camera, { point = 14, spot = 8, interval = .2, fade = .35 } = {}) {
    this.camera = camera; this.interval = interval; this.fade = fade; this.acc = interval;
    this.sources = { point: [], spot: [] };
    root.traverse(o => {
      if (o.isPointLight) this.sources.point.push(o); else if (o.isSpotLight) this.sources.spot.push(o);
    });
    this.group = new THREE.Group(); this.group.name = 'Z17_LightPool'; scene.add(this.group);
    this.slots = { point: [], spot: [] };
    const make = (type, n) => {
      if (this.sources[type].length <= n) return;                         // assez peu de lumières : rien à faire pour ce type
      for (const s of this.sources[type]) { s.visible = false; s.userData._pooled = true; }
      for (let i = 0; i < n; i++) {
        const L = type === 'point' ? new THREE.PointLight(0xffffff, 0, 1, 2) : new THREE.SpotLight(0xffffff, 0, 1, .5, .5, 2);
        L.name = `Pool_${type}_${i}`; L.castShadow = false;
        if (L.target) this.group.add(L.target);
        this.group.add(L); this.slots[type].push({ light: L, src: null, k: 0 });
      }
    };
    make('point', point); make('spot', spot);
    this.enabled = this.slots.point.length + this.slots.spot.length > 0;
  }
  update(dt) {
    if (!this.enabled) return;
    this.acc += dt;
    if (this.acc >= this.interval) { this.acc = 0; this.assign(); }
    for (const type of ['point', 'spot']) for (const s of this.slots[type]) this.sync(s, dt);
  }
  assign() {
    const cam = this.camera.getWorldPosition(_t);
    for (const type of ['point', 'spot']) {
      const slots = this.slots[type]; if (!slots.length) continue;
      // score = distance caméra → sphère d'influence (négatif = la caméra est dedans) ; lumières éteintes ignorées
      const ranked = this.sources[type].filter(s => s.intensity > 0 && s.parent && isVisibleChain(s.parent))
        .map(s => ({ s, d: s.getWorldPosition(_v).distanceTo(cam) - (s.distance || 60) }))
        .sort((a, b) => a.d - b.d).slice(0, slots.length).map(e => e.s);
      const want = new Set(ranked);
      for (const sl of slots) if (sl.src && !want.has(sl.src)) sl.leaving = true; else if (sl.src) { sl.leaving = false; want.delete(sl.src); }
      for (const src of want) {
        const free = slots.find(sl => !sl.src) || slots.find(sl => sl.leaving && sl.k <= .01);
        if (!free) break;
        free.src = src; free.k = free.leaving ? 0 : free.k; free.leaving = false;
        const L = free.light; L.color.copy(src.color); L.distance = src.distance; L.decay = src.decay;
        if (src.isSpotLight) { L.angle = src.angle; L.penumbra = src.penumbra; }
      }
    }
  }
  sync(sl, dt) {
    const L = sl.light;
    if (!sl.src) { L.intensity = 0; return; }
    sl.k = sl.leaving ? Math.max(0, sl.k - dt / this.fade) : Math.min(1, sl.k + dt / this.fade);
    if (sl.leaving && sl.k === 0) { sl.src = null; sl.leaving = false; L.intensity = 0; return; }
    const s = sl.src;
    s.updateWorldMatrix(true, false); L.position.setFromMatrixPosition(s.matrixWorld);
    if (this.group.parent) this.group.worldToLocal(L.position); // LAST REFUGE : réservoir placé dans un conteneur déplacé / mis à l’échelle
    L.color.copy(s.color); L.intensity = s.intensity * sl.k;                // intensité d'origine (suit alarme / boîtiers)
    if (s.isSpotLight) { s.target.updateWorldMatrix(true, false); L.target.position.setFromMatrixPosition(s.target.matrixWorld); if (this.group.parent) this.group.worldToLocal(L.target.position); L.target.updateMatrixWorld(); }
  }
  dispose() {
    this.group.parent?.remove(this.group);
    for (const t of ['point', 'spot']) for (const s of this.sources[t]) if (s.userData._pooled) s.visible = true;
  }
}
function isVisibleChain(o) { for (let p = o; p; p = p.parent) if (p.visible === false && !p.userData?._culled) return false; return true; }

export class ZoneCuller {
  /**
   * @param {THREE.Object3D} root   @param {THREE.Camera} camera
   * @param {{zoneDistance?:number, detailRadius?:number, detailDistance?:number, interval?:number, keep?:RegExp}} [o]
   *   zoneDistance   : distance (unités monde) au-delà de laquelle une zone entière est cachée (bord de sa boîte, pas son centre)
   *   detailRadius   : objets plus petits que ce rayon = « détails »
   *   detailDistance : distance d'affichage des détails
   */
  constructor(root, camera, { zoneDistance = 150, detailRadius = .45, detailDistance = 55, interval = .25, keep = /Ciel|Sky|Horde|Zombie|Barres_Vie|Texte_PV|Pool_|Arene_Finale/ } = {}) {
    Object.assign(this, { camera, zoneDistance, detailDistance, interval }); this.acc = interval;
    root.updateMatrixWorld(true);
    this.zones = []; this.details = [];
    const zoneRoots = new Set();
    root.traverse(o => {
      if (keep.test(o.name)) return;
      if (o.userData?.zone !== undefined && o !== root && !o.userData.collider) {
        // seulement la zone la plus haute (pas les sous-groupes d'une zone déjà comptée)
        let p = o.parent, inside = false; while (p && p !== root) { if (zoneRoots.has(p)) { inside = true; break; } p = p.parent; }
        if (!inside) { zoneRoots.add(o); const b = new THREE.Box3().setFromObject(o, true); if (!b.isEmpty()) this.zones.push({ o, box: b }); }
      }
    });
    root.traverse(o => {
      if (!o.isMesh || keep.test(o.name) || o.userData?.collider || o.isInstancedMesh) return;
      if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
      const r = o.geometry.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis();
      if (r < detailRadius && !hasInteractiveAncestor(o)) this.details.push({ o, c: o.geometry.boundingSphere.center.clone().applyMatrix4(o.matrixWorld) });
    });
  }
  update(dt) {
    this.acc += dt; if (this.acc < this.interval) return; this.acc = 0;
    const cam = this.camera.getWorldPosition(_t);
    for (const z of this.zones) { const vis = z.box.distanceToPoint(cam) < this.zoneDistance; if (z.o.visible !== vis) { z.o.visible = vis; z.o.userData._culled = !vis; } }
    const d2 = this.detailDistance * this.detailDistance;
    for (const d of this.details) { const vis = d.c.distanceToSquared(cam) < d2; if (d.o.visible !== vis) { d.o.visible = vis; d.o.userData._culled = !vis; } }
  }
  get stats() { return { zones: this.zones.length, zonesVisibles: this.zones.filter(z => z.o.visible).length, details: this.details.length, detailsVisibles: this.details.filter(d => d.o.visible).length }; }
  dispose() { for (const z of this.zones) z.o.visible = true; for (const d of this.details) d.o.visible = true; }
}
function hasInteractiveAncestor(o) { for (let p = o; p; p = p.parent) if (p.userData?.interactive || p.userData?.mode) return true; return false; }

/**
 * Tout-en-un. Retourne { update(dt), dispose(), lightPool, culler }.
 * @param {object} [o] { lights: {point, spot} | false, culling: {zoneDistance, detailRadius, detailDistance} | false }
 */
export function optimizeScene(root, scene, camera, { lights = {}, culling = {} } = {}) {
  const lightPool = lights === false ? null : new LightPool(root, scene, camera, lights);
  const culler = culling === false ? null : new ZoneCuller(root, camera, culling);
  return {
    lightPool, culler,
    update(dt) { culler?.update(dt); lightPool?.update(dt); },
    dispose() { lightPool?.dispose(); culler?.dispose(); },
  };
}
