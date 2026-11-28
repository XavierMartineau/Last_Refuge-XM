// =====================================================================================
//  Z-17 ARÈNE — rendu des 75 zombies / mutants + barres de vie au-dessus de la tête
//  • Corps « rigides articulés » (10 pièces) dessinés en InstancedMesh : ~60 appels de dessin pour TOUTE la horde.
//  • Animations procédurales (marche, course, attaque, recul, mort) calculées seulement pour les zombies mis à jour (LOD).
//  • Barres de vie + texte « PV / max » en 2 appels de dessin (shader billboard, cachées derrière les murs par le z-buffer,
//    taille adaptée à la distance).
// =====================================================================================
import * as THREE from 'three';
import { ZombieSim, ZOMBIE_TYPES } from './z17_zombie_sim.js';

const PARTS = ['torso', 'head', 'armL', 'armR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'eyes', 'spikes'];
const SKIN = { classique: 0x8d9a78, rapide: 0x9aa08a, massif: 0x7c8a6a, mutant: 0x8a6f72, mutant_special: 0x6d5560 };
const CLOTH = [0x3b4a5a, 0x5b4636, 0x4c5640, 0x6b6b6b, 0x2c2c30, 0x7a3a30, 0x5a5a48, 0x3e4f3a];
const PANTS = [0x2e3540, 0x3a3328, 0x2b2b2b, 0x43493a];

function grimeTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const im = g.createImageData(128, 128);
  for (let i = 0; i < 128 * 128; i++) {
    const n = 200 + Math.random() * 55 - (Math.random() < .06 ? 120 : 0);
    const blood = Math.random() < .03;
    im.data[i * 4] = blood ? 140 : n; im.data[i * 4 + 1] = blood ? 25 : n * .97; im.data[i * 4 + 2] = blood ? 20 : n * .92; im.data[i * 4 + 3] = 255;
  }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

function partGeometry(part, type) {
  const big = type === 'massif' ? 1.25 : type === 'mutant_special' ? 1.15 : 1;
  const mut = type === 'mutant' || type === 'mutant_special';
  let g;
  switch (part) {
    case 'torso': g = new THREE.BoxGeometry(.95 * big, 1.25, .55 * big, 1, 2, 1); g.translate(0, .62, 0);
      { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (y > .6 ? 1 : .82)); } }  // épaules plus larges
      break;
    case 'head': g = new THREE.SphereGeometry(.32, 8, 6); g.scale(1, 1.12, 1.02); g.translate(0, .3, 0);
      if (mut) { const p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getX(i) > .1) p.setX(i, p.getX(i) * 1.35); }       // crâne déformé
      break;
    case 'armL': case 'armR': g = new THREE.CapsuleGeometry(.12 * big, .55, 2, 6); g.translate(0, -.38, 0); break;
    case 'foreL': case 'foreR': {
      const k = part === 'foreR' && mut ? 1.8 : 1;                                                         // bras mutant énorme
      g = new THREE.CapsuleGeometry(.1 * big * k, .55 * (k > 1 ? 1.25 : 1), 2, 6); g.translate(0, -.36 * (k > 1 ? 1.25 : 1), 0);
      if (k > 1) { const c = new THREE.ConeGeometry(.12, .45, 5); c.translate(.12, -.95, .1); c.rotateZ(.3); g = mergeSimple([g, c]); }
      break; }
    case 'thighL': case 'thighR': g = new THREE.CapsuleGeometry(.16 * big, .6, 2, 6); g.translate(0, -.45, 0); break;
    case 'shinL': case 'shinR': g = new THREE.CapsuleGeometry(.13 * big, .62, 2, 6); g.translate(0, -.42, 0); break;
    case 'eyes': { const a = new THREE.SphereGeometry(.045, 6, 4), b = a.clone(); a.translate(-.11, .34, .27); b.translate(.11, .34, .27); g = mergeSimple([a, b]); break; }
    case 'spikes': { const list = []; for (let i = 0; i < 7; i++) { const c = new THREE.ConeGeometry(.08, .45 + (i % 3) * .15, 5); c.rotateX(-1.1);
      c.translate(((i % 3) - 1) * .22, .45 + Math.floor(i / 3) * .3, -.32); list.push(c); } g = mergeSimple(list); break; }
  }
  return g;
}
function mergeSimple(geos) {                                     // fusion minimale (position / normal / uv) sans dépendre des addons
  const out = new THREE.BufferGeometry(); const P = [], N = [], U = [], I = []; let off = 0;
  for (const g0 of geos) { const g = g0.index ? g0 : g0; const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); U.push(u ? u.getX(i) : 0, u ? u.getY(i) : 0); }
    if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + off); else for (let i = 0; i < p.count; i++) I.push(i + off);
    off += p.count; }
  out.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); out.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  out.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); out.setIndex(I); return out;
}

// ---------------------------------------------------------------- barres de vie (shader billboard instancié)
const BAR_VS = `
attribute vec3 iPos; attribute float iHp; attribute float iShow;
uniform vec2 uSize; uniform float uK, uMin, uMax, uFar;
varying vec2 vUv; varying float vHp;
void main(){
  vUv = uv; vHp = iHp;
  vec4 mv = modelViewMatrix * vec4(iPos, 1.0); float d = -mv.z;
  if (iShow < .5 || d < .3 || d > uFar) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float s = clamp(d * uK, uMin, uMax);
  mv.xy += position.xy * uSize * s;
  gl_Position = projectionMatrix * mv;
}`;
const BAR_FS = `
varying vec2 vUv; varying float vHp;
void main(){
  float bx = .035, by = .18;
  if (vUv.x < bx || vUv.x > 1. - bx || vUv.y < by || vUv.y > 1. - by) { gl_FragColor = vec4(.03, .03, .03, 1.); return; }
  float x = (vUv.x - bx) / (1. - 2. * bx);
  vec3 col = x < vHp ? mix(vec3(.85, .12, .08), mix(vec3(.95, .75, .1), vec3(.25, .85, .2), smoothstep(.45, .8, vHp)), smoothstep(.15, .5, vHp)) : vec3(.22, .05, .05);
  gl_FragColor = vec4(col, 1.);
}`;
const TXT_VS = `
attribute vec3 iPos; attribute float iOff; attribute float iChar; attribute float iShow;
uniform vec2 uChar; uniform float uK, uMin, uMax, uFar, uRise;
varying vec2 vUv; varying float vChar;
void main(){
  vUv = uv; vChar = iChar;
  vec4 mv = modelViewMatrix * vec4(iPos, 1.0); float d = -mv.z;
  if (iShow < .5 || iChar < -.5 || d < .3 || d > uFar * .6) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float s = clamp(d * uK, uMin, uMax);
  mv.xy += (position.xy * uChar + vec2(iOff * uChar.x * .82, uRise)) * s;
  gl_Position = projectionMatrix * mv;
}`;
const TXT_FS = `
uniform sampler2D uAtlas; varying vec2 vUv; varying float vChar;
void main(){
  vec4 t = texture2D(uAtlas, vec2((vChar + vUv.x) / 12.0, vUv.y));
  if (t.a < .5) discard;
  gl_FragColor = vec4(t.rgb, 1.);
}`;
function glyphAtlas() {
  const c = document.createElement('canvas'); c.width = 12 * 48; c.height = 64; const g = c.getContext('2d');
  g.font = 'bold 50px monospace'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  '0123456789/ '.split('').forEach((ch, i) => { g.lineWidth = 9; g.strokeStyle = '#000'; g.strokeText(ch, i * 48 + 24, 34); g.fillStyle = '#fff'; g.fillText(ch, i * 48 + 24, 34); });
  const t = new THREE.CanvasTexture(c); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t;
}
const MAXC = 11;

/**
 * Horde complète : simulation + rendu + barres de vie.
 * @param {object} o
 * @param {THREE.Scene} o.scene  @param {THREE.Camera} o.camera
 * @param {Array} o.spawns   [{x, z, type, yaw}]   (voir spawnsFromGLB dans z17_arena.js)
 * @param {Array} [o.obstacles]  [{minX, minZ, maxX, maxZ}]
 * @param {object} [o.bounds]    {minX, minZ, maxX, maxZ}
 * @param {object} o.hooks   voir ZombieSim (getPlayerPosition, damagePlayer, onKill, …)
 * @param {number} [o.weaponDamage]  dégâts d'UN tir de l'arme du joueur → PV des zombies (voir HITS_TO_KILL)
 */
export class ZombieHorde {
  constructor({ scene, camera, spawns, obstacles = [], bounds = null, hooks = {}, groundY = 0, weaponDamage = null }) {
    this.scene = scene; this.camera = camera; this.groundY = groundY;
    this.sim = new ZombieSim({ spawns, obstacles, bounds, hooks, weaponDamage });
    this.group = new THREE.Group(); this.group.name = 'Horde_Zombies'; scene.add(this.group);
    const grime = grimeTexture();
    // --- un InstancedMesh par (type, pièce)
    this.byType = {};
    for (const type of Object.keys(ZOMBIE_TYPES)) {
      const list = this.sim.zombies.filter(z => z.type === type); if (!list.length) continue;
      const meshes = {};
      for (const part of PARTS) {
        if (part === 'spikes' && type !== 'mutant' && type !== 'mutant_special') continue;
        const mat = part === 'eyes'
          ? new THREE.MeshBasicMaterial({ color: type.startsWith('mutant') ? 0xff3010 : 0xd8d0a0 })
          : new THREE.MeshStandardMaterial({ map: grime, roughness: .88, metalness: 0 });
        const m = new THREE.InstancedMesh(partGeometry(part, type), mat, list.length);
        m.name = `Zombie_${type}_${part}`; m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        m.castShadow = false; m.receiveShadow = false; this.group.add(m); meshes[part] = m;
      }
      list.forEach((z, i) => { z.slot = i; });
      this.byType[type] = { list, meshes };
    }
    // couleurs par zombie (peau / vêtements / pantalon) + mémorisation pour le flash rouge
    for (const z of this.sim.zombies) {
      const skin = new THREE.Color(SKIN[z.type]).offsetHSL(0, 0, (Math.random() - .5) * .08);
      z.cSkin = skin; z.cCloth = new THREE.Color(CLOTH[Math.floor(Math.random() * CLOTH.length)]).multiplyScalar(.8 + Math.random() * .3);
      z.cPants = new THREE.Color(PANTS[Math.floor(Math.random() * PANTS.length)]);
      if (z.type === 'mutant' || z.type === 'mutant_special') z.cCloth = skin.clone().multiplyScalar(.8);
      this.paint(z, false);
    }
    // --- barres de vie + texte PV/max
    const n = this.sim.zombies.length;
    const bg = new THREE.InstancedBufferGeometry(); bg.copy(new THREE.PlaneGeometry(1, 1)); bg.instanceCount = n;
    this.aPos = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.aHp = new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1), 1).setUsage(THREE.DynamicDrawUsage);
    this.aShow = new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1), 1).setUsage(THREE.DynamicDrawUsage);
    bg.setAttribute('iPos', this.aPos); bg.setAttribute('iHp', this.aHp); bg.setAttribute('iShow', this.aShow);
    const common = { uK: { value: .02 }, uMin: { value: .55 }, uMax: { value: 2.4 }, uFar: { value: 150 } };
    this.barMat = new THREE.ShaderMaterial({ vertexShader: BAR_VS, fragmentShader: BAR_FS, uniforms: { ...common, uSize: { value: new THREE.Vector2(1.5, .2) } }, depthTest: true, depthWrite: false });
    this.bars = new THREE.Mesh(bg, this.barMat); this.bars.frustumCulled = false; this.bars.renderOrder = 10; this.bars.name = 'Barres_Vie_Zombies'; this.group.add(this.bars);
    const tg = new THREE.InstancedBufferGeometry(); tg.copy(new THREE.PlaneGeometry(1, 1)); tg.instanceCount = n * MAXC;
    this.tPos = new THREE.InstancedBufferAttribute(new Float32Array(n * MAXC * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.tOff = new THREE.InstancedBufferAttribute(new Float32Array(n * MAXC), 1);
    this.tChr = new THREE.InstancedBufferAttribute(new Float32Array(n * MAXC).fill(-1), 1).setUsage(THREE.DynamicDrawUsage);
    this.tShow = new THREE.InstancedBufferAttribute(new Float32Array(n * MAXC).fill(1), 1).setUsage(THREE.DynamicDrawUsage);
    tg.setAttribute('iPos', this.tPos); tg.setAttribute('iOff', this.tOff); tg.setAttribute('iChar', this.tChr); tg.setAttribute('iShow', this.tShow);
    this.txtMat = new THREE.ShaderMaterial({ vertexShader: TXT_VS, fragmentShader: TXT_FS, depthTest: true, depthWrite: false,
      uniforms: { ...common, uChar: { value: new THREE.Vector2(.16, .2) }, uRise: { value: .24 }, uAtlas: { value: glyphAtlas() } } });
    this.text = new THREE.Mesh(tg, this.txtMat); this.text.frustumCulled = false; this.text.renderOrder = 11; this.text.name = 'Texte_PV_Zombies'; this.group.add(this.text);
    for (const z of this.sim.zombies) this.writeText(z);
    // matrices de travail
    this._m = Array.from({ length: 16 }, () => new THREE.Matrix4());
    this._q = new THREE.Quaternion(); this._v = new THREE.Vector3(); this._s = new THREE.Vector3(); this._e = new THREE.Euler();
    for (const z of this.sim.zombies) this.pose(z);
    this.flushMeshes(true);
  }

  // ---------------------------------------------------------------- API combat (à appeler depuis le système d'armes existant)
  activate() { this.sim.activate(); }
  /** @returns {{zombie, distance, point:THREE.Vector3, part}|null} */
  raycast(origin, direction, maxDist = Infinity) {
    const h = this.sim.raycast(origin.x, origin.y - this.groundY, origin.z, direction.x, direction.y, direction.z, maxDist);
    return h ? { ...h, point: new THREE.Vector3(h.point.x, h.point.y + this.groundY, h.point.z) } : null;
  }
  damage(zombie, amount, opts) { const z = typeof zombie === 'number' ? this.sim.zombies[zombie] : zombie; const k = this.sim.damage(z, amount, opts); this.writeText(z); return k; }
  damageRadius(point, radius, amount) { const l = this.sim.damageRadius(point.x, point.z, radius, amount); l.forEach(z => this.writeText(z)); return l; }
  get stats() { return this.sim.stats(); }
  /** À appeler si le joueur change d'arme / d'amélioration : les PV (et le texte « PV/max ») suivent. */
  setWeaponDamage(d) { this.sim.setWeaponDamage(d); for (const z of this.sim.zombies) this.writeText(z); }

  // ---------------------------------------------------------------- boucle
  update(dt) {
    this.sim.update(dt);
    for (const z of this.sim.zombies) {
      if (z.flashT > 0 || z._flashing) { const on = z.flashT > 0; if (on !== z._flashing) { this.paint(z, on); z._flashing = on; } }
      if (z.state === 'dead' && !z._deadText) { z._deadText = true; this.writeText(z); }
      if (z.dirty || z.state === 'dead') this.pose(z);
    }
    this.flushMeshes();
  }

  writeText(z) {
    const s = z.state === 'dead' ? '' : `${Math.ceil(z.hp)}/${z.maxHp}`, base = z.id * MAXC;
    for (let k = 0; k < MAXC; k++) {
      const ch = k < s.length ? '0123456789/ '.indexOf(s[k]) : -1;
      this.tChr.setX(base + k, ch); this.tOff.setX(base + k, k - (s.length - 1) / 2);
    }
    this.aHp.setX(z.id, z.hp / z.maxHp); this.aShow.setX(z.id, z.state === 'dead' ? 0 : 1);
    this.tChr.needsUpdate = this.tOff.needsUpdate = this.aHp.needsUpdate = this.aShow.needsUpdate = true;
  }
  paint(z, flash) {
    const M = this.byType[z.type].meshes, red = new THREE.Color(1, .15, .1);
    const pick = c => flash ? red : c;
    const set = (part, c) => { const m = M[part]; if (m && m.instanceColor !== undefined) { m.setColorAt(z.slot, pick(c)); m.instanceColor.needsUpdate = true; } };
    set('head', z.cSkin); set('foreL', z.cSkin); set('foreR', z.cSkin); set('torso', z.cCloth); set('armL', z.cCloth); set('armR', z.cCloth);
    set('thighL', z.cPants); set('thighR', z.cPants); set('shinL', z.cPants); set('shinR', z.cPants); set('spikes', z.cSkin.clone().multiplyScalar(.6));
  }

  // ---------------------------------------------------------------- squelette procédural
  pose(z) {
    z.dirty = false;
    const M = this.byType[z.type].meshes, m = this._m, s = z.scale, ph = z.phase, run = z.speedNow > z.def.walk * 1.3;
    let lean = .16 + (run ? .35 : 0), hip = 0, knee = 0, armL = -1.3, armR = -1.25, foreL = -.2, foreR = -.25, headX = .15, headZ = .18 * Math.sin(z.seed * 9), y = 0, fall = 0;
    const amp = Math.min(1, z.speedNow / (z.def.walk * s + .01));
    if (z.state === 'dead') {
      const k = Math.min(1, z.deadT / .9); fall = z.fallDir * (Math.PI / 2) * k * k; lean = .1; armL = -2.6 * k; armR = -.4; hip = .3 * k; headX = -.5 * k;
      if (z.deadT > 30) y = -Math.min(2.2, (z.deadT - 30) * .25) * s;
      if (z.deadT > 40) { for (const p in M) { M[p].setMatrixAt(z.slot, m[15].makeScale(0, 0, 0)); M[p]._dirty = true; } this.aShow.setX(z.id, 0); this.aShow.needsUpdate = true; return; }
    } else {
      const sw = Math.sin(ph); hip = sw * (run ? .85 : .5) * amp; knee = Math.max(0, Math.sin(ph + 1.6)) * (run ? 1.1 : .7) * amp;
      if (run && (z.type === 'rapide' || z.type === 'mutant')) { armL = -.5 + sw * .9; armR = -.5 - sw * .9; foreL = foreR = -1.0; }
      else { armL = -1.35 + Math.sin(ph * .5 + z.seed * 5) * .12; armR = -1.25 + Math.cos(ph * .5 + z.seed * 3) * .12; }
      if (z.state === 'idle') { lean = .08 + Math.sin(ph * .3) * .05; armL = -.35; armR = -.5; hip = knee = 0; headX = .35 + Math.sin(ph * .2) * .1; }
      if (z.state === 'attack' && z.attackPhase >= 0) {
        const t = z.attackPhase / .75, up = Math.min(1, t / .4), down = Math.max(0, (t - .4) / .25);
        armL = armR = -1.3 - 1.2 * up + 1.7 * Math.min(1, down); foreL = foreR = -.6 * up; lean = .2 + .45 * Math.min(1, down);
      }
      if (z.state === 'hit') { const k = 1 - Math.min(1, z.stateT / (z.hitT || .4)); lean = -.45 * k; headX = -.6 * k; armL -= .5 * k; armR -= .5 * k; }
      if (z.type === 'massif' || z.type === 'mutant_special') lean += .15;
    }
    // racine : position, cap, chute (pivot aux pieds), échelle
    m[0].makeTranslation(z.x, this.groundY + y, z.z).multiply(m[1].makeRotationY(z.yaw)).multiply(m[2].makeRotationX(fall)).multiply(m[3].makeScale(s, s, s));
    const pelvis = m[4].copy(m[0]).multiply(m[5].makeTranslation(0, 1.75 + (z.state !== 'dead' ? Math.abs(Math.sin(ph)) * .05 * amp : 0), 0));
    const torso = m[6].copy(pelvis).multiply(m[5].makeRotationX(lean));
    this.put(M.torso, z, torso); if (M.spikes) this.put(M.spikes, z, torso);
    const head = m[7].copy(torso).multiply(m[5].makeTranslation(0, 1.25, .05)).multiply(m[8].makeRotationFromEuler(this._e.set(headX, 0, headZ)));
    this.put(M.head, z, head); this.put(M.eyes, z, head);
    // barre de vie : suit la tête
    this._v.set(0, .75, 0).applyMatrix4(head); this.aPos.setXYZ(z.id, this._v.x, this._v.y + .25 * s, this._v.z);
    for (let k = 0; k < MAXC; k++) this.tPos.setXYZ(z.id * MAXC + k, this._v.x, this._v.y + .25 * s, this._v.z);
    this.aPos.needsUpdate = this.tPos.needsUpdate = true;
    // bras
    for (const [side, sx, a, f] of [['L', -1, armL, foreL], ['R', 1, armR, foreR]]) {
      const sh = m[9].copy(torso).multiply(m[5].makeTranslation(sx * .6, 1.12, 0)).multiply(m[8].makeRotationFromEuler(this._e.set(a, 0, sx * .12)));
      this.put(M['arm' + side], z, sh);
      const el = m[10].copy(sh).multiply(m[5].makeTranslation(0, -.76, 0)).multiply(m[8].makeRotationX(f));
      this.put(M['fore' + side], z, el);
    }
    // jambes
    for (const [side, sx, a] of [['L', -1, -hip], ['R', 1, hip]]) {
      const th = m[11].copy(pelvis).multiply(m[5].makeTranslation(sx * .25, 0, 0)).multiply(m[8].makeRotationX(a + (z.state === 'dead' ? -.2 : 0)));
      this.put(M['thigh' + side], z, th);
      const kn = m[12].copy(th).multiply(m[5].makeTranslation(0, -.9, 0)).multiply(m[8].makeRotationX(side === 'L' ? (hip > 0 ? knee : knee * .3) : (hip < 0 ? knee : knee * .3)));
      this.put(M['shin' + side], z, kn);
    }
  }
  put(mesh, z, mat) { if (!mesh) return; mesh.setMatrixAt(z.slot, mat); mesh._dirty = true; }
  flushMeshes(all = false) {
    for (const t of Object.values(this.byType)) for (const m of Object.values(t.meshes)) if (all || m._dirty) { m.instanceMatrix.needsUpdate = true; m._dirty = false; }
  }

  dispose() {
    this.scene.remove(this.group);
    this.group.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { o.material.map?.dispose?.(); o.material.uniforms?.uAtlas?.value?.dispose?.(); o.material.dispose(); } });
  }
}
