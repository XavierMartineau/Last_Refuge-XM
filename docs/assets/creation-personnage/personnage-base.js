/* Modèle provisoire : 1,74 m de haut et 0,62 m de large, sans arme ni accessoires. */
import * as THREE from 'three';

function sanitize(raw) {
  return { name: typeof raw?.name === 'string' ? raw.name.slice(0, 20) : '' };
}

function buildCharacter() {
  const root = new THREE.Group();
  const upper = new THREE.Group();
  root.add(upper);
  const bodyMaterial = new THREE.MeshStandardMaterial({ color: 0x626c59, roughness: 0.9 });
  const skinMaterial = new THREE.MeshStandardMaterial({ color: 0xb5a18e, roughness: 0.9 });
  const shoeMaterial = new THREE.MeshStandardMaterial({ color: 0x30332e, roughness: 0.9 });
  function box(parent, width, height, depth, x, y, z, material) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(width, height, depth), material);
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  }
  box(upper, 0.42, 0.58, 0.22, 0, 1.15, 0, bodyMaterial);
  const head = new THREE.Group();
  head.position.y = 1.58;
  upper.add(head);
  box(head, 0.23, 0.32, 0.22, 0, 0, 0, skinMaterial);
  const arms = [-1, 1].map((side) => {
    const arm = new THREE.Group();
    arm.position.set(side * 0.26, 1.38, 0);
    upper.add(arm);
    box(arm, 0.1, 0.42, 0.12, 0, -0.21, 0, bodyMaterial);
    box(arm, 0.1, 0.1, 0.12, 0, -0.47, 0, skinMaterial);
    return arm;
  });
  const legs = [-1, 1].map((side) => {
    const leg = new THREE.Group();
    leg.position.set(side * 0.11, 0.88, 0);
    root.add(leg);
    box(leg, 0.16, 0.8, 0.18, 0, -0.4, 0, bodyMaterial);
    box(leg, 0.16, 0.08, 0.27, 0, -0.84, 0.035, shoeMaterial);
    return leg;
  });
  const torch = new THREE.Group();
  const torchBody = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.2, 12), shoeMaterial);
  torchBody.rotation.x = Math.PI / 2;
  torch.add(torchBody);
  torch.position.set(0, -0.48, 0.09);
  torch.visible = false;
  arms[1].add(torch);

  const walk = { phase: 0, amount: 0 };
  let crouch = 0;
  root.userData.setWalk = (phase, amount) => { walk.phase = phase; walk.amount = amount; };
  root.userData.setPitch = (pitch) => { head.rotation.x = pitch; };
  root.userData.setCrouch = (amount) => { crouch = THREE.MathUtils.clamp(amount, 0, 1); };
  root.userData.setHeldItem = (item) => { torch.visible = item === 'flashlight'; };
  root.userData.getFirstPersonParts = () => arms;
  root.userData.update = () => {
    const swing = Math.sin(walk.phase) * walk.amount;
    arms[0].rotation.x = swing * 0.55;
    arms[1].rotation.x = -swing * 0.55;
    legs[0].rotation.x = -swing * 0.55 - crouch * 0.35;
    legs[1].rotation.x = swing * 0.55 - crouch * 0.35;
    upper.position.y = -crouch * 0.25;
  };
  root.userData.dispose = () => {
    root.traverse((object) => { if (object.geometry) object.geometry.dispose(); });
    [bodyMaterial, skinMaterial, shoeMaterial].forEach((material) => material.dispose());
  };
  return root;
}

export { buildCharacter, sanitize };
