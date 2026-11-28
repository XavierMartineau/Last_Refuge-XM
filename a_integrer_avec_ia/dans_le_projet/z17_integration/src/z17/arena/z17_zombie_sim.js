// =====================================================================================
//  Z-17 ARÈNE — simulation des zombies (IA, déplacements, combat, PV)  —  SANS dépendance à Three.js
//  Le rendu (InstancedMesh + barres de vie) est dans z17_zombies.js ; ce fichier ne fait que la logique.
//  Unités : celles du .glb (échelle x2 : un humain ≈ 3,4 unités de haut).
// =====================================================================================

export const ZOMBIE_TYPES = {
  //               PV    vitesse marche / course   dégâts  portée  cadence  détection  échelle
  classique:      { hp: 100, walk: 1.4, run: 2.4, dmg: 8,  range: 2.3, cooldown: 1.5, detect: 34, scale: 1.0,  label: 'Zombie' },
  rapide:         { hp: 70,  walk: 2.2, run: 7.5, dmg: 6,  range: 2.1, cooldown: .9,  detect: 48, scale: .95, label: 'Zombie rapide' },
  massif:         { hp: 450, walk: 1.1, run: 1.9, dmg: 28, range: 3.2, cooldown: 2.3, detect: 30, scale: 1.45, label: 'Zombie massif' },
  mutant:         { hp: 220, walk: 2.4, run: 5.2, dmg: 16, range: 2.8, cooldown: 1.1, detect: 44, scale: 1.15, label: 'Mutant' },
  mutant_special: { hp: 900, walk: 2.0, run: 4.4, dmg: 38, range: 3.8, cooldown: 1.6, detect: 70, scale: 1.75, label: 'Mutant alpha' },
};
export const HEADSHOT_MULT = 2.0;

// PV ADAPTÉS À L'ARME DU JOUEUR : PV = dégâts d'UN tir de l'arme × nombre de tirs (au corps) pour tuer.
// Ex. sniper 140 dégâts → classique / rapide 140 PV, mutant 350, massif 700, alpha 1400.
//     fusil d'assaut 30 dégâts → 30 / 30 / 75 / 150 / 300.   (tête = ×2 → les petits tombent toujours en 1 tir à la tête)
// Si aucune arme n'est donnée, les PV fixes `hp` du tableau ci-dessus sont utilisés.
export const HITS_TO_KILL = { classique: 1, rapide: 1, mutant: 2.5, massif: 5, mutant_special: 10 };
export function hpForWeapon(type, weaponDamage) {
  const k = HITS_TO_KILL[type] ?? 1;
  return Math.max(1, Math.round(weaponDamage * k));
}

const TAU = Math.PI * 2;
const rnd = (a, b) => a + Math.random() * (b - a);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const angDiff = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };

/**
 * @param {object} o
 * @param {Array<{x:number,z:number,type:string,yaw?:number}>} o.spawns   points d'apparition (Zombie_Spawn_* du .glb)
 * @param {Array<{minX,minZ,maxX,maxZ}>} [o.obstacles]                    AABB au sol (colliders du .glb)
 * @param {{minX,minZ,maxX,maxZ}} [o.bounds]                               limites de l'arène
 * @param {object} o.hooks  { getPlayerPosition() => {x,y,z}, damagePlayer(amount, zombie), isPlayerAlive?() => bool,
 *                            onDamage?(zombie, amount, part), onKill?(zombie), onAllDead?(), onAlert?(zombie) }
 */
export class ZombieSim {
  constructor({ spawns, obstacles = [], bounds = null, hooks = {}, lod = { near: 30, mid: 70 }, weaponDamage = null }) {
    this.hooks = hooks; this.obstacles = obstacles; this.bounds = bounds; this.lod = lod;
    this.frame = 0; this.alive = 0; this.active = false;
    this.zombies = spawns.map((s, i) => {
      const T = ZOMBIE_TYPES[s.type] || ZOMBIE_TYPES.classique;
      const sc = T.scale * rnd(.94, 1.06);
      return {
        id: i, type: s.type in ZOMBIE_TYPES ? s.type : 'classique', def: T, scale: sc,
        x: s.x, z: s.z, y: 0, yaw: s.yaw ?? rnd(0, TAU), vx: 0, vz: 0, homeX: s.x, homeZ: s.z,
        hp: T.hp, maxHp: T.hp, radius: .55 * sc,
        state: 'idle', stateT: 0, aggro: false, alertT: -1, wanderX: s.x, wanderZ: s.z, wanderT: rnd(1, 5),
        attackT: rnd(0, T.cooldown), attackPhase: -1, hitT: 0, flashT: 0, deadT: 0,
        phase: rnd(0, TAU), speedNow: 0, lean: 0, dirty: true, acc: 0, lastDist: 999,
        seed: Math.random(),
      };
    });
    this.alive = this.zombies.length;
    if (weaponDamage > 0) this.setWeaponDamage(weaponDamage);
    this.cell = 4.0; this.grid = new Map();
  }

  /** active la chasse (ex. à l'ouverture de la porte de l'armurerie) */
  activate() { this.active = true; }

  // ---------------------------------------------------------------- dégâts
  damage(z, amount, { part = 'body', dirX = 0, dirZ = 0 } = {}) {
    if (!z || z.state === 'dead') return false;
    const dmg = part === 'head' ? amount * HEADSHOT_MULT : amount;
    z.hp = Math.max(0, z.hp - dmg); z.flashT = .14; z.dirty = true; z.aggro = true; this.active = true;
    this.hooks.onDamage?.(z, dmg, part);
    if (z.hp <= 0) { this.kill(z); return true; }
    if (z.def.hp < 400 || Math.random() < .35) { z.state = 'hit'; z.stateT = 0; z.hitT = z.type === 'massif' || z.type === 'mutant_special' ? .25 : .42; }
    z.x += dirX * .25; z.z += dirZ * .25;
    this.alertAround(z, 18);
    return false;
  }
  kill(z) {
    z.state = 'dead'; z.stateT = 0; z.deadT = 0; z.hp = 0; z.dirty = true; this.alive--;
    z.fallDir = Math.random() < .5 ? 1 : -1;
    this.hooks.onKill?.(z);
    if (this.alive === 0) this.hooks.onAllDead?.();
  }
  damageRadius(x, z, radius, amount) {
    const hit = [];
    for (const zb of this.zombies) {
      if (zb.state === 'dead') continue;
      const d = Math.hypot(zb.x - x, zb.z - z); if (d > radius + zb.radius) continue;
      const k = 1 - clamp(d / (radius + zb.radius), 0, 1) * .6;
      this.damage(zb, amount * k, { dirX: (zb.x - x) / (d || 1), dirZ: (zb.z - z) / (d || 1) }); hit.push(zb);
    }
    return hit;
  }

  /**
   * Rayon contre les zombies (sphères tête / corps / jambes, analytique, sans maillage).
   * @returns {{zombie, distance, point:{x,y,z}, part:'head'|'body'|'legs'}|null}
   */
  /** Recalcule les PV de tous les zombies selon les dégâts d'un tir de l'arme du joueur (garde le % de vie restant). */
  setWeaponDamage(weaponDamage) {
    if (!(weaponDamage > 0)) return;
    this.weaponDamage = weaponDamage;
    for (const z of this.zombies) {
      if (z.state === 'dead') continue;
      const ratio = z.hp / z.maxHp; z.maxHp = hpForWeapon(z.type, weaponDamage); z.hp = Math.max(1, Math.round(z.maxHp * ratio)); z.dirty = true;
    }
  }

  raycast(ox, oy, oz, dx, dy, dz, maxDist = Infinity) {
    const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l;
    let best = null;
    for (const z of this.zombies) {
      if (z.state === 'dead') continue;
      const s = z.scale, bx = z.x - ox, bz = z.z - oz;
      const tc = bx * dx + bz * dz + (z.y + 1.8 * s - oy) * dy;                 // élimination grossière
      if (tc < -3 * s || tc > maxDist + 3 * s) continue;
      const perp2 = (bx - dx * tc) ** 2 + (z.y + 1.8 * s - oy - dy * tc) ** 2 + (bz - dz * tc) ** 2;
      if (perp2 > (2.2 * s) ** 2) continue;
      for (const [part, h, r] of [['head', 3.25 + this.headDrop(z), .36], ['body', 2.35, .62], ['legs', .95, .5]]) {
        const cx = z.x, cy = z.y + h * s, cz = z.z, rr = r * s;
        const px = cx - ox, py = cy - oy, pz = cz - oz;
        const t = px * dx + py * dy + pz * dz; if (t < 0) continue;
        const d2 = px * px + py * py + pz * pz - t * t; if (d2 > rr * rr) continue;
        const th = t - Math.sqrt(rr * rr - d2);
        if (th <= maxDist && (!best || th < best.distance)) best = { zombie: z, distance: th, point: { x: ox + dx * th, y: oy + dy * th, z: oz + dz * th }, part };
      }
    }
    return best;
  }
  headDrop(z) { return z.type === 'mutant_special' || z.type === 'massif' ? -.15 : 0; }

  // ---------------------------------------------------------------- IA
  alertAround(src, r) {
    for (const z of this.zombies) if (z !== src && z.state !== 'dead' && !z.aggro && (z.x - src.x) ** 2 + (z.z - src.z) ** 2 < r * r) z.alertT = rnd(.2, 1.2);
  }
  rebuildGrid() {
    this.grid.clear();
    for (const z of this.zombies) {
      if (z.state === 'dead') continue;
      const k = (Math.floor(z.x / this.cell) * 73856093) ^ (Math.floor(z.z / this.cell) * 19349663);
      (this.grid.get(k) || this.grid.set(k, []).get(k)).push(z);
    }
  }
  neighbours(z, out) {
    out.length = 0; const cx = Math.floor(z.x / this.cell), cz = Math.floor(z.z / this.cell);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
      const l = this.grid.get(((cx + i) * 73856093) ^ ((cz + j) * 19349663)); if (l) for (const n of l) if (n !== z) out.push(n);
    }
    return out;
  }
  collide(z) {
    const r = z.radius;
    for (const o of this.obstacles) {
      if (z.x < o.minX - r || z.x > o.maxX + r || z.z < o.minZ - r || z.z > o.maxZ + r) continue;
      const qx = clamp(z.x, o.minX, o.maxX), qz = clamp(z.z, o.minZ, o.maxZ);
      let dx = z.x - qx, dz = z.z - qz, d = Math.hypot(dx, dz);
      if (d < 1e-4) {                                                         // centre dans la boîte : sortir par le côté le plus proche
        const e = [[z.x - o.minX, -1, 0], [o.maxX - z.x, 1, 0], [z.z - o.minZ, 0, -1], [o.maxZ - z.z, 0, 1]].sort((a, b) => a[0] - b[0])[0];
        z.x += e[1] * (e[0] + r); z.z += e[2] * (e[0] + r); continue;
      }
      if (d < r) { z.x += dx / d * (r - d); z.z += dz / d * (r - d); }
    }
    const b = this.bounds; if (b) { z.x = clamp(z.x, b.minX + r, b.maxX - r); z.z = clamp(z.z, b.minZ + r, b.maxZ - r); }
  }

  /**
   * @param {number} dt
   * @returns {number} nombre de zombies mis à jour cette image (LOD)
   */
  update(dt) {
    this.frame++;
    const P = this.hooks.getPlayerPosition?.() || { x: 0, y: 0, z: 0 };
    const playerAlive = this.hooks.isPlayerAlive ? this.hooks.isPlayerAlive() : true;
    if (this.frame % 3 === 0) this.rebuildGrid();
    const nb = []; let updated = 0;
    for (const z of this.zombies) {
      z.acc += dt;
      const dx = P.x - z.x, dz = P.z - z.z, dist = Math.hypot(dx, dz); z.lastDist = dist;
      // LOD : près = chaque image, moyen = 1/2, loin = 1/4 (le temps est accumulé, rien n'est « sauté »)
      const every = dist < this.lod.near ? 1 : dist < this.lod.mid ? 2 : 4;
      if ((this.frame + z.id) % every !== 0) continue;
      const step = Math.min(z.acc, .2); z.acc = 0; updated++;
      this.step(z, step, dx, dz, dist, playerAlive, nb);
    }
    return updated;
  }

  step(z, dt, dx, dz, dist, playerAlive, nb) {
    const T = z.def; z.stateT += dt; z.flashT = Math.max(0, z.flashT - dt);
    if (z.state === 'dead') { z.deadT += dt; if (z.deadT < 1.2 || z.flashT > 0) z.dirty = true; return; }
    // détection
    if (!z.aggro) {
      if (z.alertT >= 0) { z.alertT -= dt; if (z.alertT < 0) { z.aggro = true; this.hooks.onAlert?.(z); } }
      else if (this.active && dist < T.detect) { z.aggro = true; this.hooks.onAlert?.(z); this.alertAround(z, 14); }
    }
    let tx = 0, tz = 0, speed = 0;
    if (z.state === 'hit') { if (z.stateT > z.hitT) { z.state = 'chase'; z.stateT = 0; } speed = 0; }
    else if (z.aggro && playerAlive) {
      const reach = T.range * (.8 + .2 * z.scale);
      z.attackT -= dt;
      if (z.state === 'attack') {
        if (z.attackPhase >= 0) {
          z.attackPhase += dt;
          if (z.attackPhase >= .32 && !z.struck) { z.struck = true; if (dist < reach * 1.15) this.hooks.damagePlayer?.(T.dmg, z); }
          if (z.attackPhase >= .75) { z.state = 'chase'; z.attackPhase = -1; z.attackT = T.cooldown; }
        }
        speed = 0; tx = dx; tz = dz;
      } else if (dist < reach && z.attackT <= 0) {
        z.state = 'attack'; z.stateT = 0; z.attackPhase = 0; z.struck = false; tx = dx; tz = dz;
      } else {
        z.state = 'chase'; tx = dx; tz = dz;
        speed = dist < reach * .9 ? 0 : (dist > 10 ? T.run : (T.walk + T.run) / 2);
      }
    } else {
      // errance autour du point d'apparition
      z.wanderT -= dt;
      if (z.wanderT <= 0) { z.wanderX = z.homeX + rnd(-6, 6); z.wanderZ = z.homeZ + rnd(-6, 6); z.wanderT = rnd(3, 8); z.idle = Math.random() < .4; }
      tx = z.wanderX - z.x; tz = z.wanderZ - z.z;
      const wd = Math.hypot(tx, tz); speed = z.idle || wd < .5 ? 0 : T.walk * .55; z.state = speed ? 'wander' : 'idle';
    }
    // pilotage : cible + séparation
    let mx = 0, mz = 0; const tl = Math.hypot(tx, tz);
    if (tl > 1e-3) { mx = tx / tl; mz = tz / tl; }
    let sx = 0, sz = 0;
    for (const n of this.neighbours(z, nb)) {
      const ox = z.x - n.x, oz = z.z - n.z, d2 = ox * ox + oz * oz, rr = (z.radius + n.radius) * 1.6;
      if (d2 > 1e-6 && d2 < rr * rr) { const d = Math.sqrt(d2), k = (rr - d) / rr; sx += ox / d * k; sz += oz / d * k; }
    }
    let vx = mx * speed + sx * 2.2, vz = mz * speed + sz * 2.2;
    const a = Math.min(1, dt * 6); z.vx += (vx - z.vx) * a; z.vz += (vz - z.vz) * a;
    z.x += z.vx * dt; z.z += z.vz * dt; this.collide(z);
    z.speedNow = Math.hypot(z.vx, z.vz);
    // orientation
    const wantYaw = tl > 1e-3 ? Math.atan2(tx, tz) : z.yaw;
    z.yaw += angDiff(z.yaw, wantYaw) * Math.min(1, dt * (z.state === 'attack' ? 10 : 5));
    // phase d'animation (proportionnelle à la vitesse)
    z.phase += dt * (1.5 + z.speedNow * 1.9 / z.scale);
    z.dirty = true;
  }

  stats() {
    const c = {}; for (const z of this.zombies) if (z.state !== 'dead') c[z.type] = (c[z.type] || 0) + 1;
    return { alive: this.alive, total: this.zombies.length, byType: c };
  }
}
