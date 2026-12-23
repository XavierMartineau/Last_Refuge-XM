const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', '01-zone-accueil', 'js', 'index.js'), 'utf8');
const jump = source.slice(source.indexOf('function sauter()'), source.indexOf('function changerVue()'));
const walk = source.slice(source.indexOf('function walkStep(dt)'), source.indexOf('function vault(door)'));
// Facteur d'échelle du personnage de 5 m, lu dans le jeu pour suivre toute modification.
const ECHELLE = Number(source.match(/const TAILLE_PERSO = ([\d.]+);/)[1]) / Number(source.match(/const TAILLE_MODELE = ([\d.]+);/)[1]);

function world(actions = []) {
  class Vector {
    constructor(x = 0, y = 0, z = 0) { this.set(x, y, z); }
    set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
    clone() { return new Vector(this.x, this.y, this.z); }
    copy(v) { return this.set(v.x, v.y, v.z); }
    lengthSq() { return this.x ** 2 + this.y ** 2 + this.z ** 2; }
    length() { return Math.sqrt(this.lengthSq()); }
    normalize() { const n = this.length(); return n ? this.divideScalar(n) : this; }
    divideScalar(n) { return this.multiplyScalar(1 / n); }
    multiplyScalar(n) { this.x *= n; this.y *= n; this.z *= n; return this; }
    add(v) { this.x += v.x; this.y += v.y; this.z += v.z; return this; }
    addScaledVector(v, n) { this.x += v.x * n; this.y += v.y * n; this.z += v.z * n; return this; }
  }
  const context = {
    THREE: { Vector3: Vector, Euler: class {} },
    pos: new Vector(), _d: new Vector(), _o: new Vector(), _n: new Vector(),
    camera: { position: new Vector(), quaternion: { setFromEuler() {} } },
    avatarJoueur: { position: new Vector(), rotation: {}, userData: { setWalk() {}, setCrouch() {}, setPitch() {}, update() {} } },
    walking: true, grounded: true, crouch: false, vy: 0, yaw: 0, pitch: 0,
    vueTroisieme: false, marchePhase: 0, distancePas: 0, ECHELLE, ECHELLE_DECOR: 7 / 2.16, R: 0.25 * ECHELLE, STEP: 0.5 * ECHELLE,
    YEUX: 1.6 * ECHELLE, YEUX_ACCROUPI: 0.85 * ECHELLE,
    touche: (action) => actions.includes(action),
    endurance: { disponible: (sprint) => sprint, avancer() {}, etat: { restant: 15 } },
    sons: { jouer() {} }, document: { getElementById: () => ({}) },
    updateNear() {}, hitWall: () => null, floorAt: () => 0
  };
  vm.createContext(context);
  vm.runInContext(jump + walk, context);
  return context;
}

test('le personnage mesure 5 m', () => {
  assert.ok(Math.abs(ECHELLE * 1.75 - 5) < 1e-9);
});

test('le décor à hauteur d’étage mesure de 7 à 10 m', () => {
  const min = Number(source.match(/const HAUTEUR_DECOR_MIN = ([\d.]+);/)[1]);
  const decor = min / Number(source.match(/const ECHELLE_DECOR = HAUTEUR_DECOR_MIN \/ ([\d.]+);/)[1]);
  assert.ok(Math.abs(2.16 * decor - 7) < 1e-9);
  assert.ok(3.1 * decor > 9.9 && 3.1 * decor <= 10.1);
});

test('la marche et la course parcourent davantage de distance sans dépasser leur vitesse', () => {
  for (const [actions, expected] of [[['forward'], 4.2 * ECHELLE], [['forward', 'sprint'], 6.3 * ECHELLE]]) {
    const w = world(actions);
    for (let i = 0; i < 120; i++) w.walkStep(1 / 120);
    assert.ok(Math.abs(w.pos.z + expected) < 0.001);
  }
});

test('le saut atteint environ 0,9 m à l’échelle du modèle, retombe et interdit le double saut', () => {
  const w = world();
  w.sauter();
  const impulsion = w.vy;
  w.sauter();
  assert.equal(w.vy, impulsion);
  let max = 0;
  for (let i = 0; i < 180; i++) {
    w.walkStep(1 / 120);
    max = Math.max(max, w.pos.y);
  }
  assert.ok(max > 0.85 * ECHELLE && max < 0.95 * ECHELLE, `hauteur : ${max}`);
  assert.equal(w.pos.y, 0);
  assert.equal(w.grounded, true);
});

test('la détection atteint 4 m à l’échelle du modèle dans les deux vues et respecte les obstacles', () => {
  class Vector {
    constructor(x, y, z) { this.x = x; this.y = y; this.z = z; }
    clone() { return new Vector(this.x, this.y, this.z); }
    sub(v) { this.x -= v.x; this.y -= v.y; this.z -= v.z; return this; }
    length() { return Math.hypot(this.x, this.y, this.z); }
    distanceTo(v) { return this.clone().sub(v).length(); }
    normalize() { const n = this.length(); if (n) { this.x /= n; this.y /= n; this.z /= n; } return this; }
  }
  const target = { visible: true, userData: { interactive: 'door' }, parent: null };
  let distance = 4;
  let height = 0;
  let blocked = false;
  const context = {
    THREE: { Vector3: Vector }, ECHELLE, YEUX: 1.6 * ECHELLE, YEUX_ACCROUPI: 0.85 * ECHELLE,
    walking: true, crouch: false, pos: new Vector(0, 0, 0),
    mouse: { set() {} }, camera: { position: new Vector(0, 1.6 * ECHELLE, 0) }, near: [],
    ray: { setFromCamera() {}, intersectObjects() { return [{ object: target, point: new Vector(0, (1.6 + height) * ECHELLE, -distance * ECHELLE) }]; } },
    hitWall: () => blocked ? {} : null
  };
  vm.createContext(context);
  vm.runInContext(source.slice(source.indexOf('const PORTEE_INTERACTION'), source.indexOf('let down;')), context);
  for (const cameraDistance of [0, 3]) {
    context.camera.position.z = cameraDistance * ECHELLE;
    distance = 4;
    assert.equal(context.objetVise(), target);
    assert.ok(Math.abs(context.ray.far - (Math.hypot(4, 1.75) + cameraDistance) * ECHELLE) < 1e-9);
    distance = 4.001;
    assert.equal(context.objetVise(), null);
    distance = 3.99;
    height = 1.5;
    assert.equal(context.objetVise(), target);
    height = 1.751;
    assert.equal(context.objetVise(), null);
    height = 0;
  }
  distance = 1;
  blocked = true;
  assert.equal(context.objetVise(), null);
});
