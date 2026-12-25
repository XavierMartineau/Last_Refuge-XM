// Optimise un modèle GLB pour le Web, sans changer ce dont les scènes dépendent :
// noms, hiérarchie, positions, métadonnées (extras), lumières et caméras.
//
//   node optimiser-glb.mjs <entree.glb> <sortie.glb>
//
// - géométrie : doublons fusionnés, ordre adapté au GPU, compression meshopt sans perte ;
// - textures : WebP à leur taille d'origine, conservé seulement s'il est plus léger.
//   La réduction à 512, 720, 1024, 2048 ou 4096 px se fait dans le jeu, selon les réglages.
import { readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { NodeIO, PropertyType } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression, EXTTextureWebP } from "@gltf-transform/extensions";
import { dedup, listTextureSlots, reorder, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";

const [entree, sortie] = process.argv.slice(2);
if (!entree || !sortie) {
  console.error("Usage : node optimiser-glb.mjs <entree.glb> <sortie.glb>");
  process.exit(1);
}
if (resolve(entree) === resolve(sortie)) {
  console.error("Choisissez un fichier de sortie différent : l'original ne doit pas être écrasé.");
  process.exit(1);
}

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });

// L'écriture arrondit les positions quasi nulles (moins de 0,01 mm) : seul écart admis.
const matrice = (noeud) => noeud.getMatrix().map((v, i) =>
  i >= 12 && i < 15 ? Math.round(v * 1e5) || 0 : Number(v.toPrecision(5)));

// Résumé de tout ce que les scripts des scènes peuvent consulter.
function empreinte(document) {
  const racine = document.getRoot();
  return JSON.stringify({
    noeuds: racine.listNodes().map((n) => [
      n.getName(), n.getExtras(), matrice(n), n.listChildren().map((e) => e.getName()),
      n.getMesh()?.getName(), n.getCamera()?.getName(), n.listExtensions().map((e) => e.propertyType)
    ]),
    maillages: racine.listMeshes().map((m) => [
      m.getName(), m.getExtras(),
      m.listPrimitives().map((p) => [p.getMaterial()?.getName(), p.getIndices()?.getCount(), p.listSemantics().sort()])
    ]),
    materiaux: racine.listMaterials().map((m) => [m.getName(), m.getExtras(), m.getAlphaMode()]),
    animations: racine.listAnimations().map((a) => a.getName())
  });
}

async function convertirTexture(texture) {
  const image = texture.getImage();
  if (!image || !["image/jpeg", "image/png"].includes(texture.getMimeType())) return;
  const relief = listTextureSlots(texture).includes("normalTexture");
  // exact : garde la couleur sous les pixels transparents, sinon un liseré apparaît.
  const webp = await sharp(image)
    .webp({ quality: relief ? 92 : 88, alphaQuality: 100, effort: 6, exact: true, smartSubsample: true })
    .toBuffer();
  if (webp.byteLength < image.byteLength) texture.setImage(new Uint8Array(webp)).setMimeType("image/webp");
}

const source = await readFile(entree);
const document = await io.readBinary(new Uint8Array(source));
const avant = empreinte(document);

await document.transform(
  dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] }),
  weld(),
  reorder({ encoder: MeshoptEncoder, target: "size" })
);
await Promise.all(document.getRoot().listTextures().map(convertirTexture));
if (document.getRoot().listTextures().some((t) => t.getMimeType() === "image/webp"))
  document.createExtension(EXTTextureWebP).setRequired(true);
document.createExtension(EXTMeshoptCompression).setRequired(true)
  .setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });

const resultat = await io.writeBinary(document);
// Relire le fichier produit : ne rien écrire si une information du jeu a changé.
if (empreinte(await io.readBinary(resultat)) !== avant)
  throw new Error("Le modèle optimisé diffère de l'original (noms, positions ou métadonnées) : rien n'est écrit.");
await writeFile(sortie, resultat);

const mo = (octets) => `${(octets / 1e6).toFixed(2)} Mo`;
console.log(`${mo(source.byteLength)} → ${mo(resultat.byteLength)} (−${Math.round((1 - resultat.byteLength / source.byteLength) * 100)} %)`);
