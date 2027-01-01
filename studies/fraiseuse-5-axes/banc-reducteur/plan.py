# SPDX-License-Identifier: GPL-3.0-only
"""Plan de principe coté du banc -> plan.svg (cotes en mm ; perçages du réducteur NON cotés : plan fabricant manquant)."""
from pathlib import Path

o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 700" font-family="sans-serif" font-size="14">',
     '<rect width="1100" height="700" fill="white"/>']
R = lambda x, y, w, h, c: o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="black"/>')
C = lambda x, y, r, c: o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="black"/>')
T = lambda x, y, s, a="middle": o.append(f'<text x="{x}" y="{y}" text-anchor="{a}">{s}</text>')


def cote(x1, y1, x2, y2, s, dy=-6):
    o.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#c00" fill="none"/>')
    for x, y in ((x1, y1), (x2, y2)):
        C(x, y, 2.5, "#c00")
    T((x1+x2)/2, (y1+y2)/2+dy, s)


# vue de face : axe en (400, 270)
T(400, 30, "VUE DE FACE (axe du réducteur horizontal, vers l'observateur)")
R(270, 140, 260, 400, "#e8d5a8")          # joue en contreplaqué 36
R(150, 540, 500, 36, "#d9c08c")           # semelle
R(20, 576, 760, 14, "#888")               # table
C(400, 270, 71, "#aab4bd")                # stator Ø142
C(400, 270, 50, "#cfd6dc")                # sortie
R(45, 255, 710, 30, "#6d8fb3")            # bras de charge, 2 x 300 utiles
for s in (-1, 1):
    x = 400+s*300
    C(x, 270, 5, "white")
    o.append(f'<path d="M{x} 275V470" stroke="black"/>')
    R(x-28, 470, 56, 45, "#555")
    R(x+s*40-10, 295, 20, 281, "#d9c08c")  # butée de chute SOUS LE BRAS, à 10 mm, fixée à la semelle ou à la table
R(392, 285, 16, 270-40, "#7aa36f")        # bras de mesure, vers le bas, NON chargé
C(400, 520, 4, "black")
R(408, 505, 60, 26, "#ffd75e")
T(440, 548, "comparateur", "middle")
o.append('<path d="M468 518H500V312H438" stroke="#a33" stroke-width="6" fill="none"/>')
T(510, 345, "support fixé sous les vis du STATOR", "start")
cote(100, 210, 400, 210, "300")
cote(400, 210, 700, 210, "300")
cote(372, 270, 372, 520, "250", 0)
cote(60, 285, 60, 295, "≤ 10", -12)
cote(580, 270, 580, 576, "306", 0)
T(100, 465, "masse 0 à 13,6 kg")
T(700, 465, "côté + ou −")
T(400, 185, "Ø142")
# vue de côté
T(950, 30, "VUE DE CÔTÉ")
R(900, 140, 36, 400, "#e8d5a8")
R(840, 540, 220, 36, "#d9c08c")
R(790, 576, 300, 14, "#888")
R(936, 199, 42, 142, "#aab4bd")
R(978, 220, 16, 100, "#cfd6dc")
R(994, 255, 16, 30, "#6d8fb3")
R(864, 245, 36, 50, "#b55")
T(850, 235, "blocage d'entrée")
cote(936, 180, 978, 180, "42")
T(918, 130, "36")
T(550, 625, "Aucune alimentation, aucun moteur. Charge uniquement par masses. Perçages d'entrée et de sortie : à relever sur la pièce reçue.")
T(550, 650, "La mesure compare la SORTIE au STATOR : la flexion de la joue, de la semelle et de la table n'entre pas dans le résultat.")
o.append("</svg>")
Path(__file__).with_name("plan.svg").write_text("\n".join(o)+"\n")
