#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Animation de la machine : calcule les poses, controle les interferences image par image,
puis rend la video (WebGL dans Chromium, assemblage par ffmpeg). Usage : video.py sortie.mp4"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
import assemblage as A  # noqa: E402

M, FPS = A.M, 25
TOP = np.array([0, 0, 7.5])
COULEUR = dict(bati=(150, 155, 165), X=(46, 110, 190), berceau=(235, 140, 40), C=(215, 180, 60), Y=(70, 150, 90),
               Z=(120, 90, 170), tete=(205, 65, 65), outil=(235, 235, 240))
MATIERE = dict(acier=(190, 195, 200), moteur=(55, 58, 64), laiton=(230, 190, 60), alu=(170, 176, 186))


def lisse(t):
    return t*t*(3-2*t)


def cle(bp, bo, q, ret, c=0.0, s=0.0):
    return dict(bp=bp, bo=bo, q=np.array(q, float), ret=ret, c=c, s=s)


def segment(n, titre, f):
    return [(titre, f(lisse(i/(n-1)) if n > 1 else 0, i/FPS)) for i in range(n)]


def relie(a, b, titre, n=30):
    return segment(n, titre, lambda u, t: cle(a["bp"]+(b["bp"]-a["bp"])*u, a["bo"]+(b["bo"]-a["bo"])*u,
                                              a["q"]+(b["q"]-a["q"])*u, a["ret"]+(b["ret"]-a["ret"])*u+12*np.sin(np.pi*u),
                                              a["c"], a["s"]))


def scenario():
    images = []

    def scene(titre, n, f):
        debut = f(0, 0.0)
        if images:
            images.extend(relie(images[-1][1], debut, titre))
        images.extend(segment(n, titre, f))
    scene("Petite machine : 6 axes, deux berceaux indépendants", 90, lambda u, t: cle(0, 0, TOP, 30))
    scene("Tournage : la pièce tourne, l’outil avance", 150,
          lambda u, t: cle(90, 0, (-12.5, 0, 7.5-7.5*u), 0, c=t*400))
    scene("Fraisage de face : pièce droite, broche en rotation", 150,
          lambda u, t: cle(0, 0, (9*np.cos(4*np.pi*u), 8*np.sin(4*np.pi*u), 7.5), 0, s=t*900))
    scene("Perçage oblique à 45°", 120,
          lambda u, t: cle(45, 0, TOP, 10-13*np.sin(np.pi*u), s=t*900))
    scene("La tête et la pièce s’inclinent séparément", 160,
          lambda u, t: cle(45+30*np.sin(2*np.pi*u), -30*np.sin(2*np.pi*u), TOP, 8, s=t*900))
    scene("Simulation : flèche 0,04 mm sous 5 N, 0,23 mm sous 30 N (rien n’est encore mesuré)", 110,
          lambda u, t: cle(0, 0, TOP, 30))
    return images


def transfo(k):
    x, y, z = A.axes(k["bp"], k["bo"], k["q"])
    d = A.Ry(k["bo"]) @ [0, 0, 1.0]                 # recul le long de l'axe outil
    x, y, z = x - d[0]*k["ret"], y, z + d[2]*k["ret"]
    return (x, y, z), A.poses(k["bp"], k["bo"], x, y, z, k["c"], k["s"])


PAGE = """<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#11151c;font-family:sans-serif}
canvas{display:block}div{position:fixed;left:0;right:0;color:#fff;text-align:center}
#t{bottom:28px;font-size:30px}#a{top:14px;font-size:18px;color:#9fb0c5}</style>
<canvas id="c" width="1280" height="720"></canvas><div id="t"></div><div id="a"></div><script>
const g=c.getContext('webgl2',{preserveDrawingBuffer:true,antialias:true});
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw g.getShaderInfoLog(o);return o};
const p=g.createProgram();
g.attachShader(p,sh(g.VERTEX_SHADER,`#version 300 es
in vec3 v;uniform mat4 M,V;out vec3 w;void main(){vec4 q=M*vec4(v,1.);w=q.xyz;gl_Position=V*q;}`));
g.attachShader(p,sh(g.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec3 w;uniform vec3 k;out vec4 o;void main(){vec3 n=normalize(cross(dFdx(w),dFdy(w)));
float l=.35+.5*abs(dot(n,normalize(vec3(.4,-.7,.6))))+.25*abs(n.z);o=vec4(k*l,1.);}`));
g.linkProgram(p);g.useProgram(p);g.enable(g.DEPTH_TEST);
let objs=[];
window.charge=D=>{objs=D.map(d=>{const vao=g.createVertexArray();g.bindVertexArray(vao);const b=g.createBuffer();
g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array(d.v),g.STATIC_DRAW);
g.enableVertexAttribArray(0);g.vertexAttribPointer(0,3,g.FLOAT,false,0,0);return{vao,n:d.v.length/3,k:d.k,b:d.b}})};
window.image=(T,V,titre,axes)=>{g.clearColor(.066,.082,.11,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
g.uniformMatrix4fv(g.getUniformLocation(p,'V'),false,V);
for(const o of objs){g.bindVertexArray(o.vao);g.uniformMatrix4fv(g.getUniformLocation(p,'M'),false,T[o.b]);
g.uniform3fv(g.getUniformLocation(p,'k'),o.k);g.drawArrays(g.TRIANGLES,0,o.n)}
document.getElementById('t').textContent=titre;document.getElementById('a').textContent=axes};
</script>"""

JS = """const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const d=process.argv[2];const F=JSON.parse(fs.readFileSync(d+'/images.json'));
const M=JSON.parse(fs.readFileSync(d+'/mailles.json'));let i=0,essais=0,b,p;
while(i<F.length){try{if(!p){b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
p=await b.newPage({viewport:{width:1280,height:720}});p.on('pageerror',e=>{console.log(e);process.exit(1)});
await p.goto('file://'+d+'/page.html');await p.evaluate(x=>charge(x),M);}
await p.evaluate(f=>image(f.T,f.V,f.titre,f.axes),F[i]);
await p.screenshot({path:d+'/'+String(i).padStart(5,'0')+'.jpg',type:'jpeg',quality:92});i++;
if(i%150==0){await b.close();p=null;}}                 // navigateur relance : memoire
catch(e){if(++essais>8)throw e;console.log('reprise a l image '+i);try{await b.close()}catch(x){}p=null;}}
await b.close();})();"""


def camera(az, el, dist, cible=np.array([0, 55, 150.0]), focale=2.6):
    a, e = np.radians(az), np.radians(el)
    oeil = cible + dist*np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)])
    f = (cible-oeil)/dist; r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ oeil
    n, lo = 50.0, 3000.0
    P = np.array([[focale*720/1280, 0, 0, 0], [0, focale, 0, 0], [0, 0, (lo+n)/(n-lo), 2*lo*n/(n-lo)], [0, 0, -1, 0]])
    return (P @ V).T.ravel().tolist()


def main(sortie, controle=True):
    pieces = A.charge()
    images = scenario()
    corps = list(A.poses(0, 0, 0, 0, 0))
    frames, mauvais = [], {}
    for i, (titre, k) in enumerate(images):
        (x, y, z), T = transfo(k)
        if i % 2 == 0 and controle:
            for paire, v in A.interferences(pieces, T).items():
                mauvais[paire] = max(v, mauvais.get(paire, 0))
        u = i/len(images)
        frames.append(dict(T={c: T[c].T.ravel().tolist() for c in corps}, titre=titre,
                           V=camera(-118+62*np.sin(2*np.pi*u*1.5), 20+8*np.sin(2*np.pi*u), 820),
                           axes=f"X {x:6.1f}   Y {y:6.1f}   Z {z:6.1f}   Bp {k['bp']:4.0f}°   Bo {k['bo']:4.0f}°"))
    print(f"{len(images)} images ; " + (f"paires qui se penetrent (une image sur deux controlee) : {len(mauvais)}"
                                        if controle else "interferences non controlees dans ce lancement"))
    for p, v in mauvais.items():
        print("  ", p, round(v))
    mailles = []
    for nom, (c, mat, t, _) in pieces.items():
        col = MATIERE.get(mat, COULEUR[c]) if nom != "fraise" else (255, 80, 80)
        mailles.append(dict(b=c, k=[x/255 for x in col], v=np.round(t.triangles.reshape(-1), 2).tolist()))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d/"page.html").write_text(PAGE); (d/"r.js").write_text(JS)
        (d/"mailles.json").write_text(json.dumps(mailles)); (d/"images.json").write_text(json.dumps(frames))
        subprocess.run(["node", str(d/"r.js"), str(d)], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(d/"%05d.jpg"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-movflags", "+faststart", sortie], check=True)
    print("video :", sortie)


if __name__ == "__main__":
    main(sys.argv[1])
