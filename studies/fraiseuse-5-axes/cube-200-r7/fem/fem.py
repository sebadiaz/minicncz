# SPDX-License-Identifier: GPL-3.0-only
"""Éléments finis 3D (Gmsh -> CalculiX, tétraèdres à 10 nœuds), unités N, mm, MPa, t/mm3.
Les solides sont fragmentés : deux pièces qui se touchent sont COLLÉES (contacts vissés supposés parfaits, optimiste)."""
import os
import re
import subprocess
import tempfile
from pathlib import Path
import gmsh
import numpy as np

# Modules : valeurs usuelles (hypothèses de matériau, aucun certificat)
ISO = dict(alu=(70000, .33, 2.70e-9), acier=(210000, .3, 7.85e-9), fonte=(100000, .26, 7.2e-9))


def boite(nom, pos, demi, R=None, mat="alu", paroi=None, axe=None, masse=None):
    return dict(nom=nom, forme="box", pos=list(pos), demi=list(demi), R=np.eye(3).tolist() if R is None else R,
                mat=mat, paroi=paroi, axe=axe, masse=masse)


def cylindre(nom, pos, d, long, R=None, di=0, mat="alu", masse=None):
    return dict(nom=nom, forme="cyl", pos=list(pos), demi=[d/2, d/2, long/2], R=np.eye(3).tolist() if R is None else R,
                di=di, mat=mat, masse=masse)


def _volume(s):
    """Crée le solide OCC (repère local puis rotation R dont les COLONNES sont les axes locaux, puis translation)."""
    o = gmsh.model.occ
    a, b, c = s["demi"]
    if s["forme"] == "cyl":
        v = [(3, o.addCylinder(0, 0, -c, 0, 0, 2*c, a))]
        if s.get("di"):
            trou = [(3, o.addCylinder(0, 0, -c-1, 0, 0, 2*c+2, s["di"]/2))]
            v, _ = o.cut(v, trou)
    else:
        v = [(3, o.addBox(-a, -b, -c, 2*a, 2*b, 2*c))]
        if s.get("paroi"):                                   # tube rectangulaire : évidement traversant selon l'axe local donné
            h = [a-s["paroi"], b-s["paroi"], c-s["paroi"]]
            k = s["axe"]
            h[k] = s["demi"][k]+1
            v, _ = o.cut(v, [(3, o.addBox(-h[0], -h[1], -h[2], 2*h[0], 2*h[1], 2*h[2]))])
    R, p = np.array(s["R"]).T, s["pos"]                      # s["R"] : liste des axes locaux
    o.affineTransform(v, [R[0, 0], R[0, 1], R[0, 2], p[0], R[1, 0], R[1, 1], R[1, 2], p[1], R[2, 0], R[2, 1], R[2, 2], p[2]])
    return v


class Modele:
    def __init__(self, solides, maille, materiaux=None, courbure=12):
        self.solides, self.mats = solides, dict(ISO, **(materiaux or {}))
        gmsh.initialize()
        gmsh.option.setNumber("General.Verbosity", 0)
        o = gmsh.model.occ
        vols = []
        for s in solides:
            vols += [(dt, i, s) for dt, i in _volume(s)]
        entites = [(d, i) for d, i, _ in vols]
        carte = o.fragment(entites[:1], entites[1:])[1] if len(entites) > 1 else [entites]
        o.synchronize()
        self.piece = {}                                      # volume -> solide (le premier déclaré gagne les recouvrements)
        for (_, _, s), morceaux in zip(vols, carte):
            for d, t in morceaux:
                if d == 3:
                    self.piece.setdefault(t, s)
        gmsh.option.setNumber("Mesh.CharacteristicLengthMax", maille)
        gmsh.option.setNumber("Mesh.CharacteristicLengthMin", maille/6)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", courbure)
        gmsh.option.setNumber("Mesh.ElementOrder", 2)
        gmsh.option.setNumber("Mesh.HighOrderOptimize", 2)
        gmsh.model.mesh.generate(3)
        tags, coord, _ = gmsh.model.mesh.getNodes()
        coord = np.array(coord).reshape(-1, 3)
        num = {int(t): i for i, t in enumerate(tags)}
        self.elements = {}                                   # nom de solide -> connectivité (indices)
        for t, s in self.piece.items():
            types, _, noeuds = gmsh.model.mesh.getElements(3, t)
            for ty, n in zip(types, noeuds):
                assert ty == 11, ty
                c = np.array([num[int(k)] for k in n]).reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
                self.elements.setdefault(s["nom"], []).append(c)
        gmsh.finalize()
        self.elements = {k: np.vstack(v) for k, v in self.elements.items()}
        use = np.unique(np.concatenate([c.ravel() for c in self.elements.values()]))
        renum = -np.ones(len(coord), int)
        renum[use] = np.arange(len(use))
        self.X = coord[use]
        self.elements = {k: renum[v] for k, v in self.elements.items()}
        self.par_nom = {s["nom"]: s for s in solides}
        manque = [s["nom"] for s in solides if s["nom"] not in self.elements]
        assert not manque, f"solides entièrement recouverts : {manque}"
        self._connexite()

    def _connexite(self):
        """Refuse un modèle en plusieurs morceaux (pièce flottante = résultat faux)."""
        parent = np.arange(len(self.X))

        def racine(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for c in self.elements.values():
            for e in c[:, :4]:
                r = racine(e[0])
                for k in e[1:]:
                    q = racine(k)
                    if q != r:
                        parent[q] = r
        groupes = {}
        for nom, c in self.elements.items():
            groupes.setdefault(racine(c[0, 0]), []).append(nom)
        assert len(groupes) == 1, f"modèle disjoint : {sorted(groupes.values(), key=len)[:-1]}"

    def noeuds(self, noms=None, filtre=None):
        """Indices des nœuds des solides dont le nom correspond (regex), filtrés par une fonction des coordonnées."""
        idx = np.unique(np.concatenate([c.ravel() for n, c in self.elements.items() if noms is None or re.search(noms, n)]))
        return idx if filtre is None else idx[filtre(self.X[idx])]

    def proche(self, point, rayon, noms=None):
        idx = self.noeuds(noms)
        d = np.linalg.norm(self.X[idx]-np.array(point), axis=1)
        sel = idx[d <= max(rayon, d.min()*1.001)]
        return sel

    def volume_de(self, nom):
        c = self.elements[nom][:, :4]
        p = self.X[c]
        return float(np.abs(np.einsum("ij,ij->i", p[:, 1]-p[:, 0], np.cross(p[:, 2]-p[:, 0], p[:, 3]-p[:, 0]))).sum()/6)

    def masse(self, noms=None):
        """kg"""
        total = 0
        for n in self.elements:
            if noms is None or re.search(noms, n):
                s = self.par_nom[n]
                m = self.mats[s["mat"]]
                total += s["masse"] if s.get("masse") else self.volume_de(n)*m[7 if m[0] == "ortho_cyl" else 2]*1000
        return total

    def _inp(self, fixes):
        L = ["*NODE, NSET=TOUS"]+[f"{i+1},{x:.5f},{y:.5f},{z:.5f}" for i, (x, y, z) in enumerate(self.X)]
        e = 1
        for k, (nom, c) in enumerate(self.elements.items()):
            L.append(f"*ELEMENT, TYPE=C3D10, ELSET=E{k}")
            for row in c+1:
                L.append(f"{e},"+",".join(map(str, row)))
                e += 1
        for k, nom in enumerate(self.elements):
            s = self.par_nom[nom]
            m = self.mats[s["mat"]]
            rho = s["masse"]/1000/self.volume_de(nom) if s.get("masse") else m[2]
            L.append(f"*MATERIAL, NAME=M{k}")
            if m[0] == "ortho_cyl":                          # (« ortho_cyl », Er, Et, Ez, G_rt, G_rz, G_tz, rho, point1, point2)
                _, Er, Et, Ez, Grt, Grz, Gtz, rho0, p1, p2 = m
                rho = s["masse"]/1000/self.volume_de(nom) if s.get("masse") else rho0
                L += ["*ELASTIC, TYPE=ENGINEERING CONSTANTS", f"{Er},{Et},{Ez},0.0,0.0,0.0,{Grt},{Grz},", f"{Gtz},293.",
                      "*DENSITY", f"{rho:.6e}", f"*ORIENTATION, NAME=O{k}, SYSTEM=CYLINDRICAL",
                      ",".join(map(str, list(p1)+list(p2))), f"*SOLID SECTION, ELSET=E{k}, MATERIAL=M{k}, ORIENTATION=O{k}"]
            else:
                L += ["*ELASTIC", f"{m[0]},{m[1]}", "*DENSITY", f"{rho:.6e}", f"*SOLID SECTION, ELSET=E{k}, MATERIAL=M{k}"]
        L += ["*NSET, NSET=FIXE"]+_lignes(fixes)+["*BOUNDARY", "FIXE,1,3"]
        return L

    def _lance(self, L, garde=None):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "j.inp").write_text("\n".join(L)+"\n")
            r = subprocess.run(["ccx", "-i", "j"], cwd=d, capture_output=True, text=True,
                               env=dict(os.environ, OMP_NUM_THREADS=os.environ.get("FEM_THREADS", str(os.cpu_count()))))
            dat = Path(d, "j.dat")
            assert r.returncode == 0 and dat.exists() and "*ERROR" not in r.stdout, r.stdout[-2000:]
            return dat.read_text()

    def statique(self, fixes, cas, mesures):
        """cas : liste de dict {nom: ([nœuds], (Fx,Fy,Fz))} ou "poids". mesures : {nom: [nœuds]} -> déplacement moyen par cas."""
        L = self._inp(fixes)
        ordre = list(mesures)
        for j, n in enumerate(ordre):
            L += [f"*NSET, NSET=V{j}"]+_lignes(mesures[n])
        for c in cas:
            L += ["*STEP", "*STATIC, SOLVER=SPOOLES", "*CLOAD, OP=NEW", "*DLOAD, OP=NEW"]
            if c == "poids":
                L += [f"E{k}, GRAV, 9810., 0., 0., -1." for k in range(len(self.elements))]
            else:
                for noeuds, F in c.values():
                    for axe in range(3):
                        if F[axe]:
                            L.append("*CLOAD")
                            L += [f"{i+1},{axe+1},{F[axe]/len(noeuds):.8e}" for i in noeuds]
            for j in range(len(ordre)):
                L += [f"*NODE PRINT, NSET=V{j}", "U"]
            L.append("*END STEP")
        texte = self._lance(L)
        blocs = re.findall(r"displacements \(vx,vy,vz\) for set V(\d+) and time\s+\S+\s*\n\s*\n((?:\s+\d+.*\n)+)", texte)
        assert len(blocs) == len(cas)*len(ordre), (len(blocs), len(cas), len(ordre))
        res = []
        for i in range(len(cas)):
            res.append({ordre[int(j)]: np.array([[float(v) for v in l.split()[1:4]] for l in t.strip().splitlines()]).mean(0)
                        for j, t in blocs[i*len(ordre):(i+1)*len(ordre)]})
        return res

    def frequences(self, fixes, n=6):
        L = self._inp(fixes)+["*STEP", "*FREQUENCY, SOLVER=SPOOLES", str(n), "*END STEP"]
        t = self._lance(L)
        bloc = t.split("E I G E N V A L U E   O U T P U T")[1].split("P A R T I C I P A T I O N")[0]
        return [float(l.split()[3]) for l in bloc.splitlines() if len(l.split()) == 5 and l.split()[0].isdigit()][:n]


def _lignes(idx):
    v = [str(int(i)+1) for i in idx]
    return [",".join(v[i:i+12]) for i in range(0, len(v), 12)]


def temoin():
    """Console 40 x 40 x 400 alu : flèche et premier mode comparés à la théorie, trois maillages."""
    E, nu, rho = ISO["alu"]
    L, b, F = 400, 40, 100
    I, A = b**4/12, b*b
    fleche = F*L**3/(3*E*I)+F*L/(5/6*A*E/(2*(1+nu)))
    f1 = 3.5160/(2*np.pi*L**2)*np.sqrt(E*I/(rho*A))
    res = []
    for maille in (40, 25, 16):
        m = Modele([boite("p", (L/2, 0, 0), (L/2, b/2, b/2))], maille)
        fixes = m.noeuds(filtre=lambda X: X[:, 0] < 1e-6)
        bout = m.noeuds(filtre=lambda X: X[:, 0] > L-1e-6)
        u = m.statique(fixes, [{"f": (bout, (0, 0, -F))}], {"b": bout})[0]["b"]
        f = m.frequences(fixes, 2)[0]
        res.append(dict(maille=maille, noeuds=len(m.X), fleche_mm=-u[2], fleche_theorie_mm=fleche, mode1_Hz=f, mode1_theorie_Hz=f1))
    return res


if __name__ == "__main__":
    import json
    res = [{k: (round(float(v), 5) if not isinstance(v, int) else v) for k, v in r.items()} for r in temoin()]
    Path(__file__).resolve().parents[1].joinpath("resultats/temoin.json").write_text(json.dumps(res, indent=1)+"\n")
    print(res)
