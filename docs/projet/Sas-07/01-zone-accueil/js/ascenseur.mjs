// Petit ascenseur à piétons derrière la porte « Niveau suivant ».
//   bunker → descente dans le puits → à mi-parcours, écran de chargement
//   → fin de la descente dans le Hall Z-17, visible à travers la grille → portes
//   Le joueur sort, puis la cabine remonte à vide ; elle revient quand il s'approche.
// Modèle : ../02-zone-bunker/modeles/ascenseur.glb, en unités du modèle Z-17
// (origine au seuil, ouverture vers +Z, plancher à y = 0).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

export const MODELE_ASCENSEUR = "../02-zone-bunker/modeles/ascenseur.glb?v=20261231a";
const COURSE_PORTE = 0.93, DUREE_PORTE = 1.0;
const DUREE_PUITS = 4.5, VITESSE_PUITS = 4.6; // moitié du trajet côté bunker : secondes, unités du modèle par seconde
const COURSE_HALL = 12.4, DUREE_HALL = 7; // l'autre moitié : la cabine traverse le hall, du plafond au sol
const doux = (k) => k * k * (3 - 2 * k);
const approche = (v, cible, pas) => v + Math.sign(cible - v) * Math.min(Math.abs(cible - v), pas);

/**
 * @param echelle  taille du décor (1 = personnage de 1,75 m)
 * @param sons     { jouer(nom) }
 * @param volume   () => 0..1
 * @param arrive   (lieu) => void : appelé à mi-parcours, portes fermées ; lance l'écran de chargement
 */
export async function creerAscenseur({ scene, echelle, sons, volume, arrive, onProgress }) {
  const loader = new GLTFLoader();
  loader.setMeshoptDecoder(MeshoptDecoder);
  const { scene: racine } = await loader.loadAsync(MODELE_ASCENSEUR, onProgress);
  racine.name = "Ascenseur_Pietons";
  racine.scale.setScalar(echelle);
  racine.visible = false;
  const n = (nom) => {
    const o = racine.getObjectByName("Asc_" + nom);
    if (!o) throw new Error(`Ascenseur : nœud Asc_${nom} introuvable.`);
    return o;
  };
  const cabine = n("Cabine"), portes = [n("Porte_G"), n("Porte_D")], paliers = [n("Palier_G"), n("Palier_D")];
  const puits = { bunker: n("Puits_Bunker"), hall: n("Puits_Hall") }, defile = n("Defile"), enseigne = n("Enseigne");
  const lampe = new THREE.PointLight(0xffe2b8, 9 * echelle * echelle, 7 * echelle, 2);
  lampe.position.set(0, 2.7, -1.8);
  cabine.add(lampe);
  scene.add(racine);

  const ecran = afficheur(n("Ecran"), 512, 96), panneau = afficheur(enseigne, 760, 200);
  const solides = new Set();
  for (const groupe of [cabine, ...Object.values(puits), ...paliers])
    groupe.traverse((o) => { if (o.isMesh && !/Lampe|LED|Bouton/.test(o.material.name)) solides.add(o); });

  let lieu = null, etat = "ouvert", k = 1, kp = 1, t = 0, hauteur = 0, dedans = false, arme = false, attente = 0, texte = "";
  const local = new THREE.Vector3();
  const versLocal = (P) => racine.worldToLocal(local.copy(P));
  // Dans la cabine, en deçà des portes ; `marge` évite de battre au seuil.
  const estDedans = (P, marge = 0) => {
    const q = versLocal(P);
    return Math.abs(q.x) < 1.25 && q.z < -0.78 + marge && q.z > -3.1 && q.y > hauteur - 0.6 && q.y < hauteur + 1.6;
  };
  const estDevant = (P, distance) => {
    const q = versLocal(P);
    return Math.abs(q.x) < 2 && q.z > -0.6 && q.z < distance && Math.abs(q.y) < 1.4;
  };

  function afficheur(groupe, l, h) {
    let maille = null;
    groupe.traverse((o) => { if (o.isMesh) maille = o; });
    // Le modèle fournit une simple plaque : ses UV sont recalculés d'après sa face avant.
    const g = maille.geometry.clone(), p = g.attributes.position;
    g.computeBoundingBox();
    const b = g.boundingBox, uv = new Float32Array(p.count * 2), interieur = groupe === n("Ecran");
    for (let i = 0; i < p.count; i++) {
      const u = (p.getX(i) - b.min.x) / (b.max.x - b.min.x);
      uv[i * 2] = interieur ? 1 - u : u;
      uv[i * 2 + 1] = (p.getY(i) - b.min.y) / (b.max.y - b.min.y);
    }
    g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    maille.geometry = g;
    const toile = document.createElement("canvas");
    toile.width = l;
    toile.height = h;
    const image = new THREE.CanvasTexture(toile);
    image.colorSpace = THREE.SRGBColorSpace;
    maille.material = new THREE.MeshBasicMaterial({ map: image, toneMapped: false });
    const x = toile.getContext("2d");
    return (lignes, couleur) => {
      x.fillStyle = "#070808";
      x.fillRect(0, 0, l, h);
      x.fillStyle = couleur;
      x.textAlign = "center";
      x.textBaseline = "middle";
      lignes.forEach(([mot, taille, y]) => {
        x.font = `${taille}px Anton, Impact, sans-serif`;
        x.fillText(mot, l / 2, h * y, l * 0.94);
      });
      image.needsUpdate = true;
    };
  }
  function ecrire(nouveau, couleur = "#ffb640") {
    if (nouveau === texte) return;
    texte = nouveau;
    ecran([[nouveau, 66, 0.54]], couleur);
  }
  panneau([["ASCENSEUR", 104, 0.40], ["SAS-07  ·  NIVEAU −45 M", 44, 0.83]], "#e3c98a");

  // Ronronnement du moteur, réglé par la vitesse.
  let audio = null;
  function moteur(force) {
    if (!audio) {
      if (force <= 0) return;
      const C = new (window.AudioContext || window.webkitAudioContext)();
      const sortie = C.createGain(), filtre = C.createBiquadFilter();
      sortie.gain.value = 0;
      filtre.type = "lowpass";
      filtre.frequency.value = 340;
      filtre.connect(sortie).connect(C.destination);
      const oscs = [[46, "sawtooth", 0.5], [92.6, "triangle", 0.35], [138, "sine", 0.2]].map(([f, type, g]) => {
        const o = C.createOscillator(), a = C.createGain();
        o.type = type;
        o.frequency.value = f;
        a.gain.value = g;
        o.connect(a).connect(filtre);
        o.start();
        return [o, f];
      });
      audio = { C, sortie, oscs };
    }
    const { C, sortie, oscs } = audio;
    if (force > 0 && C.state === "suspended") C.resume().catch(() => {});
    sortie.gain.setTargetAtTime(force * 0.16 * volume(), C.currentTime, 0.12);
    for (const [o, f] of oscs) o.frequency.setTargetAtTime(f * (0.6 + 0.4 * force), C.currentTime, 0.15);
  }
  function poser() {
    const e = doux(k), ep = doux(kp);
    portes[0].position.x = -COURSE_PORTE * e;
    portes[1].position.x = COURSE_PORTE * e;
    paliers[0].position.x = -COURSE_PORTE * ep;
    paliers[1].position.x = COURSE_PORTE * ep;
    cabine.position.y = hauteur;
    lampe.intensity = 9 * echelle * echelle;
  }
  // Les lampes et les poutres du puits défilent ; la cabine, elle, reste en place.
  function defiler(pas) {
    defile.visible = true;
    defile.position.y = (((defile.position.y + pas * VITESSE_PUITS) % 3) + 3) % 3;
  }
  function transferer() {
    changer("transfert");
    moteur(0);
    arrive(lieu);
  }
  function changer(nouvel) {
    etat = nouvel;
    t = 0;
  }

  return {
    racine, lampe,
    get etat() { return etat; },
    get lieu() { return lieu; },
    get enRoute() { return etat === "descend" || etat === "monte-joueur" || etat === "ferme-joueur" || etat === "termine" || etat === "transfert"; },
    estDedans,
    /** Au sol, dans l'emprise de la cage, que la cabine y soit ou non. */
    dansCage(P) { const q = versLocal(P); return Math.abs(q.x) < 1.75 && q.z < -0.2 && q.z > -3.6 && Math.abs(q.y) < 14; },
    /** Maillages à ajouter aux collisions de la zone. */
    solides() { return [...solides].filter((o) => { let p = o; while (p && p !== racine) { if (!p.visible) return false; p = p.parent; } return true; }); },
    /** Place l'ascenseur. `position` : seuil, au sol ; `normale` : vers où il s'ouvre. */
    installer(zone, position, normale, joueurDedans, enTrajet = false) {
      lieu = zone;
      racine.visible = true;
      racine.position.copy(position);
      racine.rotation.y = Math.atan2(normale.x, normale.z);
      const hall = zone === "hall";
      puits.bunker.visible = !hall;
      puits.hall.visible = enseigne.visible = hall;
      paliers.forEach((o) => (o.visible = hall));
      defile.visible = false;
      hauteur = hall && (!joueurDedans || enTrajet) ? COURSE_HALL : 0;
      k = kp = 0;
      dedans = joueurDedans;
      arme = !joueurDedans; // il faut sortir avant de pouvoir repartir
      attente = 0;
      changer(enTrajet ? "termine" : joueurDedans ? "ouvre" : hall ? "haut" : "attend");
      ecrire(hall ? "NIVEAU  −90 M" : "NIVEAU  −45 M");
      poser();
      racine.updateMatrixWorld(true);
    },
    retirer() {
      racine.visible = false;
      lieu = null;
      moteur(0);
    },
    /** `libre` : la porte du bunker est ouverte. Peut déplacer P (le joueur) avec la cabine. */
    update(dt, P, libre) {
      if (!lieu) return;
      t += dt;
      const avant = hauteur, hall = lieu === "hall";
      dedans = estDedans(P, dedans ? 0.12 : 0);
      if (!dedans && !estDevant(P, 0.4)) arme = true;
      let porte = 0, palier = 0, force = 0;
      switch (etat) {
        case "attend": // bunker, vide : s'ouvre avec la porte « Niveau suivant »
          if (libre) { changer("ouvert"); sons.jouer("door"); }
          break;
        case "ouvre":
          defile.visible = false;
          porte = palier = t > 0.5 ? 1 : 0;
          if (k === 0 && t > 0.5) sons.jouer("door");
          if (t > 0.6 + DUREE_PORTE) changer("ouvert");
          break;
        case "ouvert":
          porte = palier = 1;
          attente = dedans && arme ? attente + dt : 0;
          if (attente > 0.9) { attente = 0; changer("ferme-joueur"); sons.jouer("door"); }
          else if (hall && !dedans && arme && !estDevant(P, 1.6)) { if (t > 3) { changer("ferme-vide"); sons.jouer("door"); } }
          else if (!hall && !dedans && !libre) changer("ferme-vide");
          else if (dedans || estDevant(P, 1.6)) t = 0;
          break;
        case "ferme-vide":
          if (estDevant(P, 0.8) || dedans) { changer("ouvert"); break; }
          if (k === 0 && kp === 0) { changer(hall ? "monte-vide" : "attend"); }
          break;
        case "monte-vide":
          hauteur = COURSE_HALL * doux(Math.min(1, t / DUREE_HALL));
          force = 0.45;
          ecrire(`▲  −${Math.round(90 - 45 * Math.min(1, t / DUREE_HALL))} M`);
          if (t >= DUREE_HALL) { changer("haut"); attente = 0; }
          break;
        case "haut": // le joueur s'approche : la cabine redescend le chercher
          if (estDevant(P, 2.6)) { changer("rappel"); sons.jouer("door"); }
          break;
        case "rappel":
          hauteur = COURSE_HALL * (1 - doux(Math.min(1, t / DUREE_HALL)));
          force = 0.45;
          ecrire(`▼  −${Math.round(45 + 45 * Math.min(1, t / DUREE_HALL))} M`);
          if (t >= DUREE_HALL) { hauteur = 0; ecrire("NIVEAU  −90 M"); changer("ouvre"); }
          break;
        case "ferme-joueur":
          if (!dedans) { changer("ouvert"); break; }
          if (k === 0 && kp === 0 && t > DUREE_PORTE + 0.35) changer(hall ? "monte-joueur" : "descend");
          break;
        case "descend": // première moitié, dans le puits du bunker
          force = Math.min(1, t / 1.4);
          defiler(force * dt);
          ecrire(`▼  −${Math.round(45 + 22 * Math.min(1, t / DUREE_PUITS))} M`);
          if (t >= DUREE_PUITS) return transferer();
          break;
        case "monte-joueur": { // première moitié, à travers le hall
          const u = Math.min(1, t / DUREE_HALL);
          hauteur = COURSE_HALL * u * u * (2 - u); // démarre en douceur, arrive lancée
          force = Math.min(1, t / 1.4);
          ecrire(`▲  −${Math.round(90 - 22 * u)} M`);
          if (u >= 1) return transferer();
          break;
        }
        case "termine": { // seconde moitié, une fois la zone chargée
          const duree = hall ? DUREE_HALL : DUREE_PUITS, u = Math.min(1, t / duree), reste = 1 - u;
          force = Math.min(1, reste * 3);
          if (hall) hauteur = COURSE_HALL * reste * reste * (2 - reste);
          else defiler(-force * dt);
          ecrire(hall ? `▼  −${Math.round(90 - 22 * reste)} M` : `▲  −${Math.round(45 + 22 * reste)} M`);
          if (u >= 1) {
            hauteur = 0;
            ecrire(hall ? "NIVEAU  −90 M" : "NIVEAU  −45 M");
            changer("ouvre");
          }
          break;
        }
      }
      k = approche(k, porte, dt / DUREE_PORTE);
      kp = approche(kp, palier, dt / DUREE_PORTE);
      poser();
      if (dedans && hauteur !== avant) P.y = racine.position.y + hauteur * echelle;
      racine.updateMatrixWorld(true);
      moteur(force);
      // Légère vibration de la caméra pendant le trajet.
      this.secousse = this.enRoute ? force * 0.006 * echelle * Math.sin(t * 47) * Math.sin(t * 13) : 0;
    },
    secousse: 0,
    /** Place le joueur au centre de la cabine, face à la sortie. */
    placer(P) {
      P.copy(racine.localToWorld(new THREE.Vector3(0, hauteur, -1.95)));
      return racine.rotation.y + Math.PI;
    },
  };
}
