/* Catalogue des escape rooms du pénitencier.
   difficulty : 1 à 5 · rooms : nombre de salles · minutes : [durée min, durée max] estimée
   image : visuel du dossier, relatif aux pages html/<page>/
   libre : ouverte à tous, sans terminer la fiche d’écrou · version : mention affichée sur le dossier
   url : page jouable (null = en préparation). Ajoutez une entrée ici pour publier une nouvelle escape room. */
window.LAST_REFUGE_ESCAPE_ROOMS = [
  {
    id: "sas-07",
    image: "../../../../assets/images/menu/salles/sas-07.webp",
    code: "SAS 07",
    name: "SAS-07",
    sector: "Sous-sol du bloc C · Bunker de commandement",
    difficulty: 4,
    rooms: 3,
    minutes: [20, 20],
    url: "../../../Sas-07/01-zone-accueil/index.html",
    libre: true,
    version: "VERSION FINALE 01",
    tags: ["3D", "Exploration"],
    description: "Ouvrez le porte-coffre de la Gate 4, traversez le Sas-07 et trouvez la sortie au fond du bunker.",
    narration: "Les portes du pénitencier se sont ouvertes. Explorez les alentours et trouvez le sas de décontamination."
  },
  {
    id: "apocalitpic",
    image: "../../../../assets/images/menu/salles/apocalitpic.webp",
    code: "APO-1",
    name: "Apocalyptic",
    sector: "Surface · Ville détruite",
    difficulty: 4,
    rooms: 4,
    minutes: [30, 45],
    url: null,
    tags: ["3D", "Exploration"],
    description: "Dehors, c’est la fin du monde. Traversez la ville détruite et trouvez un passage vers un refuge.",
    narration: "Le bunker est derrière vous. La route longe un avion écrasé, des barrages abandonnés et des tours éventrées. Quelque part dans ces ruines, un accès mène encore à un refuge : trouvez-le."
  },
  {
    id: "bloc-c",
    image: "../../../../assets/images/menu/salles/bloc-c.webp",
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
    image: "../../../../assets/images/menu/salles/infirmerie.webp",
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
    image: "../../../../assets/images/menu/salles/armurerie.webp",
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
