const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');

const { source, ECHELLE, world } = require('./outils/monde-accueil.cjs');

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
