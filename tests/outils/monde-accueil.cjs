// Déplacement réel de la zone d'accueil (js/index.js), exécuté sans navigateur.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'projet', 'Sas-07', '01-zone-accueil', 'js', 'index.js'), 'utf8');
const jump = source.slice(source.indexOf('function sauter()'), source.indexOf('function changerVue()'));
const walk = source.slice(source.indexOf('function walkStep(dt)'), source.indexOf('function vault(door)'));
// Facteur d'échelle du personnage de 5 m, lu dans le jeu pour suivre toute modification.
const ECHELLE = Number(source.match(/const TAILLE_PERSO = ([\d.]+);/)[1]) / Number(source.match(/const TAILLE_MODELE = ([\d.]+);/)[1]);

// plafond : hauteur du plafond au-dessus du sol, en mètres.
function world(actions = [], plafond = Infinity) {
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
    sons: { jouer() {}, courir() {} }, document: { getElementById: () => ({}) },
    updateNear() {}, floorAt: () => 0,
    hitWall: (o, d, far) => d.y > 0 && plafond >= o.y && plafond - o.y <= far ? { distance: plafond - o.y } : null
  };
  vm.createContext(context);
  vm.runInContext(jump + walk, context);
  return context;
}

module.exports = { source, ECHELLE, world };
