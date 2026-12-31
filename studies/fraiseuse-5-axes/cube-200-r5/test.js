/* SPDX-License-Identifier: GPL-3.0-only
   Confronte la r5 aux seuils de criteres.json (identiques à ceux fixés pour r4). Écrit VALIDATION.md.
   Contrôles stricts partagés : ../cube-200-r4/verif.js. Sortie 1 si la géométrie régresse.  node test.js */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const f=n=>path.join(__dirname,n),J=n=>{try{return JSON.parse(fs.readFileSync(f(n),'utf8'));}catch{return null;}};
const M=require('./model'),C=require('./criteres.json'),VF=require('../cube-200-r4/verif');
require('../cube-200-r4/test_negatifs');
assert.deepEqual(C,J('../cube-200-r4/criteres.json'),'seuils r5 différents de ceux fixés pour r4');
const V='VALIDÉ',E='ÉCHEC',A='À CONFIRMER',D='DONNÉES INSUFFISANTES',L=[];
const t=(groupe,nom,statut,detail)=>L.push({groupe,nom,statut,detail}),si=b=>b?V:E,TAILLES=['50','100','200'];
const res=J('results.json'),chemin=J('corners-path.json'),montage=J('montage.json'),col=J('resultats/collisions.json'),sens=J('resultats/sens_de_a.json'),
 st=J('resultats/structure.json'),pre=J('resultats/precision.json'),tr=J('resultats/transmissions.json'),r3=J('../cube-200-r4/resultats/accessible.json'),temoin=J('../cube-200-r4/resultats/temoin.json');
let G='Géométrie';const g=C.geometrie;
t(G,'axe de basculement sous le plateau',si(require('./params').GEOM.d>15),require('./params').GEOM.d+' mm sous le dessus du plateau (plateau de 15 mm)');
t(G,'débattement A conservé à ±110°',si(M.P.limitA===110),'±'+M.P.limitA+'°');
t(G,'rotations A/C libres',res?si(VF.complet(res.rotation,g.rotation)):D,(res?.rotation.free)+' / '+g.rotation);
t(G,'approches sur cinq faces (brut 200)',res?si(VF.surfaces(res.surface,g.surfaces/g.faces)):D,(res?.surface||[]).reduce((s,x)=>s+x.free,0)+' / '+g.surfaces);
t(G,'parcours des coins (tous libres, au moins '+g.parcours_coins+' poses)',chemin?si(chemin.total>=g.parcours_coins&&chemin.free===chemin.total):D,chemin?.free+' / '+chemin?.total+' (courses plus longues qu’en r4)');
t(G,'mouvements simultanés',res?si(VF.complet(res.coordinated,g.coordonnees)):D,res?.coordinated.free+' / '+g.coordonnees);
t(G,'aucune pièce flottante',si(M.linked(M.home).length===0),M.linked(M.home).join()||'tout raccordé');
t(G,'montage : interpénétrations, mouvement relatif, patins',si(VF.montage(montage,38)),montage?montage.poses+' poses':'absent');
t(G,'balayage A/C : grille complète, aucune collision',col?si(VF.balayage(col.balayage,45*36)):D,col?col.balayage.grille_base_evaluee+' / 1620, '+col.balayage.poses+' au total':'absent');
t(G,'jeu tournant / fixe ≥ '+g.jeu_tournant_fixe_min_mm+' mm',col?si(VF.jeu(col.balayage,g.jeu_tournant_fixe_min_mm)):D,col?col.balayage.distance_min_mm+' mm : minimum fixé, pas une marge physique':'absent');
t(G,'huit sommets distincts accessibles (200)',col?si(VF.sommets(col.sommets)):D,(col?.sommets||[]).filter(s=>s.accessible===true).length+' / 8');
t(G,'cinq faces, arêtes comprises (200)',col?si(VF.faces(col.faces,81)):D,VF.FACES.map(x=>x+' '+(col?.faces?.[x]?col.faces[x].accessibles+'/'+col.faces[x].points:'absente')).join(', '));
for(const c of TAILLES){const x=col?.tailles?.find(v=>v.cote_mm===+c),ok=!!x&&x.rotation_libre==='552/552'&&x.approches_5_faces==='245/245'&&x.faces_carte==='125/125'&&x.sommets==='8/8';
 t(G,'brut de '+c+' mm : rotations, cinq faces, huit sommets',x?si(ok):D,x?'rehausse '+x.rehausse_mm+' mm ; '+x.approches_5_faces+', '+x.faces_carte+', '+x.sommets:'absent');}
t(G,'un seul signe de A suffit à couvrir les cinq faces',sens?si(sens.A_negatif==='405/405'&&sens.A_positif==='405/405'):D,sens?'A ≤ 0 : '+sens.A_negatif+' ; A ≥ 0 : '+sens.A_positif:'absent');
t(G,'symétrie ±A au même point et au même C',E,'à +110° le coulant Z, derrière la broche, heurte le brut là où −110° passe (usiner avec C + 180°)');
t(G,'face de bridage (dessous)',A,'non usinable : reprise obligatoire');
t(G,'changement d’outil à tout angle A',col&&VF.positif(col.idem_sur_toute_la_course_A_mm)?A:E,col?.idem_sur_toute_la_course_A_mm+' mm de dégagement ; porte-outil non défini');
G='Transmissions et perte d’énergie';
for(const c of TAILLES){const x=tr?.bruts?.[c];if(!x){t(G,'couples brut '+c,D,'absent');continue;}
 const lim=C.transmission.part_du_couple_disponible_a_vitesse_reelle_max;
 t(G,'brut '+c+' : couple A ≤ 50 %, ressort unique '+tr.ressort.force_N+' N',x.A.part_du_disponible<=lim?A:E,x.A.service_Nm+' N·m ('+x.A.part_du_disponible+')');
 t(G,'brut '+c+' : couple A ≤ 50 %, ressort réglé pour ce brut ('+x.force_reglee_N+' N)',x.A_ressort_regle.part_du_disponible<=lim?A:E,x.A_ressort_regle.service_Nm+' N·m ('+x.A_ressort_regle.part_du_disponible+')');
 t(G,'brut '+c+' : couple C ≤ 50 %',x.C.part_du_disponible<=lim?A:E,x.C.service_Nm+' N·m ('+x.C.part_du_disponible+')');
 for(const n of ['A','C'])t(G,'brut '+c+' : mouvement perdu '+n+' ≤ '+C.transmission.mouvement_perdu_au_coin_max_um.jalon+' µm',x[n].mouvement_perdu_um<=C.transmission.mouvement_perdu_au_coin_max_um.jalon?A:E,x[n].mouvement_perdu_um+' µm avec 1′ supposé');}
t(G,'retenue A hors énergie, frein serré',tr&&tr.perte_d_energie.couple_tenu_Nm>tr.perte_d_energie.gravite_max_Nm?A:E,tr?tr.perte_d_energie.couple_tenu_Nm+' N·m pour '+tr.perte_d_energie.gravite_max_Nm+' ; non mesuré':'absent');
t(G,'retenue A si le frein ou le réducteur cède',E,'aucune seconde retenue : le plateau bascule jusqu’en butée');
t(G,'butées A capables d’arrêter cette chute',D,'énergie de choc non calculée, butées non dimensionnées');
G='Simulation';
if(st){for(const [c,l] of Object.entries(st.convergence)){const a=l.at(-2).um_par_N,b=l.at(-1).um_par_N,e=100*Math.abs(a-b)/b;t(G,'convergence côté '+c,si(e<C.simulation.convergence_maillage_max_pct),e.toFixed(1)+' % entre '+l.at(-2).maille+' et '+l.at(-1).maille+' mm');}
 const pm=VF.premierMode(st.modes_structure);t(G,'premier mode de structure ≥ '+C.simulation.premier_mode_min_Hz+' Hz',pm===null?D:pm>=C.simulation.premier_mode_min_Hz?A:E,pm===null?'absent':'au plus bas '+pm+' Hz, contacts collés et A rigide en torsion : la résonance de A (lignes suivantes) est plus basse');
 for(const c of TAILLES){const x=st.tailles[c],ok=!!x&&x.sommets_couverts===8&&VF.positif(x.indexe.um_par_N_pire)&&VF.positif(x.continu.um_par_N_pire);
  t(G,'brut '+c+' : souplesse aux 8 sommets atteignables',ok?A:D,ok?x.configurations+' configurations : 3+2 '+x.indexe.um_par_N_pire+', 5 axes '+x.continu.um_par_N_pire+' µm/N':'absent');}
 const s5=st.tailles['200'].indexe.um_par_N_pire,s3=r3?.revisions.r3.indexe.um_par_N_pire;
 t(G,'souplesse 3+2 (brut 200) pas pire que r3',VF.positif(s5)&&VF.positif(s3)?(s5<=s3?A:E):D,s5+' µm/N contre '+s3+' ; dépend de la raideur supposée du réducteur');
 if(tr)for(const c of TAILLES){const fA=Math.sqrt(3.35e4/tr.bruts[c].inertie_A_kg_m2)/(2*Math.PI);
  t(G,'brut '+c+' : résonance de A sur la souplesse du réducteur ≥ 50 Hz',!VF.positif(fA)?D:fA>=50?A:E,fA.toFixed(0)+' Hz (raideur supposée)');}
}else t(G,'éléments finis',D,'fem/etude.py non exécuté');
t(G,'poutre témoin',VF.temoin(temoin)?si(Math.max(...temoin.map(x=>100*Math.abs(x.fleche_mm/x.fleche_theorie_mm-1)))<=C.simulation.ecart_poutre_analytique_max_pct):D,'r4/resultats/temoin.json, même solveur');
G='Précision au coin (sous '+C.effort_reference_N+' N)';
for(const c of TAILLES)for(const mode of ['indexe','continu'])for(const [nom,cible] of Object.entries(C.precision_au_coin_um)){const x=pre?.bruts?.[c]?.['dessine_'+mode],y=pre?.bruts?.[c]?.['ameliore_'+mode],v=x?.total_um[C.effort_reference_N];
 t(G,'brut '+c+', '+(mode==='indexe'?'3+2':'5 axes')+' : '+nom+' '+cible/1000+' mm',!VF.positif(v)?D:v<=cible?A:E,x?'dessiné '+v+' µm ; amélioré '+y.total_um[C.effort_reference_N]+' µm':'absent');}
G='Masse, montage, sécurité';
const bhb=tr?.bruts?.['200']?tr.bruts['200'].masse_tournante_kg-21.6:null;
t(G,'berceau hors brut ≤ '+C.masse.berceau_hors_brut_max_kg+' kg',VF.positif(bhb)?si(bhb<=C.masse.berceau_hors_brut_max_kg):D,bhb?.toFixed(1)+' kg');
{const {m}=M.pose(M.home),o=n=>m.find(x=>x.id===n),libre=(o('plateau C').pos[2]-o('plateau C').half[2])-(o('pont berceau A').pos[2]+o('pont berceau A').half[2]);
 const rayon=Math.hypot(o('vis palette 1 1').pos[0],o('vis palette 1 1').pos[1])-o('vis palette 1 1').half[0],st_=o('reducteur C stator').half[0];
 t(G,'vis de palette posables par dessous (vis M6×25, tête comprise 31 mm)',libre>=31&&rayon>st_?A:E,libre.toFixed(0)+' mm libres ; passe à '+(rayon-st_).toFixed(1)+' mm du stator ; clé non modélisée');}
t(G,'liaison moteur / réducteur',D,'alésage 19 mm, arbres moteur 8 mm : adaptateur non dessiné, pont sans passage d’arbre');
t(G,'bridage du cube de 200',A,'4 vis M8 dans la face de dessous taraudée ; tenue non calculée');
t(G,'bridage des bruts de 50 et 100',D,'rehausse dessinée, fixation du brut dessus non conçue');
t(G,'bride C serrable avec le brut de 200',E,'vis verticale à 2 mm sous le cube : aucune clé ne s’engage (revue)');
t(G,'rappel réalisable avec un vérin du commerce',E,'course 103 mm pour 150 mm de longueur fermée (revue)');
t(G,'retenue Z en cas de rupture de vis',E,'aucune seconde retenue');
t(G,'câbles, arrêt d’urgence, fins de course, enceinte',D,'non dessinés');
t(G,'mise en mouvement réelle',E,'interdite avant revue qualifiée');
const ordre=[...new Set(L.map(l=>l.groupe))],n={};for(const l of L)n[l.statut]=(n[l.statut]||0)+1;
let out='# Validation r5 (généré par `node test.js`, ne pas éditer)\n\nStatuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.\n\n'+Object.entries(n).map(([k,v])=>k+' : '+v).join(' · ')+'\n';
for(const gr of ordre){out+='\n## '+gr+'\n\n| Contrôle | Statut | Détail |\n|---|---|---|\n';for(const l of L.filter(l=>l.groupe===gr))out+='| '+l.nom+' | '+l.statut+' | '+l.detail+' |\n';}
fs.writeFileSync(f('VALIDATION.md'),out);console.log(n);
const regression=L.filter(l=>l.groupe==='Géométrie'&&l.statut===E&&!l.nom.startsWith('symétrie'));
if(regression.length){console.error('RÉGRESSION',regression);process.exit(1);}console.log('non-régression OK');
