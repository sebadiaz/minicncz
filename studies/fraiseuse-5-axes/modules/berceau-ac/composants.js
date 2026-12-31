/* SPDX-License-Identifier: GPL-3.0-only
   Encombrements ajoutes au modele cube-200 SANS le modifier. Cotes = HYPOTHESES d'encombrement, aucune reference choisie.
   Chaque lot modifie la liste des boites rendue par pose(). */
// les lots d'entrainement REMPLACENT l'encombrement provisoire « drive A » du modele
function sansDrive(m){const i=m.findIndex(o=>o.id==='drive A');if(i>=0)m.splice(i,1);}
const LOTS={
 'berceau corrige':(m,h)=>{for(let i=m.length-1;i>=0;i--)if(m[i].id.startsWith('joue berceau'))m.splice(i,1);
   for(const s of [-1,1])h.box('joue berceau '+s,'A',[s*181,0,-80],[36,140,241]);      // de z=-200,5 a +40,5 : entoure le tourillon
   for(const o of m)if(o.id==='traverse berceau A')o.half=[199,90,30];},
 'tourillons prolonges':(m,h)=>{for(const s of [-1,1])h.cyl('arbre A rallonge '+s,'A',[s*273,0,0],40,66,h.ry);},
 'freins A':(m,h)=>{sansDrive(m);for(const [s,n] of [[-1,'g'],[1,'d']]){h.cyl('disque A '+n,'A',[s*272,0,0],160,8,h.ry);
   for(const t of [-1,1])h.box('plaquette '+n+' '+t,'F',[s*272+t*9,0,-62],[10,30,24]);}},
 'entrainement A par courroie':(m,h)=>{sansDrive(m);h.cyl('poulie A','A',[296,0,0],150,20,h.ry);h.box('moteur A NEMA23','F',[278,122,-200],[56,76,57]);},
 'moteur C':(m,h)=>{h.box('moteur C NEMA23','A',[100,122,-198],[57,57,60]);},
 'bride C':(m,h)=>{h.box('bride plateau C','A',[0,168,-160],[50,30,34]);},
 'mors lateraux':(m,h)=>{for(const [x,y,w,d] of [[108,0,16,40],[-108,0,16,40],[0,108,40,16],[0,-108,40,16]])h.box('mors '+x+' '+y,'C',[x,y,-92],[w,d,16]);},
};
module.exports=LOTS;
