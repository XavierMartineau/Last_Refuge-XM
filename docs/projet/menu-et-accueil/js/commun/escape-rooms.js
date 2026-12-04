/* Catalogue des escape rooms du pénitencier.
   difficulty : 1 à 5 · rooms : nombre de salles · minutes : [durée min, durée max] estimée
   url : page jouable (null = en préparation). Ajoutez une entrée ici pour publier une nouvelle escape room. */
window.LAST_REFUGE_ESCAPE_ROOMS = [
  {
    id: "sas-07",
    code: "SAS 07",
    name: "Bunker nord",
    sector: "Sous-sol du bloc C · Bunker de commandement",
    difficulty: 4,
    rooms: 3,
    minutes: [40, 60],
    url: "../../../Sas-07/html/escape-room.html",
    tags: ["3D", "Exploration"],
    description: "Explorez la Gate 4, ouvrez le porte-coffre et descendez dans le bunker. Les zones suivantes sont en préparation.",
    narration: "Les portes du pénitencier se sont ouvertes. Traversez le poste de contrôle de la Gate 4 et explorez le bunker souterrain."
  },
  {
    id: "bloc-c",
    code: "BLOC C",
    name: "Couloir des cellules",
    sector: "Quartier de détention",
    difficulty: 2,
    rooms: 5,
    minutes: [25, 40],
    url: null,
    tags: ["Fouille", "Crochetage", "Initiation"],
    description: "Une évasion d’initiation : sortez de votre cellule, fouillez celles des voisins et ouvrez la grille du couloir.",
    narration: "La porte de votre cellule s’est déverrouillée pendant la nuit, en même temps que toutes les autres. Le couloir est silencieux, mais les lits voisins sont vides et le sol est marqué de traînées sombres. Le surveillant a laissé son trousseau quelque part dans le bloc : retrouvez-le avant que les détenus disparus ne reviennent."
  },
  {
    id: "infirmerie",
    code: "INF-3",
    name: "Patient zéro",
    sector: "Aile médicale",
    difficulty: 3,
    rooms: 7,
    minutes: [45, 60],
    url: null,
    tags: ["Énigmes", "Laboratoire", "Infiltration"],
    description: "Dans l’infirmerie condamnée, reconstituez le dossier du premier détenu infecté pour récupérer l’antidote expérimental.",
    narration: "Tout a commencé ici. Les registres parlent d’un détenu transféré de nuit depuis une base militaire, d’une fièvre qui ne baissait pas et d’un médecin qui a fini par s’enfermer avec ses notes. Les vitres sont couvertes de mains ensanglantées. Si un remède existe, il se trouve derrière la porte du laboratoire."
  },
  {
    id: "armurerie",
    code: "ARM-1",
    name: "Dernière cartouche",
    sector: "Armurerie et mirador",
    difficulty: 5,
    rooms: 9,
    minutes: [75, 120],
    url: null,
    tags: ["Combat", "Survie", "Expert"],
    description: "Rejoignez l’armurerie puis le mirador nord sous la pression d’une horde, avec des munitions comptées.",
    narration: "Le haut-parleur du mirador nord crache le même message en boucle : « Hélicoptère d’extraction à l’aube. Un seul passage. » Entre vous et le toit, il y a l’armurerie verrouillée, la cour de promenade et deux cents détenus qui ne dorment plus. Chaque balle compte."
  }
];
