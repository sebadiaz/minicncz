#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Controle des trajectoires : interferences, jeux minimaux, courses. Code de sortie 1 au premier defaut reel.
Usage : controle.py [fraisage|tournage|alesage] ; variables L10_MANDRIN, L10_PIECE."""
import sys, pickle, hashlib
import multiprocessing as mp
from itertools import combinations
from pathlib import Path
import numpy as np
import manifold3d as mf
import trimesh
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import operations as O                 # noqa: E402
from cinematique import l10, A         # noqa: E402

M = l10.M
JEU_MIN, JEU_CABLE = 1.0, 2.0          # mm (HYPOTHESES)
PAS = 1.0                              # deplacement maximal d'un point entre deux echantillons
RAYONS = dict(bp=140.0, bo=110.0, c=34.0)   # bornes des distances aux axes (verifiees par bornes())
MARGE_COURSE = 2.0
OUTILS = ("fraise", "barreau", "barre")

# Contacts VOULUS, nommes un a un (motif de debut de nom, motif, raison). Tout autre rapprochement est un defaut.
CONTACTS = [
    ("rail_", "patin_", "guidage"), ("vis_", "ecrou_", "vis/ecrou"), ("vis_", "coupleur_", "accouplement"),
    ("moteur_", "coupleur_", "accouplement"), ("vis_", "rlt_", "palier"), ("vis_", "bv_", "bague"),
    ("rlt_", "bv_", "appui de bague"), ("rlt_", "palier", "logement"), ("rlt_", "couv_", "serrage du roulement"),
    ("arbre_outil", "roulement_o", "portee"), ("arbre_outil", "bague_o", "bague"), ("arbre_outil", "poulie_broche", "calage"),
    ("arbre_outil", "fraise", "outil serre"), ("roulement_o", "cartouche_outil", "logement"), ("roulement_o", "bague_o", "appui"),
    ("moteur_", "poulie_", "calage sur arbre"), ("nez", "roulement_c", "portee"), ("nez", "poulie_c", "calage"),
    ("nez", "mandrin", "bride"), ("mandrin", "brut", "serrage"), ("roulement_c", "berceau", "logement"),
    ("roulement_bp", "montant_", "logement"), ("roulement_bp", "berceau", "portee"), ("roulement_bp", "tourillon_avant", "portee"),
    ("roulement_bo", "chariot_z", "logement"), ("roulement_bo", "tete", "portee"), ("poulie_bp", "tourillon_avant", "calage"),
    ("poulie_bo", "tete", "calage"), ("rondelle_bo", "roulement_bo", "arret axial"), ("rondelle_bo", "tete", "appui"),
    ("courroie_c", "poulie_c", "courroie"),
    ("roulement_c", "poulie_c", "bossage sur bague interieure"), ("roulement_bo_av", "poulie_bo", "bossage sur bague interieure"), ("courroie_bp", "poulie_bp", "courroie"), ("courroie_bo", "poulie_bo", "courroie"),
    ("courroie_broche", "poulie_broche", "courroie"), ("courroie_broche", "poulie_775", "courroie"),
    ("cable_y", "moteur_y", "sortie"), ("cable_z", "moteur_z", "sortie"), ("cable_broche", "moteur_broche", "sortie"),
    ("entretoise_c", "roulement_c", "appui bague interieure"), ("entretoise_c", "nez", "portee"),
    ("ecrou_nez", "nez", "filetage"), ("ecrou_nez", "poulie_c", "serrage"),
    ("cable_c", "moteur_c", "sortie de cable"), ("cable_x", "moteur_x", "sortie"), ("cable_bp", "moteur_bp", "sortie"),
    ("cable_bo", "moteur_bo", "sortie"), ("porte_outil", "barreau", "outil serre"), ("porte_outil", "barre", "outil serre"),
    ("porte_outil", "tete", "logement"), ("cartouche_outil", "tete", "logement"),
]


def voulu(a, b):
    return any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q, _ in CONTACTS)


def charge(mode, tetes=True):
    """Maillages (cache disque selon le texte des sources) -> {nom: (corps, matiere, Manifold)}."""
    src = b"".join(p.read_bytes() for d in ("compacte", "grande", "l10")
                   for p in sorted((Path(__file__).parents[2]/"cad"/d).glob("*.py")))
    cle = hashlib.sha1(src + f"{mode}{l10.D_MANDRIN}{l10.PIECE}{tetes}".encode()).hexdigest()[:16]
    cache = Path("/tmp")/f"l10_{cle}.pkl"
    if cache.exists():
        brut = pickle.loads(cache.read_bytes())
    else:
        brut = {}
        for nom, (c, m, f) in l10.pieces(tetes=tetes, mode=mode).items():
            v, fa, n = M.maille(f, 6.0, 48)
            t = trimesh.Trimesh(v, fa, process=True); trimesh.repair.fix_normals(t)
            assert n == 1 and t.is_watertight, (nom, n)
            if m == "pla":
                assert max(t.extents) <= 140.01, (nom, "trop grand", t.extents.round(1))
            brut[nom] = (c, m, np.array(t.vertices, np.float32), np.array(t.faces, np.uint32))
        cache.write_bytes(pickle.dumps(brut))
    out = {}
    for nom, (c, m, v, f) in brut.items():
        man = mf.Manifold(mf.Mesh(v, f))
        man = man.simplify(0.005)
        assert man.volume() > 0, nom
        out[nom] = (c, m, man)
    return out


def echantillons(seq, pas=PAS):
    """Interpolation lineaire en coordonnees articulaires, pas borne par le deplacement maximal d'un point."""
    w = np.array([1, 1, 1, np.radians(RAYONS["bp"]), np.radians(RAYONS["bo"]), np.radians(RAYONS["c"])])
    prec = seq[0]
    for nom, coupe, e in seq[1:]:
        d = float(np.abs(e-prec[2]) @ w)
        n = max(1, int(np.ceil(d/pas)))
        for k in range(1, n+1):
            yield nom, coupe, prec[2] + (e-prec[2])*k/n, d/n
        prec = (nom, coupe, e)


def ecart_boites(a, b):
    d = np.maximum(0, np.maximum(a[:3]-b[3:], b[:3]-a[3:]))
    return float(np.linalg.norm(d))


class Controle:
    def __init__(self, pieces):
        self.p = pieces
        self.noms = list(pieces)
        self.defauts, self.proches = {}, {}
        self.marge = {}                        # reserve de mouvement par paire (avancement conservatif)
        self.memo = {}

    def seuil(self, a, b):
        return JEU_CABLE if "cable" in (self.p[a][1], self.p[b][1]) else JEU_MIN

    def pose(self, etiquette, coupe, e, delta):
        x, y, z, bp, bo, c = e
        Ts = A.poses(bp, bo, x, y, z, c)
        objs, boites = {}, {}

        def obj(n):
            if n not in objs:
                objs[n] = self.p[n][2].transform(Ts[self.p[n][0]][:3].tolist())
            return objs[n]

        def boite(n):                                  # boite englobante des 8 coins : majore, ne coupe pas le maillage
            if n not in boites:
                b = np.array(self.p[n][2].bounding_box())
                coins = np.array([[b[3*i], b[3*j+1], b[3*k+2], 1] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
                v = (coins @ Ts[self.p[n][0]].T)[:, :3]
                boites[n] = np.r_[v.min(0), v.max(0)]
            return boites[n]
        for a, b in self.paires:
            r = self.marge.get((a, b))
            if r is not None and r > 2*delta:
                self.marge[a, b] = r - 2*delta
                continue
            ca, cb = self.p[a][0], self.p[b][0]
            outil = a if a in OUTILS else b if b in OUTILS else None
            en_coupe = coupe and outil and "brut" in (a, b)
            s = self.seuil(a, b)
            rel = (a, b, np.round(np.linalg.solve(Ts[ca], Ts[cb]), 4).tobytes())
            if rel in self.memo:                               # meme position relative : meme resultat
                g, v = self.memo[rel]
            else:
                g = ecart_boites(boite(a), boite(b))
                v = 0.0
                if g <= s + 4:
                    g = obj(a).min_gap(obj(b), s + 4)
                    if g < 1e-3:
                        v = (obj(a) ^ obj(b)).volume()
                self.memo[rel] = g, v
            self.marge[a, b] = 1e9 if ca == cb else g - s
            if g < s and not en_coupe and not (ca == cb and v <= 1.0):   # meme corps : seule la penetration compte
                if voulu(a, b) and v <= 1.0:
                    continue
                k = (a, b)
                if v > 1.0:
                    if v > self.defauts.get(k, (0,))[0]:
                        self.defauts[k] = (v, etiquette, np.round(e, 1).tolist())
                elif g < self.proches.get(k, (9,))[0]:
                    self.proches[k] = (g, etiquette, np.round(e, 1).tolist())

    def parcours(self, lot):
        self.paires = list(combinations(self.noms, 2))
        self.marge = {}                       # chaque tranche repart sans reserve
        for nom, coupe, e, d in lot:
            self.pose(nom, coupe, e, d)
        return self.defauts, self.proches

    def verifie(self, seq, coeurs=4):
        lot = [(seq[0][0], seq[0][1], seq[0][2], 1e9)] + list(echantillons(seq))   # premier point compris
        ext = {}
        for nom, _, e, _ in lot:
            for i in range(3):
                for s in (-1, 1):
                    if (i, s) not in ext or s*e[i] > s*ext[i, s][1][i]:
                        ext[i, s] = (nom, e.copy())
        if coeurs > 1:                                  # tranches contigues, une par processus
            taille = len(lot)//(4*coeurs) + 1
            tranches = [lot[i:i+taille] for i in range(0, len(lot), taille)]
            global _PIECES
            _PIECES = self.p
            with mp.get_context("fork").Pool(coeurs) as pool:
                res = pool.map(_tranche, tranches, chunksize=1)
        else:
            res = [self.parcours(lot)]
        for defauts, proches in res:
            for k, v in defauts.items():
                if v[0] > self.defauts.get(k, (0,))[0]:
                    self.defauts[k] = v
            for k, v in proches.items():
                if v[0] < self.proches.get(k, (9,))[0]:
                    self.proches[k] = v
        # courses : 2 mm au-dela de chaque extreme atteint, aucune penetration supplementaire
        courses = []
        self.paires = list(combinations(self.noms, 2))
        for (i, s), (nom, e) in ext.items():
            f = e.copy(); f[i] += s*MARGE_COURSE
            garde = dict(self.defauts), dict(self.proches)
            self.marge, self.defauts = {}, {}
            self.pose("butee", True, f, 1e9)
            nouveaux = [k for k in self.defauts if k not in garde[0]]
            self.defauts, self.proches = garde
            nouveaux += hors_guide(self.p, e, MARGE_COURSE)
            courses.append(("XYZ"[i], "+" if s > 0 else "-", float(e[i]), sorted(nouveaux)))
        return len(lot), courses


def _tranche(lot):
    return Controle(_PIECES).parcours(lot)


def hors_guide(pieces, e, garde=MARGE_COURSE):
    """Patins qui sortent de leur rail (ou a moins de garde mm du bout) : aucune collision ne le signalerait."""
    x, y, z, bp, bo, c = e
    Ts = A.poses(bp, bo, x, y, z, c)

    def etendue(n):
        v = np.array(pieces[n][2].transform(Ts[pieces[n][0]][:3].tolist()).bounding_box())
        return v[:3], v[3:]
    out = []
    for n in pieces:
        if not n.startswith("patin_"):
            continue
        rail = "rail_" + n[6:8]
        i = "xyz".index(n[6])
        (a, b), (r0, r1) = etendue(n), etendue(rail)
        if a[i] - garde < r0[i] - 1e-6 or b[i] + garde > r1[i] + 1e-6:
            out.append((n, rail))
    return out


def bornes(pieces):
    """Verifie que RAYONS majore la distance des sommets mobiles a leur axe."""
    pire = dict(bp=0.0, bo=0.0, c=0.0)
    for nom, (c, _, man) in pieces.items():
        v = np.array(man.to_mesh().vert_properties)[:, :3]
        if c in ("berceau", "C"):
            pire["bp"] = max(pire["bp"], np.hypot(v[:, 0], v[:, 2]-M.ZP).max())
        if c in ("tete", "outil"):
            pire["bo"] = max(pire["bo"], np.hypot(v[:, 0], v[:, 2]-M.ZO).max())
        if c == "C":
            pire["c"] = max(pire["c"], np.hypot(v[:, 0], v[:, 1]).max())
    return pire


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "fraisage"
    pieces = charge(mode)
    b = bornes(pieces)
    trop = {k: round(v, 1) for k, v in b.items() if v > RAYONS[k]}
    ctl = Controle(pieces)
    n, courses = ctl.verifie(O.sequence(mode))
    print(f"mode {mode}, piece {l10.PIECE}, mandrin Ø{l10.D_MANDRIN:.0f} : {len(pieces)} solides, {n} echantillons")
    print(f"rayons mobiles : {({k: round(v, 1) for k, v in b.items()})} ; depassements : {trop}")
    print(f"INTERFERENCES (> 1 mm3) : {len(ctl.defauts)}")
    for k, v in sorted(ctl.defauts.items(), key=lambda t: -t[1][0]):
        print(f"  {k[0]:22s} {k[1]:22s} {v[0]:8.0f} mm3  {v[1]}  {v[2]}")
    print(f"JEUX SOUS LE SEUIL (hors contacts nommes) : {len(ctl.proches)}")
    for k, v in sorted(ctl.proches.items(), key=lambda t: t[1][0]):
        print(f"  {k[0]:22s} {k[1]:22s} {v[0]:6.2f} mm  {v[1]}  {v[2]}")
    bloquees = [c for c in courses if c[3]]
    print(f"COURSES sans {MARGE_COURSE} mm de marge : {len(bloquees)}")
    for axe, s, v, qui in courses:
        print(f"  {axe}{s} extreme {v:6.1f} : {'ok' if not qui else 'BUTE ' + str(qui[:3])}")
    ok = not (ctl.defauts or ctl.proches or bloquees or trop)
    print("VERDICT :", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
