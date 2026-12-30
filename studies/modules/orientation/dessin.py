#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""interface.svg : vue de face du disque commun et empilages de Bo et Bp, traces depuis volumes.py et modele.py. ETUDE, pas un plan."""
import math
import sys
from pathlib import Path
sys.dont_write_bytecode = True
import modele as M
import volumes as V
o = []
E = 3.0                                        # px par mm
NOIR, GRIS, BLEU, ROUGE, VERT, OCRE = "#222", "#999", "#1f5fa8", "#b3372b", "#2c7a4b", "#a06a00"


def cercle(x, y, r, c=NOIR, w=1.2, f="none", d=""):
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*E:.1f}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/>')


def rect(x0, y0, x1, y1, c=NOIR, f="none", d=""):
    o.append(f'<rect x="{min(x0, x1):.1f}" y="{min(y0, y1):.1f}" width="{abs(x1-x0):.1f}" height="{abs(y1-y0):.1f}" fill="{f}" fill-opacity="0.25" stroke="{c}" stroke-width="1.2" stroke-dasharray="{d}"/>')


def ligne(x0, y0, x1, y1, c=NOIR, w=1.0, d=""):
    o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/>')


def texte(x, y, t, c=NOIR, s=13, a="start", g=""):
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" fill="{c}" text-anchor="{a}" font-weight="{g}">{t}</text>')


def cote_h(x0, x1, y, t):
    ligne(x0, y, x1, y); ligne(x0, y-4, x0, y+4); ligne(x1, y-4, x1, y+4); texte((x0+x1)/2, y-5, t, s=12, a="middle")


# ---- face
cx, cy = 260, 390
texte(20, 30, "ÉTUDE : interface commune d'orientation (Bp, Bo). Pas un plan de fabrication, rien n'est mesuré.", ROUGE, 16, g="bold")
texte(20, 58, "Vue de face, suivant l'axe (mm)", s=14, g="bold")
c_bo = M.G.entraxe(240, 80, 16)
cercle(cx, cy, M.R_DISQUE, w=2, f="#f2f2f2"); cercle(cx, cy, M.R_UTILE, GRIS, 1, d="6 4"); cercle(cx, cy, 15); cercle(cx, cy, 20, GRIS, 1, d="3 3")
cercle(cx, cy, M.G.rayon(80), BLEU, 1.2, d="8 3")
for k in range(6):
    a = math.radians(60*k+30); cercle(cx+20*E*math.cos(a), cy-20*E*math.sin(a), 1.7)
for k in range(M.N_ENCOCHES):                  # Bo au milieu de course : encoche 3 en face du doigt
    a = math.radians((k-3)*M.PAS_ENCOCHE)
    ligne(cx+31*E*math.cos(a), cy-31*E*math.sin(a), cx+39*E*math.cos(a), cy-39*E*math.sin(a), VERT, 5)
q = cy-c_bo*E
m = M.G.DEMI_MOTEUR*E
rect(cx-m, q-m, cx+m, q+m, GRIS, "#ddd"); cercle(cx, q, M.G.rayon(16), BLEU)
texte(cx+m+6, q-20, "moteur NEMA 17, sur lumières de 4", GRIS, 12)
ligne(cx, cy, cx, q, GRIS, .8, "10 3 2 3"); texte(cx+m+6, q-4, f"entraxe Bo {c_bo:.1f} ; Bp {M.G.entraxe(260, 80, 16):.1f}", BLEU, 12)
for s, c, t in ((-1, ROUGE, "FREIN"), (1, VERT, "DOIGT")):
    x0, x1 = cx+s*30*E, cx+s*50*E
    rect(x0, cy-13*E, x1, cy+45*E, c, c); texte((x0+x1)/2+s*14, cy+45*E+16, t, c, 13, "middle", "bold")
rect(cx-20*E, cy+42*E, cx+20*E, cy+58*E, OCRE, OCRE, "5 3"); texte(cx, cy+51*E, "évolution : vis tangente", OCRE, 12, "middle")
cote_h(cx-40*E, cx+40*E, cy+66*E, f"disque Ø{2*M.R_DISQUE:.0f} x {M.EP_DISQUE:.0f}")
y = cy+74*E
for t in (f"r {M.R_UTILE:.0f} : piste de frein à gauche, {M.N_ENCOCHES} encoches en V radiales (60°) au pas de {M.PAS_ENCOCHE:.0f}° à droite",
          "Bp : encoches 0, 45, 90° (et 15, 30, 60, 75) ; Bo : -30, 0, +30° (et ±15 ; ±45 hors course)",
          "alésage Ø30 ; 6 vis M3 sur Ø40, communes au disque et à la poulie de 80 dents (Ø primitif 50,9)",
          "vue de Bo ; sur Bp, le moteur est dessous et la vis tangente dessus",
          "brides latérales : 4 vis M4, 20 (axe) x 30 (vertical), à 35 de l'axe ; cale de 7 sur Bo"):
    texte(20, y, "• "+t, s=12); y += 18

# ---- empilages (coupe par l'axe, vue de dessus : y machine vers la droite, x vers le haut)
def empile(axe, X0, Y0, y_ref, corps, titre):
    v = V.VOL[axe]; px = lambda yy: X0+(yy-y_ref)*E; py = lambda x: Y0-x*E
    texte(X0, Y0-66*E, titre, s=14, g="bold")
    for y0, y1, x0, x1, nom, dy in corps:
        rect(px(y0), py(x0), px(y1), py(x1), GRIS, "#bbb"); texte((px(y0)+px(y1))/2, py(x0)+13+dy, nom, GRIS, 11, "middle")
    d0, d1 = v["disque"]; p0, p1 = v["poulie"]
    rect(px(d0), py(-40), px(d1), py(40), NOIR, "#444"); rect(px(p0), py(-V.R_POULIE), px(p1), py(V.R_POULIE), BLEU, BLEU)
    for s, c in ((v["frein"], ROUGE), (v["doigt"], VERT)):
        for b in s:
            rect(px(b[2]), py(b[0]), px(b[3]), py(b[1]), c, c)
    ligne(px(y_ref)-10, py(0), px(y_ref)+92*E, py(0), GRIS, .8, "10 3 2 3")
    h = Y0+64*E
    for n, (a, b, t) in enumerate(((d0, d1, f"disque {d1-d0:.0f}"), (p0, p1, f"poulie {p1-p0:.0f}"))):
        yy = h+(0 if a <= min(d0, p0) else 22); ligne(px(a), yy, px(b), yy); ligne(px(a), yy-4, px(a), yy+4); ligne(px(b), yy-4, px(b), yy+4)
        texte(px(b)+6, yy+4, f"{t} : y {a:.0f} à {b:.0f}", s=12)


empile("Bo", 680, 300, 5, [(5, 28, -28, 28, "tête", 0), (48, 92, -28, 28, "chariot Z", 0), (28, 92, -14.5, 14.5, "tourillon Ø29", 0)],
       "Bo, vu de dessus : fond de tête ramené de y = 34 à 28")
empile("Bp", 680, 740, -100, [(-70, -48, -35, 35, "montant avant", 0), (-83, -48, -14.5, 14.5, "tourillon Ø29", 0)],
       "Bp, vu de dessus : disque en bout de tourillon")
texte(680, 975, "rouge : frein ; vert : doigt ; bleu : poulie ; noir : disque ; ocre : évolution", s=12)
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="1000" viewBox="0 0 1180 1000" font-family="DejaVu Sans, Arial, sans-serif">'
       '<rect width="1180" height="1000" fill="white"/>'+"\n".join(o)+"</svg>\n")
(Path(__file__).resolve().parent/"interface.svg").write_text(svg, encoding="utf-8")
print("interface.svg ecrit")
