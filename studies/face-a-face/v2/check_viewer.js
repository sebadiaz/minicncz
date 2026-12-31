/* SPDX-License-Identifier: GPL-3.0-only */
// Tests de logique du lecteur + rendu Canvas natif (DOM minimal, pas un vrai navigateur).
const assert=require('node:assert/strict'), vm=require('node:vm'), fs=require('node:fs'), path=require('node:path');
const {createCanvas}=require('@napi-rs/canvas');
const els={},canvas=createCanvas(1000,620),rendered=[];
class Element{constructor(id){this.id=id;this.value='';this.textContent='';this.children=[];this.className=''}
  append(e){this.children.push(e)} replaceChildren(...e){this.children=e}
  set innerHTML(v){for(const m of v.matchAll(/id="([^"]+)"/g))els[m[1]]=new Element(m[1])}
}
for(const id of ['mode','offset','stock','view','sliders','demo','status','hits','singularity','iso','side','top','reset','contact','tilt','radial'])els[id]=new Element(id);
els.offset.value='25';els.mode.value='milling';els.stock.value='T1';els.view.clientWidth=1000;els.view.clientHeight=620;els.view.getContext=()=>canvas.getContext('2d');els.view.setPointerCapture=()=>{};
Object.defineProperties(els.view,{width:{set:v=>canvas.width=v},height:{set:v=>canvas.height=v}});
let next=null;
const ctx=vm.createContext({document:{getElementById:id=>els[id],createElement:()=>new Element()},window:{addEventListener:()=>{}},devicePixelRatio:1,performance:{now:()=>0},requestAnimationFrame:f=>(next=f,1),cancelAnimationFrame:()=>next=null,console});
const html=fs.readFileSync(path.join(__dirname,'maquette.html'),'utf8'),script=html.match(/<script>([\s\S]*)<\/script>/)[1];vm.runInContext(script,ctx);
function render(name){fs.writeFileSync(path.join(__dirname,name),canvas.toBuffer('image/png'))}
assert.match(els.status.textContent,/Aucune/);render('vue-neutre.png');
els.tilt.onclick();assert.equal(els.oA.textContent,'60°');render('vue-inclinee.png');
els.radial.onclick();assert.equal(els.mode.value,'turning');assert.match(els.status.textContent,/Aucune/);render('vue-tournage.png');
els.demo.onclick();assert.ok(next);next(1200);assert.match(els.demo.textContent,/Arrêter/);els.demo.onclick();assert.equal(next,null);
els.mode.value='milling';els.mode.onchange();els.reset.onclick();els.rX.value='-100';els.rX.oninput();assert.match(els.status.textContent,/intersection\(s\)/);render('vue-collision.png');
els.view.clientWidth=390;els.view.clientHeight=420;els.reset.onclick();render('vue-mobile.png');
console.log('PASS : logique du lecteur, actions des boutons, animation, alerte de collision et rendus Canvas 1000/390 px. Navigateur réel non testé.');
