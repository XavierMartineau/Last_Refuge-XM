// Hall principal du complexe Z-17 (grand bunker et ses cellules) : branche les
// interactions fournies avec le modèle (02-zone-bunker/src/z17_interactions.js)
// sur le joueur, les messages et la sauvegarde du Sas-07.
import * as THREE from "three";
import { InteractionManager } from "../../02-zone-bunker/src/z17_interactions.js";

export function creerHall({ racine, scene, camera, renderer, message, surNote, surInventaire }) {
  const ventilateurs = [], projecteurs = [], cameras = [], balises = [], cibles = [];
  let gyro = null, t = 0, occupe = false;
  racine.traverse((o) => {
    const u = o.userData;
    if (/^VentilationFan_\d+$/.test(o.name)) ventilateurs.push(o);
    if (u.interactive === "searchlight") { u.phase = Math.random() * 6; projecteurs.push(o); }
    if (u.interactive === "cctv_camera") { u.phase = Math.random() * 6; cameras.push(o); }
    if (u.interactive === "beacon") balises.push(o);
    if (o.name === "Gyrophare_Console") gyro = o;
    if (o.isMesh) {
      if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
      let p = o, cache = false;
      while (p) { if (p.userData.collider) cache = true; p = p.parent; }
      if (!cache && o.material.name !== "Ciel_Apocalyptique") cibles.push(o);
    }
  });
  const im = new InteractionManager({
    scene, camera, renderer, debug: false,
    ui: {
      message,
      onInventory: surInventaire,
      // Le pavé numérique a besoin de la souris : le jeu est figé pendant la saisie.
      askCode: async (libelle) => {
        occupe = true;
        if (document.pointerLockElement) document.exitPointerLock();
        try { return await im.codePad(libelle); } finally { occupe = false; }
      },
    },
  });
  im.init();
  im.on("note", surNote);
  const rayon = new THREE.Raycaster(), centre = new THREE.Vector2(), sphere = new THREE.Sphere();
  const entree = racine.getObjectByName("Declencheur_Arene"), boite = new THREE.Vector3();
  const bloque = (nom) => im.entries.get(nom)?.state !== "open";

  return {
    im,
    get occupe() { return occupe; },
    /** Objet interactif au centre de l'écran, à `portee` au plus des yeux. */
    vise(yeux, portee) {
      rayon.setFromCamera(centre, camera);
      rayon.far = portee + camera.position.distanceTo(yeux);
      const proches = cibles.filter((m) => {
        if (!m.visible) return false;
        sphere.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
        return sphere.center.distanceTo(yeux) < sphere.radius + portee;
      });
      const visible = (o) => { while (o) { if (!o.visible) return false; o = o.parent; } return true; };
      const touche = rayon.intersectObjects(proches, false).find((h) => visible(h.object));
      if (!touche || touche.point.distanceTo(yeux) > portee) return null;
      for (let o = touche.object; o; o = o.parent) if (im.triggers.has(o.name)) return { objet: touche.object, distance: touche.distance };
      return null;
    },
    utiliser: (cible) => im.handleObject(cible.objet, cible.distance),
    /** Vrai quand le joueur franchit la grande porte ouverte : fin de la salle. */
    sortie(P) {
      if (!entree || (bloque("porte_entree_g") && bloque("porte_entree_d"))) return false;
      entree.worldToLocal(boite.copy(P));
      const [x, , z] = entree.userData.half_extents;
      return Math.abs(boite.x) < x && Math.abs(boite.z) < z;
    },
    update(dt) {
      t += dt;
      for (const f of ventilateurs) {
        const u = f.userData, v = u.stopped ? 0 : u.speed || 3;
        u.w = (u.w || 0) + (v - (u.w || 0)) * Math.min(dt * 1.5, 1);
        f.rotation.z += dt * u.w;
      }
      if (gyro) gyro.rotation.y += dt * 4;
      for (const s of projecteurs) if (s.userData.sweep !== false) s.rotation.y = Math.sin(t * 0.45 + s.userData.phase) * 0.55;
      for (const c of cameras) if (c.userData.pan !== false) c.rotation.y = Math.sin(t * 0.3 + c.userData.phase) * 0.6;
      for (const b of balises) if (b.userData.on) b.rotation.y += dt * (b.userData.spin_speed || 4);
      im.update(dt);
    },
    liberer() { im.rt?.dispose(); },
  };
}
