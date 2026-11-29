/* LAST REFUGE · XM — Escape room « Sas 07 » · Système d’objets interactifs, état de la partie et actions.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   5. SYSTÈME D’OBJETS INTERACTIFS
   interactive(obj,id,hint,actionType,extra) : donne un nom, un id et un userData standard.
   Pour ajouter vos propres événements : Actions.register('mon_id', obj => {...})
   ════════════════════════════════════════════════════════════════ */
function interactive(obj, id, hint, actionType = 'inspect', extra = {}) {
  obj.name = id;
  obj.userData = {
    interactive: true,
    id,
    actionType,
    state: 'idle',
    hint: TEXTS.hints[id] ?? hint,
    ...extra
  };
  return obj;
}
let modalOpen = false; // état « une fenêtre modale est ouverte » (déclaré en premier : utilisé par de nombreux écouteurs)
const State = {
  room: 7, // niveau courant (7 = complexe Z-17)
  focus: null, // objet regardé de près (zoom)
  doorExit: false, // partie terminée
  book: true // carnet de mission (touche O)
};
const Actions = {
  handlers: {},
  register(id, fn) {
    this.handlers[id] = fn;
  }
};
