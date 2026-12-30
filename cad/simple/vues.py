#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Refait images/ : vue eclatee numerotee, etapes du guide, ensembles. Apres controle.py. Demande openscad, xvfb-run, Pillow."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ICI = Path(__file__).resolve().parent
IM = ICI/"images"
FOND = (255, 255, 255)


def vue(a):
    nom, cam, large, v = a
    d = [x for k, w in v.items() for x in ("-D", f"{k}={w}" if w == "true" or not isinstance(w, str) else f'{k}="{w}"')]
    p = IM/f"{nom}.png"
    subprocess.run(["xvfb-run", "-a", "openscad", "-q", "-o", str(p), "--imgsize=3200,2200", "--projection=o", "--autocenter", "--viewall",
                    f"--camera=0,0,0,{cam},900", "-D", f'brut="{ICI/"cache"/"natif"}"', *d, str(ICI/"simple.scad")], check=True, capture_output=True)
    i = Image.open(p).convert("RGB")
    f = i.getpixel((0, 0))
    i = i.crop(ImageChops.difference(i, Image.new("RGB", i.size, f)).getbbox())
    i = i.resize((large, round(i.height*large/i.width)), Image.LANCZOS)
    b = Image.new("RGB", (i.width+80, i.height+80), f)
    b.paste(i, (40, 40))
    b.save(p, optimize=True)


# numero -> points, en milliemes de la largeur et de la hauteur de l'image rognee
NUM = {1: [(520, 520)], 2: [(460, 690), (650, 520)], 3: [(350, 640)], 4: [(622, 400)], 5: [(655, 375)], 6: [(420, 340), (610, 830)], 7: [(560, 215)],
       8: [(200, 770)], 9: [(60, 870), (260, 700)], 10: [(5, 925), (315, 665)], 11: [(35, 895), (293, 680)], 12: [(795, 320)], 13: [(870, 190)], 14: [(930, 205)], 15: [(985, 100)],
       17: [(780, 20), (105, 520)], 18: [(772, 65), (150, 560)], 19: [(312, 565)]}


def numeros():
    i = Image.open(IM/"eclate.png")
    d = ImageDraw.Draw(i)
    f = ImageFont.load_default(26)
    for n, pts in NUM.items():
        for x, y in pts:
            X, Y = 40+x/1000*(i.width-80), 40+y/1000*(i.height-80)
            d.ellipse((X-19, Y-19, X+19, Y+19), fill=(20, 60, 110), outline="white", width=2)
            d.text((X, Y), str(n), fill="white", font=f, anchor="mm")
    i.save(IM/"eclate.png", optimize=True)


def main():
    IM.mkdir(exist_ok=True)
    axe = dict(piece="axe")
    L = [("eclate", "60,0,-40", 1600, dict(axe, eclate=1))]
    L += [(f"etape{n}", "60,0,-40", 800, dict(axe, etape=n)) for n in range(1, 8)]
    L += [("fraisage", "68,0,-35", 900, {}), ("tournage", "68,0,-35", 900, dict(mode="tournage", px=-90, pz=225)),
          ("incline", "68,0,-20", 900, dict(bp=45, bo=-30, px=-60, pz=270)),
          ("retenue_z", "72,0,40", 900, {}), ("retenue_z_gauche", "70,0,-60", 900, dict(px=-105)),
          ("cable_barreau", "75,0,-25", 900, dict(mode="tournage", px=-105, pz=250)), ("arbre_vis", "65,0,25", 1100, dict(piece="arbre", serrage="arbreT2", eclate=1)), ("arbre_vis_monte", "68,0,30", 900, dict(mode="tournage", serrage="arbreT2", px=-30, pz=233))]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(vue, L))
    numeros()


if __name__ == "__main__":
    main()
