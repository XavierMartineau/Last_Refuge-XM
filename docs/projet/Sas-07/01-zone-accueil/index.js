import * as THREE from "three";
import { creerSuiviDecontamination } from "./quete.mjs";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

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
scene.background = new THREE.Color(0x0c1018);
scene.fog = new THREE.FogExp2(0x1a2230, 0.012);
const ENV = {
  out: { bg: 0x0c1018, fog: 0x1a2230, d: 0.012, hemi: 0.38, exp: 1.15 },
  under: { bg: 0x07090b, fog: 0x0b1016, d: 0.02, hemi: 0.32, exp: 1.0 },
};
let envMode = "";
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.14;
const hemi = new THREE.HemisphereLight(0x8a96ab, 0x1a1612, 0.38);
scene.add(hemi);
const camera = new THREE.PerspectiveCamera(
  60,
  innerWidth / innerHeight,
  0.05,
  400,
);
camera.position.set(0, 14, 40);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, -8);
controls.enableDamping = true;
controls.maxDistance = 160;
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

// =====================================================================================================
//  NIVEAU SUIVANT — à configurer ici quand le prochain niveau existera.
//  null  -> aucun niveau assigné : la porte « NIVEAU SUIVANT » reste verrouillée et ses voyants restent ROUGES.
//  Exemples :
//    const NIVEAU_SUIVANT = { nom:'Complexe Z-17 — Niveau 1', glb:'/_blob/xxxxxxxxxxxxxxxx', spawn:'Spawn_Depuis_Niveau_Precedent' };
//        -> charge ce .glb dans ce viewer et place le joueur sur le spawn indiqué
//    const NIVEAU_SUIVANT = { nom:'Niveau 2', lien:'https://claude.ai/artifact/xxxxxxxx' };
//        -> ouvre le viewer de ce niveau
// =====================================================================================================
const NIVEAU_SUIVANT = null;
const DANS_NIVEAU_SUIVANT =
  new URLSearchParams(location.search).get("niveau") === "suivant" &&
  !!(NIVEAU_SUIVANT && NIVEAU_SUIVANT.glb);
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
//  QUALITÉ GRAPHIQUE (textures) — à relier au paramètre « graphismes » du jeu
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
const TEXS = new Set(),
  MATS = new Set();
function texTaille(t, max) {
  const im0 = t.userData.img0;
  if (!im0) return;
  const w = im0.width,
    h = im0.height;
  if (Math.max(w, h) <= max) {
    if (t.image !== im0) {
      t.image = im0;
      t.needsUpdate = true;
    }
    return;
  }
  const C_ = t.userData.cache || (t.userData.cache = {});
  let c = C_[max];
  if (!c) {
    const k = max / Math.max(w, h);
    c = document.createElement("canvas");
    c.width = Math.max(4, Math.round(w * k));
    c.height = Math.max(4, Math.round(h * k));
    c.getContext("2d").drawImage(im0, 0, 0, c.width, c.height);
    C_[max] = c;
  }
  if (t.image !== c) {
    t.image = c;
    t.needsUpdate = true;
  }
}
function appliquerGraphismes(n) {
  const Q = GFX_NIVEAUX[n] || GFX_NIVEAUX.haute;
  GFX = GFX_NIVEAUX[n] ? n : "haute";
  try {
    localStorage.setItem("z17_gfx", GFX);
  } catch (e) {}
  TEXS.forEach((t) => {
    texTaille(t, Q.tex);
    t.anisotropy = Q.aniso;
  });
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
function enregistrerMateriau(m) {
  if (!m || MATS.has(m)) return;
  MATS.add(m);
  m.userData.orig = {
    normalMap: m.normalMap,
    roughnessMap: m.roughnessMap,
    metalnessMap: m.metalnessMap,
  };
  [
    "map",
    "emissiveMap",
    "roughnessMap",
    "metalnessMap",
    "normalMap",
    "aoMap",
    "alphaMap",
  ].forEach((k) => {
    const t = m[k];
    if (t && t.image && !t.userData.img0) {
      t.userData.img0 = t.image;
      TEXS.add(t);
    }
  });
}
window.Z17_GRAPHISMES = {
  niveaux: Object.keys(GFX_NIVEAUX),
  get: () => GFX,
  set: appliquerGraphismes,
};
addEventListener("message", (e) => {
  const d = e.data;
  if (d && d.type === "z17_graphismes" && GFX_NIVEAUX[d.niveau])
    appliquerGraphismes(d.niveau);
});
const PERF_TEX = 512,
  texDone = new WeakSet();
function shrink(t) {
  if (!t || texDone.has(t) || !t.image) return;
  texDone.add(t);
  const im = t.image,
    w = im.width,
    h = im.height;
  if (!w || !h || Math.max(w, h) <= PERF_TEX) return;
  const k = PERF_TEX / Math.max(w, h),
    c = document.createElement("canvas");
  c.width = Math.max(4, Math.round(w * k));
  c.height = Math.max(4, Math.round(h * k));
  c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
  t.image = c;
  t.needsUpdate = true;
}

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
    this.open_d = u.open_dist ?? 2.5;
    this.close_d = u.close_dist ?? 0.5;
    this.w = u.width || 2;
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
    if (this.g.userData.niveau_suivant && !NIVEAU_SUIVANT) {
      // aucun niveau assigné : porte verrouillée
      const d0 = Math.hypot(P.x - this.c.x, P.z - this.c.z);
      if (
        d0 < 2.5 &&
        Math.abs(P.y - (this.c.y - this.g.userData.height / 2)) < 2.2 &&
        (this.lockT = (this.lockT || 0) - dt) <= 0
      ) {
        this.lockT = 4;
        toast(
          "Niveau suivant",
          "Verrouillé — aucun niveau assigné pour l’instant",
        );
      }
      return;
    }
    const dx = P.x - this.c.x,
      dz = P.z - this.c.z,
      d = Math.hypot(dx, dz),
      s = dx * this.n.x + dz * this.n.z,
      near =
        Math.abs(P.y - (this.c.y - this.g.userData.height / 2)) < 2.2;
    if (this.target === 0) {
      if (!this.armed) {
        this.maxAbs = Math.max(this.maxAbs, Math.abs(s));
        if (d > this.open_d || Math.abs(s) < this.maxAbs - 0.3)
          this.armed = true;
      }
      if (this.armed && near && d <= this.open_d) {
        this.target = 1;
        this.side = Math.sign(s) || 1;
      }
    } else {
      if (Math.sign(s) !== this.side && Math.abs(s) >= this.close_d) {
        this.target = 0;
        this.armed = false;
        this.maxAbs = Math.abs(s);
      } // passé de 0,5 m : on referme derrière
      else if (d > this.open_d + 0.5 || !near) {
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
      this.leaves.forEach((l) =>
        l.position
          .copy(l.userData.p0)
          .add(new THREE.Vector3(...l.userData.slide).multiplyScalar(e)),
      );
    }
  }
}
// ------------------------------------------------------------------ chargement
const NIV = { trig: null, c: null, gone: false };
function allerNiveauSuivant() {
  if (NIV.gone || !NIVEAU_SUIVANT) return;
  NIV.gone = true;
  const f = document.createElement("div");
  f.style.cssText =
    "position:fixed;inset:0;background:#000;opacity:0;transition:opacity .8s;z-index:50;display:flex;align-items:center;justify-content:center;color:#ddd;font:600 18px system-ui";
  f.textContent =
    "Chargement : " + (NIVEAU_SUIVANT.nom || "niveau suivant") + "…";
  document.body.append(f);
  requestAnimationFrame(() => (f.style.opacity = "1"));
  setTimeout(() => {
    if (NIVEAU_SUIVANT.glb) {
      const q = new URLSearchParams(location.search);
      q.set("niveau", "suivant");
      location.search = q.toString();
    } else if (NIVEAU_SUIVANT.lien) {
      window.open(NIVEAU_SUIVANT.lien, "_blank");
      f.textContent =
        "Le niveau suivant s’est ouvert dans un nouvel onglet.";
      setTimeout(() => {
        f.remove();
        NIV.gone = false;
        if (walking) {
          const s = spawns.Spawn_Retour_Complexe;
          if (s) s.getWorldPosition(pos);
        }
      }, 2500);
    }
  }, 900);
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
function onLoaded(gltf) {
  const root = gltf.scene;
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
      fx.lights[o.name] = o;
      if (o.isPointLight) pool.point.push(o);
      if (o.isSpotLight) pool.spot.push(o);
      if (o.isDirectionalLight) lob.suns.push(o);
    }
    if (o.isMesh && o.material.name === "Ciel_Orage") {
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
    if (u.trigger && u.target_level === "niveau_suivant") NIV.trig = o;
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
        floorY: p.y - porte.userData.height / 2,
        width: porte.userData.width,
      };
    };
    suiviDecontamination = creerSuiviDecontamination(repere(porteVersBunker), repere(porteVersLobby));
  } else {
    console.error("Portes de décontamination introuvables dans le modèle.");
    document.getElementById("quest-main").textContent = "Suivi de la décontamination indisponible : portes introuvables.";
  }
  // Collisions : maillages visibles opaques et volumes invisibles dédiés au bunker.
  const SKIP =
    /^(Glass|Ciel_Orage|Brume|Holo|Vitre|Givre|Scan_Faisceau|Trace|Huile|Flaque|Mot_|Sign|Danger|Light|LED|Etincelle|UV_|Lampe|Feu|Panneau|Screen|Cell_Numbers|Blood|Floor_Decal|Floor_Dash|Stencil|Zone09|Banner)/;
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
  {
    const m = fx.mats.LED_Niveau;
    if (m) {
      const on = !!NIVEAU_SUIVANT;
      m.color.setRGB(0.05, 0.05, 0.05);
      m.emissive.setRGB(on ? 0.2 : 1, on ? 1 : 0.06, on ? 0.35 : 0.04);
    }
  }
  if (NIV.trig) NIV.c = NIV.trig.getWorldPosition(new THREE.Vector3());
  doors.forEach((d) =>
    d.leaves.forEach((l) =>
      l.traverse((c) => {
        if (c.isMesh) colliders.push(c);
      }),
    ),
  );
  setTimeout(() => appliquerGraphismes(GFX), 0);
  document.getElementById("load").remove();
  if (DANS_NIVEAU_SUIVANT) {
    toast(NIVEAU_SUIVANT.nom || "Niveau suivant", "Bienvenue");
    setTimeout(
      () =>
        startWalk(
          NIVEAU_SUIVANT.spawn || "Spawn_Depuis_Niveau_Precedent",
        ),
      300,
    );
    return;
  }
  toast(
    "Z-17 - Départ",
    "Ouvre le porte-coffre (clic sur le volant), puis passe la porte automatique au fond du tunnel",
  );
  {
    const ov = document.createElement("div");
    ov.style.cssText =
      "position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:radial-gradient(circle,rgba(0,0,0,.35),rgba(0,0,0,.8));z-index:40;font-family:system-ui;color:#eee";
    ov.innerHTML =
      '<div style="font:800 44px system-ui;letter-spacing:.08em;color:#f0c830">Z-17 - DÉPART</div><div style="opacity:.8">Lobby Gate 4 — devant le porte-coffre</div>';
    const b = document.createElement("button");
    b.textContent = "▶  Commencer";
    b.style.cssText =
      "font:700 20px system-ui;padding:12px 34px;border-radius:8px;border:2px solid #f0c830;background:#1b1a14;color:#f0c830;cursor:pointer";
    b.onclick = () => {
      ov.remove();
      startWalk("Spawn_Lobby");
    };
    ov.append(b);
    document.body.append(ov);
  }
}
class NoBlobTextures {
  constructor(parser) {
    this.parser = parser;
    this.name = "Z17_NO_BLOB";
    this.cache = new Map();
  }
  loadTexture(i) {
    const json = this.parser.json,
      def = json.textures[i],
      src = json.images[def.source];
    if (!src || src.bufferView === undefined) return null;
    if (this.cache.has(i)) return this.cache.get(i);
    const p = this.parser
      .getDependency("bufferView", src.bufferView)
      .then((buf) =>
        createImageBitmap(
          new Blob([buf], { type: src.mimeType || "image/png" }),
          {
            imageOrientation: "none",
            premultiplyAlpha: "none",
            colorSpaceConversion: "none",
          },
        ),
      )
      .then((bmp) => {
        const t = new THREE.Texture(bmp);
        t.flipY = false;
        t.wrapS = t.wrapT = THREE.RepeatWrapping;
        t.minFilter = THREE.LinearMipmapLinearFilter;
        t.anisotropy = Math.min(
          8,
          renderer.capabilities.getMaxAnisotropy(),
        );
        t.name = src.name || "";
        t.needsUpdate = true;
        return t;
      });
    this.cache.set(i, p);
    return p;
  }
}
const loader = new GLTFLoader();
loader.register((p) => new NoBlobTextures(p));
const SOURCES = DANS_NIVEAU_SUIVANT
  ? [NIVEAU_SUIVANT.glb]
  : ["z17_monde.glb"];
const prog = (e) => {
  if (e.total)
    lmsg.textContent = `Chargement… ${Math.round((e.loaded / e.total) * 100)} %`;
};
(function tryLoad(i) {
  if (i >= SOURCES.length) {
    lmsg.textContent = "Ouvre le fichier .glb pour l’afficher ici.";
    pick.style.display = "inline-block";
    return;
  }
  loader.load(SOURCES[i], onLoaded, prog, (error) => {
    console.error("Impossible de charger le monde :", SOURCES[i], error);
    tryLoad(i + 1);
  });
})(0);
file.onchange = () => {
  const f = file.files[0];
  if (f) f.arrayBuffer().then((buf) => loader.parse(buf, "", onLoaded));
};

// Mode joueur : position des pieds, hauteur des yeux et rayon du corps en mètres.
const R = 0.25,
  STEP = 0.5,
  keys = {};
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
const _s = new THREE.Sphere();
function updateNear(P, force) {
  // Limiter les tests de collision aux maillages proches plutôt qu'à tout le monde.
  if (!force && (nearT -= 1 / 60) > 0) return;
  nearT = 0.15;
  near = colliders.filter((m) => {
    _s.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
    return _s.center.distanceTo(P) < _s.radius + 7;
  });
}
function floorAt(x, y, z, maxDown, list) {
  rc.set(new THREE.Vector3(x, y, z), new THREE.Vector3(0, -1, 0));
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
      80,
      colliders,
    );
    if (fy !== null) {
      pos.set(camera.position.x, fy, camera.position.z);
      ok = true;
    }
  }
  if (!ok) {
    const s = spawns[spawnName || "Spawn_Lobby"];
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
  keys[e.code] = true;
  if (e.code === "KeyC" && walking && !e.repeat) crouch = !crouch;
});
addEventListener("keyup", (e) => {
  keys[e.code] = false;
});
addEventListener("blur", () => {
  for (const key in keys) keys[key] = false;
});
addEventListener("mousemove", (e) => {
  if (!walking) return;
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
  yaw -= mx * 0.0022;
  pitch = Math.max(-1.45, Math.min(1.45, pitch - my * 0.0022));
});
renderer.domElement.addEventListener("mousedown", (e) => {
  if (walking && !locked) dragLook = [e.clientX, e.clientY];
});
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
  updateNear(pos);
  const sp = crouch ? 1.5 : keys.ShiftLeft || keys.ShiftRight ? 6.0 : 3.2;
  const f =
      (keys.KeyW || keys.KeyZ || keys.ArrowUp ? 1 : 0) -
      (keys.KeyS || keys.ArrowDown ? 1 : 0),
    r =
      (keys.KeyD || keys.ArrowRight ? 1 : 0) -
      (keys.KeyA || keys.KeyQ || keys.ArrowLeft ? 1 : 0);
  let mv = new THREE.Vector3(
    -Math.sin(yaw) * f + Math.cos(yaw) * r,
    0,
    -Math.cos(yaw) * f - Math.sin(yaw) * r,
  );
  if (mv.lengthSq() > 0) mv.normalize().multiplyScalar(sp * dt);
  const hs = crouch ? [0.35, 0.75] : [0.55, 1.1, 1.6];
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
  pos.add(mv);
  for (let k = 0; k < 8; k++) {
    const a = (k * Math.PI) / 4;
    _d.set(Math.cos(a), 0, Math.sin(a));
    _o.set(pos.x, pos.y + 1.0, pos.z);
    const h = hitWall(_o, _d, R);
    if (h) pos.addScaledVector(_d, -(R - h.distance));
  }
  // Rester sur le sol proche ; sinon appliquer la gravité.
  const fy = floorAt(
    pos.x,
    pos.y + STEP,
    pos.z,
    STEP + Math.max(0.3, -vy * dt + 0.05),
  );
  if (
    fy !== null &&
    (grounded || vy <= 0) &&
    pos.y - fy <= 0.32 + -vy * dt
  ) {
    pos.y = fy;
    vy = 0;
    grounded = true;
  } else {
    grounded = false;
    vy -= 9.81 * dt;
    pos.y += vy * dt;
    if (fy !== null && pos.y < fy) {
      pos.y = fy;
      vy = 0;
      grounded = true;
    }
    if (pos.y < -80) {
      startWalk("Spawn_Lobby");
    }
  }
  const eye = crouch ? 0.85 : 1.6;
  camera.position.set(pos.x, pos.y + eye, pos.z);
  camera.quaternion.setFromEuler(new THREE.Euler(pitch, yaw, 0, "YXZ"));
}
function vault(door) {
  const u = door.userData;
  if (u.busy) return;
  u.busy = true;
  const wheel = door.getObjectByName(u.wheel);
  if (u.open) {
    lob.spinning.push(...lob.gears);
    tween(door.rotation, "y", 0, 2.6, () => {
      lob.bolts.forEach((b) =>
        tween(b, "position", b.userData.p0.clone(), 0.8),
      );
      lob.spinning.length = 0;
      u.open = false;
      u.busy = false;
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
  const go = () =>
    tween(door.rotation, "y", u.swing || -1.6, 3.2, () => {
      u.open = true;
      u.busy = false;
      lob.spinning.length = 0;
      toast(door.name.replace(/_/g, " "), "Ouvert");
    });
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
const ouvrables = new Set(["vault_wheel", "vault_door", "keypad", "vault_mechanism", "boom_barrier", "door", "gate_swing"]);
ray.far = 3;
function objetVise() {
  // Le même rayon sert à l'indication et au clic : un mur bloque l'interaction.
  if (!walking) return null;
  mouse.set(0, 0);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObjects(near, false).find((h) => {
    let p = h.object;
    while (p) {
      if (!p.visible || p.userData.collider) return false;
      p = p.parent;
    }
    return true;
  });
  if (!hit) return null;
  let o = hit.object;
  while (o && !o.userData.interactive && !o.userData.animated) o = o.parent;
  return o;
}
let down;
renderer.domElement.addEventListener(
  "pointerdown",
  (e) => (down = [e.clientX, e.clientY]),
);
renderer.domElement.addEventListener("pointerup", (e) => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5)
    return;
  if (walking && !locked) {
    renderer.domElement.requestPointerLock?.()?.catch?.(() => {});
  }
  const o = objetVise();
  if (!o) return;
  const u = o.userData;
  if (u.interactive === "auto_door")
    return toast(
      o.name.replace(/_/g, " "),
      "Porte automatique : approche-toi à 2,5 m",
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
    tween(o.rotation, "z", u.open ? u.open_angle : 0, 1.2);
    toast("Barrière Gate 4", u.open ? "Levée" : "Baissée");
    return;
  }
  if (u.interactive === "door" || u.interactive === "gate_swing") {
    u.open = !u.open;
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
        _lp.distanceTo(camera.position) - (l.distance || 20) * 0.6;
    });
    L.slice()
      .sort((a, b) => a.userData._s - b.userData._s)
      .forEach((l, i) => (l.visible = i < POOL_MAX[k]));
  }
}
const clock = new THREE.Clock();
const _P = new THREE.Vector3();
let interactionTimer = 0;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05),
    t = clock.elapsedTime;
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
    walkStep(dt);
    // Le ciblage est actualisé périodiquement pour éviter un raycast à chaque image.
    if ((interactionTimer -= dt) <= 0) {
      interactionTimer = 0.15;
      const cible = objetVise();
      interaction.hidden = !cible || !ouvrables.has(cible.userData.interactive);
    }
    // Seul le déplacement du joueur peut faire progresser la quête.
    if (suiviDecontamination && suiviDecontamination.avancer(pos)) {
      document.getElementById("quest-complete").hidden = false;
      document.getElementById("quest-main").textContent = "Aller au prochain niveau.";
      document.getElementById("quest-optional").textContent = "Explorer le sous-sol.";
      toast("Quête terminée", "Décontamination franchie. Aller au prochain niveau.");
    }
  }
  if (walking) _P.copy(pos);
  else _P.copy(camera.position).setY(camera.position.y - 1.6);
  doors.forEach((d) => d.update(_P, dt));
  if (
    walking &&
    NIV.c &&
    NIVEAU_SUIVANT &&
    !NIV.gone &&
    Math.hypot(pos.x - NIV.c.x, pos.z - NIV.c.z) < 1.4 &&
    Math.abs(pos.y + 1.4 - NIV.c.y) < 1.6
  )
    allerNiveauSuivant();
  if ((poolT -= dt) <= 0) {
    poolT = 0.25;
    updatePool();
    const c = camera.position,
      under = (c.z < -15.5 && c.y < 9) || c.y < -1,
      m = under ? "under" : "out";
    if (m !== envMode) {
      envMode = m;
      const E = ENV[m];
      scene.background.setHex(E.bg);
      scene.fog.color.setHex(E.fog);
      scene.fog.density = E.d;
      hemi.intensity = E.hemi;
      renderer.toneMappingExposure = E.exp;
      lob.sky.forEach((o) => (o.visible = !under));
      lob.suns.forEach((l) => (l.visible = !under));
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
  fx.fan.forEach((o) =>
    o.rotateOnAxis(
      new THREE.Vector3(...o.userData.axis),
      dt * (o.userData.speed || 3),
    ),
  );
  const fl = Math.random();
  fx.sparks.forEach((o) => (o.visible = fl > 0.45));
  const ls = fx.lights.Point_Etincelles;
  if (ls) ls.intensity = fl > 0.45 ? 5 + fl * 6 : 0.5;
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
        Math.abs(s) < 0.45 &&
        lat < u.width / 2 + 0.1 &&
        Math.abs(_P.y - (u.c.y - 1.25)) < 1;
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
});
