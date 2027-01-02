// SPDX-License-Identifier: GPL-3.0-only — captures : node images.js
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1300,height:950}});
 const err=[];p.on('pageerror',e=>err.push(String(e)));p.on('console',m=>m.type()==='error'&&err.push(m.text()));
 await p.goto('file://'+path.join(__dirname,'maquette.html'));
 fs.mkdirSync(path.join(__dirname,'images'),{recursive:true});
 const vues={assemblee:{ex:0,az:-.75,el:.4,d:2100},'a90':{ex:0,az:-1.25,el:.25,q:{A:90,C:0,yc:20,tip:350,xc:0}},eclatee:{ex:75,az:-.75,el:.45,q:{A:0,yc:-60,tip:498}},arriere:{ex:0,az:2.5,el:.4,q:{A:0}}};
 for(const [n,v] of Object.entries(vues)){await p.evaluate(v=>vue(v),v);await p.screenshot({path:path.join(__dirname,'images',n+'.png')});}
 await b.close();if(err.length){console.log(err);process.exit(1)}console.log('ok')
})();
