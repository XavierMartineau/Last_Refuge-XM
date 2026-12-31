import * as THREE from "three";
import { creerSuiviDecontamination } from "./quete.mjs?v=20261223d7";
import { creerEndurance } from "./endurance.mjs";
import { creerSons } from "./sons.mjs?v=20261228b";
import { creerSauvegardes } from "./sauvegarde.mjs";
import { buildCharacter, sanitize } from "../../../../assets/creation-personnage/personnage-base.js";
import { creerTextures, tailleReglee } from "../../commun/textures.mjs?v=20261228c";
import { creerEcranChargement } from "./chargement.mjs?v=20261231a";
import { ZONES as ZONES_SAS, HALL, PORTE_PASSAGE, zoneDeSauvegarde } from "./zones.mjs?v=20261231a";
import { creerAscenseur } from "./ascenseur.mjs?v=20261231a";
import { creerHall } from "./hall.mjs?v=20261231a";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from "three-mesh-bvh";

// Les collisions lancent une quinzaine de rayons par image : un BVH par maillage
// évite de tester chaque triangle. Sans BVH calculé, le rayon d'origine est utilisé.
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
THREE.Mesh.prototype.raycast = acceleratedRaycast;

// Échelles, les modèles Z-17 étant conçus pour un personnage de 1,75 m.
// ECHELLE : le joueur mesure TAILLE_PERSO mètres ; son corps, ses vitesses, son
// saut, sa gravité et sa portée d'interaction suivent ce facteur (même rythme).
// ECHELLE_DECOR : le monde est agrandi pour que ses éléments à hauteur d'étage,
// de 2,16 m (porte du poste) à 3,1 m (poste, murs) dans le modèle, mesurent de
// HAUTEUR_DECOR_MIN à HAUTEUR_DECOR_MAX mètres. Lumières, brouillard, portes
// automatiques, scanner et quête suivent ce facteur.
const TAILLE_PERSO = 5;
const TAILLE_MODELE = 1.75;
const ECHELLE = TAILLE_PERSO / TAILLE_MODELE;
const HAUTEUR_DECOR_MIN = 7;
const HAUTEUR_DECOR_MAX = 10;
const ECHELLE_DECOR = HAUTEUR_DECOR_MIN / 2.16; // 3,1 m × 3,24 ≈ HAUTEUR_DECOR_MAX

const PERF =
  /perf=1/.test(location.search) ||
  (() => {
    try {
      return (
        localStorage.getItem("z17_perf") === "1" &&
        !/perf=0/.test(location.search)
      );
    } catch (e) {
      return false;
    }
  })();
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: "high-performance",
});
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene();
// Le portrait reprend le modèle provisoire et le nom enregistrés par le projet.
function afficherPersonnage() {
  let sauvegarde;
  try {
    sauvegarde = JSON.parse(localStorage.getItem("lastrefuge-3d-character") || "{}");
  } catch (error) {
    console.warn("Impossible de lire le personnage enregistré :", error);
    sauvegarde = {};
  }
  const nom = sanitize(sauvegarde).name.trim();
  document.getElementById("player-name").textContent = nom || "DÉTENU";
  const canvas = document.getElementById("player-portrait");
  const portrait = new THREE.Scene();
  portrait.background = new THREE.Color(0x252a22);
  portrait.add(new THREE.HemisphereLight(0xe4e9dc, 0x464039, 1.8));
  const light = new THREE.DirectionalLight(0xffe6c6, 2);
  light.position.set(1, 3, 4);
  portrait.add(light);
  const avatar = buildCharacter();
  portrait.add(avatar);
  const vue = new THREE.PerspectiveCamera(32, 1, 0.01, 10);
  vue.position.set(0, 1.62, 0.9);
  vue.lookAt(0, 1.58, 0);
  const cible = new THREE.WebGLRenderTarget(canvas.width, canvas.height);
  cible.texture.colorSpace = THREE.SRGBColorSpace;
  const precedent = renderer.getRenderTarget();
  try {
    renderer.setRenderTarget(cible);
    renderer.render(portrait, vue);
    const pixels = new Uint8Array(canvas.width * canvas.height * 4);
    renderer.readRenderTargetPixels(cible, 0, 0, canvas.width, canvas.height, pixels);
    const contexte = canvas.getContext("2d");
    const image = contexte.createImageData(canvas.width, canvas.height);
    for (let y = 0; y < canvas.height; y++) {
      const source = (canvas.height - 1 - y) * canvas.width * 4;
      image.data.set(pixels.subarray(source, source + canvas.width * 4), y * canvas.width * 4);
    }
    contexte.putImageData(image, 0, 0);
  } finally {
    renderer.setRenderTarget(precedent);
    cible.dispose();
    avatar.userData.dispose();
  }
}
afficherPersonnage();
scene.background = new THREE.Color(0x0c1018);
scene.fog = new THREE.FogExp2(0x1a2230, 0.012 / ECHELLE_DECOR);
const ENV = {
  out: { bg: 0x0c1018, fog: 0x1a2230, d: 0.012, hemi: 0.38, exp: 1.15 },
  under: { bg: 0x07090b, fog: 0x0b1016, d: 0.02, hemi: 0.32, exp: 1.0 },
  hall: { bg: 0x0a0908, fog: 0x0a0908, d: 0.009, hemi: 0.35, exp: 1.15 },
};
let envMode = "";
const pm = new THREE.PMREMGenerator(renderer);
const salleEnvironnement = new RoomEnvironment();
scene.environment = pm.fromScene(salleEnvironnement, 0.04).texture;
salleEnvironnement.dispose();
pm.dispose();
scene.environmentIntensity = 0.14;
const hemi = new THREE.HemisphereLight(0x8a96ab, 0x1a1612, 0.38);
scene.add(hemi);
const camera = new THREE.PerspectiveCamera(
  60,
  innerWidth / innerHeight,
  0.05 * ECHELLE_DECOR,
  400 * ECHELLE_DECOR,
);
camera.position.set(0, 14 * ECHELLE_DECOR, 40 * ECHELLE_DECOR);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3 * ECHELLE_DECOR, -8 * ECHELLE_DECOR);
controls.enableDamping = true;
controls.maxDistance = 160 * ECHELLE_DECOR;
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(innerWidth / 2, innerHeight / 2),
  0.55,
  0.5,
  0.85,
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

// Zones jouables : l'accueil puis le bunker, reliés par PORTE_PASSAGE, puis le Hall
// Z-17, où descend l'ascenseur de la porte « Niveau suivant » (voir zones.mjs).
const ZONES = { ...ZONES_SAS, hall: HALL };
const PORTE_ASCENSEUR = "Porte_Auto_Sortie_Complexe";
let ascenseur = null, hall = null, etatHall = null, inventaire = [];
const echelleZone = () => ECHELLE_DECOR * (ZONES[zone].echelle ?? 1);
let zone = "accueil";
let monde = null;
let portePassage = null;
// Vrai pendant l'écran de chargement entre deux zones : le jeu est figé.
let transition = false;
// Délai anti-rebond après un changement de zone pour éviter de rebasculer aussitôt.
let cooldownPassage = 0;
// Quête et portes, gardées en mémoire quand leur zone n'est pas chargée.
let quete = { dansZone: false, terminee: false };
const portesMemorisees = new Map();
const etatQuete = () => (suiviDecontamination ? suiviDecontamination.etat() : quete);
let salleFinie = false;
// Temps de jeu en secondes, hors menus ; NaN pour une ancienne sauvegarde sans chronomètre.
let tempsJeu = 0;
// La porte au fond du bunker est la sortie de la salle : elle se déverrouille
// (voyants verts) après la décontamination, et la franchir termine la partie.
const sortieOuverte = () => etatQuete().terminee;
const toast_ = document.getElementById("toast");
const toast = (t, s) => {
  tt.textContent = t;
  ts.textContent = s;
  toast_.classList.add("on");
  clearTimeout(toast.h);
  toast.h = setTimeout(() => toast_.classList.remove("on"), 2600);
};
const anims = [];
function tween(obj, key, to, dur, done) {
  const from = obj[key].clone ? obj[key].clone() : obj[key];
  anims.push({ obj, key, from, to, t: 0, dur, done });
}
// =====================================================================================================
//  QUALITÉ GRAPHIQUE : les profils de la scène sont reliés aux réglages du jeu.
//  Niveaux : 'ultra' | 'haute' | 'moyenne' | 'basse' | 'potato'
//  Depuis le jeu :  window.Z17_GRAPHISMES.set('basse')      (changement en direct, sans recharger)
//            ou  :  iframe.contentWindow.postMessage({ type:'z17_graphismes', niveau:'potato' }, '*')
//            ou  :  URL  ?gfx=moyenne
// =====================================================================================================
const GFX_NIVEAUX = {
  ultra: {
    tex: 4096,
    normal: true,
    pbr: true,
    bloom: true,
    pr: 1.5,
    aniso: 8,
    point: 8,
    spot: 6,
    nom: "Ultra",
  },
  haute: {
    tex: 1024,
    normal: true,
    pbr: true,
    bloom: true,
    pr: 1.25,
    aniso: 4,
    point: 8,
    spot: 6,
    nom: "Haute",
  },
  moyenne: {
    tex: 512,
    normal: true,
    pbr: true,
    bloom: true,
    pr: 1.0,
    aniso: 2,
    point: 6,
    spot: 4,
    nom: "Moyenne",
  },
  basse: {
    tex: 256,
    normal: false,
    pbr: true,
    bloom: false,
    pr: 0.85,
    aniso: 1,
    point: 4,
    spot: 3,
    nom: "Basse",
  },
  potato: {
    tex: 128,
    normal: false,
    pbr: false,
    bloom: false,
    pr: 0.6,
    aniso: 1,
    point: 3,
    spot: 2,
    nom: "Potato PC",
  },
};
let GFX =
  new URLSearchParams(location.search).get("gfx") ||
  (() => {
    try {
      return localStorage.getItem("z17_gfx");
    } catch (e) {
      return null;
    }
  })() ||
  (PERF ? "moyenne" : "haute");
if (!GFX_NIVEAUX[GFX]) GFX = "haute";
const MATS = new Set();
const anisotropieGPU = (niveau) => Math.min(niveau, renderer.capabilities.getMaxAnisotropy());
// Les textures sont décodées dès le chargement à la taille des réglages (ou de ?gfx=).
const textures = creerTextures({
  THREE,
  tailleGPU: renderer.capabilities.maxTextureSize,
  taille: new URLSearchParams(location.search).has("gfx")
    ? GFX_NIVEAUX[GFX].tex
    : tailleReglee(window.LastRefugeReglages.load()),
  anisotropie: anisotropieGPU(GFX_NIVEAUX[GFX].aniso),
});
function appliquerGraphismes(n, tailleTextures) {
  const Q = GFX_NIVEAUX[n] || GFX_NIVEAUX.haute;
  GFX = GFX_NIVEAUX[n] ? n : "haute";
  try {
    localStorage.setItem("z17_gfx", GFX);
  } catch (e) {}
  textures.appliquer(tailleTextures ?? Q.tex, anisotropieGPU(Q.aniso));
  MATS.forEach((m) => {
    const o = m.userData.orig;
    m.normalMap = Q.normal ? o.normalMap : null;
    m.roughnessMap = Q.pbr ? o.roughnessMap : null;
    m.metalnessMap = Q.pbr ? o.metalnessMap : null;
    m.needsUpdate = true;
  });
  bloomPass.enabled = Q.bloom;
  renderer.setPixelRatio(Math.min(devicePixelRatio, Q.pr));
  composer.setPixelRatio(Math.min(devicePixelRatio, Q.pr));
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
  if (typeof POOL_MAX !== "undefined") {
    POOL_MAX.point = Q.point;
    POOL_MAX.spot = Q.spot;
  }
  const b = document.getElementById("gfxsel");
  if (b) b.value = GFX;
}
function appliquerReglagesGraphiques(respecterUrl = false) {
  const profils = { high: "haute", normal: "moyenne", low: "basse", potato: "potato" };
  const urlExplicite = respecterUrl && new URLSearchParams(location.search).has("gfx");
  if (urlExplicite) return;
  appliquerGraphismes(profils[reglages.graphicsPreset] || "haute", tailleReglee(reglages));
  const echelle = Math.min(reglages.renderScale / 100, reglages.lowEnd ? 1 : Infinity);
  renderer.setPixelRatio(Math.min(devicePixelRatio, echelle));
  composer.setPixelRatio(Math.min(devicePixelRatio, echelle));
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
  bloomPass.enabled = !reglages.lowEnd && reglages.bloom;
  camera.far = (reglages.lowEnd ? Math.min(reglages.viewDistance, 60) : reglages.viewDistance) * ECHELLE_DECOR;
  camera.updateProjectionMatrix();
  renderer.toneMappingExposure = (ENV[envMode || "out"].exp * reglages.brightness) / 100;
}
function enregistrerMateriau(m) {
  if (!m || MATS.has(m)) return;
  MATS.add(m);
  m.userData.orig = {
    normalMap: m.normalMap,
    roughnessMap: m.roughnessMap,
    metalnessMap: m.metalnessMap,
  };
}
window.Z17_GRAPHISMES = {
  niveaux: Object.keys(GFX_NIVEAUX),
  get: () => GFX,
  set: (niveau) => appliquerGraphismes(niveau),
  textures: () => textures.etat(),
};
addEventListener("message", (e) => {
  const d = e.data;
  if (d && d.type === "z17_graphismes" && GFX_NIVEAUX[d.niveau])
    appliquerGraphismes(d.niveau);
});
// ------------------------------------------------------------------ portes automatiques (même logique que src/z17/z17_autodoors.js)
const doors = [];
class AutoDoor {
  constructor(g) {
    this.g = g;
    const u = g.userData;
    this.n = new THREE.Vector3(...u.normal)
      .applyQuaternion(
        g.parent.getWorldQuaternion(new THREE.Quaternion()),
      )
      .setY(0)
      .normalize();
    this.c = g.getWorldPosition(new THREE.Vector3());
    this.open_d = (u.open_dist ?? 2.5) * ECHELLE_DECOR;
    this.close_d = (u.close_dist ?? 0.5) * ECHELLE_DECOR;
    this.w = (u.width || 2) * ECHELLE_DECOR;
    this.h = u.height * ECHELLE_DECOR;
    this.leaves = [];
    g.traverse((o) => {
      if (o.userData.leaf) {
        o.userData.p0 = o.position.clone();
        this.leaves.push(o);
      }
    });
    this.k = 0;
    this.target = 0;
    this.armed = true;
    this.side = 0;
    this.maxAbs = 0;
  }
  update(P, dt) {
    if (this.g.userData.niveau_suivant && !sortieOuverte()) {
      const d0 = Math.hypot(P.x - this.c.x, P.z - this.c.z);
      if (
        d0 < 2.5 * ECHELLE_DECOR &&
        Math.abs(P.y - (this.c.y - this.h / 2)) < 2.2 * ECHELLE_DECOR &&
        (this.lockT = (this.lockT || 0) - dt) <= 0
      ) {
        this.lockT = 4;
        toast(
          "Niveau suivant",
          "Verrouillé — passez d’abord la décontamination",
        );
      }
      return;
    }
    const dx = P.x - this.c.x,
      dz = P.z - this.c.z,
      d = Math.hypot(dx, dz),
      s = dx * this.n.x + dz * this.n.z,
      near =
        Math.abs(P.y - (this.c.y - this.h / 2)) < 2.2 * ECHELLE_DECOR;
    if (this.target === 0) {
      if (!this.armed) {
        this.maxAbs = Math.max(this.maxAbs, Math.abs(s));
        if (d > this.open_d || Math.abs(s) < this.maxAbs - 0.3 * ECHELLE_DECOR)
          this.armed = true;
      }
      if (this.armed && near && d <= this.open_d) {
        this.target = 1;
        if (walking) sons.jouer("door");
        this.side = Math.sign(s) || 1;
      }
    } else {
      if (Math.sign(s) !== this.side && Math.abs(s) >= this.close_d) {
        this.target = 0;
        this.armed = false;
        this.maxAbs = Math.abs(s);
      } // passé de 0,5 m : on referme derrière
      else if (d > this.open_d + 0.5 * ECHELLE_DECOR || !near) {
        this.target = 0;
        this.armed = true;
      } // reparti sans passer
    }
    const k0 = this.k;
    this.k +=
      Math.sign(this.target - this.k) *
      Math.min(Math.abs(this.target - this.k), dt / 0.55);
    if (this.k !== k0) {
      const e =
        this.k < 0.5
          ? 2 * this.k * this.k
          : 1 - Math.pow(-2 * this.k + 2, 2) / 2;
      this.leaves.forEach((l) => {
        const u = l.userData;
        u.slideV ??= new THREE.Vector3(...u.slide);
        l.position.copy(u.p0).addScaledVector(u.slideV, e);
      });
    }
  }
}
// ------------------------------------------------------------------ chargement
const SORTIE = { trig: null, c: null };
function actualiserVoyantsSortie() {
  const m = fx.mats.LED_Niveau;
  if (!m) return;
  const on = sortieOuverte();
  m.color.setRGB(0.05, 0.05, 0.05);
  m.emissive.setRGB(on ? 0.2 : 1, on ? 1 : 0.06, on ? 0.35 : 0.04);
}
const lob = {
  beacons: [],
  gears: [],
  dishes: [],
  bolts: [],
  spinning: [],
  sky: [],
  suns: [],
};
const fx = {
  spin: [],
  fan: [],
  sparks: [],
  arm: [],
  idle: [],
  turret: [],
  beams: [],
  scanners: [],
  mist: [],
  lights: {},
  mats: {},
};
const colliders = [];
let spawns = {};
let suiviDecontamination;
const pool = { point: [], spot: [] };
function installerMonde(gltf) {
  const root = (monde = gltf.scene);
  // Agrandir le monde avant de figer les matrices des objets statiques.
  const echelle = echelleZone();
  root.scale.setScalar(echelle);
  scene.add(root);
  root.traverse((o) => {
    let p = o,
      dyn = false;
    while (p) {
      const u = p.userData;
      if (u && (u.interactive || u.animated || u.leaf)) {
        dyn = true;
        break;
      }
      p = p.parent;
    }
    if (!dyn && !o.isLight && !o.isCamera) {
      o.updateMatrix();
      o.matrixAutoUpdate = false;
    }
    if (o.isMesh && o.material) enregistrerMateriau(o.material);
    if (o.isMesh && o.material) {
      fx.mats[o.material.name] = o.material;
    }
    if (o.isLight) {
      o.decay = 2;
      if (o.isPointLight || o.isSpotLight) {
        // Éclairement en 1/d² : à distance multipliée par ECHELLE_DECOR, même rendu.
        o.intensity *= echelle * echelle;
        if (o.distance) o.distance *= echelle;
      }
      fx.lights[o.name] = o;
      if (o.isPointLight) pool.point.push(o);
      if (o.isSpotLight) pool.spot.push(o);
      if (o.isDirectionalLight) {
        o.userData.intensite0 = o.intensity;
        lob.suns.push(o);
      }
    }
    if (o.isMesh && /^Ciel_/.test(o.material.name)) {
      o.material.fog = false;
      o.material.depthWrite = false;
      o.renderOrder = -10;
      o.frustumCulled = false;
      lob.sky.push(o);
    }
    const u = o.userData;
    if (u.collider) {
      o.visible = false;
      if (o.name.startsWith("Bunker_Collisions"))
        o.traverse((c) => {
          if (c.isMesh) colliders.push(c);
        });
    }
    // Le hall anime ses propres objets (voir hall.mjs).
    if (zone === "hall") {
      if (u.spawn) spawns[o.name] = o;
      return;
    }
    if (u.interactive === "beacon") lob.beacons.push(o);
    if (u.animated === "gear") lob.gears.push(o);
    if (u.animated === "bolt") {
      u.p0 = o.position.clone();
      lob.bolts.push(o);
    }
    if (u.interactive === "dish") {
      u.phase = Math.random() * 6;
      lob.dishes.push(o);
    }
    if (u.interactive === "auto_door") doors.push(o);
    if (u.spawn) spawns[o.name] = o;
    if (u.trigger && u.target_level === "niveau_suivant") SORTIE.trig = o;
    if (u.animated === "holo_spin") fx.spin.push(o);
    if (u.animated === "fan") fx.fan.push(o);
    if (u.animated === "sparks") fx.sparks.push(o);
    if (u.animated === "robot_arm") fx.arm.push(o);
    if (u.animated === "robot_idle") {
      u.p0 = o.position.clone();
      fx.idle.push(o);
    }
    if (u.animated === "turret") fx.turret.push(o);
    if (u.animated === "scan_beam") {
      u.p0 = o.position.clone();
      fx.beams.push(o);
    }
    if (u.interactive === "scanner") fx.scanners.push(o);
    if (u.animated === "mist") {
      u.p0 = o.position.clone();
      fx.mist.push(o);
    }
  });
  root.updateMatrixWorld(true);
  // Les noms des portes dans le GLB sont inversés par rapport au trajet depuis le lobby.
  // Leurs positions mondiales tiennent compte de la rotation et du raccord du bunker.
  const porteVersBunker = root.getObjectByName("Porte_Auto_Decon_Entree");
  const porteVersLobby = root.getObjectByName("Porte_Auto_Decon_Sortie");
  if (porteVersBunker && porteVersLobby) {
    const repere = (porte) => {
      const p = porte.getWorldPosition(new THREE.Vector3());
      return {
        x: p.x, z: p.z,
        floorY: p.y - (porte.userData.height * ECHELLE_DECOR) / 2,
        width: porte.userData.width * ECHELLE_DECOR,
      };
    };
    suiviDecontamination = creerSuiviDecontamination(repere(porteVersBunker), repere(porteVersLobby), ECHELLE_DECOR);
    suiviDecontamination.restaurer(quete);
  } else if (zone === "bunker") {
    console.error("Portes de décontamination introuvables dans le modèle.");
    document.getElementById("quest-main").textContent = "Suivi de la décontamination indisponible : portes introuvables.";
  }
  // Collisions : maillages visibles opaques et volumes invisibles dédiés au bunker.
  const SKIP =
    /^(Glass|Ciel_|Brume|Vapeur|Flaque|Croix_Rouge_Decal|Porte_Txt|Affiche|Rideau|Cable_|Holo|Vitre|Givre|Scan_Faisceau|Trace|Huile|Flaque|Mot_|Sign|Danger|Light|LED|Etincelle|UV_|Lampe|Feu|Panneau|Screen|Cell_Numbers|Blood|Floor_Decal|Floor_Dash|Stencil|Zone09|Banner)/;
  root.traverse((o) => {
    if (!o.isMesh || SKIP.test(o.material.name)) return;
    let p = o,
      vis = true;
    while (p) {
      if (!p.visible || p.userData.collider) {
        vis = false;
        break;
      }
      p = p.parent;
    }
    if (vis) colliders.push(o);
  });
  colliders.forEach((m) => {
    if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
  });
  doors.splice(0, doors.length, ...doors.map((g) => new AutoDoor(g)));
  actualiserVoyantsSortie();
  if (SORTIE.trig) SORTIE.c = SORTIE.trig.getWorldPosition(new THREE.Vector3());
  portePassage = doors.find((d) => d.g.name === PORTE_PASSAGE) || null;
  if (!portePassage && ZONES[zone].vers) {
    console.error("Porte de passage introuvable :", PORTE_PASSAGE);
    console.info("Portes détectées :", doors.map((d) => d.g.name));
  }
  doors.forEach((d) =>
    d.leaves.forEach((l) =>
      l.traverse((c) => {
        if (c.isMesh) colliders.push(c);
      }),
    ),
  );
  if (zone === "hall") installerHall(root);
  if (zone === "bunker") degagerPuits(root);
  console.info(
    `[GLB contenu] zone="${zone}" | racine="${root.name || "(sans nom)"}" | spawns=${JSON.stringify(Object.keys(spawns))} | portes=${JSON.stringify(doors.map((d) => d.g.name))} | colliders=${colliders.length}`,
  );
}
// ------------------------------------------------------------------ ascenseur et Hall Z-17
// Seuil de l'ascenseur (au sol) et côté où il s'ouvre, dans la zone chargée.
function seuilAscenseur() {
  if (zone === "hall") return { position: new THREE.Vector3(0, 0, -5 * echelleZone()), normale: new THREE.Vector3(0, 0, 1) };
  const d = doors.find((porte) => porte.g.name === PORTE_ASCENSEUR);
  if (!d) return null;
  return { position: d.c.clone().setY(d.c.y - d.h / 2), normale: d.n.clone(), porte: d };
}
// Le modèle du bunker ferme le couloir juste derrière la porte « Niveau suivant » :
// on retire ce mur de fond (décor et collision) là où passe le puits de l'ascenseur.
function degagerPuits(root) {
  const s = seuilAscenseur();
  if (!s) return;
  const E = ECHELLE_DECOR, v = new THREE.Vector3(), c = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry.computeBoundingBox();
    const zoneMur = new THREE.Box3().setFromCenterAndSize(c.copy(s.position).addScaledVector(s.normale, -2 * E), v.set(8 * E, 14 * E, 8 * E));
    if (!zoneMur.intersectsBox(new THREE.Box3().copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld))) return;
    const p = o.geometry.attributes.position, i0 = o.geometry.index;
    const total = i0 ? i0.count : p.count, garde = [];
    for (let i = 0; i < total; i += 3) {
      const abc = [0, 1, 2].map((k) => (i0 ? i0.getX(i + k) : i + k));
      c.set(0, 0, 0);
      for (const k of abc) c.add(v.fromBufferAttribute(p, k));
      c.divideScalar(3).applyMatrix4(o.matrixWorld).sub(s.position);
      const fond = -c.dot(s.normale) / E, cote = Math.abs(c.x * s.normale.z - c.z * s.normale.x) / E, haut = c.y / E;
      if (fond > 1.05 && fond < 4 && cote < 3.2 && haut > -1.2 && haut < 5) continue;
      garde.push(...abc);
    }
    if (garde.length === total) return;
    o.geometry = o.geometry.clone();
    o.geometry.setIndex(garde);
  });
}
function installerHall(root) {
  // La cage de l'ascenseur remplace l'ancien accès du modèle.
  const acces = root.getObjectByName("Acces_Niveau_Precedent");
  if (acces) {
    acces.visible = false;
    for (let i = colliders.length - 1; i >= 0; i--) {
      let p = colliders[i];
      while (p && p !== acces) p = p.parent;
      if (p) colliders.splice(i, 1);
    }
  }
  hall = creerHall({
    racine: root, scene, camera, renderer,
    message: (titre, texte) => { if (!transition && (texte || "").length < 90) toast(titre, texte); },
    surNote: ({ title, text }) => lireNote(title, text),
    surInventaire: (objets) => { inventaire = objets; },
  });
  if (etatHall) {
    hall.im.setState(etatHall);
    inventaire = etatHall.inventory || [];
    hall.im.update(10); // portes déjà ouvertes : sans rejouer leur animation
    hall.im.update(10);
  }
}
function lireNote(titre, texte) {
  if (interfaceOuverte()) return;
  for (const key in keys) keys[key] = false;
  if (document.pointerLockElement) document.exitPointerLock();
  sons.suspendre();
  document.getElementById("game-dialog-title").textContent = titre || "Note";
  const p = document.createElement("p");
  p.style.whiteSpace = "pre-line";
  p.textContent = texte || "";
  document.getElementById("game-dialog-content").replaceChildren(p);
  dialogue.showModal();
}
function majQueteHall() {
  if (zone !== "hall" || salleFinie) return;
  document.getElementById("quest-main").textContent = "Rétablir le courant, boîtier par boîtier, et ouvrir la grande porte.";
  document.getElementById("quest-optional").textContent = "Fouiller les cellules et lire les notes.";
}
// Prépare l'ascenseur de la zone chargée. joueurDedans : on arrive par la cabine.
async function installerAscenseur(joueurDedans) {
  ascenseur?.retirer();
  if (zone === "accueil") return;
  try {
    ascenseur ??= await creerAscenseur({
      scene, echelle: ECHELLE_DECOR, sons, arrive: arriveeAscenseur,
      volume: () => (reglages.master / 100) * (reglages.sfx / 100),
    });
  } catch (error) {
    return console.error("Ascenseur indisponible :", error);
  }
  const s = seuilAscenseur();
  if (!s) return console.error("Porte de l'ascenseur introuvable :", PORTE_ASCENSEUR);
  ascenseur.installer(zone, s.position, s.normale, joueurDedans, joueurDedans);
  // Une partie reprise dans la cabine doit pouvoir en sortir.
  if (!joueurDedans && walking && ascenseur.dansCage(pos)) {
    ascenseur.installer(zone, s.position, s.normale, true);
    yaw = ascenseur.placer(pos);
  }
  ascenseur.porte = s.porte;
  if (!pool.point.includes(ascenseur.lampe)) pool.point.push(ascenseur.lampe);
  for (const m of ascenseur.solides()) {
    if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
    if (!m.geometry.boundsTree) m.geometry.computeBoundsTree();
    colliders.push(m);
  }
}
// À mi-parcours, portes fermées : charger l'autre zone, puis la cabine finit son trajet.
function arriveeAscenseur(lieu) {
  const vers = lieu === "hall" ? "bunker" : "hall";
  changerZone(vers, () => {
    vy = 0;
    grounded = true;
    pitch = 0;
    if (ascenseur) yaw = ascenseur.placer(pos);
    else startWalk(vers === "hall" ? HALL.depart : "Spawn_Retour_Complexe");
    suiviDecontamination?.reinitialiserPassage();
    updateNear(pos, true);
  }, true);
}
// Prépare tout ce qui provoquerait une saccade à la première image pendant que
// l'écran de chargement est affiché : BVH des collisions, profil graphique (qui
// modifie les matériaux), sélection des lumières, puis compilation des shaders.
async function preparerRendu() {
  const debut = performance.now();
  for (const m of colliders) if (!m.geometry.boundsTree) m.geometry.computeBoundsTree();
  appliquerGraphismes(GFX);
  appliquerReglagesGraphiques(true);
  updatePool();
  ecran.etape("Préparation du rendu…", 90);
  try {
    await textures.appliquer(textures.etat().taille);
    await renderer.compileAsync(scene, camera);
    composer.render();
  } catch (error) {
    console.warn("Précompilation des shaders impossible :", error);
  }
  ecran.etape("Prêt", 100);
  console.info(`Zone ${zone} prête en ${Math.round(performance.now() - debut)} ms après le chargement du modèle.`);
}
function dechargerMonde() {
  if (!monde) return;
  memoriserPortes();
  quete = etatQuete();
  if (hall) {
    etatHall = hall.im.getState();
    hall.liberer();
    hall = null;
  }
  suiviDecontamination = undefined;
  scene.remove(monde);
  const texturesMonde = new Set();
  for (const m of MATS) {
    for (const v of [...Object.values(m), ...Object.values(m.userData.orig)]) if (v?.isTexture) texturesMonde.add(v);
    m.dispose();
  }
  monde.traverse((o) => {
    if (o.geometry) {
      o.geometry.disposeBoundsTree?.();
      o.geometry.dispose();
    }
    if (o.isLight) o.dispose?.();
  });
  textures.liberer(texturesMonde);
  MATS.clear();
  for (const groupe of [lob, fx, pool])
    for (const cle in groupe) {
      if (Array.isArray(groupe[cle])) groupe[cle].length = 0;
      else groupe[cle] = {};
    }
  anims.length = doors.length = colliders.length = near.length = 0;
  spawns = {};
  SORTIE.trig = SORTIE.c = portePassage = monde = null;
  envMode = "";
  poolT = 0;
}
const ecran = creerEcranChargement();
async function telecharger(nom) {
  ecran.ouvrir(nom);
  const { glb, octets } = ZONES[nom];
  const urlGlb = new URL(glb, location.href).href;
  console.info(`[GLB] zone="${nom}" -> ${urlGlb}`);
  // La taille connue sert de total : le serveur peut compresser le fichier.
  const gltf = await loader.loadAsync(glb, (e) => ecran.etape("Chargement du monde…", Math.min(85, (e.loaded / octets) * 85)));
  console.info(`[GLB chargé] zone="${nom}" | fichier="${glb}" | scène="${gltf.scene?.name || "(sans nom)"}" | enfants=${gltf.scene?.children?.length ?? 0}`);
  ecran.etape("Construction du décor…", 86);
  // Laisser l'écran s'afficher avant le travail qui bloque la page.
  await new Promise((suite) => setTimeout(suite, 60));
  return gltf;
}
async function demarrer() {
  let gltf;
  try {
    gltf = await telecharger(zone);
  } catch (error) {
    console.error("Impossible de charger la zone :", zone, error);
    return ecran.echec(demarrer);
  }
  installerMonde(gltf);
  await preparerRendu();
  afficherAccueil();
}
// Charge une autre zone derrière l'écran de chargement, puis y place le joueur.
async function changerZone(vers, placer, parAscenseur = false) {
  if (transition) return;
  transition = true;
  for (const key in keys) keys[key] = false;
  for (const action in actionsTactiles) actionsTactiles[action] = false;
  interaction.hidden = true;
  sons.suspendre();
  let gltf;
  try {
    gltf = await telecharger(vers);
  } catch (error) {
    console.error("Impossible de charger la zone :", vers, error);
    // La zone actuelle est encore en place : on peut réessayer sans rien perdre.
    return ecran.echec(() => {
      transition = false;
      changerZone(vers, placer, parAscenseur);
    });
  }
  dechargerMonde();
  zone = vers;
  installerMonde(gltf);
  appliquerPortes();
  if (parAscenseur) await installerAscenseur(true);
  placer();
  if (!parAscenseur) await installerAscenseur(false);
  walkStep(0);
  if (zone === "hall") majQueteHall();
  else if (etatQuete().terminee) afficherQueteTerminee();
  await preparerRendu();
  transition = false;
  enregistrerPartie();
  ecran.fermer();
}
function teleporterVersZone(cible, spawnNom = null) {
  if (transition || !ZONES[cible]) return;
  const spawn =
    spawnNom ||
    (cible === zone
      ? ZONES[cible].depart
      : ZONES[zone].vers === cible
        ? ZONES[zone].arrivee
        : ZONES[cible].depart);
  changerZone(cible, () => {
    startWalk(spawn);
    cooldownPassage = 1.2;
    if (cible === "bunker" && !etatQuete().terminee) {
      toast("Bunker Z-17", "Traversez la décontamination pour déverrouiller la sortie");
    }
  });
}
function franchirPassage() {
  const { vers, arrivee } = ZONES[zone];
  teleporterVersZone(vers, arrivee);
}
// Le joueur est dans l'embrasure de la porte de passage, battants ouverts.
function dansPassage() {
  const d = portePassage;
  if (!d || cooldownPassage > 0) return false;
  if (Math.abs(pos.y - (d.c.y - d.h / 2)) > 2.8 * ECHELLE_DECOR) return false;
  const dx = pos.x - d.c.x, dz = pos.z - d.c.z;
  if (Math.abs(dx * d.n.z - dz * d.n.x) > d.w * 0.65) return false;
  // Distance signée vers l'autre zone : le bunker est vers -Z, l'accueil vers +Z.
  const versAutreZone = (dx * d.n.x + dz * d.n.z) * (Math.sign(d.n.z) || 1) * (zone === "accueil" ? -1 : 1);
  // Battants ouverts dans l'embrasure, ou porte déjà dépassée : à basse fréquence
  // d'images, un sprint peut traverser l'embrasure entre deux images.
  return (d.k >= 0.65 && Math.abs(versAutreZone) < 1.1 * ECHELLE_DECOR) ||
    (versAutreZone > 0 && versAutreZone < 6 * ECHELLE_DECOR);
}
function afficherAccueil() {
  ecran.fermer();
  toast(
    "Z-17 - Départ",
    "Ouvre le porte-coffre (clic sur le volant), traverse le Sas-07 puis trouve la sortie du bunker",
  );
  {
    const ov = document.createElement("div");
    ov.className = "save-overlay";
    ov.innerHTML =
      '<form class="save-card"><h1>Z-17 - DÉPART</h1><p>VERSION FINALE 01</p><p>Lobby Gate 4 — devant le porte-coffre</p><label for="save-name">Nom d’utilisateur</label><input id="save-name" maxlength="32" autocomplete="username" required><p class="save-note">Sauvegarde locale : toute personne connaissant ce nom peut y accéder.</p><p class="save-error" role="alert"></p><button class="save-start" type="submit">▶ Commencer</button><button class="save-reset" type="button" disabled>Réinitialiser la progression</button></form>';
    const form = ov.querySelector("form");
    const champ = ov.querySelector("input");
    const erreur = ov.querySelector(".save-error");
    const b = ov.querySelector(".save-start");
    const reset = ov.querySelector(".save-reset");
    const t = (texte) => window.LastRefugeLangue ? window.LastRefugeLangue.t(texte) : texte;
    let sauvegarde = null;
    function actualiserSauvegarde() {
      erreur.textContent = "";
      sauvegarde = null;
      b.disabled = !champ.value.trim();
      reset.disabled = true;
      if (b.disabled) return;
      try {
        sauvegarde = creerSauvegardes(localStorage).lire(champ.value);
        reset.disabled = !sauvegarde;
        b.textContent = t(sauvegarde ? "▶ Continuer" : "▶ Commencer");
      } catch (error) {
        console.error("Impossible de lire la sauvegarde.", error);
        erreur.textContent = t("Impossible de lire la sauvegarde locale.");
        b.disabled = true;
        reset.disabled = false;
      }
    }
    champ.addEventListener("input", actualiserSauvegarde);
    reset.addEventListener("click", () => {
      if (!confirm(t("Supprimer définitivement la progression de cet utilisateur ?"))) return;
      try {
        creerSauvegardes(localStorage).supprimer(champ.value);
        actualiserSauvegarde();
      } catch (error) {
        console.error("Impossible de supprimer la sauvegarde.", error);
        erreur.textContent = t("Impossible de supprimer la sauvegarde locale.");
      }
    });
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      actualiserSauvegarde();
      if (b.disabled) return;
      utilisateurSauvegarde = champ.value.trim();
      ov.remove();
      if (sauvegarde) return restaurerPartie(sauvegarde);
      startWalk(ZONES[zone].depart);
      enregistrerPartie();
    });
    actualiserSauvegarde();
    document.body.append(ov);
  }
}
const loader = new GLTFLoader();
loader.setMeshoptDecoder(MeshoptDecoder);
textures.brancher(loader);
demarrer();

// Mode joueur : position des pieds, hauteur des yeux et rayon du corps en mètres.
const R = 0.25 * ECHELLE,
  STEP = 0.5 * ECHELLE,
  YEUX = 1.6 * ECHELLE,
  YEUX_ACCROUPI = 0.85 * ECHELLE,
  keys = {};
const endurance = creerEndurance();
let reglages = window.LastRefugeReglages.load();
let vueTroisieme = reglages.view !== "fp";
const avatarJoueur = buildCharacter();
avatarJoueur.visible = false;
avatarJoueur.scale.setScalar(ECHELLE);
scene.add(avatarJoueur);
const sons = creerSons(() => reglages);
camera.fov = reglages.fov;
camera.updateProjectionMatrix();
let distancePas = 0;
const settingsHost = document.getElementById("settings-host");
const dialogue = document.getElementById("game-dialog");
const interfaceOuverte = () => transition || !!hall?.occupe || !settingsHost.hidden || dialogue.open;
const optionsActives = new Set([
  "lang", "fov", "view", "graphicsPreset", "textureSize", "renderScale", "bloom", "brightness",
  "viewDistance", "lowEnd", "master", "sfx", "sensitivity", "invertY",
  "padModel", "padLookX", "padLookY", "padInvertY", "padDeadL", "padDeadR",
  "kb_forward", "kb_back", "kb_left", "kb_right", "kb_turnLeft", "kb_turnRight",
  "kb_sprint", "kb_jump", "kb_crouch", "kb_take", "kb_inventory", "kb_objectives", "kb_view",
  "pb_interact", "pb_crouch", "pb_sprint", "pb_inventory", "pb_objectives", "pb_view"
]);
const consoleReglages = window.LastRefugeReglages.mount(settingsHost, {
  context: "jeu",
  backLabel: "Reprendre",
  isOpen: () => !settingsHost.hidden,
  rowFilter: (row) => row.id && optionsActives.has(row.id),
  onBack: fermerParametres
});
const quitterPartie = document.createElement("button");
quitterPartie.type = "button";
quitterPartie.className = "rg-btn";
quitterPartie.textContent = window.LastRefugeLangue ? window.LastRefugeLangue.t("Quitter la partie") : "Quitter la partie";
quitterPartie.addEventListener("click", () => {
  enregistrerPartie();
  if (window.parent !== window) {
    window.parent.postMessage({ type: "lastrefuge-game-quit" }, window.location.origin);
  } else {
    window.location.href = "../../menu-et-accueil/html/info/info.html";
  }
});
settingsHost.querySelector("footer").prepend(quitterPartie);
function ouvrirParametres() {
  if (!walking || interfaceOuverte()) return;
  for (const key in keys) keys[key] = false;
  if (document.pointerLockElement) document.exitPointerLock();
  sons.suspendre();
  settingsHost.hidden = false;
  consoleReglages.refresh();
}
function fermerParametres() {
  settingsHost.hidden = true;
}
document.getElementById("menu-button").addEventListener("click", ouvrirParametres);
function ouvrirDialogue(type) {
  if (!walking || interfaceOuverte()) return;
  for (const key in keys) keys[key] = false;
  if (document.pointerLockElement) document.exitPointerLock();
  sons.suspendre();
  const titre = document.getElementById("game-dialog-title");
  const contenu = document.getElementById("game-dialog-content");
  contenu.replaceChildren();
  if (type === "inventory") {
    titre.textContent = "Inventaire";
    if (!inventaire.length) {
      const vide = document.createElement("p");
      vide.textContent = "Inventaire vide.";
      contenu.append(vide);
    }
    for (const objet of inventaire) {
      const ligne = document.createElement("p");
      ligne.textContent = objet.replace(/_/g, " ");
      contenu.append(ligne);
    }
  } else {
    titre.textContent = "Carnet de mission";
    for (const id of ["quest-complete", "quest-main", "quest-optional"]) {
      const source = document.getElementById(id);
      if (source.hidden) continue;
      const ligne = document.createElement("p");
      ligne.textContent = source.textContent;
      contenu.append(ligne);
    }
  }
  dialogue.showModal();
}
document.getElementById("game-dialog-close").addEventListener("click", () => dialogue.close());
const actionsManette = {};
const actionsTactiles = {};
const touche = (action) => !!actionsManette[action] || !!actionsTactiles[action] || (reglages["kb_" + action] || []).some((code) => keys[code]);
addEventListener("lastrefuge-reglages", () => {
  const vuePrecedente = reglages.view;
  reglages = window.LastRefugeReglages.load();
  if (reglages.view !== vuePrecedente) vueTroisieme = reglages.view !== "fp";
  sons.actualiser();
  camera.fov = reglages.fov;
  camera.updateProjectionMatrix();
  appliquerReglagesGraphiques();
  for (const key in keys) keys[key] = false;
  for (const action in actionsTactiles) actionsTactiles[action] = false;
});
let walking = false,
  yaw = 0,
  pitch = 0,
  crouch = false,
  vy = 0,
  grounded = false,
  locked = false,
  dragLook = null;
const pos = new THREE.Vector3(),
  rc = new THREE.Raycaster();
rc.layers.enableAll();
rc.firstHitOnly = true;
const cross = document.getElementById("cross");
const interaction = document.getElementById("interaction");
let near = [],
  nearT = 0;
let marchePhase = 0;
let utilisateurSauvegarde = "";
let tempsSauvegarde = 0;
let erreurSauvegardeSignalee = false;
const typesPortesSauvegardees = new Set(["vault_door", "door", "gate_swing", "boom_barrier"]);
function afficherQueteTerminee() {
  document.getElementById("quest-complete").hidden = false;
  document.getElementById("quest-main").textContent = salleFinie
    ? "Salle terminée. Exploration libre."
    : "Rejoindre la porte « Niveau suivant » au fond du bunker.";
  document.getElementById("quest-optional").textContent = "Explorer le sous-sol.";
  actualiserVoyantsSortie();
}
function terminerSalle() {
  if (salleFinie || interfaceOuverte()) return;
  salleFinie = true;
  afficherQueteTerminee();
  enregistrerPartie();
  for (const key in keys) keys[key] = false;
  if (document.pointerLockElement) document.exitPointerLock();
  sons.suspendre();
  document.getElementById("game-dialog-title").textContent = "Évasion réussie";
  const contenu = document.getElementById("game-dialog-content");
  const ligne = (texte) => {
    const p = document.createElement("p");
    p.textContent = texte;
    contenu.append(p);
    return p;
  };
  contenu.replaceChildren();
  ligne("Vous avez traversé le Sas-07 et trouvé la sortie du bunker.");
  if (Number.isFinite(tempsJeu)) {
    const s = Math.floor(tempsJeu);
    const temps = document.createElement("strong");
    temps.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
    const p = ligne("");
    const libelle = document.createElement("span");
    libelle.textContent = "Temps de jeu";
    p.append(libelle, " : ", temps);
  }
  const actions = document.createElement("div");
  actions.className = "end-actions";
  const bouton = (texte, action) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = texte;
    b.addEventListener("click", action);
    actions.append(b);
    return b;
  };
  const continuer = bouton("Continuer l’exploration", () => dialogue.close());
  bouton("Rejouer", () => {
    try {
      creerSauvegardes(localStorage).supprimer(utilisateurSauvegarde);
    } catch (error) {
      console.error("Impossible de supprimer la sauvegarde.", error);
      return toast("Impossible de supprimer la sauvegarde locale.", "");
    }
    // Sans nom, la fermeture de la page n'enregistre pas de nouveau la partie finie.
    utilisateurSauvegarde = "";
    location.reload();
  });
  bouton("Quitter la partie", () => quitterPartie.click());
  contenu.append(actions);
  dialogue.showModal();
  continuer.focus();
}
function memoriserPortes() {
  scene.traverse((o) => {
    if (typesPortesSauvegardees.has(o.userData.interactive))
      portesMemorisees.set(o.name, !!(o.userData.saveOpen ?? o.userData.open));
  });
}
function enregistrerPartie() {
  if (!utilisateurSauvegarde || !walking || !grounded || transition || !monde || ascenseur?.enRoute) return;
  memoriserPortes();
  const portes = [...portesMemorisees].map(([nom, ouverte]) => ({ nom, ouverte }));
  try {
    creerSauvegardes(localStorage).enregistrer(utilisateurSauvegarde, {
      version: 1, zone, echelle: ECHELLE_DECOR, position: pos.toArray(), yaw, pitch,
      ...etatQuete(), portes, salleFinie, temps: tempsJeu,
      hall: hall ? hall.im.getState() : etatHall
    });
    erreurSauvegardeSignalee = false;
  } catch (error) {
    console.error("Impossible d'enregistrer la partie.", error);
    if (!erreurSauvegardeSignalee) {
      toast("Sauvegarde impossible", "Vérifiez le stockage du navigateur.");
      erreurSauvegardeSignalee = true;
    }
  }
}
// Remet les portes de la zone chargée dans leur état mémorisé.
function appliquerPortes() {
  for (const [nom, ouverte] of portesMemorisees) {
    const porte = { nom, ouverte };
    const o = scene.getObjectByName(nom);
    if (!o || !typesPortesSauvegardees.has(o.userData.interactive)) continue;
    const u = o.userData;
    u.open = porte.ouverte;
    u.saveOpen = porte.ouverte;
    if (u.interactive === "vault_door") {
      o.rotation.y = porte.ouverte ? u.swing || -1.6 : 0;
      lob.bolts.forEach((b) => {
        let parent = b.parent;
        while (parent && parent !== o) parent = parent.parent;
        if (!parent) return;
        b.position.copy(b.userData.p0);
        if (porte.ouverte) {
          const d = b.userData.dir, c = b.userData.course;
          b.position.add(new THREE.Vector3(-d[0] * c, -d[1] * c, 0));
        }
      });
    } else if (u.interactive === "boom_barrier") {
      o.rotation.z = porte.ouverte ? u.open_angle : 0;
    } else {
      const base = u._r0 ?? (u._r0 = o.rotation.y);
      o.rotation.y = base + (porte.ouverte ? (u.interactive === "door" ? u.swing : -u.swing) : 0);
    }
  }
}
function restaurerPartie(etat) {
  quete = { dansZone: etat.dansZone, terminee: etat.terminee };
  salleFinie = etat.salleFinie === true;
  etatHall = etat.hall || null;
  tempsJeu = Number.isFinite(etat.temps) ? etat.temps : NaN;
  for (const { nom, ouverte } of etat.portes) portesMemorisees.set(nom, ouverte);
  appliquerPortes();
  if (etat.terminee) afficherQueteTerminee();
  const vers = zoneDeSauvegarde(etat, portePassage?.c.z / ECHELLE_DECOR);
  if (vers === zone) placerSauvegarde(etat);
  else changerZone(vers, () => placerSauvegarde(etat));
}
function placerSauvegarde(etat) {
  startWalk(ZONES[zone].depart);
  // Les sauvegardes antérieures à l'agrandissement sont à l'échelle 1.
  pos.fromArray(etat.position).multiplyScalar(ECHELLE_DECOR / (etat.echelle || 1));
  yaw = etat.yaw;
  pitch = etat.pitch;
  vy = 0;
  grounded = true;
  suiviDecontamination?.restaurer(etat);
  for (const porte of doors) {
    porte.update(pos, 0);
    if (porte.target === 1) porte.update(pos, 0.55);
  }
  scene.updateMatrixWorld(true);
  updateNear(pos, true);
}
addEventListener("pagehide", enregistrerPartie);
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) return;
  sons.suspendre();
  enregistrerPartie();
});
const _s = new THREE.Sphere();
const portesEnMouvement = new Set();
function updateNear(P, force, dt = 1 / 60) {
  // Limiter les tests de collision aux maillages proches plutôt qu'à tout le monde.
  // Le délai suit le temps réel, pas le nombre d'images (identique à 30 ou 144 Hz).
  if (!force && (nearT -= dt) > 0) return;
  nearT = 0.15;
  near = colliders.filter((m) => {
    // Un porte-coffre en mouvement balaie le sol : sans cela, il pousse le joueur
    // et le coince entre la porte et le mur.
    for (const porte of portesEnMouvement) {
      let p = m;
      while (p && p !== porte) p = p.parent;
      if (p) return false;
    }
    _s.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
    return _s.center.distanceTo(P) < _s.radius + 7 * ECHELLE_DECOR;
  });
}
const _solOrigine = new THREE.Vector3(),
  _solBas = new THREE.Vector3(0, -1, 0);
function floorAt(x, y, z, maxDown, list) {
  rc.set(_solOrigine.set(x, y, z), _solBas);
  rc.far = maxDown;
  const h = rc.intersectObjects(list || near, false)[0];
  return h ? h.point.y : null;
}
function startWalk(spawnName) {
  if (!colliders.length) return;
  // Une téléportation ne doit pas compter comme une traversée du sas.
  if (suiviDecontamination) suiviDecontamination.reinitialiserPassage();
  let ok = false;
  if (!spawnName) {
    const fy = floorAt(
      camera.position.x,
      camera.position.y,
      camera.position.z,
      80 * ECHELLE_DECOR,
      colliders,
    );
    if (fy !== null) {
      pos.set(camera.position.x, fy, camera.position.z);
      ok = true;
    }
  }
  if (!ok) {
    const s = spawns[spawnName || ZONES[zone].depart];
    if (s) {
      s.getWorldPosition(pos);
      const q = s.getWorldQuaternion(new THREE.Quaternion());
      const e = new THREE.Euler().setFromQuaternion(q, "YXZ");
      yaw = (s.userData.yaw || 0) + e.y;
    }
  } else {
    const d = new THREE.Vector3();
    camera.getWorldDirection(d);
    yaw = Math.atan2(-d.x, -d.z);
  }
  updateNear(pos, true);
  pitch = 0;
  vy = 0;
  walking = true;
  controls.enabled = false;
  cross.style.display = "block";
  renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
}
document.addEventListener("pointerlockchange", () => {
  locked = document.pointerLockElement === renderer.domElement;
});
addEventListener("keydown", (e) => {
  if (e.defaultPrevented) return;
  if (e.code === "Escape" && dialogue.open) {
    dialogue.close();
    e.preventDefault();
    return;
  }
  if (e.code === "Escape" && walking && !interfaceOuverte()) {
    ouvrirParametres();
    e.preventDefault();
    return;
  }
  if (interfaceOuverte()) return;
  keys[e.code] = true;
  if (walking && !e.repeat && (reglages.kb_inventory || []).includes(e.code)) {
    ouvrirDialogue("inventory");
    e.preventDefault();
    return;
  }
  if (walking && !e.repeat && (reglages.kb_objectives || []).includes(e.code)) {
    ouvrirDialogue("objectives");
    e.preventDefault();
    return;
  }
  if (walking && !e.repeat && (reglages.kb_view || []).includes(e.code)) {
    changerVue();
    e.preventDefault();
    return;
  }
  if (walking && !e.repeat && (reglages.kb_take || []).includes(e.code)) {
    interagir();
    e.preventDefault();
  }
  if (walking && !e.repeat && (reglages.kb_jump || []).includes(e.code)) {
    sauter();
    e.preventDefault();
  }
});
function sauter() {
  if (!walking || !grounded || crouch) return;
  grounded = false;
  vy = 4.2 * ECHELLE;
}
function changerVue() {
  vueTroisieme = !vueTroisieme;
  toast(vueTroisieme ? "Vue 3e personne" : "Vue 1re personne", "");
}
addEventListener("keyup", (e) => {
  keys[e.code] = false;
});
addEventListener("blur", () => {
  for (const key in keys) keys[key] = false;
});
addEventListener("mousemove", (e) => {
  if (!walking || transition) return;
  let mx = 0,
    my = 0;
  if (locked) {
    mx = e.movementX;
    my = e.movementY;
  } else if (dragLook) {
    mx = e.clientX - dragLook[0];
    my = e.clientY - dragLook[1];
    dragLook = [e.clientX, e.clientY];
  } else return;
  const sensibilite = reglages.sensitivity / 10;
  yaw -= mx * 0.0022 * sensibilite;
  pitch = Math.max(-1.45, Math.min(1.45, pitch - my * 0.0022 * sensibilite * (reglages.invertY ? -1 : 1)));
});
renderer.domElement.addEventListener("mousedown", (e) => {
  if (walking && !locked) dragLook = [e.clientX, e.clientY];
});
let regardTactile = null;
renderer.domElement.addEventListener("pointerdown", (e) => {
  if (walking && !interfaceOuverte() && e.pointerType === "touch") {
    regardTactile = { id: e.pointerId, x: e.clientX, y: e.clientY };
    renderer.domElement.setPointerCapture(e.pointerId);
  }
});
renderer.domElement.addEventListener("pointermove", (e) => {
  if (!regardTactile || regardTactile.id !== e.pointerId || interfaceOuverte()) return;
  const sensibilite = reglages.sensitivity / 10;
  yaw -= (e.clientX - regardTactile.x) * 0.0022 * sensibilite;
  pitch = THREE.MathUtils.clamp(pitch - (e.clientY - regardTactile.y) * 0.0022 * sensibilite * (reglages.invertY ? -1 : 1), -1.45, 1.45);
  regardTactile.x = e.clientX;
  regardTactile.y = e.clientY;
});
for (const evenement of ["pointerup", "pointercancel"]) {
  renderer.domElement.addEventListener(evenement, (e) => {
    if (regardTactile && regardTactile.id === e.pointerId) regardTactile = null;
  });
}
addEventListener("mouseup", () => (dragLook = null));
const _d = new THREE.Vector3(),
  _o = new THREE.Vector3(),
  _n = new THREE.Vector3();
function hitWall(o, dir, far) {
  rc.set(o, dir);
  rc.far = far;
  return rc.intersectObjects(near, false)[0];
}
function walkStep(dt) {
  updateNear(pos, false, dt);
  yaw += ((touche("turnLeft") ? 1 : 0) - (touche("turnRight") ? 1 : 0)) * 1.8 * dt;
  crouch = touche("crouch");
  const demandeSprint = touche("sprint");
  const peutCourir = !crouch && endurance.disponible(demandeSprint);
  const marche = 4.2 * ECHELLE;
  const sp = crouch ? marche * 0.45 : peutCourir ? marche * 1.5 : marche;
  const f =
      (touche("forward") ? 1 : 0) -
      (touche("back") ? 1 : 0),
    r =
      (touche("right") ? 1 : 0) -
      (touche("left") ? 1 : 0);
  let mv = new THREE.Vector3(
    -Math.sin(yaw) * f + Math.cos(yaw) * r,
    0,
    -Math.cos(yaw) * f - Math.sin(yaw) * r,
  );
  if (mv.lengthSq() > 0) mv.normalize().multiplyScalar(sp * dt);
  const hs = (crouch ? [0.35, 0.75] : [0.55, 1.1, 1.6]).map((h) => h * ECHELLE);
  // Retirer la composante qui entre dans un mur pour permettre le glissement.
  for (let pass = 0; pass < 2 && mv.lengthSq() > 1e-8; pass++) {
    const L = mv.length();
    _d.copy(mv).divideScalar(L);
    let blocked = false;
    for (const h of hs) {
      _o.set(pos.x, pos.y + h, pos.z);
      const hit = hitWall(_o, _d, L + R);
      if (hit && hit.face) {
        _n.copy(hit.face.normal)
          .transformDirection(hit.object.matrixWorld)
          .setY(0);
        if (_n.lengthSq() < 1e-6) continue;
        _n.normalize();
        if (_n.dot(_d) > 0) _n.negate();
        const into = mv.dot(_n);
        if (into < 0) {
          mv.addScaledVector(_n, -into);
          blocked = true;
        }
      }
    }
    if (!blocked) break;
  }
  const avant = pos.clone();
  pos.add(mv);
  for (let k = 0; k < 8; k++) {
    const a = (k * Math.PI) / 4;
    _d.set(Math.cos(a), 0, Math.sin(a));
    _o.set(pos.x, pos.y + 1.0 * ECHELLE, pos.z);
    const h = hitWall(_o, _d, R);
    if (h) pos.addScaledVector(_d, -(R - h.distance));
  }
  const distanceParcourue = Math.hypot(pos.x - avant.x, pos.z - avant.z);
  marchePhase += (distanceParcourue / ECHELLE) * 4.2;
  const court = peutCourir && distanceParcourue > 0.0001;
  endurance.avancer(dt, court, demandeSprint);
  sons.courir(court);
  if (grounded) {
    distancePas += distanceParcourue;
    if (distancePas >= 1.7 * ECHELLE) {
      distancePas = 0;
      sons.jouer("step");
    }
  }
  // N'écrire dans le DOM que si l'affichage change (évite un recalcul de style par image).
  const barreEndurance = document.getElementById("stamina-bar");
  const texteEndurance = document.getElementById("stamina-value");
  const restantArrondi = Math.round(endurance.etat.restant * 20) / 20;
  if (barreEndurance.value !== restantArrondi) barreEndurance.value = restantArrondi;
  const secondesEndurance = Math.ceil(endurance.etat.restant) + " s";
  if (texteEndurance.textContent !== secondesEndurance) texteEndurance.textContent = secondesEndurance;
  if (vy > 0) {
    _o.set(pos.x, pos.y + YEUX, pos.z);
    _d.set(0, 1, 0);
    const plafond = hitWall(_o, _d, vy * dt + 0.05 * ECHELLE);
    if (plafond) vy = Math.min(vy, Math.max(0, plafond.distance - 0.05 * ECHELLE) / dt);
  }
  // Rester sur le sol proche ; sinon appliquer la gravité.
  const fy = floorAt(
    pos.x,
    pos.y + STEP,
    pos.z,
    STEP + Math.max(0.3 * ECHELLE, -vy * dt + 0.05 * ECHELLE),
  );
  if (
    fy !== null &&
    (grounded || vy <= 0) &&
    pos.y - fy <= 0.32 * ECHELLE + -vy * dt
  ) {
    pos.y = fy;
    vy = 0;
    grounded = true;
  } else {
    grounded = false;
    vy -= 9.81 * ECHELLE * dt;
    pos.y += vy * dt;
    if (fy !== null && pos.y < fy) {
      pos.y = fy;
      vy = 0;
      grounded = true;
    }
    if (pos.y < -80 * ECHELLE_DECOR) {
      startWalk(ZONES[zone].depart);
    }
  }
  const eye = crouch ? YEUX_ACCROUPI : YEUX;
  camera.position.set(pos.x, pos.y + eye, pos.z);
  camera.quaternion.setFromEuler(new THREE.Euler(pitch, yaw, 0, "YXZ"));
  avatarJoueur.position.copy(pos);
  avatarJoueur.rotation.y = yaw + Math.PI;
  avatarJoueur.userData.setWalk(marchePhase, grounded && distanceParcourue > 0.0001 ? 1 : 0);
  avatarJoueur.userData.setCrouch(crouch ? 1 : 0);
  avatarJoueur.userData.setPitch(-pitch * 0.7);
  avatarJoueur.userData.update();
  avatarJoueur.visible = false;
  if (vueTroisieme) {
    const origine = camera.position.clone();
    const recul = new THREE.Vector3(0.45, 0.2, 3).multiplyScalar(ECHELLE).applyQuaternion(camera.quaternion);
    const distance = recul.length();
    const obstacle = hitWall(origine, recul.clone().normalize(), distance);
    const libre = obstacle ? Math.max(0, obstacle.distance - 0.15 * ECHELLE) : distance;
    camera.position.addScaledVector(recul, libre / distance);
    avatarJoueur.visible = libre > 0.75 * ECHELLE;
  }
}
const zonesPrechargees = new Set();
function prechargerZone(nom) {
  if (zonesPrechargees.has(nom)) return;
  zonesPrechargees.add(nom);
  const lien = document.createElement("link");
  lien.rel = "prefetch";
  lien.as = "fetch";
  lien.crossOrigin = "anonymous";
  lien.href = ZONES[nom].glb;
  document.head.append(lien);
}
// La porte redevient solide seulement quand le joueur n'est plus dans son volume.
function finirMouvement(door) {
  door.userData.busy = false;
  door.updateWorldMatrix(true, true);
  const boite = new THREE.Box3().setFromObject(door).expandByScalar(R);
  const liberer = () => {
    if (!portesEnMouvement.has(door)) return;
    if (boite.containsPoint(_o.set(pos.x, pos.y + ECHELLE, pos.z))) return setTimeout(liberer, 200);
    portesEnMouvement.delete(door);
    updateNear(pos, true);
  };
  liberer();
}
function vault(door) {
  const u = door.userData;
  if (u.busy) return;
  u.saveOpen = !u.open;
  // Le coffre mène au bunker : le télécharger dès maintenant raccourcit l'attente.
  if (u.saveOpen && ZONES[zone].vers) prechargerZone(ZONES[zone].vers);
  sons.jouer("door");
  u.busy = true;
  const debutMouvement = () => {
    portesEnMouvement.add(door);
    updateNear(pos, true);
  };
  const wheel = door.getObjectByName(u.wheel);
  if (u.open) {
    lob.spinning.push(...lob.gears);
    debutMouvement();
    tween(door.rotation, "y", 0, 2.6, () => {
      lob.bolts.forEach((b) =>
        tween(b, "position", b.userData.p0.clone(), 0.8),
      );
      lob.spinning.length = 0;
      u.open = false;
      finirMouvement(door);
      toast(door.name.replace(/_/g, " "), "Verrouillé");
    });
    toast(door.name.replace(/_/g, " "), "Fermeture");
    return;
  }
  toast(door.name.replace(/_/g, " "), "Déverrouillage…");
  lob.spinning.push(...lob.gears);
  const myBolts = lob.bolts.filter((b) => {
    let p = b.parent;
    while (p && p !== door) p = p.parent;
    return !!p;
  });
  const go = () => {
    debutMouvement();
    tween(door.rotation, "y", u.swing || -1.6, 3.2, () => {
      u.open = true;
      finirMouvement(door);
      lob.spinning.length = 0;
      toast(door.name.replace(/_/g, " "), "Ouvert");
    });
  };
  const retract = () => {
    if (!myBolts.length) return go();
    toast(door.name.replace(/_/g, " "), "Rétraction des verrous…");
    myBolts.forEach((b, i) => {
      const d = b.userData.dir,
        c = b.userData.course;
      tween(
        b,
        "position",
        b.userData.p0
          .clone()
          .add(new THREE.Vector3(-d[0] * c, -d[1] * c, 0)),
        1.1,
        i === 0 ? () => setTimeout(go, 150) : null,
      );
    });
  };
  if (wheel)
    tween(
      wheel.rotation,
      "z",
      wheel.rotation.z + Math.PI * 4,
      2.4,
      retract,
    );
  else retract();
}
const ray = new THREE.Raycaster(),
  mouse = new THREE.Vector2();
const PORTEE_INTERACTION = 4 * ECHELLE;
const HAUTEUR_INTERACTION = 1.75 * ECHELLE;
const ouvrables = new Set(["vault_wheel", "vault_door", "keypad", "vault_mechanism", "boom_barrier", "door", "gate_swing"]);
function objetVise() {
  // Le même rayon sert à l'indication et au clic : un mur bloque l'interaction.
  if (!walking) return null;
  if (hall) return hall.vise(new THREE.Vector3(pos.x, pos.y + (crouch ? YEUX_ACCROUPI : YEUX), pos.z), PORTEE_INTERACTION * 1.2);
  mouse.set(0, 0);
  ray.setFromCamera(mouse, camera);
  const yeux = new THREE.Vector3(pos.x, pos.y + (crouch ? YEUX_ACCROUPI : YEUX), pos.z);
  ray.far = Math.hypot(PORTEE_INTERACTION, HAUTEUR_INTERACTION) + camera.position.distanceTo(yeux);
  const hit = ray.intersectObjects(near, false).find((h) => {
    let p = h.object;
    while (p) {
      if (!p.visible || p.userData.collider) return false;
      p = p.parent;
    }
    return true;
  });
  if (!hit || Math.hypot(hit.point.x - yeux.x, hit.point.z - yeux.z) > PORTEE_INTERACTION ||
      Math.abs(hit.point.y - yeux.y) > HAUTEUR_INTERACTION) return objetProche(yeux);
  const versObjet = hit.point.clone().sub(yeux);
  const distanceObjet = versObjet.length();
  const obstruction = hitWall(yeux, versObjet.normalize(), Math.max(0, distanceObjet - 0.01 * ECHELLE));
  if (obstruction) return objetProche(yeux);
  let o = hit.object;
  while (o && !o.userData.interactive && !o.userData.animated) o = o.parent;
  return o || objetProche(yeux);
}
// Aide à la visée : la barrière ne mesure que quelques pixels à l'écran. Quand le
// rayon ne touche rien d'utile, on retient l'objet ouvrable le plus en face du
// joueur, à portée et sans mur devant.
const DEMI_ANGLE_AIDE = Math.cos(THREE.MathUtils.degToRad(35));
const _boite = new THREE.Box3(), _proche = new THREE.Vector3(), _vers = new THREE.Vector3();
function objetProche(yeux) {
  let choix = null, meilleur = DEMI_ANGLE_AIDE;
  const vus = new Set();
  for (const m of near) {
    let o = m;
    while (o && !ouvrables.has(o.userData.interactive)) o = o.parent;
    if (!o || vus.has(o)) continue;
    vus.add(o);
    _boite.setFromObject(o).clampPoint(yeux, _proche);
    const dx = _proche.x - yeux.x, dz = _proche.z - yeux.z, d = Math.hypot(dx, dz);
    if (d < 1e-3 || d > PORTEE_INTERACTION || Math.abs(_proche.y - yeux.y) > HAUTEUR_INTERACTION) continue;
    const face = (-Math.sin(yaw) * dx - Math.cos(yaw) * dz) / d;
    if (face <= meilleur) continue;
    const longueur = _vers.copy(_proche).sub(yeux).length();
    const mur = hitWall(yeux, _vers.divideScalar(longueur), Math.max(0, longueur - 0.05 * ECHELLE));
    let p = mur?.object;
    while (p && p !== o) p = p.parent;
    if (mur && !p) continue;
    meilleur = face;
    choix = o;
  }
  return choix;
}
let down;
renderer.domElement.addEventListener(
  "pointerdown",
  (e) => (down = [e.clientX, e.clientY]),
);
renderer.domElement.addEventListener("pointerup", (e) => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5)
    return;
  if (walking && !locked && e.pointerType !== "touch") {
    renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
  }
  interagir();
});
function interagir() {
  const o = objetVise();
  if (!o) return;
  if (hall) {
    sons.jouer("door");
    return hall.utiliser(o);
  }
  const u = o.userData;
  if (u.interactive === "auto_door")
    return toast(
      o.name.replace(/_/g, " "),
      `Porte automatique : approche-toi à ${(2.5 * ECHELLE_DECOR).toFixed(1).replace(".", ",")} m`,
    );
  if (u.interactive === "vault_wheel" || u.interactive === "vault_door") {
    let d = o;
    while (d && d.userData.interactive !== "vault_door") d = d.parent;
    if (d) vault(d);
    return;
  }
  if (u.interactive === "keypad") {
    const d = scene.getObjectByName(u.door);
    if (d) vault(d);
    return;
  }
  if (u.interactive === "vault_mechanism") {
    const d = scene.getObjectByName("Vault_Gate4_Porte");
    if (d) vault(d);
    return;
  }
  if (u.interactive === "boom_barrier") {
    u.open = !u.open;
    u.saveOpen = u.open;
    sons.jouer("door");
    tween(o.rotation, "z", u.open ? u.open_angle : 0, 1.2);
    toast("Barrière Gate 4", u.open ? "Levée" : "Baissée");
    return;
  }
  if (u.interactive === "door" || u.interactive === "gate_swing") {
    u.open = !u.open;
    u.saveOpen = u.open;
    sons.jouer("door");
    const base = u._r0 ?? (u._r0 = o.rotation.y);
    tween(
      o.rotation,
      "y",
      base +
        (u.open ? (u.interactive === "door" ? u.swing : -u.swing) : 0),
      1.2,
    );
    toast(o.name.replace(/_/g, " "), u.open ? "Ouvert" : "Fermé");
    return;
  }
  if (u.interactive === "vault")
    return toast(
      "Porte du coffre intérieur",
      "Derrière : le tunnel du lobby Gate 4",
    );
  const info = {
    holo_spin: "Table holographique — opérations centrales",
    fan: "Ventilateur de filtration",
    sparks: "Couplage de transfert d’énergie",
    robot_arm: "Bras robotisé",
    robot_idle: "Robot archiviste",
    turret: "Tourelle du poste interne",
    holo_pulse: "Schéma des générateurs",
    pod_glow: "Capsule de stase",
    uv_glow: "Réacteur UV",
  };
  toast(
    o.name.replace(/_/g, " "),
    info[u.animated] || u.interactive || "",
  );
}

// La manette utilise la même détection et les mêmes affectations que les menus du projet.
const manette = window.LastRefugeManette;
let accroupiManette = false, sprintManette = false;
manette.attach({
  menuActive: () => !walking || interfaceOuverte(),
  spatial: () => true,
  scope: () => dialogue.open ? dialogue : !settingsHost.hidden ? settingsHost : document,
  onMenu: () => { if (!settingsHost.hidden) fermerParametres(); },
  onFrame: (pad, { pressed, dt }) => {
    const axe = (v, zone) => Math.abs(v) < zone ? 0 : (v - Math.sign(v) * zone) / (1 - zone);
    const x = axe(pad.axes[0] || 0, reglages.padDeadL / 100);
    const y = axe(pad.axes[1] || 0, reglages.padDeadL / 100);
    const rx = axe(pad.axes[2] || 0, reglages.padDeadR / 100);
    const ry = axe(pad.axes[3] || 0, reglages.padDeadR / 100);
    const appui = (action, defaut) => {
      const i = manette.index(reglages["pb_" + action] || defaut);
      return i >= 0 && pressed(i);
    };
    actionsManette.forward = y < -0.35;
    actionsManette.back = y > 0.35;
    actionsManette.left = x < -0.35;
    actionsManette.right = x > 0.35;
    if (appui("crouch", "B")) accroupiManette = !accroupiManette;
    if (appui("sprint", "L3")) sprintManette = !sprintManette;
    if (Math.hypot(x, y) < 0.2 || endurance.etat.epuise) sprintManette = false;
    actionsManette.crouch = accroupiManette;
    actionsManette.sprint = sprintManette;
    yaw -= rx * Math.abs(rx) * reglages.padLookX * 0.55 * dt;
    pitch = THREE.MathUtils.clamp(pitch - ry * Math.abs(ry) * reglages.padLookY * 0.45 * dt * (reglages.padInvertY ? -1 : 1), -1.45, 1.45);
    if (appui("interact", "A")) interagir();
    if (appui("view", "R3")) changerVue();
    if (pressed(manette.BUTTONS.X)) sauter();
    if (appui("inventory", "LB")) ouvrirDialogue("inventory");
    if (appui("objectives", "RB")) ouvrirDialogue("objectives");
    if (pressed(manette.BUTTONS.MENU)) ouvrirParametres();
  }
});
addEventListener("gamepaddisconnected", () => {
  for (const action in actionsManette) actionsManette[action] = false;
  accroupiManette = false;
  sprintManette = false;
});

// Le joystick tactile alimente les mêmes actions que le clavier et la manette.
const stick = document.getElementById("touch-stick");
const stickKnob = stick.firstElementChild;
let stickPointer = null;
function mouvementTactile(e) {
  const rect = stick.getBoundingClientRect(), rayon = rect.width / 2;
  let x = e.clientX - rect.left - rayon, y = e.clientY - rect.top - rayon;
  const distance = Math.hypot(x, y);
  if (distance > rayon) { x *= rayon / distance; y *= rayon / distance; }
  stickKnob.style.transform = `translate(${x}px, ${y}px)`;
  actionsTactiles.forward = y < -rayon * 0.28;
  actionsTactiles.back = y > rayon * 0.28;
  actionsTactiles.left = x < -rayon * 0.28;
  actionsTactiles.right = x > rayon * 0.28;
}
stick.addEventListener("pointerdown", (e) => {
  if (!walking || interfaceOuverte()) return;
  stickPointer = e.pointerId;
  stick.setPointerCapture(e.pointerId);
  mouvementTactile(e);
});
stick.addEventListener("pointermove", (e) => { if (e.pointerId === stickPointer) mouvementTactile(e); });
for (const evenement of ["pointerup", "pointercancel", "lostpointercapture"]) {
  stick.addEventListener(evenement, (e) => {
    if (e.pointerId !== stickPointer) return;
    stickPointer = null;
    stickKnob.style.transform = "";
    for (const action of ["forward", "back", "left", "right"]) actionsTactiles[action] = false;
  });
}
document.querySelectorAll("#touch-actions button").forEach((bouton) => {
  bouton.addEventListener("pointerdown", (e) => {
    if (!walking || interfaceOuverte()) return;
    e.preventDefault();
    const action = bouton.dataset.action;
    if (action === "sprint") { actionsTactiles.sprint = true; bouton.setPointerCapture(e.pointerId); }
    else if (action === "crouch") actionsTactiles.crouch = !actionsTactiles.crouch;
    else if (action === "jump") sauter();
    else if (action === "view") changerVue();
    else if (action === "interact") interagir();
    else ouvrirDialogue(action);
  });
  for (const evenement of ["pointerup", "pointercancel", "lostpointercapture"]) {
    bouton.addEventListener(evenement, () => { if (bouton.dataset.action === "sprint") actionsTactiles.sprint = false; });
  }
});

const POOL_MAX = { point: 8, spot: 6 };
let poolT = 0;
const _lp = new THREE.Vector3();
function updatePool() {
  for (const k of ["point", "spot"]) {
    const L = pool[k];
    if (L.length <= POOL_MAX[k]) continue;
    L.forEach((l) => {
      l.getWorldPosition(_lp);
      l.userData._s =
        _lp.distanceTo(camera.position) - (l.distance || 20 * ECHELLE_DECOR) * 0.6;
    });
    L.slice()
      .sort((a, b) => a.userData._s - b.userData._s)
      .forEach((l, i) => (l.visible = i < POOL_MAX[k]));
  }
}
const clock = new THREE.Clock();
const _P = new THREE.Vector3();
let interactionTimer = 0;
let renduPauseRequis = true;
addEventListener("lastrefuge-reglages", () => (renduPauseRequis = true));
renderer.setAnimationLoop(() => {
  const ecoule = clock.getDelta(),
    dt = Math.min(ecoule, 0.05),
    t = clock.elapsedTime;
  if (document.hidden || transition) return;
  if (interfaceOuverte()) {
    // Le monde est figé pendant les menus : une seule image suffit, puis une
    // nouvelle seulement si un réglage ou la taille de la fenêtre change.
    if (renduPauseRequis) {
      renduPauseRequis = false;
      composer.render();
    }
    return;
  }
  renduPauseRequis = true;
  for (let i = anims.length - 1; i >= 0; i--) {
    const a = anims[i];
    a.t += dt;
    const k = Math.min(1, a.t / a.dur),
      e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    if (a.from.isVector3) a.obj[a.key].lerpVectors(a.from, a.to, e);
    else a.obj[a.key] = a.from + (a.to - a.from) * e;
    if (k >= 1) {
      anims.splice(i, 1);
      a.done && a.done();
    }
  }
  if (walking) {
    if (!salleFinie) tempsJeu += Math.min(ecoule, 1);
    walkStep(dt);
    // Le ciblage est actualisé périodiquement pour éviter un raycast à chaque image.
    if ((interactionTimer -= dt) <= 0) {
      interactionTimer = 0.15;
      const cible = objetVise();
      interaction.hidden = !cible || (!hall && !ouvrables.has(cible.userData.interactive));
    }
    // Seul le déplacement du joueur peut faire progresser la quête.
    if (suiviDecontamination && suiviDecontamination.avancer(pos)) {
      afficherQueteTerminee();
      prechargerZone("hall");
      toast("Quête terminée", "Décontamination franchie. Trouvez la sortie au fond du bunker.");
    }
    if ((tempsSauvegarde -= dt) <= 0) {
      tempsSauvegarde = 2;
      enregistrerPartie();
    }
  }
  if (walking) _P.copy(pos);
  else _P.copy(camera.position).setY(camera.position.y - YEUX);
  doors.forEach((d) => d.update(_P, dt));
  hall?.update(dt);
  if (ascenseur && walking) {
    ascenseur.update(dt, pos, !!ascenseur.porte && ascenseur.porte.k > 0.35);
    if (transition) return;
    camera.position.y += ascenseur.secousse;
  }
  cooldownPassage = Math.max(0, cooldownPassage - dt);
  if (walking && dansPassage()) return franchirPassage();
  if (
    walking &&
    hall &&
    !salleFinie &&
    hall.sortie(pos)
  )
    terminerSalle();
  // Sans ascenseur (modèle absent), la porte « Niveau suivant » termine la salle comme avant.
  if (
    walking &&
    !ascenseur &&
    SORTIE.c &&
    !salleFinie &&
    sortieOuverte() &&
    Math.hypot(pos.x - SORTIE.c.x, pos.z - SORTIE.c.z) < 1.4 * ECHELLE_DECOR &&
    Math.abs(pos.y + 1.4 * ECHELLE - SORTIE.c.y) < 1.6 * ECHELLE_DECOR
  )
    terminerSalle();
  if ((poolT -= dt) <= 0) {
    poolT = 0.25;
    updatePool();
    const c = camera.position,
      under = (c.z < -15.5 * ECHELLE_DECOR && c.y < 9 * ECHELLE_DECOR) || c.y < -1 * ECHELLE_DECOR,
      m = zone === "hall" ? "hall" : under ? "under" : "out";
    if (m !== envMode) {
      envMode = m;
      const E = ENV[m];
      scene.background.setHex(E.bg);
      scene.fog.color.setHex(E.fog);
      scene.fog.density = E.d / ECHELLE_DECOR;
      hemi.intensity = E.hemi;
      renderer.toneMappingExposure = E.exp * reglages.brightness / 100;
      lob.sky.forEach((o) => (o.visible = m !== "under"));
      // Masquer une lumière change le nombre de lumières et recompile les
      // 115 matériaux (saccade à l'entrée du bunker) : on l'éteint plutôt.
      lob.suns.forEach((l) => (l.intensity = m === "under" ? 0 : l.userData.intensite0));
    }
  }
  lob.beacons.forEach((b) => (b.rotation.y = t * 4));
  lob.spinning.forEach(
    (g, i) =>
      (g.rotation.z +=
        dt *
        (i % 2 ? -1.6 : 1.0) *
        (g.userData.teeth ? 24 / g.userData.teeth : 1)),
  );
  lob.dishes.forEach(
    (d) => (d.rotation.y = Math.sin(t * 0.15 + d.userData.phase) * 0.04),
  );
  fx.spin.forEach(
    (o) => (o.rotation.y += dt * (o.userData.speed || 0.2)),
  );
  fx.fan.forEach((o) => {
    const u = o.userData;
    u.axeV ??= new THREE.Vector3(...u.axis);
    o.rotateOnAxis(u.axeV, dt * (u.speed || 3));
  });
  const fl = Math.random();
  fx.sparks.forEach((o) => (o.visible = fl > 0.45));
  const ls = fx.lights.Point_Etincelles;
  if (ls) ls.intensity = (fl > 0.45 ? 5 + fl * 6 : 0.5) * ECHELLE_DECOR * ECHELLE_DECOR;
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
  fx.beams.forEach(
    (o) => (o.position.y = o.userData.p0.y + Math.sin(t * 2.4) * 1.05),
  );
  fx.scanners.forEach((o) => {
    const u = o.userData;
    if (!u.c) {
      u.c = o.getWorldPosition(new THREE.Vector3());
      u.ax = new THREE.Vector3(...u.axis)
        .applyQuaternion(
          o.parent.getWorldQuaternion(new THREE.Quaternion()),
        )
        .normalize();
    }
    const dx = _P.x - u.c.x,
      dz = _P.z - u.c.z,
      s = dx * u.ax.x + dz * u.ax.z,
      lat = Math.hypot(dx - s * u.ax.x, dz - s * u.ax.z),
      inside =
        Math.abs(s) < 0.45 * ECHELLE_DECOR &&
        lat < ((u.width || 2.6) / 2 + 0.1) * ECHELLE_DECOR &&
        Math.abs(_P.y - (u.c.y - 1.25 * ECHELLE_DECOR)) < 1 * ECHELLE_DECOR;
    if (inside && !u.hot) {
      u.hot = 2.2;
      toast("Portique scanner", "Scan OK — accès autorisé");
    }
    if (u.hot > 0) {
      u.hot -= dt;
      const g = u.hot > 0;
      ["Scan_Lampe", "Scan_Faisceau"].forEach((n) => {
        const m = fx.mats[n];
        if (m) {
          m.emissive.setRGB(g ? 0.15 : 1, g ? 1 : 0.15, g ? 0.3 : 0.08);
          if (n === "Scan_Faisceau")
            m.color.setRGB(g ? 0.2 : 1, g ? 1 : 0.2, g ? 0.35 : 0.1);
        }
      });
      if (!g) u.hot = 0;
    }
  });
  const M = fx.mats;
  if (M.Givre_Capsule)
    M.Givre_Capsule.emissiveIntensity = 0.5 + 0.15 * Math.sin(t * 1.3);
  if (M.Holo_Cyan)
    M.Holo_Cyan.emissiveIntensity = 1.6 + 0.4 * Math.sin(t * 3);
  if (M.Holo_Voile)
    M.Holo_Voile.emissiveIntensity = 0.45 + 0.2 * Math.sin(t * 2.1);
  if (M.Holo_Carte)
    M.Holo_Carte.emissiveIntensity = 1.4 + 0.25 * Math.sin(t * 1.7);
  if (M.UV_Bleu)
    M.UV_Bleu.emissiveIntensity =
      2.2 + 0.4 * Math.sin(t * 9) * Math.sin(t * 2.3);
  if (!walking) controls.update();
  composer.render();
});
addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
  renduPauseRequis = true;
});
