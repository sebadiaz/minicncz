/* SPDX-License-Identifier: GPL-3.0-only
   Confronte les résultats aux critères de criteres.json (fixés avant le dessin). Écrit VALIDATION.md.
   Code de sortie 1 si un contrôle de géométrie régresse ou si les tests unitaires des calculs échouent. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const f=n=>path.join(__dirname,n),J=n=>fs.existsSync(f(n))?JSON.parse(fs.readFileSync(f(n),'utf8')):null;
const M=require('./model'),PR=require('./params'),MA=require('./calc/masses'),C=require('./criteres.json'),VF=require('./verif');
require('./test_negatifs');
const V='VALIDÉ',E='ÉCHEC',A='À CONFIRMER',D='DONNÉES INSUFFISANTES',L=[];
const t=(groupe,nom,statut,detail)=>L.push({groupe,nom,statut,detail}),si=b=>b?V:E;
/* ---- tests unitaires mécaniques ---- */
assert.ok(Math.abs(MA.masse({id:'x',shape:'box',half:[50,50,50]})-2.7)<1e-9,'masse d’un cube alu de 100');
assert.ok(Math.abs(1e3*.15*.01*Math.PI/180-.02618)<1e-4,'0,01° à 150 mm = 26,2 µm');
for(const [nom,a,b] of [['plateau','plateau C','reducteur C sortie'],['pile','reducteur C sortie','reducteur C stator']]){
 const {m}=M.pose(M.home),x=m.find(o=>o.id===a),y=m.find(o=>o.id===b);assert.ok(Math.abs((x.pos[2]-x.half[2])-(y.pos[2]+y.half[2]))<1e-9,'contact '+nom);}
const res=J('results.json'),chemin=J('corners-path.json'),montage=J('montage.json'),col=J('resultats/collisions.json'),
 st=J('resultats/structure.json'),pre=J('resultats/precision.json'),tr=J('resultats/transmissions.json'),ac=J('resultats/accessible.json');
let G='Géométrie';const g=C.geometrie;
t(G,'rotations A/C libres',si(VF.complet(res.rotation,g.rotation)),res.rotation.free+' / '+g.rotation);
const surf=res.surface.reduce((s,x)=>s+x.free,0);t(G,'approches sur cinq faces (chacune 121)',si(VF.surfaces(res.surface,g.surfaces/g.faces)),surf+' / '+g.surfaces);
t(G,'parcours des coins',si(VF.complet(chemin,g.parcours_coins)),chemin.free+' / '+g.parcours_coins);
t(G,'positions coordonnées',si(VF.complet(res.coordinated,g.coordonnees)),res.coordinated.free+' / '+g.coordonnees);
t(G,'aucune pièce flottante (pose neutre)',si(M.linked(M.home).length===0),M.linked(M.home).join()||'tout raccordé');
t(G,'montage : interpénétrations, mouvement relatif, patins',si(VF.montage(montage,38)),montage.poses+' poses');
if(col){t(G,'balayage A/C : grille complète et aucune collision',si(VF.balayage(col.balayage,45*36)),col.balayage.grille_base_evaluee+' / 1620 poses de base, '+col.balayage.poses+' au total');
 t(G,'jeu tournant / fixe ≥ '+g.jeu_tournant_fixe_min_mm+' mm',si(VF.jeu(col.balayage,g.jeu_tournant_fixe_min_mm)),col.balayage.distance_min_mm+' mm');
 t(G,'huit sommets distincts accessibles',si(VF.sommets(col.sommets)),(col.sommets||[]).filter(s=>s.accessible===true).length+' / '+g.sommets);
 t(G,'cinq faces libres entièrement (81 points chacune)',si(VF.faces(col.faces,81)),VF.FACES.map(f=>f+' '+(col.faces?.[f]?col.faces[f].accessibles+'/'+col.faces[f].points:'absente')).join(', '));
 t(G,'face de bridage (dessous)',A,'non usinable : reprise obligatoire');
 t(G,'changement d’outil à A = 0',col.pointe_au_dessus_de_tout_a_Z_max_et_A0_mm>=40?A:E,col.pointe_au_dessus_de_tout_a_Z_max_et_A0_mm+' mm ; porte-outil non défini');
 t(G,'changement d’outil à tout angle A',si(col.idem_sur_toute_la_course_A_mm>0),col.idem_sur_toute_la_course_A_mm+' mm : revenir à A = 0 obligatoire');}
else t(G,'balayage des collisions',D,'calc/collisions.js non exécuté');
G='Transmissions';
for(const n of ['A','C']){const x=tr[n];
 t(G,n+' : capacité momentanée ≥ '+C.transmission.facteur_service_sur_couple_maxi+' × couple moteur max',x.capacite_momentanee_sur_couple_max>=2?A:E,x.capacite_momentanee_sur_couple_max+' (catalogue vendeur)');
 t(G,n+' : couple de service ≤ 50 % du disponible à '+x.tr_min_sortie+' tr/min',x.part_du_disponible<=C.transmission.part_du_couple_disponible_a_vitesse_reelle_max?A:E,x.service_Nm+' N·m sur '+x.couple_disponible_Nm+' ('+x.part_du_disponible+') ; rendement supposé');
 for(const [nom,lim] of Object.entries(C.transmission.mouvement_perdu_au_coin_max_um))
  t(G,n+' : mouvement perdu, seuil '+nom+' ('+lim+' µm)',x.mouvement_perdu_um<=lim?A:E,x.mouvement_perdu_um+' µm avec 1′ supposé (jeu annoncé seul : '+x.jeu_annonce_um+' µm)');}
t(G,'raideur et hystérésis du réducteur retenu',D,'non publiées ; 0,5 × CSF-32 supposé ; à mesurer');
t(G,'interfaces : bride, perçages, alésage d’entrée',D,'plans du réducteur non lus (hôte files. refusé)');
G='Simulation';
for(const rev of ['r4'])for(const [c,l] of Object.entries(st.revisions[rev].convergence)){const a=l.at(-2).um_par_N,b=l.at(-1).um_par_N,e=100*Math.abs(a-b)/b;
 t(G,'convergence '+rev+' côté '+c,si(e<C.simulation.convergence_maillage_max_pct),e.toFixed(1)+' % entre '+l.at(-2).maille+' et '+l.at(-1).maille+' mm');}
const temoin=J('resultats/temoin.json');const et=VF.temoin(temoin)?Math.max(...temoin.map(x=>100*Math.abs(x.fleche_mm/x.fleche_theorie_mm-1))):null;
t(G,'poutre témoin contre théorie',et!==null?si(et<=C.simulation.ecart_poutre_analytique_max_pct):D,et!==null?et.toFixed(1)+' % au plus':'donnée absente ou incomplète');
for(const rev of ['r3','r4']){const x=ac&&ac.revisions[rev],ok=!!x&&x.sommets_couverts===8&&VF.fini(x.configurations)&&x.configurations>=8&&['indexe','continu'].every(m=>VF.fini(x[m]?.um_par_N_pire)&&x[m].um_par_N_pire>0);
 t(G,'souplesse aux configurations atteignables '+rev+' (8 sommets couverts)',ok?A:D,ok?x.configurations+' configurations : 3+2 '+x.indexe.um_par_N_pire+' µm/N, 5 axes '+x.continu.um_par_N_pire+' µm/N (pires positions combinées : '+st.revisions[rev].indexe.um_par_N+' et '+st.revisions[rev].continu.um_par_N+')':'donnée absente ou incomplète');}
const pm=VF.premierMode(st.revisions.r4.modes_structure);
t(G,'premier mode de structure ≥ '+C.simulation.premier_mode_min_Hz+' Hz',pm===null?D:pm>=C.simulation.premier_mode_min_Hz?A:E,pm===null?'donnée absente':'au plus bas '+pm+' Hz ; liaisons collées et masses de moteurs omises (optimiste : 49,99 Hz avec elles, revue)');
const md=st.mode_entrainement_Hz;t(G,'premier mode avec la souplesse des réducteurs (5 axes)',!md||!VF.positif(md.A)||!VF.positif(md.C)?D:Math.min(md.A,md.C)>=50?A:E,'A '+md.A+' Hz, C '+md.C+' Hz : résonance basse sur les axes rotatifs');
G='Précision au coin';
for(const c of pre.cibles)for(const mode of ['indexe','continu']){const F=C.effort_reference_N,
 x=pre.scenarios.find(s=>s.revision==='r4'&&s.cas==='dessine'&&s.mode===mode&&s.effort_N===F),y=pre.scenarios.find(s=>s.revision==='r4'&&s.cas==='ameliore'&&s.mode===mode&&s.effort_N===F);
 const nom=(mode==='indexe'?'3+2':'5 axes')+' : '+c.nom+' '+c.cible_um/1000+' mm sous '+F+' N';
 t(G,nom,x.total_um<=c.cible_um?A:E,'dessiné '+x.total_um+' µm ; amélioré '+y.total_um+' µm ; effort max dessiné '+c['r4_dessine_'+mode+'_effort_max_N']+' N, amélioré '+c['r4_ameliore_'+mode+'_effort_max_N']+' N');}
t(G,'titane',E,'aucun effort de coupe établi ; précision non tenue');
G='Masse et rigidité';
t(G,'berceau hors brut ≤ '+C.masse.berceau_hors_brut_max_kg+' kg',si(tr.masses.berceau_hors_brut_kg<=C.masse.berceau_hors_brut_max_kg),tr.masses.berceau_hors_brut_kg+' kg');
const s3=ac.revisions.r3.indexe.um_par_N_pire,s4=ac.revisions.r4.indexe.um_par_N_pire;
t(G,'souplesse 3+2 pas pire que r3 (même méthode)',!VF.positif(s3)||!VF.positif(s4)?D:s4<=s3?A:E,s4+' µm/N contre '+s3+' (r3 par éléments finis) ; dépend de la raideur supposée du réducteur : 3,40 à 60 kN·m/rad (revue)');
t(G,'souplesse 3+2 ≤ '+C.masse.souplesse_totale_max_um_par_N+' µm/N (seuil r3 à poutres)',!VF.positif(st.revisions.r4.indexe.um_par_N)?D:st.revisions.r4.indexe.um_par_N<=C.masse.souplesse_totale_max_um_par_N?A:E,st.revisions.r4.indexe.um_par_N+' µm/N en pires positions combinées, comme le seuil r3');
G='Montage et sécurité';
t(G,'vis de palette posables',E,'posées par dessous : 42 mm libres pour au moins 48 mm à traverser (revue)');
t(G,'liaison moteur / réducteur',D,'alésage 19 mm, arbres moteur 8 mm : adaptateur non dessiné ; pont sans passage d’arbre');
t(G,'bridage du cube modélisé',A,'4 vis M8 dans la face de dessous ; taraudage du brut requis, tenue non calculée');
t(G,'course Z complète sans contact',si(VF.montage(montage,38)),'patins sur rails aux deux bouts');
t(G,'accès de serrage de chaque vis',D,'non contrôlé automatiquement ; brides des réducteurs non cotées');
t(G,'retenue A hors énergie',tr.A.frein_hors_energie.couple_tenu_Nm>tr.A.frein_hors_energie.gravite_max_Nm?A:E,'frein moteur à travers le réducteur : '+tr.A.frein_hors_energie.couple_tenu_Nm+' N·m pour '+tr.A.frein_hors_energie.gravite_max_Nm+' ; non mesuré');
t(G,'retenue Z hors énergie',A,'frein moteur sur la vis ; aucune retenue en cas de rupture de vis');
t(G,'retenue Z en cas de rupture de vis',E,'aucune seconde retenue');
t(G,'câbles (moteur C tournant avec A), arrêt d’urgence, fins de course, enceinte',D,'non dessinés');
const ordre=[...new Set(L.map(l=>l.groupe))],n={};for(const l of L)n[l.statut]=(n[l.statut]||0)+1;
let out='# Validation r4 (généré par `node test.js`, ne pas éditer)\n\nStatuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.\n\n'+Object.entries(n).map(([k,v])=>k+' : '+v).join(' · ')+'\n';
for(const gr of ordre){out+='\n## '+gr+'\n\n| Contrôle | Statut | Détail |\n|---|---|---|\n';for(const l of L.filter(l=>l.groupe===gr))out+='| '+l.nom+' | '+l.statut+' | '+l.detail+' |\n';}
fs.writeFileSync(f('VALIDATION.md'),out);console.log(n);
const regression=L.filter(l=>l.groupe==='Géométrie'&&l.statut===E&&!l.nom.startsWith('changement d’outil à tout'));
if(regression.length){console.error('RÉGRESSION',regression);process.exit(1);}console.log('non-régression OK');
