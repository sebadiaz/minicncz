#!/bin/sh
# Contrôle rapide d'une géométrie : R5_VARIANTE=compact sh calc/variantes.sh  (ou R5_D=60)
cd "$(dirname "$0")/.." && node -e "
const M=require('./model');let h={},n=0,ko=0;for(let A=-110;A<=110;A+=10)for(let C=0;C<360;C+=15){n++;const x=M.collision({...M.home,A,C});if(x.length){ko++;for(const k of x)h[k]=(h[k]||0)+1}}
console.log('d',require('./params').GEOM.d,'courses',M.P.limitX,M.P.limitY,M.P.limitZ,'flottant',JSON.stringify(M.linked(M.home)),'rotation',n-ko+'/'+n,JSON.stringify(h))" && node check_montage.js >/dev/null; node -e "const r=require('./montage.json');console.log(r.etat,JSON.stringify([r.interpenetrations,r.patins_hors_rail]))"
