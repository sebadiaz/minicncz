/* SPDX-License-Identifier: GPL-3.0-only
   Ouvre maquette.html dans Chromium, actionne les commandes, refuse toute erreur JavaScript. node check_viewer.js [dossier-images] */
const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict'),fs=require('node:fs');
(async()=>{const dir=process.argv[2],b=await chromium.launch(),pg=await b.newPage({viewport:{width:1400,height:900}}),err=[];
 pg.on('pageerror',e=>err.push(e.message));pg.on('console',m=>{if(m.type()==='error')err.push(m.text());});
 await pg.goto('file://'+path.join(__dirname,'maquette.html'));
 const statut=()=>pg.textContent('#status'),shot=async n=>{if(dir)await pg.screenshot({path:path.join(dir,n+'.png')});};
 assert.match(await statut(),/Aucune collision/);await shot('neutre');
 for(const v of [{A:90,C:45},{A:-110,C:200},{X:200,Y:-250,Z:0,A:0}]){await pg.evaluate(v=>window.__maq.set(v),v);assert.match(await statut(),/Aucune collision/);}
 await pg.evaluate(()=>window.__maq.set({X:0,Y:0,Z:-175,A:0,C:0}));assert.match(await statut(),/collision\(s\)/);await shot('collision');
 await pg.click('#reset');
 for(const id of ['demo5','demoU','demoC']){await pg.click('#'+id);await pg.waitForTimeout(900);await pg.click('#'+id);}
 await pg.click('#reset');await pg.click('#focus');await shot('reducteurs');await pg.click('#focus');
 await pg.evaluate(()=>window.__maq.set({},{coupeOn:true}));await shot('coupe');
 await pg.evaluate(()=>window.__maq.set({},{coupeOn:false,eclate:'100'}));await shot('eclate');
 await pg.evaluate(()=>window.__maq.set({},{eclate:'0',carters:false,balaye:true,zones:true}));await shot('zones');
 await pg.click('#dCoupe summary');await pg.waitForTimeout(100);if(dir)await (await pg.$('#coupe')).screenshot({path:path.join(dir,'coupe2.png')});
 await pg.evaluate(()=>window.scrollTo(0,0));await pg.mouse.click(515,420);assert.ok((await pg.textContent('#piece')).length>10);
 for(const c of ['50','100','200']){await pg.click('#reset');await pg.selectOption('#brut',c);assert.match(await statut(),/Aucune collision/);await shot('brut'+c);}
 await pg.setViewportSize({width:390,height:800});await pg.click('#reset');await shot('mobile');
 assert.deepEqual(err,[]);console.log('PASS : commandes, démos, coupe, éclaté, zones, sélection, mobile ; aucune erreur JavaScript.');await b.close();})();
