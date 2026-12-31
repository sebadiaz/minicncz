/* SPDX-License-Identifier: GPL-3.0-only
   Contrôles stricts sur les résultats. Règle : une donnée absente, vide, en double ou non numérique ne donne
   JAMAIS « vrai » (un every() sur une liste vide vaut vrai en JavaScript : piège corrigé ici). */
const FACES=['dessus','X+','X-','Y+','Y-'];
const fini=v=>typeof v==='number'&&Number.isFinite(v);
/* huit sommets distincts (±1,±1,±1), chacun présent une seule fois et accessible */
function sommets(l){if(!Array.isArray(l)||l.length!==8)return false;const vus=new Set();
 for(const s of l){if(!s||!Array.isArray(s.sommet)||s.sommet.length!==3||!s.sommet.every(v=>v===1||v===-1)||s.accessible!==true)return false;vus.add(s.sommet.join());}
 return vus.size===8;}
/* les cinq faces attendues, avec leur nombre de points exact, tous accessibles */
function faces(o,points){if(!o||!fini(points)||points<=0)return false;return FACES.every(f=>o[f]&&o[f].points===points&&o[f].accessibles===points);}
/* approches de surface : une entrée par face attendue, total exact, toutes libres */
function surfaces(l,parFace){if(!Array.isArray(l)||l.length!==FACES.length)return false;const noms={'dessus':1,'X+':1,'X-':1,'Y+':1,'Y-':1};
 const vus=new Set();for(const s of l){if(!s||!noms[s.face]||s.total!==parFace||s.free!==parFace)return false;vus.add(s.face);}return vus.size===FACES.length;}
/* compteur intégral : total ET libres égaux à l'attendu */
const complet=(o,n,cle='free')=>!!o&&fini(n)&&n>0&&o.total===n&&o[cle]===n;
/* balayage : toute la grille de base évaluée, sans collision */
function balayage(b,attendues){return !!b&&b.grille_base_attendue===attendues&&b.grille_base_evaluee===attendues&&fini(b.poses)&&b.poses>=attendues&&b.collisions===0;}
const jeu=(b,min)=>!!b&&fini(b.distance_min_mm)&&b.distance_min_mm>=min;
/* valeur physique : un nombre fini strictement positif (null <= 3,67 vaut vrai en JavaScript) */
const positif=v=>fini(v)&&v>0;
/* témoin : au moins deux maillages, chacun avec sa flèche et sa théorie */
const temoin=l=>Array.isArray(l)&&l.length>=2&&l.every(x=>x&&positif(x.fleche_mm)&&positif(x.fleche_theorie_mm));
/* montage : verdict ET listes présentes et vides ET nombre de poses */
const montage=(o,poses)=>!!o&&o.etat==='PASS'&&fini(o.poses)&&o.poses>=poses&&['interpenetrations','en_mouvement_relatif','patins_hors_rail'].every(k=>Array.isArray(o[k])&&o[k].length===0);
/* plus petit premier mode, ou null si l'un des deux côtés manque */
const premierMode=o=>{const l=['outil','piece'].map(k=>o&&o[k]&&Array.isArray(o[k].modes_Hz)?o[k].modes_Hz[0]:null);return l.every(positif)?Math.min(...l):null;};
module.exports={positif,temoin,montage,premierMode,FACES,fini,sommets,faces,surfaces,complet,balayage,jeu};
