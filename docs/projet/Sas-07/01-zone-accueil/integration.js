/* Adaptation du monde extrait à la caméra, aux commandes et au HUD du Sas 07. */
'use strict';
const MONDE = (() => {
  const api = { active: false };
  const feet = new THREE.Vector3();
  const ray = new THREE.Raycaster();
  ray.firstHitOnly = true;
  const sphere = new THREE.Sphere();
  const direction = new THREE.Vector3();
  const origin = new THREE.Vector3();
  const normal = new THREE.Vector3();
  const movement = new THREE.Vector3();
  const colliders = [];
  const near = [];
  const effects = { beacons: [], gears: [], dishes: [], bolts: [], spinning: [], sky: [], suns: [], lights: [], animated: [], scanners: [], materials: {} };
  const skipMaterial = /^(Glass|Ciel_Orage|Brume|Holo|Vitre|Givre|Scan_Faisceau|Trace|Huile|Flaque|Mot_|Sign|Danger|Light|LED|Etincelle|UV_|Lampe|Feu|Panneau|Screen|Cell_Numbers|Blood|Floor_Decal|Floor_Dash|Stencil|Zone09|Banner)/;
  const kinds = new Set(['vault_wheel', 'vault_door', 'keypad', 'vault_mechanism', 'boom_barrier', 'door', 'gate_swing', 'vault']);
  let root, doors, spawn, velocityY = 0, grounded = true, nearTimer = 0, lightTimer = 0, vaultOpen = false;

  function addCollider(mesh) {
    if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere();
    if (!mesh.geometry.boundsTree) computeBoundsTree.call(mesh.geometry);
    mesh.raycast = acceleratedRaycast;
    colliders.push(mesh);
  }
  function refreshNear() {
    near.length = 0;
    root.updateMatrixWorld();
    for (const mesh of colliders) {
      sphere.copy(mesh.geometry.boundingSphere).applyMatrix4(mesh.matrixWorld);
      if (sphere.center.distanceTo(feet) < sphere.radius + 7) near.push(mesh);
    }
    nearTimer = 0.15;
  }
  function hit(from, dir, distance, objects = near) {
    ray.set(from, dir);
    ray.far = distance;
    return ray.intersectObjects(objects, false)[0];
  }
  function floorAt(x, y, z, distance) {
    origin.set(x, y, z);
    direction.set(0, -1, 0);
    const result = hit(origin, direction, distance);
    return result ? result.point.y : null;
  }
  function reset() {
    if (!spawn) throw new Error('Le point de départ Spawn_Lobby est absent du monde.');
    spawn.getWorldPosition(feet);
    const q = spawn.getWorldQuaternion(new THREE.Quaternion());
    rig.yaw = (spawn.userData.yaw || 0) + new THREE.Euler().setFromQuaternion(q, 'YXZ').y;
    rig.pitch = 0;
    velocityY = 0;
    grounded = true;
    rig.pos.set(feet.x, feet.y + 1.6, feet.z);
    refreshNear();
  }
  api.enter = async (progress) => {
    const url = new URL('../01-zone-accueil/z17_monde.glb', location.href);
    progress('Téléchargement du monde Gate 4 et bunker…');
    const gltf = await new GLTFLoader().loadAsync(url.href, (event) => {
      if (event.lengthComputable) progress('Téléchargement du monde Gate 4 et bunker…', event.loaded, event.total);
    });
    progress('Préparation du monde et des collisions…');
    await new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 0)));
    root = gltf.scene;
    root.updateMatrixWorld(true);
    scene.add(root);
    doors = new AutoDoors(root);
    doors.onChange = (door, open) => SND.play(open ? 'latch' : 'lockerdoor');
    root.traverse((object) => {
      const u = object.userData;
      if (u.collider) object.visible = false;
      if (object.isLight) {
        object.decay = 2;
        object.castShadow = false;
        if (object.isDirectionalLight) effects.suns.push(object);
        else if (object.isPointLight || object.isSpotLight) effects.lights.push(object);
      }
      if (object.isMesh && object.material && object.material.name === 'Ciel_Orage') {
        object.material.fog = false;
        object.material.depthWrite = false;
        object.renderOrder = -10;
        object.frustumCulled = false;
        effects.sky.push(object);
      }
      if (object.isMesh && object.material) {
        for (const material of [].concat(object.material)) effects.materials[material.name] = material;
      }
      if (['holo_spin', 'fan', 'sparks', 'robot_arm', 'robot_idle', 'turret', 'scan_beam', 'mist'].includes(u.animated)) {
        u.animationStart = object.position.clone();
        effects.animated.push(object);
      }
      if (u.interactive === 'beacon') effects.beacons.push(object);
      if (u.interactive === 'dish') effects.dishes.push(object);
      if (u.interactive === 'scanner') effects.scanners.push(object);
      if (u.animated === 'gear') effects.gears.push(object);
      if (u.animated === 'bolt') {
        u.p0 = object.position.clone();
        effects.bolts.push(object);
      }
      if (typeof u.interactive === 'string') {
        u.kind = u.interactive;
        u.interactive = true;
        u.monde = true;
        u.actionType = 'inspect';
        u.hint = object.name.replace(/_/g, ' ');
      }
    });
    const meshes = [];
    root.traverse((object) => {
      if (!object.isMesh || !object.geometry || !object.material) return;
      let dedicated = false;
      let hidden = false;
      for (let p = object; p && p !== root; p = p.parent) {
        if (p.userData.collider) {
          if (p.name.startsWith('Bunker_Collisions')) dedicated = true;
          else hidden = true;
        } else if (!p.visible) hidden = true;
      }
      if (hidden) return;
      if (!dedicated && [].concat(object.material).some((m) => skipMaterial.test(m.name))) return;
      meshes.push(object);
    });
    for (let i = 0; i < meshes.length; i++) {
      addCollider(meshes[i]);
      if (i % 16 === 15) {
        progress('Préparation des collisions…', i + 1, meshes.length);
        await new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 0)));
      }
    }
    spawn = root.getObjectByName('Spawn_Lobby');
    if (!spawn) throw new Error('Le point de départ Spawn_Lobby est absent du monde.');
    if (!colliders.length) throw new Error('Le monde ne contient aucune collision.');
    reset();
    State.room = 6;
    api.active = true;
    scene.background.setHex(0x0c1018);
    scene.fog.color.setHex(0x1a2230);
    scene.fog.density = 0.012;
    scene.add(new THREE.HemisphereLight(0x8a96ab, 0x1a1612, 0.38));
    setObjective(api.objective());
  };
  api.walk = (dx, dz, dt) => {
    nearTimer -= dt;
    if (nearTimer <= 0) refreshNear();
    movement.set(dx, 0, dz);
    const heights = State.crouch ? [0.35, 0.75] : [0.55, 1.1, 1.6];
    for (let pass = 0; pass < 2 && movement.lengthSq() > 1e-8; pass++) {
      const length = movement.length();
      direction.copy(movement).divideScalar(length);
      let blocked = false;
      for (const height of heights) {
        origin.set(feet.x, feet.y + height, feet.z);
        const result = hit(origin, direction, length + CONTROLS.walk.radius);
        if (!result || !result.face) continue;
        normal.copy(result.face.normal).transformDirection(result.object.matrixWorld).setY(0);
        if (normal.lengthSq() < 1e-6) continue;
        normal.normalize();
        if (normal.dot(direction) > 0) normal.negate();
        const into = movement.dot(normal);
        if (into < 0) {
          movement.addScaledVector(normal, -into);
          blocked = true;
        }
      }
      if (!blocked) break;
    }
    feet.add(movement);
    for (let i = 0; i < 8; i++) {
      const angle = i * Math.PI / 4;
      direction.set(Math.cos(angle), 0, Math.sin(angle));
      origin.set(feet.x, feet.y + 1, feet.z);
      const result = hit(origin, direction, CONTROLS.walk.radius);
      if (result) feet.addScaledVector(direction, -(CONTROLS.walk.radius - result.distance));
    }
    const floor = floorAt(feet.x, feet.y + 0.5, feet.z, 0.5 + Math.max(0.3, -velocityY * dt + 0.05));
    if (floor !== null && grounded && feet.y - floor <= 0.32) {
      feet.y = floor;
      velocityY = 0;
      grounded = true;
    } else {
      grounded = false;
      velocityY -= 9.81 * dt;
      let vertical = velocityY * dt;
      if (vertical > 0) {
        const height = State.crouch ? 0.95 : 1.74;
        direction.set(0, 1, 0);
        for (const [x, z] of [[0, 0], [0.18, 0], [-0.18, 0], [0, 0.18], [0, -0.18]]) {
          origin.set(feet.x + x, feet.y + height, feet.z + z);
          const ceiling = hit(origin, direction, vertical + 0.01);
          if (ceiling) {
            vertical = Math.min(vertical, Math.max(0, ceiling.distance - 0.01));
            velocityY = 0;
          }
        }
      }
      const previousY = feet.y;
      feet.y += vertical;
      if (floor !== null && previousY >= floor - 1e-5 && feet.y <= floor) {
        feet.y = floor;
        velocityY = 0;
        grounded = true;
      }
      if (feet.y < -80) reset();
    }
  };
  api.jump = () => {
    if (!grounded) return false;
    grounded = false;
    velocityY = CONTROLS.walk.jumpSpeed;
    return true;
  };
  api.feet = () => feet;
  api.eyeY = (dip) => feet.y + 1.6 - dip;
  api.cameraFree = (from, to) => {
    direction.copy(to).sub(from);
    const length = direction.length();
    if (!length) return 1;
    direction.divideScalar(length);
    const result = hit(from, direction, length);
    return result ? Math.max(0.05, (result.distance - 0.2) / length) : 1;
  };
  api.objective = () => vaultOpen
    ? 'Traversez le tunnel et descendez dans le bunker.'
    : 'Gate 4 : ouvrez le porte-coffre au fond du lobby.';
  api.invList = () => [];
  api.musicMood = () => 'z17';
  api.toStart = reset;

  async function vault(door) {
    if (!door || door.userData.busy) return;
    const u = door.userData;
    u.busy = true;
    const start = door.rotation.y;
    const target = u.open ? 0 : (u.swing || -1.6);
    const wheel = door.getObjectByName(u.wheel);
    const bolts = effects.bolts.filter((bolt) => {
      for (let p = bolt.parent; p; p = p.parent) if (p === door) return true;
      return false;
    });
    effects.spinning.push(...effects.gears);
    if (!u.open && wheel) {
      const angle = wheel.rotation.z;
      await tween(2.4, (k) => { wheel.rotation.z = angle + Math.PI * 4 * k; });
    }
    if (!u.open) {
      await tween(1.1, (k) => bolts.forEach((bolt) => {
        const b = bolt.userData;
        bolt.position.copy(b.p0).addScaledVector(new THREE.Vector3(-b.dir[0], -b.dir[1], 0), b.course * k);
      }));
    }
    await tween(u.open ? 2.6 : 3.2, (k) => { door.rotation.y = start + (target - start) * k; });
    if (u.open) await tween(0.8, (k) => bolts.forEach((bolt) => {
      const b = bolt.userData;
      bolt.position.copy(b.p0).addScaledVector(new THREE.Vector3(-b.dir[0], -b.dir[1], 0), b.course * (1 - k));
    }));
    u.open = !u.open;
    u.busy = false;
    effects.spinning.length = 0;
    if (door.name === 'Vault_Gate4_Porte') {
      vaultOpen = u.open;
      setObjective(api.objective());
    }
    say(u.open ? 'Porte-coffre ouverte.' : 'Porte-coffre fermée.');
  }
  api.use = (object) => {
    const u = object.userData;
    if (u.kind === 'vault_wheel' || u.kind === 'vault_door') {
      let door = object;
      while (door && door.userData.kind !== 'vault_door') door = door.parent;
      if (!door) throw new Error('Porte-coffre introuvable.');
      return vault(door);
    }
    if (u.kind === 'keypad' || u.kind === 'vault_mechanism') {
      const door = root.getObjectByName(u.kind === 'keypad' ? u.door : 'Vault_Gate4_Porte');
      if (!door) throw new Error('Porte-coffre introuvable.');
      return vault(door);
    }
    if (u.kind === 'vault') return say('Porte du coffre intérieur.');
    if (u.kind === 'auto_door') return say('Porte automatique : approchez-vous pour l’ouvrir.');
    if (!kinds.has(u.kind)) return say(u.hint);
    if (u.busy) return;
    const axis = u.kind === 'boom_barrier' ? 'z' : 'y';
    const start = object.rotation[axis];
    if (u.baseRotation === undefined) u.baseRotation = start;
    const angle = u.kind === 'boom_barrier' ? u.open_angle : u.kind === 'door' ? u.swing : -u.swing;
    const end = u.baseRotation + (u.open ? 0 : angle);
    u.busy = true;
    tween(1.2, (k) => { object.rotation[axis] = start + (end - start) * k; }).then(() => {
      u.open = !u.open;
      u.busy = false;
    });
  };
  api.devOpen = () => {
    const door = root.getObjectByName('Vault_Gate4_Porte');
    if (!door) throw new Error('Porte-coffre introuvable.');
    if (!door.userData.open) vault(door);
  };
  api.update = (dt, t) => {
    if (!api.active) return;
    doors.update(dt, [feet]);
    effects.beacons.forEach((object) => { object.rotation.y = t * 4; });
    effects.spinning.forEach((object, i) => { object.rotation.z += dt * (i % 2 ? -1.6 : 1) * (object.userData.teeth ? 24 / object.userData.teeth : 1); });
    effects.dishes.forEach((object) => { object.rotation.y = Math.sin(t * 0.15) * 0.04; });
    const spark = Math.random();
    effects.animated.forEach((object) => {
      const u = object.userData;
      if (u.animated === 'holo_spin') object.rotation.y += dt * (u.speed || 0.2);
      else if (u.animated === 'fan') object.rotateOnAxis(new THREE.Vector3(...u.axis), dt * (u.speed || 3));
      else if (u.animated === 'sparks') object.visible = spark > 0.45;
      else if (u.animated === 'robot_arm') object.rotation.y = Math.sin(t * 0.6) * 0.7;
      else if (u.animated === 'robot_idle') {
        object.position.y = u.animationStart.y + Math.sin(t * 2.2) * 0.012;
        object.rotation.y = Math.sin(t * 0.25) * 0.5;
      } else if (u.animated === 'turret') object.rotation.y = Math.sin(t * 0.45) * 0.8;
      else if (u.animated === 'scan_beam') object.position.y = u.animationStart.y + Math.sin(t * 2.4) * 1.05;
      else if (u.animated === 'mist') {
        object.position.y = u.animationStart.y + Math.sin(t * 0.6) * 0.12;
        const k = 1 + 0.05 * Math.sin(t * 0.9);
        object.scale.set(k, 1, k);
      }
    });
    const materials = effects.materials;
    if (materials.Givre_Capsule) materials.Givre_Capsule.emissiveIntensity = 0.5 + 0.15 * Math.sin(t * 1.3);
    if (materials.Holo_Cyan) materials.Holo_Cyan.emissiveIntensity = 1.6 + 0.4 * Math.sin(t * 3);
    if (materials.Holo_Voile) materials.Holo_Voile.emissiveIntensity = 0.45 + 0.2 * Math.sin(t * 2.1);
    if (materials.Holo_Carte) materials.Holo_Carte.emissiveIntensity = 1.4 + 0.25 * Math.sin(t * 1.7);
    if (materials.UV_Bleu) materials.UV_Bleu.emissiveIntensity = 2.2 + 0.4 * Math.sin(t * 9) * Math.sin(t * 2.3);
    effects.scanners.forEach((object) => {
      const u = object.userData;
      if (!u.scanCenter) {
        u.scanCenter = object.getWorldPosition(new THREE.Vector3());
        u.scanAxis = new THREE.Vector3(...u.axis).applyQuaternion(object.parent.getWorldQuaternion(new THREE.Quaternion())).normalize();
      }
      const dx = feet.x - u.scanCenter.x, dz = feet.z - u.scanCenter.z;
      const along = dx * u.scanAxis.x + dz * u.scanAxis.z;
      const across = Math.hypot(dx - along * u.scanAxis.x, dz - along * u.scanAxis.z);
      const inside = Math.abs(along) < 0.45 && across < u.width / 2 + 0.1 && Math.abs(feet.y - (u.scanCenter.y - 1.25)) < 1;
      if (inside && !u.scanTime) {
        u.scanTime = 2.2;
        say('Portique scanner : accès autorisé.');
      }
      if (u.scanTime > 0) {
        u.scanTime = Math.max(0, u.scanTime - dt);
        const green = u.scanTime > 0;
        for (const name of ['Scan_Lampe', 'Scan_Faisceau']) {
          const material = materials[name];
          if (!material) continue;
          material.emissive.setRGB(green ? 0.15 : 1, green ? 1 : 0.15, green ? 0.3 : 0.08);
          if (name === 'Scan_Faisceau') material.color.setRGB(green ? 0.2 : 1, green ? 1 : 0.2, green ? 0.35 : 0.1);
        }
      }
    });
    lightTimer -= dt;
    if (lightTimer <= 0) {
      lightTimer = 0.25;
      const nearest = effects.lights.map((light) => ({
        light,
        distance: light.getWorldPosition(origin).distanceToSquared(feet)
      })).sort((a, b) => a.distance - b.distance);
      let point = 0, spot = 0;
      nearest.forEach(({ light }) => {
        if (light.isPointLight) light.visible = point++ < 8;
        else light.visible = spot++ < 6;
      });
      const underground = (feet.z < -15.5 && feet.y < 9) || feet.y < -1;
      scene.background.setHex(underground ? 0x07090b : 0x0c1018);
      scene.fog.color.setHex(underground ? 0x0b1016 : 0x1a2230);
      scene.fog.density = underground ? 0.02 : 0.012;
      effects.sky.forEach((object) => { object.visible = !underground; });
      effects.suns.forEach((light) => { light.visible = !underground; });
    }
  };
  return api;
})();
const LVL = () => MONDE;
