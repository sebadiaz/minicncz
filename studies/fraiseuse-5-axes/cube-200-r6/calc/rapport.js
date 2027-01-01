/* SPDX-License-Identifier: GPL-3.0-only
   Écrit RESULTATS.md à partir des JSON (aucun chiffre recopié à la main).  node calc/rapport.js */
const fs=require('node:fs'),path=require('node:path'),R=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../resultats',n),'utf8'),(k,v)=>typeof v==='number'?+v.toFixed(Math.abs(v)>=20?1:3):v);
const S=R('structure.json'),P=R('precision.json'),Q=R('equilibrage.json'),F=R('efforts.json'),AL=R('alternatives.json');
const tab=(t,l)=>'| '+t.join(' | ')+' |\n|'+t.map(()=>'---').join('|')+'|\n'+l.map(x=>'| '+x.join(' | ')+' |').join('\n')+'\n';
const NOM={structure_piece:'structure côté pièce',axe_A:'axe A (entraînement, serrage, support)',axe_C:'axe C',structure_outil:'portique, coulant, broche',vis_broche:'vis et broche'};
let o='# Résultats r6 (généré par `node calc/rapport.js`)\n\n**Calculs sur hypothèses. Aucune mesure.** Souplesse en µm/N (pire configuration atteignable), déplacements en µm.\n\n';
o+='## r3 à r6, mêmes conditions (brut de 200)\n\n'+tab(['Révision','5 axes','3+2','3+2, bride seule','pesanteur : structure','torsion de A','total'],
 Object.entries(S.comparaison_brut_200).map(([r,v])=>[r,v.continu.um_par_N_pire,v.indexe.um_par_N_pire,v.indexe_bride_seule.um_par_N_pire,v.pesanteur.structure_seule_um,v.pesanteur.torsion_A_seule_um,v.pesanteur.total_um]));
o+='\nConvention : contacts collés ; même raideur tangentielle de serrage (K_t = '+S.convention.K_t_N_par_mm+' N/mm) au rayon dessiné ; entraînement engagé en parallèle en 3+2 ; r4 à r6 avec le même réducteur supposé, r3 avec sa courroie. La pesanteur est l’écart vectoriel par rapport à A = 0.\n';
o+='\nr6, brut de 200 **sans le vérin** (oubli ou panne) : pesanteur '+S.r6_200_sans_verin.total_um+' µm, couple '+S.r6_200_sans_verin.couple_A_restant_max_Nm+' N·m.\n';
o+='\n## r6 par brut\n\n'+tab(['Brut','5 axes','3+2','pesanteur','10 N (3+2)','20 N','50 N','100 N','50 N (5 axes)'],
 Object.entries(S.r6_par_brut).map(([c,v])=>[c,v.continu.um_par_N_pire,v.indexe.um_par_N_pire,v.pesanteur.total_um,...[10,20,50,100].map(k=>v.indexe.deplacement_um[k]),v.continu.deplacement_um[50]]));
o+='\n## Causes d’erreur, brut de 200 sous 50 N\n';
for(const [m,c] of Object.entries(S.classement_causes)){o+='\n**'+(m==='indexe'?'3+2':'5 axes')+'** : '+c.deplacement_um+' µm de flexion.\n\n'+tab(['Source','part (µm)','gain si raideur doublée (µm)'],
 Object.keys(c.gain_um_si_raideur_doublee).map(k=>[NOM[k],c.parts_um[k],c.gain_um_si_raideur_doublee[k]]));}
o+='\n## Sensibilité (r6, 200)\n\n'+tab(['Hypothèse','5 axes','3+2','pesanteur (µm)'],Object.entries(S.sensibilite_r6_200_um_par_N).map(([n,v])=>[n.replaceAll('_',' '),v.continu,v.indexe,v.pesanteur_um??'—']));
o+='\n## Précision au coin sous 50 N (flexion + reste supposé)\n\n'+tab(['Brut','3+2 dessiné','3+2 amélioré','5 axes dessiné','5 axes amélioré'],
 Object.entries(P.bruts).map(([c,v])=>[c,...['dessine_indexe','ameliore_indexe','dessine_continu','ameliore_continu'].map(k=>Math.ceil(v[k].total_um[50]))]));
o+='\nCibles exploratoires : 100, 50, 20 µm. « Amélioré » suppose vis préchargées, pas compensé et pesanteur corrigée à 70 %.\n';
o+='\n## Équilibrage (brut de 200)\n\n'+tab(['Solution','couple restant (N·m)','inertie ajoutée (kg·m²)','remarque'],AL.solutions.map(s=>[s.solution,s.couple_restant_Nm,s.inertie_ajoutee_kg_m2,s.remarque]));
o+='\nVérin : '+Q.verin_requis.reference+'. Réglage : '+Object.entries(Q.bruts).map(([c,v])=>c+' mm → '+(v.force_N?v.force_N+' N':'retiré')+' ('+v.residuel_max_Nm+' N·m)').join(' ; ')+'.\n';
o+='\n## Efforts transmis et assemblages (100 N)\n\n'+tab(['Brut','couple A (N·m)','couple C (N·m)','serrage A, friction (N·m)','à retenir hors énergie (N·m)'],
 Object.entries(F.bruts).map(([c,v])=>[c,v.couple_A_Nm[100],v.couple_C_Nm[100],v.serrage_A_friction_Nm,+v.hors_energie.couple_a_retenir_Nm.toFixed(1)]));
o+='\nAu banc : moment '+F.banc[100].moment_au_banc_Nm+' N·m, réaction verticale ±'+F.banc[100].reaction_verticale_par_palier_N+' N par palier.\n\n'+tab(['Assemblage','vis','rotation rapportée au coin (µm)','marge au décollement'],
 F.assemblages.map(a=>[a.nom,a.vis,a.efforts[100].rotation_um_au_coin,a.efforts[100].marge_decollement+' ×']));
o+='\nBride C : '+F.bride_C.couple_friction_Nm+' N·m de friction pour '+F.bride_C.couple_a_100N_Nm+' N·m à 100 N (marge '+F.bride_C.marge+').\nRaideur de contact supposée : '+F.hypothese_raideur_contact_N_mm3+' N/mm³. Ces termes ne sont pas ajoutés aux souplesses ci-dessus.\n';
o+='\n## Maillage et modes\n\n'+tab(['Côté','mailles (mm) → µm/N'],Object.entries(S.convergence).map(([c,l])=>[c,l.map(x=>x.maille+' → '+x.um_par_N).join(' ; ')]));
o+='\nPremiers modes, A rigide : outil '+S.modes_structure.outil.modes_Hz.join(', ')+' Hz ; pièce '+S.modes_structure.piece.modes_Hz.join(', ')+' Hz.\n';
fs.writeFileSync(path.join(__dirname,'../RESULTATS.md'),o);console.log('RESULTATS.md');
