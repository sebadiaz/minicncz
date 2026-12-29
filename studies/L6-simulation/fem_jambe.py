#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Elements finis (CalculiX) de la jambe d'essai. Unites mm, N, MPa.
Contacts serres supposes COLLES (majorant de raideur) ; jeux non simules ; proprietes = hypotheses."""
import subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gmsh
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cad" / "jambe-essai"))
import jambe as J  # noqa: E402  (cotes partagees avec la CAO)

ACIER = (200e3, 0.30)
F = 30.0


def maille(h, d_queue, oeil, dossier, tete_renf=False, pied_renf=False):
    """Maillage C3D10 conforme plastique/acier. Retourne noeuds, elements par matiere, ensembles."""
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0); occ = gmsh.model.occ

    def boite(x0, x1, y0, y1, z):
        return (3, occ.addBox(x0, y0, -z/2, x1-x0, y1-y0, z))

    def cyl(p0, p1, d):
        p0 = np.array(p0, float); v = np.array(p1, float)-p0
        return (3, occ.addCylinder(*p0, *v, d/2))

    def union(objs):
        return objs if len(objs) == 1 else occ.fuse(objs[:1], objs[1:])[0]

    def coupe(corps, trous):
        return occ.cut(corps, trous)[0]

    def lamages(nom):
        out = []
        for s in (-1, 1):
            u = J.axe_tige(s, J.L)-J.axe_tige(s, 0); u /= np.linalg.norm(u)
            for y0, sens in J.PORTEES[nom]:
                p = J.axe_tige(s, y0)
                out.append(cyl(p, p+sens*u*12, J.RONDELLE_M8[0]+1.0))
        return out

    Z = J.EP_PIED
    pied = union([boite(-42, 42, -14, 14, Z), boite(-42, 42, 24, 40, Z), boite(*((-14, 14) if pied_renf else (-5, 5)), 13, 25, Z),
                  boite(-42, -35, 13, 40, Z), boite(35, 42, 13, 40, Z)])
    trous = [cyl([-50, 0, 0], [50, 0, 0], 11.0)]
    for s in (-1, 1):
        trous += [cyl([s*35, 0, 0], [s*43, 0, 0], J.ROUL[0]+J.JEU_AJUST), cyl([s*34, 0, 0], [s*35, 0, 0], 19.0),
                  cyl(J.axe_tige(s, 18), J.axe_tige(s, 46), J.TIGE+0.4)]
    pied = coupe(pied, trous+lamages("pied"))

    face = J.L-oeil
    if tete_renf:                                   # joues de 10 mm, ame centrale, 28 mm d'epaisseur
        t = [boite(-30, 30, 48, 64, Z), boite(-30, -20, 63, 75, Z), boite(20, 30, 63, 75, Z),
             boite(-2.5, 2.5, 63, 75, Z), boite(-30, 30, 74, face, Z)]
    else:
        t = [boite(-23, 23, 48, 64, J.EP), boite(-23, -20, 63, 75, J.EP), boite(20, 23, 63, 75, J.EP),
             boite(-23, 23, 74, face, J.EP)]
    tete = union(t)
    trous = [cyl([0, 70, 0], [0, face+1, 0], d_queue+0.3), boite(-5.15, 5.15, 78, 83.3, Z+2 if tete_renf else J.EP+2)]
    for s in (-1, 1):
        trous.append(cyl(J.axe_tige(s, 44), J.axe_tige(s, 74), J.TIGE+0.4))
    tete = coupe(tete, trous+lamages("tete"))

    acier = []
    for s in (-1, 1):
        u = J.axe_tige(s, J.L)-J.axe_tige(s, 0); u /= np.linalg.norm(u)
        acier.append(cyl(J.axe_tige(s, 18), J.axe_tige(s, 71), 6.83))        # M8, section resistante
        for nom in ("pied", "tete"):
            for y0, sens in J.PORTEES[nom]:
                p = J.axe_tige(s, y0); q = p+sens*u*J.RONDELLE_M8[1]
                acier += [cyl(p, q, J.RONDELLE_M8[0]), cyl(q, q+sens*u*J.ECROU_M8[1], 13.6)]
    acier += [cyl([0, 78, 0], [0, J.L, 0], d_queue),                         # queue de la rotule
              boite(-5.15, 5.15, 78, 83.3, 10.3),                            # ecrou M6 captif
              cyl([0, face, 0], [0, face+5, 0], 10.5)]                       # contre-ecrou
    acier = union(acier)

    plast = pied+tete
    _, carte = occ.fragment(plast, acier)
    occ.synchronize()
    v_acier = {t for m in carte[len(plast):] for _, t in m}
    v_plast = {t for m in carte[:len(plast)] for _, t in m} - v_acier
    assert {t for _, t in gmsh.model.getEntities(3)} == v_plast | v_acier

    paliers, charge = {-1: [], 1: []}, []
    for d, t in gmsh.model.getEntities(2):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        r = (J.ROUL[0]+J.JEU_AJUST)/2
        for s in (-1, 1):
            if min(s*x0, s*x1) > 34.9 and abs((y1-y0)-2*r) < 0.05 and abs((z1-z0)-2*r) < 0.05 and x1-x0 > 6:
                paliers[s].append(t)
        if abs(y0-J.L) < 1e-3 and abs(y1-J.L) < 1e-3:
            charge.append(t)
    assert paliers[-1] and paliers[1] and charge

    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", h/3)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 16)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)      # evite les elements courbes degeneres
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)

    tags, xyz, _ = gmsh.model.mesh.getNodes(); noeuds = dict(zip(tags.astype(int), xyz.reshape(-1, 3)))
    elems = {}
    for nom, vols in [("PLASTIQUE", v_plast), ("ACIER", v_acier)]:
        out = []
        for v in sorted(vols):
            types, etags, enodes = gmsh.model.mesh.getElements(3, v)
            for ty, et, en in zip(types, etags, enodes):
                assert ty == 11
                for e, n in zip(et, en.reshape(-1, 10)):
                    n = list(map(int, n)); n[8], n[9] = n[9], n[8]           # ordre gmsh -> CalculiX
                    out.append((int(e), n))
        elems[nom] = out

    def noeuds_surf(ts):
        s = set()
        for t in ts:
            s.update(map(int, gmsh.model.mesh.getNodes(2, t, includeBoundary=True)[0]))
        return sorted(s)

    ens = {"PAL_G": noeuds_surf(paliers[-1]), "PAL_D": noeuds_surf(paliers[1]), "CHARGE": noeuds_surf(charge)}
    gmsh.finalize()
    return noeuds, elems, ens


def resout(maillage, e_pla, k_rad, k_ax, direction, dossier):
    """k_rad, k_ax : raideur d'un roulement en N/mm. Retourne fleche (um), contrainte PLA (MPa)."""
    noeuds, elems, ens = maillage
    n0 = max(noeuds)
    refs = {"PAL_G": (n0+1, n0+2, (-38.5, 0, 0)), "PAL_D": (n0+3, n0+4, (38.5, 0, 0)),
            "CHARGE": (n0+5, n0+6, (0, J.L, 0))}
    L = ["*NODE, NSET=TOUS"]
    L += [f"{i},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}" for i, p in noeuds.items()]
    for a, b, p in refs.values():
        L += [f"{a},{p[0]},{p[1]},{p[2]}", f"{b},{p[0]},{p[1]},{p[2]}"]
    for nom, els in elems.items():
        L.append(f"*ELEMENT, TYPE=C3D10, ELSET={nom}")
        L += [f"{e},"+",".join(map(str, n)) for e, n in els]
    for nom, ns in ens.items():
        L.append(f"*NSET, NSET={nom}")
        L += [",".join(map(str, ns[i:i+12])) for i in range(0, len(ns), 12)]
        L.append(f"*RIGID BODY, NSET={nom}, REF NODE={refs[nom][0]}, ROT NODE={refs[nom][1]}")
    eid = max(e for els in elems.values() for e, _ in els)
    for nom in ("PAL_G", "PAL_D"):
        for ddl, k in ((1, k_ax), (2, k_rad), (3, k_rad)):
            eid += 1
            L += [f"*ELEMENT, TYPE=SPRING1, ELSET=R{eid}", f"{eid},{refs[nom][0]}",
                  f"*SPRING, ELSET=R{eid}", f"{ddl}", f"{k}"]
    L += ["*MATERIAL, NAME=PLA", "*ELASTIC", f"{e_pla},0.35", "*MATERIAL, NAME=AC", "*ELASTIC",
          f"{ACIER[0]},{ACIER[1]}", "*SOLID SECTION, ELSET=PLASTIQUE, MATERIAL=PLA",
          "*SOLID SECTION, ELSET=ACIER, MATERIAL=AC", "*STEP", "*STATIC",
          "*BOUNDARY", f"{refs['CHARGE'][0]},3,3",      # les deux autres jambes tiennent la rotule hors plan
          "*CLOAD", f"{refs['CHARGE'][0]},{direction},{F}",
          "*NODE PRINT, NSET=NREF", "U", "*EL PRINT, ELSET=PLASTIQUE", "S", "*END STEP"]
    i = L.index("*MATERIAL, NAME=PLA")
    L[i:i] = ["*NSET, NSET=NREF", str(refs["CHARGE"][0])]
    (Path(dossier)/"j.inp").write_text("\n".join(L)+"\n")
    r = subprocess.run(["ccx", "j"], cwd=dossier, capture_output=True, text=True, env={"OMP_NUM_THREADS": "1", "PATH": "/usr/bin:/bin"})
    dat = (Path(dossier)/"j.dat").read_text()
    assert "Job finished" in r.stdout, r.stdout[-2000:]
    bloc = [l for l in dat.split("displacements")[1].split("stresses")[0].strip().splitlines()[1:] if l.strip()]
    u = np.array(bloc[0].split()[1:4], float)
    S = np.array([l.split()[2:8] for l in dat.split("stresses")[1].strip().splitlines()[1:] if len(l.split()) >= 8], float)
    xx, yy, zz, xy, xz, yz = S.T
    vm = np.sqrt(0.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy**2+xz**2+yz**2))
    return u[direction-1]*1000, np.percentile(vm, 99.9)


# module PLA (MPa), raideur radiale et axiale d'un roulement 608 serre (N/mm)
CAS = {"bas": (1600, 5e3, 2e3), "moyen": (2500, 20e3, 8e3), "haut": (3500, 50e3, 20e3)}
M6, M8 = (5.06, 20.0), (6.47, 24.0)          # diametre de queue, distance centre de bille - face
VARIANTES = {                                  # nom : (queue, oeil, tete renforcee, pied renforce)
    "V0 dessin livre, rotule M6": (*M6, False, False),
    "V1 tete renforcee, M6": (*M6, True, False),
    "V2 tete et pied renforces, M6": (*M6, True, True),
    "V3 tete et pied renforces, M8": (*M8, True, True),
}
QUASI = {"PLA quasi rigide": (2.5e6, 20e3, 8e3), "roulements quasi rigides": (2500, 1e8, 1e8)}


def ligne(m, e, kr, ka, d):
    out = []
    for ddl, sens in ((1, "lateral"), (2, "axial")):
        u, vm = resout(m, e, kr, ka, ddl, d)
        out.append(f"{sens} {u:6.1f} um (k={F/u:5.2f} N/um, PLA {vm:3.1f} MPa)")
    return " ; ".join(out)


def variante(nom, h=3.5):
    dq, oeil, tr, pr = VARIANTES[nom]
    with tempfile.TemporaryDirectory() as d:
        m = maille(h, dq, oeil, d, tr, pr)
        out = [f"\n=== {nom} ; maille {h} mm ==="]
        if h == 3.5:
            out += [f"{cas:6s} : {ligne(m, *args, d)}" for cas, args in CAS.items()]
            out += [f"  ({quoi:25s} : {ligne(m, *args, d)})" for quoi, args in QUASI.items()]
        else:
            out.append(f"moyen  : {ligne(m, *CAS['moyen'], d)}")
    return "\n".join(out)


if __name__ == "__main__":
    taches = [(n, 3.5) for n in VARIANTES] + [("V0 dessin livre, rotule M6", 2.5)]
    print(f"Fleche au centre de rotule sous {F:.0f} N", flush=True)
    with ProcessPoolExecutor(4) as ex:
        for texte in ex.map(variante, *zip(*taches)):
            print(texte, flush=True)
