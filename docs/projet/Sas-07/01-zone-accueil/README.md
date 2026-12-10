# Zone 01 — monde Z-17 importé

Cette zone contient les quatre fichiers de l'archive `z17_monde_depart.zip`.
La page autonome `index.html` charge `index.css`, `index.js`, `quete.mjs` et
`z17_monde.glb` dans le même dossier. Les scripts Python sont les sources de
génération fournies dans l'archive.

Depuis la racine du dépôt, lancez `python -m http.server 8000`, puis ouvrez
`http://localhost:8000/docs/projet/Sas-07/01-zone-accueil/`. Une connexion
Internet est nécessaire pour charger Three.js depuis le CDN. Choisissez
« Commencer » pour explorer le monde.

La scène possède ses propres commandes : ZQSD ou WASD pour marcher, Maj pour
courir, C pour s'accroupir et la souris pour regarder. Un clic sur un objet
ouvrable visé à moins de 3 m permet d'interagir. Les portes automatiques
s'ouvrent à l'approche. Échap libère le curseur ; cliquez dans la scène pour
le recapturer. La scène n'est pas encore reliée au lancement du Sas 07 ni à
ses réglages ou son système sonore ; le jeu principal reste en reconstruction.

Le HUD affiche les objectifs. Après le passage de la décontamination vers le
bunker, l'objectif principal devient « Aller au prochain niveau » et
l'objectif facultatif « Explorer le sous-sol ». Le prochain niveau reste
verrouillé tant qu'il n'est pas configuré. La progression de cette quête est
conservée pendant la session de la page, sans sauvegarde.
