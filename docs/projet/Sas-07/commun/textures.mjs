// Textures dynamiques, communes à toutes les scènes : chaque texture est créée à
// la taille choisie dans Réglages → Textures, puis recréée si ce choix change.
// Une image n'est jamais agrandie : cela coûterait de la mémoire sans détail en plus.
export const TAILLES_TEXTURES = [512, 720, 1024, 2048, 4096];
// Taille des textures dessinées par le code quand le réglage est « Originale ».
const TAILLE_DESSIN = 2048;
const DECODAGES_SIMULTANES = 6;

/** Limite en pixels pour des réglages ; Infinity signifie « Originale ». */
export function tailleReglee({ textureSize, lowEnd }) {
  const taille = textureSize > 0 ? textureSize : Infinity;
  return lowEnd ? Math.min(taille, 512) : taille;
}

/** Dimensions réduites pour tenir dans `max`, proportions gardées, sans agrandir. */
export function dimensions(largeur, hauteur, max) {
  const k = Math.min(1, max / Math.max(largeur, hauteur));
  return [Math.max(1, Math.round(largeur * k)), Math.max(1, Math.round(hauteur * k))];
}

const DECODAGE = { imageOrientation: "none", premultiplyAlpha: "none", colorSpaceConversion: "none" };

async function decoder(blob, max) {
  const image = await createImageBitmap(blob, DECODAGE);
  const [l, h] = dimensions(image.width, image.height, max);
  if (l === image.width && h === image.height) return image;
  try {
    return await createImageBitmap(image, { ...DECODAGE, resizeWidth: l, resizeHeight: h, resizeQuality: "high" });
  } finally {
    image.close();
  }
}

/**
 * Gestionnaire de textures d'une scène.
 * @param THREE module Three.js de la scène
 * @param tailleGPU plus grande texture acceptée par la carte graphique
 * @param taille limite initiale, voir tailleReglee()
 */
export function creerTextures({ THREE, tailleGPU, taille = Infinity, anisotropie = 1 }) {
  const fiches = new Set();
  let voulue = taille;
  let enCours = null;

  const creerImage = (fiche, max) => fiche.dessiner ? dessinerToile(fiche, max) : decoder(fiche.blob, Math.min(max, tailleGPU));

  function dessinerToile({ dessiner, proportions }, max) {
    const cote = Math.min(max === Infinity ? TAILLE_DESSIN : max, tailleGPU);
    const k = cote / Math.max(...proportions);
    const [l, h] = dimensions(proportions[0] * k, proportions[1] * k, cote);
    const toile = document.createElement("canvas");
    toile.width = l;
    toile.height = h;
    const contexte = toile.getContext("2d");
    if (!contexte) throw new Error("Impossible de dessiner une texture : canevas 2D indisponible.");
    dessiner(contexte, l, h);
    return toile;
  }

  function inscrire(fiche, image, max) {
    const texture = new THREE.Texture(image);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.minFilter = THREE.LinearMipmapLinearFilter;
    texture.anisotropy = anisotropie;
    texture.needsUpdate = true;
    // GLTFLoader clone une texture réutilisée avec un autre cadrage : la copie partage
    // la même image et doit être mise à jour avec elle.
    const copies = [texture];
    texture.clone = () => {
      const copie = THREE.Texture.prototype.clone.call(texture);
      copies.push(copie);
      return copie;
    };
    fiches.add(Object.assign(fiche, { texture, copies, max }));
    return texture;
  }

  async function mettreAJour(fiche) {
    const max = voulue;
    const image = await creerImage(fiche, max);
    // Même taille qu'avant (image d'origine déjà plus petite) : rien à renvoyer au GPU.
    const actuelle = fiche.texture.image;
    fiche.max = max;
    if (!fiche.dessiner && actuelle.width === image.width && actuelle.height === image.height) {
      image.close();
      return;
    }
    // Le stockage GPU a une taille fixe : il faut le libérer avant d'en changer.
    const source = new THREE.Source(image);
    for (const texture of fiche.copies) {
      texture.dispose();
      texture.source = source;
      texture.needsUpdate = true;
    }
    actuelle.close?.();
  }

  async function boucle() {
    await null; // plusieurs réglages changés à la suite ne donnent qu'une mise à jour
    const echecs = new Set();
    for (;;) {
      const lot = [...fiches].filter((f) => f.max !== voulue && !echecs.has(f)).slice(0, DECODAGES_SIMULTANES);
      if (!lot.length) return;
      await Promise.all(lot.map((fiche) => mettreAJour(fiche).catch((erreur) => {
        echecs.add(fiche);
        console.error("Texture non redimensionnée :", fiche.texture.name, erreur);
      })));
    }
  }

  function extensionGLTF(parser) {
    const cache = new Map();
    return {
      name: "LASTREFUGE_textures",
      loadTexture(index) {
        const { json } = parser;
        const definition = json.textures[index];
        const source = json.images[definition.extensions?.EXT_texture_webp?.source ?? definition.source];
        if (!source || source.bufferView === undefined) return null;
        if (!cache.has(index)) cache.set(index, (async () => {
          const donnees = await parser.getDependency("bufferView", source.bufferView);
          const fiche = { blob: new Blob([donnees], { type: source.mimeType || "image/png" }) };
          const max = voulue;
          const texture = inscrire(fiche, await creerImage(fiche, max), max);
          texture.flipY = false;
          texture.name = source.name || "";
          return texture;
        })());
        return cache.get(index);
      }
    };
  }

  return {
    /** Branche un GLTFLoader : ses textures sont créées directement à la bonne taille. */
    brancher(chargeur) {
      // Passer avant le lecteur WebP intégré, qui chargerait les images en taille réelle.
      chargeur.pluginCallbacks.unshift(extensionGLTF);
      return chargeur;
    },
    /**
     * Texture dessinée par le code, avec un vrai détail à chaque taille jusqu'à 4096 px.
     * dessiner(contexte2D, largeur, hauteur) est rappelée quand le réglage change.
     */
    dessiner(nom, dessiner, { proportions = [1, 1], colorSpace = THREE.SRGBColorSpace } = {}) {
      const fiche = { dessiner, proportions };
      const texture = inscrire(fiche, creerImage(fiche, voulue), voulue);
      texture.name = nom;
      texture.colorSpace = colorSpace;
      return texture;
    },
    /** Change la taille de toutes les textures ; la promesse aboutit quand tout est prêt. */
    appliquer(max, niveauAnisotropie = anisotropie) {
      voulue = max;
      if (niveauAnisotropie !== anisotropie) {
        anisotropie = niveauAnisotropie;
        for (const texture of [...fiches].flatMap((fiche) => fiche.copies)) {
          texture.anisotropy = anisotropie;
          texture.needsUpdate = true;
        }
      }
      enCours ??= boucle().finally(() => { enCours = null; });
      return enCours;
    },
    /** Libère les textures d'une scène retirée, sur la carte graphique et en mémoire. */
    liberer(liste) {
      for (const fiche of fiches) {
        if (!fiche.copies.some((texture) => liste.has(texture))) continue;
        fiches.delete(fiche);
        for (const texture of fiche.copies) texture.dispose();
        fiche.texture.image?.close?.();
      }
    },
    /** Taille et mémoire GPU estimée (RVBA et mipmaps), utile pour les mesures. */
    etat() {
      let octets = 0;
      for (const { texture: { image } } of fiches) octets += image.width * image.height * 4 * 4 / 3;
      return { taille: voulue, nombre: fiches.size, memoireMo: Math.round(octets / 1e6) };
    }
  };
}
