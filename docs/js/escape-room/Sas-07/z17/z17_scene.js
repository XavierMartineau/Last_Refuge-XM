// =====================================================================================
//  Z-17 — chargeur de la scène (sans viewer)
//  Charge hall_principal.glb dans TA scène Three.js, prépare les colliders / spawns / caméras,
//  anime les éléments d'ambiance et branche le gestionnaire d'interactions.
//
//  import { loadZ17 } from './z17/z17_scene.js';
//  const z17 = await loadZ17({ url: '/assets/hall_principal.glb', scene, camera, renderer, ui: { message: (t, s) => … } });
//  // dans la boucle :   z17.update(dt);
//  // au clic (NDC -1..1) : z17.click(ndc)  ou  z17.useObject(intersection.object, distance)
// =====================================================================================
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { InteractionManager } from './z17_interactions.js';
import { optimizeScene } from './z17_optim.js';

// Textures du .glb décodées via createImageBitmap(Blob) au lieu d'URL blob:
// (corrige « Couldn't load texture blob-request://… » dans certains webviews / Electron / VS Code)
export class NoBlobTextures {
  constructor(parser, renderer) { this.parser = parser; this.renderer = renderer; this.name = 'Z17_NO_BLOB'; this.cache = new Map(); }
  loadTexture(i) {
    const json = this.parser.json, def = json.textures[i], src = json.images[def.source];
    if (!src || src.bufferView === undefined) return null;
    if (this.cache.has(i)) return this.cache.get(i);
    const p = this.parser.getDependency('bufferView', src.bufferView)
      .then(buf => createImageBitmap(new Blob([buf], { type: src.mimeType || 'image/png' }), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
      .then(bmp => {
        const t = new THREE.Texture(bmp); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping;
        t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
        t.anisotropy = Math.min(4, this.renderer.capabilities.getMaxAnisotropy()); t.name = src.name || ''; t.needsUpdate = true; return t;
      });
    this.cache.set(i, p); return p;
  }
}

/** Réduit une texture (mode performance : n'agit QUE sur les textures, jamais sur les lumières). */
export function shrinkTexture(t, max, done) {
  if (!t || done.has(t) || !t.image) return; done.add(t);
  const im = t.image, w = im.width, h = im.height; if (!w || !h || Math.max(w, h) <= max) return;
  const k = max / Math.max(w, h), c = document.createElement('canvas');
  c.width = Math.max(4, Math.round(w * k)); c.height = Math.max(4, Math.round(h * k));
  c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); t.image = c; t.needsUpdate = true;
}

/**
 * @param {object} o
 * @param {string} o.url            chemin du .glb
 * @param {THREE.Scene} o.scene     @param {THREE.Camera} o.camera   @param {THREE.WebGLRenderer} o.renderer
 * @param {boolean} [o.perfTextures=false]  textures max 512 px + pas de normal maps (lumières inchangées)
 * @param {object}  [o.ui]          { message(titre, texte), askCode(label)=>Promise<string|null>, onInventory(items) }
 * @param {boolean} [o.debug=false] logs [Z17] dans la console
 * @param {function} [o.onProgress] (0..1)
 * @param {object|false} [o.optimize]  réservoir de lumières + masquage des zones lointaines (voir z17_optim.js) ; false = désactivé
 * @param {object} [o.dracoLoader]       DRACOLoader (LAST REFUGE : les .glb du projet sont compressés en Draco)
 * @param {number} [o.worldScale=1]      LAST REFUGE : échelle du conteneur (0.5 = carte ramenée à l’échelle réelle du joueur).
 *                                        Les lumières sont converties pour garder exactement le même rendu (portée × k, intensité × k²).
 */
export async function loadZ17({ url, scene, camera, renderer, perfTextures = false, ui = {}, debug = false, onProgress, optimize = {}, dracoLoader = null, worldScale = 1 } = {}) {
  const loader = new GLTFLoader();
  if (dracoLoader) loader.setDRACOLoader(dracoLoader); // LAST REFUGE : géométrie compressée (Draco)
  loader.register(p => new NoBlobTextures(p, renderer));
  const gltf = await loader.loadAsync(url, e => e.total && onProgress?.(e.loaded / e.total));
  const root = gltf.scene; scene.add(root);

  const colliders = [], spawns = {}, spawnNodes = {}, levelDoors = [], fans = [], sweepers = [], pans = [], beacons = [];
  let gyro = null;
  const dynamicRe = /^(VentilationFan_|Gyrophare|Vault_|HeavyBlastDoor|CamSurv|Projecteur)/;
  const texDone = new WeakSet();

  root.traverse(o => {
    const u = o.userData || {};
    // objets décoratifs immobiles : pas de recalcul de matrice à chaque image
    let p = o, dyn = false;
    while (p) { if ((p.userData && (p.userData.interactive || p.userData.mode)) || dynamicRe.test(p.name)) { dyn = true; break; } p = p.parent; }
    if (!dyn && !o.isLight && !o.isCamera) { o.updateMatrix(); o.matrixAutoUpdate = false; }

    if (o.isLight) { o.decay = 2; if (worldScale !== 1) { o.intensity *= worldScale * worldScale; if (o.distance) o.distance *= worldScale; } }
    if (u.collider) { o.visible = false; o.traverse(c => c.layers.set(1)); colliders.push(o); }
    if (u.spawn) { spawns[o.name] = o.getWorldPosition(new THREE.Vector3()); spawnNodes[o.name] = o; }
    if (u.interactive === 'level_door') levelDoors.push(o);
    if (o.isMesh) {
      if (o.material.name === 'Ciel_Apocalyptique') { o.material.fog = false; o.material.depthWrite = false; o.renderOrder = -10; o.frustumCulled = false; }
      if (perfTextures && o.material.name !== 'Ciel_Apocalyptique') {
        const m = o.material; ['map', 'emissiveMap', 'roughnessMap', 'metalnessMap', 'alphaMap'].forEach(k => shrinkTexture(m[k], 512, texDone));
        if (m.normalMap) { m.normalMap = null; m.needsUpdate = true; }
      }
    }
    if (/^VentilationFan_\d+$/.test(o.name)) fans.push(o);
    if (u.interactive === 'searchlight') { u.phase = Math.random() * 6; sweepers.push(o); }
    if (u.interactive === 'cctv_camera') { u.phase = Math.random() * 6; pans.push(o); }
    if (u.interactive === 'beacon') beacons.push(o);
    if (o.name === 'Gyrophare_Console') gyro = o;
  });
  root.updateMatrixWorld(true);
  colliders.forEach(c => { c.updateMatrixWorld(true); });

  // caméras du .glb : Vue_* = points de vue, CamSurv_* = caméras de surveillance (flux sur écran)
  const views = {}; gltf.cameras.forEach(c => { views[c.name] = c; });

  const im = new InteractionManager({ scene, camera, renderer, ui, debug }).init();
  const raycaster = new THREE.Raycaster(); raycaster.layers.set(0);
  const opt = optimize === false ? null : optimizeScene(root, scene, camera, optimize);
  let t = 0;

  return {
    gltf, root, im, colliders, spawns, views, levelDoors, optim: opt,
    /** à appeler à chaque image (dt en secondes) */
    update(dt) {
      t += dt;
      for (const f of fans) { const v = f.userData.stopped ? 0 : (f.userData.speed || 3); f.userData.w = (f.userData.w || 0) + (v - (f.userData.w || 0)) * Math.min(dt * 1.5, 1); f.rotation.z += dt * f.userData.w; }
      if (gyro) gyro.rotation.y += dt * 4;
      for (const s of sweepers) if (s.userData.sweep !== false) s.rotation.y = Math.sin(t * .45 + s.userData.phase) * .55;
      for (const c of pans) if (c.userData.pan !== false) c.rotation.y = Math.sin(t * .3 + c.userData.phase) * .6;
      for (const b of beacons) if (b.userData.on) b.rotation.y += dt * (b.userData.spin_speed || 4);
      im.update(dt);
      opt?.update(dt);
    },
    /** orientation (yaw, radians) enregistrée sur un Spawn_* (0 si absente) */
    spawnYaw(name) { return spawnNodes[name]?.userData.yaw ?? 0; },
    dispose() { opt?.dispose(); },
    /** clic depuis une position écran normalisée (-1..1). Renvoie true si un objet interactif a réagi. */
    click(ndc, maxDistance = Infinity) {
      raycaster.setFromCamera(ndc, camera);
      const hit = raycaster.intersectObject(root, true).find(h => h.object.isMesh && h.object.visible);
      return hit && hit.distance <= maxDistance ? im.handleObject(hit.object, hit.distance) : false;
    },
    /** si tu fais ton propre raycast */
    useObject(object, distance = 0) { return im.handleObject(object, distance); },
    /** position d'un point d'apparition (Spawn_*) */
    spawn(name) { return spawns[name]?.clone() ?? null; },
    /** pose d'une caméra du .glb (Vue_* / CamSurv_*) : { position, quaternion } */
    view(name) { const c = views[name]; if (!c) return null; c.updateWorldMatrix(true, false);
      return { position: c.getWorldPosition(new THREE.Vector3()), quaternion: c.getWorldQuaternion(new THREE.Quaternion()) }; },
  };
}
