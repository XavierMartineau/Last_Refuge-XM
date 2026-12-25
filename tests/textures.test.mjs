import test from "node:test";
import assert from "node:assert/strict";
import { creerTextures, dimensions, tailleReglee, TAILLES_TEXTURES } from "../docs/projet/Sas-07/commun/textures.mjs";

class Source { constructor(data) { this.data = data; } }
class Texture {
  constructor(image) { this.source = new Source(image); this.disposed = 0; }
  get image() { return this.source.data; }
  clone() { const t = new Texture(); t.source = this.source; return t; }
  dispose() { this.disposed++; }
}
const THREE = { Source, Texture, SRGBColorSpace: "srgb" };
let decodages = 0;
globalThis.createImageBitmap = async (source, options) => {
  if (source instanceof Blob) decodages++;
  const [l, h] = source instanceof Blob ? (await source.text()).split("x").map(Number) : [source.width, source.height];
  return { width: options.resizeWidth || l, height: options.resizeHeight || h, close() {} };
};
globalThis.document = { createElement: () => ({ getContext: () => ({}) }) };

function analyseur(...tailles) {
  return {
    json: {
      textures: tailles.map((_, i) => ({ extensions: { EXT_texture_webp: { source: i } } })),
      images: tailles.map((t, i) => ({ name: t, bufferView: i, mimeType: "image/webp" }))
    },
    getDependency: async (_, i) => tailles[i]
  };
}

// Le lecteur du projet doit précéder ceux déjà inscrits dans GLTFLoader.
function extension(gestion, parser) {
  const integre = () => null;
  const chargeur = gestion.brancher({ pluginCallbacks: [integre] });
  assert.equal(chargeur.pluginCallbacks[1], integre);
  return chargeur.pluginCallbacks[0](parser);
}

test("les réglages donnent la limite, plafonnée à 512 px en mode performance", () => {
  for (const taille of TAILLES_TEXTURES) assert.equal(tailleReglee({ textureSize: taille }), taille);
  assert.equal(tailleReglee({ textureSize: 0 }), Infinity);
  assert.equal(tailleReglee({ textureSize: 0, lowEnd: true }), 512);
  assert.equal(tailleReglee({ textureSize: 4096, lowEnd: true }), 512);
});

test("les proportions sont gardées et une image n'est jamais agrandie", () => {
  assert.deepEqual(dimensions(4096, 2048, 720), [720, 360]);
  assert.deepEqual(dimensions(1024, 180, 4096), [1024, 180]);
  assert.deepEqual(dimensions(4096, 1, 512), [512, 1]);
});

test("une texture du modèle est créée puis recréée à la taille demandée", async () => {
  const gestion = creerTextures({ THREE, tailleGPU: 8192, taille: 720 });
  const modele = extension(gestion, analyseur("4096x4096", "256x128"));
  const [grande, petite] = await Promise.all([modele.loadTexture(0), modele.loadTexture(1)]);
  assert.equal(await modele.loadTexture(0), grande);
  const copie = grande.clone();
  assert.equal(grande.image.width, 720);
  for (const taille of [512, 1024, 2048, 4096]) {
    await gestion.appliquer(taille);
    assert.equal(grande.image.width, taille);
    assert.equal(copie.image, grande.image);
  }
  assert.equal(grande.disposed, 4);
  assert.equal(copie.disposed, 4);
  assert.equal(petite.image.width, 256);
  assert.equal(petite.disposed, 0);
});

test("la carte graphique borne la taille et des changements rapides ne gardent que le dernier", async () => {
  const gestion = creerTextures({ THREE, tailleGPU: 2048, taille: 512 });
  const texture = await extension(gestion, analyseur("4096x4096")).loadTexture(0);
  decodages = 0;
  gestion.appliquer(1024);
  gestion.appliquer(720);
  await gestion.appliquer(4096);
  assert.equal(decodages, 1);
  assert.equal(texture.image.width, 2048);
});

test("une texture dessinée est vraiment redessinée à chaque taille", async () => {
  const gestion = creerTextures({ THREE, tailleGPU: 4096, taille: 512 });
  const appels = [];
  const texture = gestion.dessiner("mur", (_, l, h) => appels.push([l, h]), { proportions: [2, 1] });
  await gestion.appliquer(4096);
  await gestion.appliquer(Infinity);
  assert.deepEqual(appels, [[512, 256], [4096, 2048], [2048, 1024]]);
  assert.equal(texture.image.width, 2048);
});
