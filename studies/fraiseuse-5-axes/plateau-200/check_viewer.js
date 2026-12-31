/* SPDX-License-Identifier: GPL-3.0-only */
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const {createCanvas}=require('@napi-rs/canvas');
const els={},canvas=createCanvas(1000,620);
class E {constructor(id){this.id=id;this.value='';this.textContent='';this.children=[];this.className=''}append(v){this.children.push(v)}replaceChildren(...v){this.children=v}set innerHTML(v){for(let m of v.matchAll(/id="([^"]+)"/g))els[m[1]]=new E(m[1])}}
for(let id of ['view','sliders','demo','reset','stock','face','radial','oblique','under','status','hits','iso','front','side','top','path'])els[id]=new E(id);
els.stock.value='large';els.view.clientWidth=1000;els.view.clientHeight=620;els.view.getContext=()=>canvas.getContext('2d');els.view.setPointerCapture=()=>{};
Object.defineProperties(els.view,{width:{set:v=>canvas.width=v},height:{set:v=>canvas.height=v}});
let next=null;const ctx=vm.createContext({document:{getElementById:id=>els[id],createElement:()=>new E()},window:{devicePixelRatio:1,addEventListener:()=>{}},performance:{now:()=>0},requestAnimationFrame:f=>(next=f,1),cancelAnimationFrame:()=>next=null,console});
const html=fs.readFileSync(path.join(__dirname,'maquette.html'),'utf8');vm.runInContext(html.match(/<script>([\s\S]*)<\/script>/)[1],ctx);
function render(name){fs.writeFileSync(path.join(__dirname,name),canvas.toBuffer('image/png'))}
assert.match(els.status.textContent,/Aucune/);render('vue-neutre.png');els.front.onclick();render('vue-front.png');els.side.onclick();render('vue-side.png');els.top.onclick();render('vue-top.png');els.iso.onclick();
els.face.onclick();assert.match(els.path.textContent,/libre/);render('vue-face.png');
els.radial.onclick();assert.equal(els.oA.textContent,'-90°');assert.match(els.path.textContent,/libre/);render('vue-radiale.png');
els.under.onclick();assert.equal(els.oA.textContent,'0°');assert.match(els.path.textContent,/libre/);render('vue-disque.png');els.stock.value='cube';els.stock.onchange();assert.match(els.status.textContent,/interférence/);render('vue-cube.png');els.stock.value='large';els.stock.onchange();
els.demo.onclick();assert.ok(next);next(1200);els.demo.onclick();assert.equal(next,null);
els.reset.onclick();els.rZ.value='-100';els.rZ.oninput();assert.match(els.status.textContent,/interférence/);render('vue-collision.png');
els.view.clientWidth=390;els.view.clientHeight=350;els.reset.onclick();render('vue-mobile.png');console.log('PASS : commandes, 5 axes, vue, exemples, animation, alerte de collision. Rendu Canvas natif ; navigateur complet non testé par ce script.');
