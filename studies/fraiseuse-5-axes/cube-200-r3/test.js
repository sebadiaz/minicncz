/* SPDX-License-Identifier: GPL-3.0-only
   Contrôles à quatre statuts -> VALIDATION.md. Code de sortie 1 si une NON-RÉGRESSION géométrique échoue.
   Lancer d'abord : analyse.js, check_path.js, check_montage.js, calc/*.js, calc/structure.py. */
const fs=require('node:fs'),path=require('node:path'),M=require('./model'),PR=require('./params'),VF=require('../cube-200-r4/verif');
const R=n=>{try{return JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));}catch{return null;}};
const res=R('results.json'),chemin=R('corners-path.json'),montage=R('montage.json'),tr=R('resultats/transmissions.json'),rl=R('resultats/roulements.json'),st=R('resultats/structure.json'),pre=R('resultats/precision.json'),col=R('resultats/collisions.json');
const V='VALIDÉ',E='ÉCHEC',C='À CONFIRMER',D='DONNÉES INSUFFISANTES',L=[];let regression=false;
function t(groupe,nom,statut,detail,geo=false){L.push({groupe,nom,statut,detail});if(geo&&statut!==V)regression=true;}
const si=(ok,sinon=E,oui=V)=>ok===null||ok===undefined?D:ok?oui:sinon;
/* 1. non-régression géométrique (modèle de boîtes) */
const G='Géométrie (modèle d’encombrement)';
t(G,'rotation A/C outil retiré',si(res&&res.rotation.total===3240&&res.rotation.free===3240),res&&res.rotation.free+' / 3240',true);
t(G,'X/Y outil retiré',si(res&&res.travel.free===81&&res.travel.total===81),res&&res.travel.free+' / 81',true);
const faces=res&&res.surface.reduce((s,f)=>s+f.free,0);t(G,'approches sur cinq faces',si(faces===605),faces+' / 605',true);
t(G,'parcours des coins',si(chemin&&chemin.total===855&&chemin.free===855),chemin&&chemin.free+' / '+chemin.total,true);
t(G,'positions coordonnées',si(res&&res.coordinated.free===121),res&&res.coordinated.free+' / 121',true);
t(G,'aucune pièce flottante (pose neutre)',si(M.linked(M.home).length===0),M.linked(M.home).join(', ')||'tout raccordé',true);
t(G,'montage : interpénétrations et patins, tendeurs aux deux bouts',si(montage&&montage.etat==='PASS'),montage&&montage.poses+' poses',true);
{const bad=[];for(let i=0;i<M.COAX.length;i++)for(let j=i+1;j<M.COAX.length;j++){const [a,ai,ae,a0,a1]=M.COAX[i],[b,bi,be,b0,b1]=M.COAX[j];
  if(Math.min(a1,b1)-Math.max(a0,b0)>1e-9&&Math.min(ae,be)-Math.max(ai,bi)>1e-9)bad.push(a+' / '+b);}
 t(G,'pile coaxiale C sans interpénétration (rayon, z)',si(!bad.length),bad.join(', ')||M.COAX.length+' pièces',true);}
for(const [n,e] of Object.entries(PR.E)){const [z1,z2]=PR.GEOM[n],L0=PR.DATA.courroie[n].L;t(G,'courroie '+n+' : longueur catalogue à l’entraxe dessiné',si(Math.abs(PR.longueur(e,z1,z2)-L0)<.01),'E = '+e.toFixed(2)+' mm, L = '+L0,true);}
t(G,'entraxes du dessin conformes aux courroies',si((()=>{const T=M.transmissions(M.P);return Math.abs(Math.hypot(T.J[0],T.J[1]-M.P.pivotZ)-PR.E.A2)<.01&&Math.abs(Math.hypot(T.MOT[0]-T.J[0],T.MOT[1]-T.J[1])-PR.E.A1)<.01&&Math.abs(T.C-PR.E.C)<.01;})()),'A1, A2, C',true);
/* 2. volume d'usinage */
const U='Volume d’usinage';
t(U,'balayage A/C raffiné : aucune collision',si(col&&col.balayage.collisions===0),col&&col.balayage.poses+' poses, distance mini '+col.balayage.distance_min_mm+' mm ('+col.balayage.paire.join(' / ')+')');
t(U,'huit sommets du cube accessibles',col?si(VF.sommets(col.sommets)):D,col&&(col.sommets||[]).filter(s=>s.accessible===true).length+' / 8');
for(const f of [...VF.FACES,'dessous']){const v=col&&col.faces&&col.faces[f];t(U,'face '+f+' (arêtes comprises)',!v?D:f==='dessous'?C:si(v.points===81&&v.accessibles===81),v?v.accessibles+' / '+v.points+(f==='dessous'?' : face de bridage, reprise obligatoire':''):'donnée absente');}
t(U,'dégagement de changement d’outil à A = 0, Z en haut',col?(col.pointe_au_dessus_de_tout_a_Z_max_et_A0_mm>=40?C:E):D,col&&col.pointe_au_dessus_de_tout_a_Z_max_et_A0_mm+' mm ; besoin réel (porte-outil) non défini');
t(U,'changement d’outil à n’importe quel angle A',si(col&&col.idem_sur_toute_la_course_A_mm>0),col&&col.idem_sur_toute_la_course_A_mm+' mm : le plateau basculé dépasse la pointe ; revenir à A = 0 obligatoire');
t(U,'câbles, flexibles, aspiration, enceinte',D,'non modélisés');
/* 3. transmissions */
const T='Transmissions';
for(const e of tr.etages)t(T,'courroie '+e.nom+' : capacité au couple moteur maximal',e.couple_corrige_Nm===null?D:e.marge_saut_de_dents>=PR.HYP.Ks?C:E,'capacité / couple moteur maximal = '+e.marge_saut_de_dents+', exigé '+PR.HYP.Ks+' (facteur de service supposé ; table HTD appliquée au GT3)');
t(T,'A : couple de service ≤ 50 % du disponible',si(tr.A.part_du_couple_max<=.5,E,C),tr.A.service_Nm+' N·m pour '+tr.A.couple_max_sortie_Nm+' N·m');
t(T,'C : couple de service en 5 axes ≤ 50 % du disponible',si(tr.C.part_du_couple_max<=.5,E,C),tr.C.service_Nm+' N·m pour '+tr.C.couple_max_sortie_Nm+' N·m');
t(T,'C : coupe indexée tenue par la bride',D,tr.C.coupe_indexee_Nm+' N·m à tenir ; bride sans actionneur');
t(T,'A : frein',D,'disque et plaquettes sans actionneur ni fail-safe');
t(T,'A : maintien à la coupure (équilibrage '+tr.equilibrage.force_N+' N)',D,'résiduel '+tr.equilibrage.couple_residuel_max_Nm+' N·m calculé ; aucun vérin choisi ; réversibilité non mesurée');
t(T,'tendeurs : course ±6 mm sans collision',si(montage&&montage.etat==='PASS'),'allongement et jeu de montage requis par Gates : non lus');
t(T,'alésages catalogue des poulies compatibles des arbres',C,'26T sur Ø16 (9,5 à 17,46), 18T sur moteur Ø8 (6,35 à 9,5), 112T douille 2012 sur Ø40, 90T douille 1610 sur Ø20');
t(T,'liaison arbre-moyeu (clavette, douille) : couple',D,'non dimensionnée ni dessinée en détail');
/* 4. roulements */
const B='Roulements et arbres';
t(B,'RB 8016 : sécurité statique ≥ 3',si(rl.C.pire_statique.fs>=3,E,C),'fs = '+rl.C.pire_statique.fs+', M = '+rl.C.moment_de_renversement_max_Nm+' N·m ; formule et épaulements (88/110 ou 91/111) à confirmer');
t(B,'7008 (paire) et 6008 : sécurité statique ≥ 3',si(Math.min(rl.A.palier_fixe.fs_statique,rl.A.palier_libre.fs_statique)>=3,E,C),'fs = '+rl.A.palier_fixe.fs_statique+' et '+rl.A.palier_libre.fs_statique);
t(B,'6004 de l’arbre relais : sécurité statique ≥ 3',si(rl.relais.fs_statique>=3,E,C),'fs = '+rl.relais.fs_statique);
t(G,'tournant / fixe : jeu minimal d’au moins 1 mm',col?si(VF.jeu(col.balayage,1)):D,col&&col.balayage.distance_min_mm+' mm : '+col.balayage.paire.join(' / '));
t(B,'ajustements, précharge, rigidité des roulements',D,'aucune valeur constructeur de rigidité lue');
/* 5. précision */
for(const c of pre.cibles){const ok=c.atteint.filter(s=>s.startsWith('dessine'));t('Précision au coin du brut',c.cible_um/1000+' mm avec le dessin actuel',ok.length?C:E,'effort max par la seule flexion nominale : '+c.effort_max_N_indexe_nominal+' N indexé, '+c.effort_max_N_continu_nominal+' N en continu ; jeux et pas : voir précision');}
t('Précision au coin du brut','titane',E,'aucun effort de coupe établi ; la flexion dépasse 0,1 mm au-delà de '+pre.cibles[0].effort_max_N_indexe_nominal+' N');
t('Précision au coin du brut','vibrations, fréquences propres, broutement',D,'non calculés');
/* 6. sécurité */
for(const [n,s,d] of [['arrêt d’urgence et coupure de puissance',D,'non dessinés'],['fins de course et prises d’origine X, Y, Z, C',D,'non dessinés'],['butées mécaniques A',C,'dessinées, énergie d’impact non calculée'],['carters de courroie',C,'A2 et fond C seulement ; A1 et poulies côté intérieur ouverts'],['rupture de vis Z',E,'aucune seconde retenue'],['enceinte, copeaux, lubrification',D,'non dessinés']])t('Sécurité',n,s,d);
const compte=Object.fromEntries([V,E,C,D].map(s=>[s,L.filter(l=>l.statut===s).length]));
const ordre=[...new Set(L.map(l=>l.groupe))];L.sort((a,b)=>ordre.indexOf(a.groupe)-ordre.indexOf(b.groupe));
let md='# Validation (généré par `node test.js`, ne pas éditer)\n\nStatuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse ou source non relue), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.\n\n';
md+=Object.entries(compte).map(([k,v])=>k+' : '+v).join(' · ')+'\n';let g='';
for(const l of L){if(l.groupe!==g){g=l.groupe;md+='\n## '+g+'\n\n| Contrôle | Statut | Détail |\n|---|---|---|\n';}md+='| '+l.nom+' | '+l.statut+' | '+String(l.detail).replaceAll('|','/')+' |\n';}
fs.writeFileSync(path.join(__dirname,'VALIDATION.md'),md);console.log(compte,regression?'RÉGRESSION':'non-régression OK');process.exit(regression?1:0);
