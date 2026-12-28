// Sépare le monde Z-17 déjà optimisé en deux niveaux, chargés l'un après l'autre :
//
//   node separer-zones.mjs <z17_monde.glb> <z17_accueil.glb> <z17_bunker.glb>
//
// Les deux fichiers gardent les coordonnées du monde réuni : les sauvegardes, la
// quête et les réglages d'ambiance n'ont donc pas à être convertis.
// Porte_Auto_Bunker est présente des deux côtés : c'est elle qui relie les niveaux.
import { readFile, writeFile } from "node:fs/promises";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { prune } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";

const [entree, accueil, bunker] = process.argv.slice(2);
if (!bunker) {
  console.error("Usage : node separer-zones.mjs <z17_monde.glb> <z17_accueil.glb> <z17_bunker.glb>");
  process.exit(1);
}
const RACCORD = "Bunker_Z17_Raccord";
const PORTE = "Porte_Auto_Bunker";

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const source = new Uint8Array(await readFile(entree));

function supprimer(noeud) {
  noeud.listChildren().forEach(supprimer);
  noeud.dispose();
}

async function ecrire(sortie, garder) {
  const document = await io.readBinary(source);
  const racines = document.getRoot().listScenes()[0].listChildren();
  for (const nom of [RACCORD, PORTE])
    if (!document.getRoot().listNodes().some((n) => n.getName() === nom)) throw new Error(`${nom} est introuvable.`);
  garder(racines);
  // Les repères vides (spawns, déclencheurs) et les métadonnées servent au jeu.
  await document.transform(prune({ keepLeaves: true, keepExtras: true, keepAttributes: true }));
  const resultat = await io.writeBinary(document);
  await writeFile(sortie, resultat);
  console.log(sortie, resultat.byteLength, "octets,", document.getRoot().listNodes().length, "nœuds,", document.getRoot().listTextures().length, "textures");
}

await ecrire(accueil, (racines) => racines.filter((n) => n.getName() === RACCORD).forEach(supprimer));
await ecrire(bunker, (racines) => {
  // Hors du bunker, ne garder que la porte et ses parents.
  const contientPorte = (n) => n.getName() === PORTE || n.listChildren().some(contientPorte);
  const elaguer = (n) => {
    if (n.getName() === PORTE) return;
    if (!contientPorte(n)) return supprimer(n);
    n.setMesh(null);
    n.listChildren().forEach(elaguer);
  };
  racines.filter((n) => n.getName() !== RACCORD).forEach(elaguer);
});
