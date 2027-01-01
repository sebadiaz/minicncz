/* SPDX-License-Identifier: GPL-3.0-only
   Confronte la r6 aux seuils de criteres.json (identiques à r4 et r5) et aux sept défauts de la revue r5.
   Écrit VALIDATION.md. Sortie 1 si la géométrie régresse ou si un résultat est périmé.  node test.js */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const f=n=>path.join(__dirname,n),J=n=>{try{return JSON.parse(fs.readFileSync(f(n),'utf8'));}catch{return null;}};
const M=require('./model'),PR=require('./params'),C=require('./criteres.json'),VF=require('../cube-200-r4/verif'),V6=require('./verif');
require('./test_negatifs');
assert.deepEqual(C,J('../cube-200-r4/criteres.json'),'seuils r6 différents de ceux fixés pour r4');
const V='VALIDÉ',E='ÉCHEC',A='À CONFIRMER',D='DONNÉES INSUFFISANTES',L=[];
const t=(groupe,nom,statut,detail)=>L.push({groupe,nom,statut,detail}),si=b=>b?V:E,T=['50','100','200'],emp=V6.empreinte();
const res=J('results.json'),chemin=J('corners-path.json'),montage=J('montage.json'),col=J('resultats/collisions.json'),sens=J('resultats/sens_de_a.json'),
 st=J('resultats/structure.json'),pre=J('resultats/precision.json'),ef=J('resultats/efforts.json'),eq=J('resultats/equilibrage.json'),temoin=J('../cube-200-r4/resultats/temoin.json');
const mm=v=>+v.toFixed(3)+' mm',u=v=>Math.ceil(v);      // affichage seul ; les seuils comparent les valeurs brutes
let G='Géométrie';const g=C.geometrie;
t(G,'pivot de A sous le plateau',si(PR.GEOM.d>15),PR.GEOM.d+' mm sous le dessus du plateau');
t(G,'butée logicielle de A à ±110° conservée',si(M.P.limitA===110),'±'+M.P.limitA+'°');
t(G,'rotations A/C libres',res?si(VF.complet(res.rotation,g.rotation)):D,res?.rotation.free+' / '+g.rotation);
t(G,'approches cinq faces (brut 200)',res?si(VF.surfaces(res.surface,g.surfaces/g.faces)):D,(res?.surface||[]).reduce((s,x)=>s+x.free,0)+' / '+g.surfaces);
t(G,'parcours des coins',chemin?si(chemin.total>=g.parcours_coins&&chemin.free===chemin.total):D,chemin?.free+' / '+chemin?.total);
t(G,'mouvements simultanés',res?si(VF.complet(res.coordinated,g.coordonnees)):D,res?.coordinated.free+' / '+g.coordonnees);
t(G,'aucune pièce flottante',si(T.every(c=>M.linked(M.home,M.brut(+c)).length===0)),'trois bruts');
t(G,'montage : interpénétrations, mouvement relatif, patins',si(VF.montage(montage,38)),montage?montage.poses+' poses':'absent');
t(G,'balayage A/C sans collision',col?si(V6.balayageComplet(col.balayage,emp,V6.posesAttendues())):D,col?col.balayage.poses+' poses, raffinement compris':'absent');
const dg=V6.degagement();
t(G,'jeu tournant / fixe ≥ '+g.jeu_tournant_fixe_min_mm+' mm (seuil d’origine)',si(V6.auMoins(dg.min_mm,g.jeu_tournant_fixe_min_mm)),mm(dg.min_mm));
t(G,'objectif r6 : dégagement ≥ 5 mm',si(V6.auMoins(dg.min_mm,5)),mm(dg.min_mm)+' ('+dg.paire+'), '+dg.poses+' poses ; modèle en boîtes, pas une marge physique');
t(G,'huit sommets distincts (200)',col?si(VF.sommets(col.sommets)):D,(col?.sommets||[]).filter(s=>s.accessible===true).length+' / 8');
t(G,'cinq faces, arêtes comprises (200)',col?si(VF.faces(col.faces,81)):D,VF.FACES.map(x=>x+' '+(col?.faces?.[x]?col.faces[x].accessibles+'/'+col.faces[x].points:'absente')).join(', '));
for(const c of T){const x=col?.tailles?.find(v=>v.cote_mm===+c),ok=!!x&&x.rotation_libre==='552/552'&&x.approches_5_faces==='245/245'&&x.faces_carte==='125/125'&&x.sommets==='8/8';
 t(G,'brut '+c+' : rotations, cinq faces, huit sommets',x?si(ok):D,x?x.approches_5_faces+', '+x.faces_carte+', '+x.sommets:'absent');}
t(G,'un seul signe de A couvre les cinq faces',sens?si(sens.A_negatif==='405/405'&&sens.A_positif==='405/405'):D,sens?'A ≤ 0 : '+sens.A_negatif+' ; A ≥ 0 : '+sens.A_positif:'absent');
const sy=V6.symetrie();t(G,'±110° équivalents au même C (brut 200)',sy['-110']===sy['110']&&sy['110']>0?V:E,'points accessibles : −110° '+sy['-110']+', +110° '+sy['110']);
t(G,'face de bridage (dessous)',A,'non usinable : reprise obligatoire');
G='Liaisons et serrages';
const dl=V6.disqueLibre();t(G,'disque Ø320 libre des supports d’étrier (rayon exact)',si(dl.pieces===2&&dl.jeu_mm>=2),mm(dl.jeu_mm));
const cx=V6.coaxiale();t(G,'pile coaxiale de l’axe C sans recouvrement',si(cx.pieces===5&&cx.fautes.length===0),cx.pieces+' pièces'+(cx.fautes.length?' : '+cx.fautes.join(', '):''));
const k=V6.cle(60);t(G,'vis de bride C : couloir de clé libre, brut monté, cinq angles de 3+2, trois bruts',V6.cleOK(k)?V:E,k.essais+' essais'+(k.bloques.length?' ; '+k.bloques.join(', '):'')+' ; forme de la main non modélisée');
t(G,'serrage de A : étrier flottant à vis axiale',A,'colonnettes, ressorts de rappel et vis non détaillés ; effort de 2 kN supposé');
t(G,'serrage de C : couple de friction ≥ 2 × couple à 100 N',ef?.bride_C?(ef.bride_C.marge>=2?A:E):D,ef?.bride_C?ef.bride_C.couple_friction_Nm.toFixed(1)+' N·m pour '+ef.bride_C.couple_a_100N_Nm+' ; 2 kN radiaux sur le réducteur, non vérifiés':'absent');
t(G,'moteur / réducteur : adaptateurs 8 vers 19 dessinés',A,'douilles du commerce, référence et longueur d’emmanchement non vérifiées');
t(G,'arbre gauche / joue : moyeu et disque boulonnés dessinés',A,'flasque-support Ø40 non référencé ; vis non calculées en fatigue');
t(G,'rappel constructible (vérin en compression)',eq&&eq.longueur_mm.course<=100&&eq.verin_requis.longueur_comprimee_max_mm>=150?A:E,eq?'course '+eq.longueur_mm.course+' mm, comprimé ≤ '+eq.verin_requis.longueur_comprimee_max_mm+', étendu ≥ '+eq.verin_requis.longueur_etendue_min_mm+' mm ; aucune référence vérifiée':'absent');
t(G,'bridage du cube de 200',A,'4 vis M8 dans la face de dessous taraudée ; contact non mesuré');
t(G,'bridage des bruts de 50 et 100',D,'rehausse dessinée, fixation du brut dessus non conçue');
G='Retenue hors énergie';
for(const c of T){const x=ef?.bruts?.[c]?.hors_energie;t(G,'brut '+c+' : frein secours ≥ 2 × couple à retenir',x?(x.marge_frein_secours>=2?A:E):D,x?x.couple_a_retenir_Nm.toFixed(2)+' N·m à retenir, frein exigé '+x.frein_secours_exige_Nm+' N·m (non référencé)':'absent');}
const sv=ef?.brut_200_sans_verin;
t(G,'brut de 200 sans vérin (oubli ou panne) : le frein secours seul tient',sv?(sv.tenu_par_le_frein_secours_seul?A:E):D,sv?sv.couple_Nm+' N·m à tenir, piste de frein '+sv.frein_piste_Nm+' N·m':'absent');
t(G,'vérin : dépose sans danger',A,'vis de détente dessinée (course 40 mm), glissière et détrompeur non conçus ; précharge d’environ 370 N à A = 0');
t(G,'vérin oublié au réglage du brut de 200',E,eq?'brut de 50 : '+eq.bruts[50].avec_le_reglage_200_Nm.toFixed(1)+' N·m, au-delà du frein secours seul ; procédure à faire respecter':'absent');
t(G,'butées capables d’arrêter une chute',D,'énergie de choc non calculée');
t(G,'retenue Z en cas de rupture de vis',E,'aucune seconde retenue');
G='Simulation';
const ok=V6.structureComplete(st,emp);
t(G,'résultats complets et issus du modèle courant',ok?V:D,ok?'empreinte '+emp:'structure.json absent, incomplet ou périmé');
for(const [n,x] of [['precision.json',pre],['efforts.json',ef]])t(G,n+' issu du modèle courant',x?.empreinte===emp?V:E,x?.empreinte===emp?emp:'absent ou périmé : relancer');
if(ok){for(const [c,l] of Object.entries(st.convergence)){const a=l.at(-2).um_par_N,b=l.at(-1).um_par_N,e=100*Math.abs(a-b)/b;t(G,'convergence côté '+c,si(e<C.simulation.convergence_maillage_max_pct),e.toFixed(1)+' % entre '+l.at(-2).maille+' et '+l.at(-1).maille+' mm');}
 const pm=VF.premierMode(st.modes_structure);t(G,'premier mode de structure (A rigide) ≥ '+C.simulation.premier_mode_min_Hz+' Hz',pm===null?D:pm>=C.simulation.premier_mode_min_Hz?A:E,pm===null?'absent':pm+' Hz, contacts collés');
 const K=st.convention.axes_Nmm_rad.r6;
 for(const [mode,nom] of [['continu','5 axes'],['indexe','3+2']])for(const c of T){const fr=V6.resonance(K[mode][0],st.inertie_A_kg_m2?.[c]);
  t(G,'brut '+c+', '+nom+' : résonance de A ≥ 50 Hz',fr===null?D:fr>=50?A:E,fr===null?'absent':fr.toFixed(0)+' Hz (raideurs supposées)');}
 for(const m of ['indexe','continu']){const s=r=>st.comparaison_brut_200[r][m].um_par_N_pire,n=m==='indexe'?'3+2':'5 axes';
  for(const r of ['r3','r4','r5'])t(G,'brut 200, '+n+' : souplesse pas pire que '+r,s('r6')<=s(r)?A:E,s('r6').toFixed(3)+' µm/N contre '+s(r).toFixed(3)+' ; même convention');}
 for(const r of ['r5'])t(G,'brut 200 : pesanteur (torsion comprise) inférieure à '+r,st.comparaison_brut_200.r6.pesanteur.total_um<st.comparaison_brut_200[r].pesanteur.total_um?A:E,st.comparaison_brut_200.r6.pesanteur.total_um.toFixed(1)+' µm contre '+st.comparaison_brut_200[r].pesanteur.total_um.toFixed(1));
}
t(G,'poutre témoin',VF.temoin(temoin)?si(Math.max(...temoin.map(x=>100*Math.abs(x.fleche_mm/x.fleche_theorie_mm-1)))<=C.simulation.ecart_poutre_analytique_max_pct):D,'r4/resultats/temoin.json, même solveur');
G='Précision au coin (sous '+C.effort_reference_N+' N)';
for(const c of T)for(const mode of ['indexe','continu'])for(const [nom,cible] of Object.entries(C.precision_au_coin_um)){const x=pre?.bruts?.[c]?.['dessine_'+mode],y=pre?.bruts?.[c]?.['ameliore_'+mode],v=x?.total_um[C.effort_reference_N];
 t(G,'brut '+c+', '+(mode==='indexe'?'3+2':'5 axes')+' : '+nom+' '+cible/1000+' mm',!ok||!VF.positif(v)?D:v<=cible?A:E,x?'dessiné '+u(v)+' µm ; amélioré '+u(y.total_um[C.effort_reference_N])+' µm':'absent');}
G='Sécurité';
t(G,'câbles, arrêt d’urgence, fins de course, enceinte, protections',D,'non dessinés');
t(G,'mise en mouvement réelle',E,'interdite avant revue qualifiée');
const ordre=[...new Set(L.map(l=>l.groupe))],n={};for(const l of L)n[l.statut]=(n[l.statut]||0)+1;
let out='# Validation r6 (généré par `node test.js`, ne pas éditer)\n\nStatuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.\n\n'+Object.entries(n).map(([k,v])=>k+' : '+v).join(' · ')+'\n';
for(const gr of ordre){out+='\n## '+gr+'\n\n| Contrôle | Statut | Détail |\n|---|---|---|\n';for(const l of L.filter(l=>l.groupe===gr))out+='| '+l.nom+' | '+l.statut+' | '+l.detail+' |\n';}
fs.writeFileSync(f('VALIDATION.md'),out);console.log(n);
const regression=L.filter(l=>l.groupe==='Géométrie'&&l.statut===E&&!/±110|objectif r6/.test(l.nom));
if(regression.length||!ok||pre?.empreinte!==emp||ef?.empreinte!==emp){console.error('RÉGRESSION OU RÉSULTAT PÉRIMÉ',regression);process.exit(1);}console.log('non-régression OK');
