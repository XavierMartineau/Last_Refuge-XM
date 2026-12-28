// z17_autodoors.js — portes automatiques coulissantes (bunker Z-17 et autres niveaux)
// Règle : la porte s'ouvre quand le personnage est à 2,5 m (open_dist) de son centre,
// et se referme derrière lui dès qu'il l'a franchie de 0,5 m (close_dist).
// Si le personnage repart sans passer, elle se referme quand il est à plus de 3 m.
// Si, une fois refermée, il revient vers la porte, elle se réarme et se rouvre.
//
// Utilisation :
//   import { AutoDoors } from './z17_autodoors.js';
//   const doors = new AutoDoors(gltf.scene);          // trouve les nœuds userData.interactive === 'auto_door'
//   // chaque frame : position des PIEDS du joueur (et éventuellement des PNJ / zombies)
//   doors.update(dt, [player.position, ...zombies.map(z => z.position)]);
//   doors.colliders  -> meshes des battants (à ajouter aux collisions tant que la porte n'est pas ouverte)
//   doors.onChange = (door, open) => sons.play(open ? 'porte_ouvre' : 'porte_ferme', door.center);
import * as THREE from 'three';

const ease = k => (k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);

export class AutoDoor {
  constructor(group) {
    const u = group.userData;
    this.group = group; this.name = group.name;
    group.updateWorldMatrix(true, false);
    this.center = group.getWorldPosition(new THREE.Vector3());
    this.floorY = this.center.y - (u.height || 2.5) / 2;
    this.normal = new THREE.Vector3(...(u.normal || [1, 0, 0]));            // repère du niveau -> monde (bunker tourné dans z17_monde.glb)
    if (group.parent) this.normal.applyQuaternion(group.parent.getWorldQuaternion(new THREE.Quaternion()));
    this.normal.setY(0).normalize();
    this.openDist = u.open_dist ?? 2.5; this.closeDist = u.close_dist ?? 0.5;
    this.duration = 0.55;
    this.leaves = [];
    group.traverse(o => { if (o.userData.leaf) { o.userData.p0 = o.position.clone(); o.userData.slideV = new THREE.Vector3(...o.userData.slide); this.leaves.push(o); } });
    this.k = 0; this.target = 0; this.armed = true; this.side = 1; this.maxAbs = 0; this.locked = false;
  }
  get isOpen() { return this.k > .95; }
  // positions : tableau de Vector3 (pieds). Retourne true si l'état cible a changé.
  update(dt, positions) {
    let best = null, bestD = Infinity, bestS = 0;
    for (const P of positions) {
      if (Math.abs(P.y - this.floorY) > 2.2) continue;
      const dx = P.x - this.center.x, dz = P.z - this.center.z, d = Math.hypot(dx, dz);
      if (d < bestD) { bestD = d; best = P; bestS = dx * this.normal.x + dz * this.normal.z; }
    }
    const t0 = this.target;
    if (this.locked) this.target = 0;
    else if (this.target === 0) {
      if (!this.armed) {
        if (!best || bestD > this.openDist) this.armed = true;
        else { this.maxAbs = Math.max(this.maxAbs, Math.abs(bestS)); if (Math.abs(bestS) < this.maxAbs - .3) this.armed = true; }
      }
      if (this.armed && best && bestD <= this.openDist) { this.target = 1; this.side = Math.sign(bestS) || 1; }
    } else if (!best || bestD > this.openDist + .5) { this.target = 0; this.armed = true; }
    else if (Math.sign(bestS) !== this.side && Math.abs(bestS) >= this.closeDist) { this.target = 0; this.armed = false; this.maxAbs = Math.abs(bestS); }
    const k0 = this.k;
    this.k += Math.sign(this.target - this.k) * Math.min(Math.abs(this.target - this.k), dt / this.duration);
    if (this.k !== k0) { const e = ease(this.k); for (const l of this.leaves) l.position.copy(l.userData.p0).addScaledVector(l.userData.slideV, e); }
    return this.target !== t0;
  }
}

export class AutoDoors {
  constructor(root) {
    this.doors = [];
    root.traverse(o => { if (o.userData.interactive === 'auto_door') this.doors.push(new AutoDoor(o)); });
    this.colliders = [];
    for (const d of this.doors) for (const l of d.leaves) l.traverse(c => { if (c.isMesh) this.colliders.push(c); });
    this.onChange = null;
  }
  update(dt, positions) {
    for (const d of this.doors) if (d.update(dt, positions) && this.onChange) this.onChange(d, d.target === 1);
  }
  get(name) { return this.doors.find(d => d.name === name); }
  lock(name, v = true) { const d = this.get(name); if (d) d.locked = v; }   // ex. verrouiller pendant une alerte
}
