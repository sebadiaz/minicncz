#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Guidages, vis, courroies, maintien des axes inclines : jeu et raideur AU POINT DE COUPE, memes entrees pour tous.
  python3 -B modele.py        tableaux, autotest, controle de solutions.csv (code 1 si un defaut interne)
  python3 -B modele.py --csv  reecrit solutions.csv
Calcul sur HYPOTHESES : aucune mesure. mm, N, N/um, um (demi-largeur). Triplets = (bas, central, haut)."""
import csv
import io
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
import geometrie as G
from geometrie import jeux
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[2]/"cad"/"modules"))
import interfaces as I
sys.path.insert(0, str(ICI.parent/"tete-porte-outil"))
from percage import effort_percage             # fonction commune du module tete
import hypotheses as H                         # entrees communes ; geometrie.py a deja ajoute studies/conventions


def porte_outil(id):
    """Raideurs (bas, central, haut) publiees par le module tete ; flexion de la tete et de l'outil exclue."""
    for l in csv.DictReader((ICI.parent/"tete-porte-outil"/"solutions.csv").open(encoding="utf-8")):
        if l["id"] == id:
            return tuple(float(l["raideur_N_um_"+n]) for n in ("bas", "central", "haut"))
    raise ValueError(f"porte-outil {id} absent du module tete")


# ---------------------------------------------------------------- entrees (statut) --------------------------------
F = H.EFFORT_FINITION                          # E  5 N (ADR-002), seul cas ADMIS
PRECHARGE = 40.0                               # H  N : ressort d'ecrou, paire de paliers de vis, ou masse de rappel
SENSIBILITE = {"crete fraisage ap 0,5 fz 0,02": 23.0,                             # calcul sur extrait non verifie
               **{f"percage laiton Ø3 f 0,01, {n}": effort_percage(3, 0.01, "laiton", i)["poussee_N"]
                  for i, n in enumerate(("favorable", "central", "defavorable"))}}
SEUIL_JEU, SEUIL_K = 5.0, 1.0                  # H  par module : 5 um (allocation vis et courroie, budget L10) ; 5 um sous 5 N
E_PLA = (700.0, 2300.0, 3500.0)                # S  extrait non verifie, N/mm2 ; G = E/2,7
E_ACIER = 210e3
KT_MOTEUR = 50*0.4                             # H  N.m/rad : 50 dents x couple de maintien 0,4 N.m (comme L10)
FROTT_PATIN = (0.3, 1.0, 2.0)                  # H  N par patin (joints)
MU = (0.05, 0.15, 0.25)                        # H  laiton/acier, PLA/acier ; 0,05 : filet bien graisse
# Patins et masses de L10. Repere (s course, t transverse, n vers le point de coupe), origine au centre des patins.
# S : CAO L10. C : masses = volumes CAO x densites supposees (moteur 4, PLA plein 1,24 g/cm3).
AXES = {
    "X": dict(ls=60, lt=70, outil=(0, 0, 182), vis=(0, 0, 12), W=31.0, g=(6, -11, 90), d=(0, 0, -1), course=100, xyz=(0, 1, 2)),
    "Y": dict(ls=48, lt=110, outil=(-137.5, 0, 192), vis=(0, 0, 11), W=62.0, g=(-30.6, 8, 199), d=(0, 0, -1), course=50, xyz=(1, 0, 2)),
    "Z": dict(ls=63, lt=50, outil=(-83.5, 0, 107), vis=(0, 62, -8), W=18.3, g=(11, 12.8, 58.6), d=(-1, 0, 0), course=60, xyz=(2, 0, 1)),
}
TETE_K, OUTIL_K = porte_outil("TPO-5"), 4.2                    # fraise Ø6 : 4,2 N/um (README du module tete)
LARGE = {"X": (90, 90), "Y": (90, 110), "Z": (90, 70)}        # entraxes proposes ; plateau <= 140 : 90 + 45 = 135
INCLINES = {                                                 # W : C (CAO) ; bras de gravite et distance au point de coupe
    "Bp": dict(d=30.0, W=16.5, bras=0.0444),                  # d = 30 : arete de la face finie (25 ; 15)
    "Bo": dict(d=80.0, W=8.8, bras=0.0233),
}
D_C = I.v("commun", "piece_d")/2
D_TANGENT = {"C": D_C, "Bp": 30.0, "Bo": 80.0}


# ---------------------------------------------------------------- (a) guidages -------------------------------------
def serie(*k):
    return 1/sum(1/x for x in k)


def machine(J, k, entraxes=None, outils=None):
    """Jeu (um) et raideur (N/um) entre outil et piece, trois axes en serie, selon x, y, z machine. Pire cas."""
    e, s = np.zeros(3), np.zeros(3)
    for nom, a in AXES.items():
        ls, lt = entraxes[nom] if entraxes else (a["ls"], a["lt"])
        c = G.Chariot(ls, lt, (outils or {}).get(nom, a["outil"]), a["vis"])
        i = list(a["xyz"])
        e[i] += c.jeu(J)
        s[i] += 1/c.raideur(k)
    return e, 1/s


def k_arbre(d, portee):
    """Raideur (N/um) rapportee a UNE douille : arbre sur deux appuis simples, deux douilles pres du milieu."""
    return 48*E_ACIER*math.pi*d**4/64/portee**3/2/1000


def k_lardon(E, b=12.0, h=8.0, portee=25.0):
    """Lardon imprime regle par deux vis : poutre entre vis."""
    return 48*E*b*h**3/12/portee**3/1000


# ---------------------------------------------------------------- (b) vis ------------------------------------------
def console(E, b, t, h, corr=1.2):
    """Support imprime en console de hauteur h, section b x t (t dans le sens de l'effort) : flexion + cisaillement."""
    return serie(3*E*b*t**3/12/h**3, E/2.7*b*t/(corr*h))/1000


def k_moteur_vis(pas):
    """Raideur axiale (N/um) due au moteur : Kt (2 pi / pas)^2."""
    return KT_MOTEUR*1e3*(2*math.pi/pas)**2/1000


def k_vis(pas, noyau, L, palier, ecrou, E):
    """Chaine axiale : moteur, noyau, palier, ecrou, support d'ecrou et support de palier imprimes (42 x 20, h 30)."""
    c = console(E, 42, 20, 30)
    return serie(k_moteur_vis(pas), E_ACIER*math.pi*noyau**2/4/L/1000, palier, ecrou, c, c)


def seuil_irreversible(pas, dm, filet=15.0):
    """Frottement en dessous duquel la charge entraine la vis."""
    return pas/(math.pi*dm)*math.cos(math.radians(filet))


def couple_retenue(W, pas):
    """Couple (N.m) a tenir sur la vis SANS compter sur aucun frottement."""
    return W*pas/(2*math.pi)/1000


def couple_vis(P, pas, dm, mu, filet=15.0, monte=True):
    """Couple (N.m) pour pousser P (N) ; monte=False : couple a FOURNIR pour descendre (negatif = la charge entraine)."""
    phi, lam = math.atan(mu/math.cos(math.radians(filet))), math.atan(pas/(math.pi*dm))
    return P*dm/2000*math.tan(phi+lam if monte else phi-lam)


def precharge_requise(effort, frott):
    """Effort minimal (ressort ou masse) pour garder le meme flanc : coupe + frottement des guidages."""
    return effort+frott


def tient(precharge, effort, frott):
    return precharge > precharge_requise(effort, frott)


# ---------------------------------------------------------------- (c) courroies ------------------------------------
JEU_C = H.JEU["courroie_primitif"]             # H  jeu total de la transmission (deux engrenements), au rayon primitif mene
EA = (5e3, 1e4, 2e4)                           # H  N, GT2 6 mm fibre de verre
ECART_L, JOUE = 0.5, 1.5                       # H  mm : tolerance de boucle ; passage d'une joue
#             axe : L10 (r menee, r motrice, entraxe), choix (menee, motrice, boucle), effort tangent (N.m)
COURROIES = {
    "C": ((19.1, 5.1, 60.0), (60, 16, 200)),
    "Bp": ((26.0, 8.0, 80.0), (80, 16, 260)),
    "Bo": ((26.0, 8.0, 70.0), (80, 16, 240)),
    "broche": ((14.0, 10.0, 52.0), (44, 32, 180)),
}
RECHERCHE = {"C": (60, 4, (60, 72, 80), (16, 20), (3.7, 5.1)), "Bp": (80, 6, (60, 72, 80), (16, 20), (3.7, 5.1)),
             "Bo": (70, 6, (60, 72, 80), (16, 20), (3.7, 5.1)),
             "broche": (52, 4, (28, 30, 32, 36, 40, 44, 48), (20, 24, 28, 30, 32, 36), (1.3, 1.5))}


def moment_max(axe, effort=F):
    """Couple (N.m) a tenir : coupe tangentielle + balourd de pesanteur (axe horizontal)."""
    g = INCLINES.get(axe)
    return effort*D_TANGENT[axe]/1000+(g["W"]*g["bras"] if g else 0.0)


def maintien_courroie(R, r, c, dist, i_jeu=1, part=1.0):
    """(demi-largeur um, raideur N/um) au bec, moteur alimente a l'arret, courroie tendue sur ses deux brins.
    part = 0,5 si la courroie est bridee sur l'element mene (un seul engrenement ; partage egal : H)."""
    e = jeux.angulaire(part*JEU_C[i_jeu], R, dist)
    brin = math.sqrt(c*c-(R-r)**2)
    kc = 2*EA[2-i_jeu]/brin*R*R/1000                         # N.m/rad ; (N.m/rad)/mm2 = N/um
    return e, serie(KT_MOTEUR*(R/r)**2, kc)/dist**2


def montage_courroie(axe):
    z1, z2, L = COURROIES[axe][1]
    c = G.entraxe(L, z1, z2)
    R = G.rayon(z1)
    M = moment_max(axe) if axe in D_TANGENT else F*0.003     # broche : 5 N sur fraise Ø6 ; couple du moteur INCONNU
    T0 = max(20.0, M*1000/(2*R))                             # brin mou jamais detendu ; plancher 20 N (H)
    ret, av = G.course_tendeur(L, z1, z2, T0, EA[0], ECART_L, JOUE)
    return dict(z1=z1, z2=z2, L=L, c=c, prise=G.dents_en_prise(c, z1, z2), T0=T0, F=M*1000/R, retrait=ret, avance=av)


# ---------------------------------------------------------------- (d) maintien des axes inclines -------------------
RETRAIT_BORD = 5.0                             # H  mm : rayon utile (frottement ou goupille) = rayon exterieur - 5


def rayon_utile(axe):
    """Rayon utile du disque ou secteur, au rayon exterieur admissible devant le corps moteur de l'axe."""
    m = montage_courroie(axe)
    R = G.rayon_admissible(m["c"], m["retrait"])
    assert G.controle_disque(R, m["c"], m["retrait"]) == []
    return R-RETRAIT_BORD


BRIDE = dict(b=20, t=40, h=25)                 # H  console imprimee portant l'etrier ou la goupille


def effort_frein(M, R, mu=H.FREIN["mu"], faces=2, marge=H.FREIN["marge"]):
    """Serrage normal (N) d'un disque : marge.M = mu.N.R.faces."""
    return marge*M*1000/(mu*R*faces)


def au_bec(k, R, dist):
    return k*(R/dist)**2


def k_goupille(E, d=6.0, porte=8.0, appui=10.0):
    """Goupille acier en porte-a-faux + matage du logement imprime (k = E.appui, ordre de grandeur) + console."""
    return serie(3*E_ACIER*math.pi*d**4/64/porte**3/1000, E*appui/1000, console(E, **BRIDE))


# ---------------------------------------------------------------- solutions ----------------------------------------
def triplet(f):
    return tuple(f(i) for i in range(3))


def tri(a):
    return tuple(sorted(float(x) for x in a))


def solutions():
    """Une ligne par principe ; J, erreur, raideur en triplets (None = INCONNU)."""
    S = []

    def ajoute(id, principe, J, err, k, variable, dims, impr, non_impr, comp, bom, fab, rem, defaut, statut, preuve):
        S.append(dict(id=id, principe=principe, J=J, err=err and tri(err), k=k and tri(k), variable=variable, dims=dims, impr=impr,
                      non_impr=non_impr, comp=comp, bom=bom, fab=fab, rem=rem, defaut=defaut, statut=statut, preuve=preuve))
    acier = "contact roulant sous charge : acier trempe"
    km12, zf = (20.0, 40.0, 63.0), H.JEU["patin"]             # H bas et centre (sans marque) ; 63 extrait HIWIN

    def guide(J, k, ent=None):
        return J and triplet(lambda i: machine(J[i], k[i], ent)[0].max()), triplet(lambda i: machine(0.0, k[i], ent)[1].min())
    e, k = guide(zf, km12)
    ajoute("G0-L10", "MGN12H par paires ; entraxes L10 ; sans precharge", zf, e, k, "oui (patins souleves sous quelques N)",
           "patins 60x70 / 48x110 / 63x50", "plateaux", acier, "MGN12H ; rails 150 a 320 non standard", "B020;B021;B022;B023;B074",
           "plateaux FDM", "rails visses sur face de reference puis dimensions relevees", "bras de levier 182 a 192 mm sur 48 a 60 mm", "ECARTEE",
           "jeu > 5 um au centre")
    pz = None                                                 # precharge non prouvee : ni zero ni valeur
    e, k = guide(pz, km12)
    ajoute("G1", "MGN12H precharge legere ; entraxes L10", pz, e, k, "oui si la precharge est absente", "identique L10", "plateaux", acier,
           "MGN12H classe Z1", "B020;B021;B022;B023;B074", "plateaux FDM", "identique", "raideur au bec moitie de G2", "BLOCKED",
           "precharge non prouvee (fiche ou T1) ; repli de G2")
    e, k = guide(pz, km12, LARGE)
    ajoute("G2", "MGN12H precharge legere ; entraxes elargis", pz, e, k, "oui si la precharge est absente", "patins 90x90 / 90x110 / 90x70 ; plateaux 135",
           "plateaux", acier, "MGN12H classe Z1 ; rails 250/200/230 a couper", "B020;B021;B022;B023;B074", "plateaux FDM <= 140 mm",
           "identique ; un rail de reference et un rail flottant", "classe de precharge non annoncee par beaucoup de vendeurs (H) ; Y rencontre la table X (collision 3D NOT RUN)", "BLOCKED",
           "precharge non prouvee (fiche ou T1)")
    k9 = (10.0, 25.0, 40.0)
    e, k = guide(pz, k9, LARGE)
    ajoute("G3", "MGN9H precharge legere ; entraxes elargis", pz, e, k, "oui si la precharge est absente", "comme G2 ; 3 mm plus bas (H)", "plateaux", acier,
           "MGN9H", "B020;B021;B022;B023;B074", "plateaux FDM ; vis M3", "identique ; vis plus petites dans le PLA", "raideur de patin non sourcee (H)",
           "BLOCKED", "raideur d'un patin MGN9H manquante ; precharge non prouvee")
    ja, ka = (0.01, 0.02, 0.04), triplet(lambda i: k_arbre(12, (260, 220, 180)[i]))
    e, k = guide(ja, ka, LARGE)
    ajoute("G4", "arbres Ø12 sur deux appuis et douilles a billes", ja, e, k, "oui", "comme G2 ; portee 180 a 260", "supports d'arbre", acier,
           "arbre Ø12 h6 ; LM12UU", "AUCUN", "supports FDM", "parallelisme regle a la pose", "flexion des arbres et jeu des douilles", "ECARTEE",
           "raideur haute < 1 N/um et jeu bas > 5 um")
    jg, kg = (0.02, 0.05, 0.10), triplet(lambda i: k_lardon(E_PLA[i]))
    e, k = guide(jg, kg, LARGE)
    ajoute("G5", "glissieres imprimees a lardon regle", jg, e, k, "oui (usure ; temperature)", "comme G2", "tout sauf vis de reglage", "sans objet",
           "vis M4 de reglage", "AUCUN", "FDM ; portees rodees", "reglage du lardon puis usure", "jeu ; frottement d'inversion ; dilatation", "ECARTEE",
           "jeu bas > 5 um ; maquette sans coupe seulement")

    # vis : erreur = demi-jeu residuel + demi-hysteresis d'inversion (frottement / raideur) ; axe X, 5 N, L 200
    ff = tuple(4*x for x in FROTT_PATIN)
    js, jm = H.JEU["ecrou_tr8"], triplet(lambda i: H.axial(H.PALIER_VIS, i))   # ecrou simple ; 688 seul, jeu AXIAL
    kp, ke = (10.0, 20.0, 30.0), (50.0, 100.0, 200.0)         # H  palier precharge ; ecrou

    def vis(J, pas, noyau, mult=1.0):
        k = triplet(lambda i: k_vis(pas, noyau, 200.0, kp[i], ke[i]*mult, E_PLA[i]))
        return triplet(lambda i: jeux.demi(J[i])+ff[i]/k[2-i]), k
    nul = (0.0, 0.0, 0.0)
    J0 = tuple(a+b for a, b in zip(js, jm))
    e, k = vis(J0, 2, 5.5)
    acv = "filet sous charge"
    ajoute("V0-L10", "Tr8x2 ; ecrou simple ; 688 non precharge", J0, e, k, "oui en X et Y ; plaque par le poids en Z", "ecrou Ø22", "supports", acv,
           "Tr8x2 ; ecrou laiton ; 688 ; coupleur 5/8", "B005;B009;B024;B029;B030;B031", "supports FDM", "vis alignee chariot en bout de course",
           "jeu axial de l'ecrou et du palier", "ECARTEE", "demi-jeu bas > 5 um")
    e, k = vis(js, 2, 5.5)
    ajoute("V1", "Tr8x2 ; ecrou simple ; paliers precharges ; approche dans un seul sens", js, e, k,
           "non si le frottement ou le poids depasse l'effort ; sinon oui", "ecrou Ø22", "supports", acv, "Tr8x2 ; 2 x 688", "B005;B009;B024;B029;B030;B031",
           "supports FDM", "identique", "ne tient que si F < frottement (4 N au centre) ou poids", "ECARTEE", "X et Y : 5 N > 4 N de frottement central ; pour Z voir V1Z")
    e, k = vis(nul, 2, 5.5)
    ajoute("V1Z", "axe Z seul : Tr8x2 ; ecrou simple et palier plaques par le poids 18 N", nul, e, k,
           "non sous 14 N montants ; oui au-dela", "ecrou Ø22", "supports", acv, "Tr8x2 ; 2 x 688", "B005;B009;B024;B031", "supports FDM", "identique",
           "retenue hors tension a ajouter ; plongee rapide ou effort > 14 N : decolle", "CANDIDATE", "poids 18,3 N moins 4 N de frottement ; test T2")
    e, k = vis(nul, 2, 5.5)
    ajoute("V2", "Tr8x2 ; double ecrou a ressort 40 N ; paires de 688 a 40 N precharges", nul, e, k, "non sous la precharge ; oui au-dela",
           "2 ecrous Ø22 sur 40 mm (H)", "logement coulissant du second ecrou ; supports", acv, "Tr8x2 ; 2 ecrous ; ressort ; 2 x 688 + rondelle elastique",
           "B005;B009;B024;B029;B030;B031", "logement anti-rotation FDM", "comprimer le ressort a cote mesuree puis bloquer",
           "deux precharges a 40 N (ecrou et paliers) ; decolle au-dela de 40 N moins frottement", "CANDIDATE", "test T2")
    e, k = vis(nul, 8, 5.5)
    ajoute("V3", "Tr8x8 (4 filets) ; double ecrou a ressort 40 N", nul, e, k, "non sous la precharge", "comme V2", "comme V2", acv,
           "Tr8x8 ; 2 ecrous ; ressort", "B005;B009;B024", "comme V2", "comme V2", "reversible : Z descend hors tension ; raideur moteur 16 fois moindre",
           "ECARTEE", "domine par V2 en raideur et en maintien de Z")
    e, k = vis(nul, 2, 5.5)
    ajoute("V4", "Tr8x2 ; ecrou simple ; rappel constant du chariot 40 N (masse et corde)", nul, e, k, "non sous le rappel ; oui au-dela",
           "poulie de renvoi et masse 4 kg", "renvois ; bac a masse", acv, "Tr8x2 ; 688 ; corde", "B005;B009;B024;B029;B030;B031", "FDM",
           "aucun reglage d'ecrou", "masse mobile a guider ; plaque aussi les paliers simples", "CANDIDATE", "test T2 ; repli de V2")
    jb = (0.01, 0.03, 0.05)
    e, k = vis(jb, 4, 9.5)
    ajoute("V5", "vis a billes 1204 ; ecrou simple non precharge", jb, e, k, "oui", "ecrou Ø22 ; bride 42 (H)", "supports", acv,
           "SFU1204 ; paliers BK/BF 10", "AUCUN", "supports FDM", "ne jamais devisser l'ecrou de la vis", "jeu ; reversible en Z ; encombrement ; bouts usines",
           "BLOCKED", "jeu axial d'une fiche reelle manquant ; candidate si <= 0,010 ou precharge")

    e, k = vis(nul, 4, 9.5)
    ajoute("V6", "vis a billes 1204 ; ecrou simple ; rappel constant du chariot 40 N (masse et corde)", nul, e, k,
           "non sous le rappel ; oui au-dela", "ecrou Ø22 ; bride 42 (H) ; masse 4 kg", "supports ; renvois ; bac a masse", acv,
           "SFU1204 ; paliers simples ; corde", "AUCUN", "supports FDM", "comme V5 plus V4",
           "reversible : le rappel deplace l'axe hors tension ; bouts usines ; masse mobile", "CANDIDATE", "meme hypothese et meme test T2 que V4")

    # courroies : comparees au point le plus defavorable (Bo, 80 mm)
    d = D_TANGENT["Bo"]
    jt = JEU_C

    def cour(R, r, c, n=1.0):
        a = [maintien_courroie(R, r, c, d, i, n) for i in range(3)]
        return [x[0] for x in a], [x[1] for x in a]
    r80, r16, m = G.rayon(80), G.rayon(16), montage_courroie("Bo")
    e, k = cour(26.0, 8.0, 70.0)
    ajoute("T0-L10", "boucle GT2 ; poulies 26/8 (81,7 et 25,1 dents) ; sans tendeur", jt, e, k, "oui", "poulie Ø52 x 10,5", "grande poulie", "sans objet",
           "GT2 6 mm", "B006;B018;B019;B072", "poulies FDM", "vis de moyeu sous la courroie", "non montable : dents non entieres", "ECARTEE", "geometrie.controle_courroie")
    e, k = cour(r80, r16, m["c"])
    ajoute("T1", "boucle GT2 80/16 ; moteur coulissant", jt, e, k, "oui ; sans effet si l'axe est bloque", "poulie Ø55 x 15", "grande poulie", "petite poulie : traction sur 16 dents",
           "GT2 240 / 260 / 200 / 180 ; 16 dents alesage 5", "B006;B007;B018;B019;B072", "poulie FDM ; joue rapportee",
           "lumieres de moteur et vis de poussee ; courroie sans rien deposer", "transmet la position mais ne la tient pas", "CANDIDATE",
           "geometrie resolue ; entrainement seul ; longueurs a verifier")
    ajoute("T2", "boucle GT2 80/16 ; galet excentrique sur le brin mou", jt, e, k, "comme T1", "comme T1 plus galet Ø22", "grande poulie ; excentrique",
           "petite poulie", "comme T1 plus 608", "B006;B007;B018;B019;B072", "FDM", "reglage a une vis ; moteur fixe",
           "brin mou change de cote avec le couple ; un roulement de plus", "CANDIDATE", "repli si la lumiere du moteur n'est pas logeable")
    R3 = 50.0
    assert m["c"] > R3+r16+4                                 # secteur dans la tranche de la courroie, devant le corps moteur
    e, k = cour(R3, r16, m["c"], 0.5)
    ajoute("T3", "secteur R50 imprime ; courroie GT2 ouverte bridee aux deux bouts", tuple(j/2 for j in jt), e, k, "oui, moitie de T1 a rayon egal", "secteur R50 sur 90 deg (Bp) ou 60 deg (Bo)",
           "secteur ; brides", "petite poulie", "GT2 ouverte 6 mm ; 16 dents", "B006;B019;B072", "FDM", "tension par la bride ; aucune longueur standard requise",
           "course limitee : pas pour C ; R50 contre chariot et table NOT RUN", "CANDIDATE", "ne depend d'aucune boucle standard")

    # maintien (Bo, 80 mm). erreur = jeu une fois maintenu ; l'ecart de position avant serrage est traite dans le README
    e, k = cour(26.0, 8.0, 70.0)
    ajoute("B0-L10", "moteur seul a travers la courroie", jt, e, k, "oui", "nul", "sans objet", "sans objet", "NEMA17", "B006;B014", "sans objet", "sans objet",
           "jeu de denture et raideur au bec", "ECARTEE", "jeu bas > 5 um et raideur < 1 N/um")
    Ru = rayon_utile("Bo")
    dq = f"disque R{Ru+RETRAIT_BORD:.0f} (Bo) R{rayon_utile('Bp')+RETRAIT_BORD:.0f} (Bp) x 8"
    kf = triplet(lambda i: au_bec(console(E_PLA[i], **BRIDE), Ru, d))
    ajoute("B1", "frein a disque ; pince a vis ou levier", None, None, kf, "INCONNU (decalage au serrage)", dq+" ; etrier 40 x 25", "disque ; etrier ; levier",
           "sans objet", "vis M5 ; garniture", "AUCUN", "FDM ; faces planes", "serrer a la main axe arrete",
           "angle quelconque mais position a re-mesurer apres serrage ; fluage du PLA", "BLOCKED", "decalage au serrage inconnu : T4")
    kg_ = triplet(lambda i: au_bec(k_goupille(E_PLA[i]), Ru, d))
    jc = (0.02, 0.05, 0.10)
    ajoute("B2", "secteur perce ; goupille cylindrique Ø6 ; angles fixes", jc, triplet(lambda i: jeux.angulaire(jc[i], Ru, d)), kg_, "oui",
           dq.replace("disque", "secteur"), "secteur", "goupille : cisaillement", "goupille Ø6 h6 ; douilles", "AUCUN", "percage apres collage des douilles", "goupille a la main", "jeu de la goupille", "ECARTEE", "erreur basse > 5 um")
    ajoute("B3", "secteur a logements coniques ; goupille conique poussee ; plus frein B1", None, None, triplet(lambda i: kg_[i]+kf[i]),
           "INCONNU (repetabilite d'indexage et decalage au serrage)", dq+" ; secteur commun", "secteur ; disque ; etrier", "cone et logement : matage", "goupille conique ou centreur a billes ; douilles ; vis M5", "AUCUN",
           "douilles collees en place sur gabarit angulaire", "goupille puis frein", "angles fixes seulement (0 ; 45 ; 90 ; +-30)", "BLOCKED", "repetabilite inconnue : T4 et T5")
    jw = (0.05, 0.10, 0.20)
    kw = triplet(lambda i: au_bec(console(E_PLA[i], 20, 20, 30), 25.0, d))
    ajoute("B4", "roue et vis sans fin module 1 ; R25", jw, triplet(lambda i: jeux.angulaire(jw[i], 25.0, d)), kw, "oui ; plaque si le balourd domine la coupe", "roue Ø52 ; vis Ø16 x 40",
           "roue (maquette)", "denture sous charge", "couple vis/roue module 1", "AUCUN", "roue FDM pour maquette", "entraxe reglable", "jeu de denture ; un reducteur de plus", "ECARTEE", "erreur basse > 5 um sans frein ; avec frein : domine par B1")
    return S


COLONNES = ("module,id,principe,jeu_total_mm_bas,jeu_total_mm_central,jeu_total_mm_haut,erreur_piece_um_bas,erreur_piece_um_central,"
            "erreur_piece_um_haut,part_variable,raideur_N_um_bas,raideur_N_um_central,raideur_N_um_haut,encombrement_mm,imprimable,"
            "non_imprimable_justifie,composants_standard,besoins_bom,cout_eur,statut_cout,fabrication,remontage,defaut_principal,statut,preuve").split(",")


def nombres(t, fmt):
    return [format(x, fmt) for x in t] if t else ["INCONNU"]*3


def texte_csv(S):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(COLONNES)
    for s in S:
        w.writerow(["guidages-transmissions", s["id"], s["principe"], *nombres(s["J"], ".3f"), *nombres(s["err"], ".1f"),
                    s["variable"], *nombres(s["k"], ".3g"), s["dims"], s["impr"], s["non_impr"],
                    s["comp"], s["bom"], "INCONNU", "INCONNU", s["fab"], s["rem"], s["defaut"], s["statut"], s["preuve"]])
    return f.getvalue()


def controle(S):
    """Coherence statut / chiffres : liste de defauts."""
    d = []
    for s in S:
        jeu_ok, k_ok = bool(s["err"]) and s["err"][1] <= SEUIL_JEU, s["k"][1] >= SEUIL_K
        entrainement = s["id"].startswith("T")                # une courroie n'est pas jugee sur le maintien
        if s["statut"] == "CANDIDATE" and not entrainement and not (jeu_ok and k_ok):
            d.append(f"{s['id']} candidate inconnue ou hors seuil")
        if s["statut"] == "ECARTEE" and jeu_ok and k_ok and s["id"] != "V3":
            d.append(f"{s['id']} ecartee sans critere chiffre")
        if s["statut"] == "ECARTEE" and not s["err"]:
            d.append(f"{s['id']} ecartee sur un inconnu")
        if s["statut"] not in ("CANDIDATE", "ECARTEE", "BLOCKED") or not s["preuve"]:
            d.append(f"{s['id']} statut ou preuve invalide")
        if any("," in str(v) and "\n" in str(v) for v in s.values()):
            d.append(f"{s['id']} champ illisible")
    return d


# ---------------------------------------------------------------- sorties ------------------------------------------
def tableaux(S):
    f = lambda t: " / ".join(f"{x:7.3g}" for x in t) if t is not None else "INCONNU"
    print("CALCUL SUR HYPOTHESES, AUCUNE MESURE. Demi-largeur um et N/um au point de coupe.\n")
    print("Solutions               jeu um (bas/central/haut)      raideur N/um            statut")
    for s in S:
        print(f"{s['id']:8}{f(s['err']):>32}{f(s['k']):>32}   {s['statut']}")
    print("\n(a) Effet de l'entraxe longitudinal, axe par axe : jeu pour J = 0,010 et raideur pour k = 40 N/um (pire direction)")
    for nom, a in AXES.items():
        for ls in sorted({40, a["ls"], 75, 90, 110, 140}):
            c = G.Chariot(ls, a["lt"], a["outil"], a["vis"])
            mini, r = G.longueur_rail(ls, 45.4, a["course"])
            print(f"  {nom} ls {ls:4} lt {a['lt']:4} : jeu s/t/n {f(c.jeu(0.01))} um ; raideur {f(c.raideur(40))} ; rail >= {mini:.0f} -> {r}"
                  f" ; un patin se souleve a {c.decollement(a['W'], a['g'], a['d']):.1f} N")
    for lt in (50, 70, 90, 110):
        a = AXES["X"]
        c = G.Chariot(60, lt, a["outil"], a["vis"])
        print(f"  X ls   60 lt {lt:4} : jeu s/t/n {f(c.jeu(0.01))} um ; raideur {f(c.raideur(40))}")
    e, k = machine(0.01, 40.0), machine(0.01, 40.0, LARGE)
    print(f"  X+Y+Z, L10     : jeu x/y/z {f(e[0])} ; raideur {f(e[1])}\n  X+Y+Z, elargis : jeu x/y/z {f(k[0])} ; raideur {f(k[1])}")
    print("  jeu maximal par patin pour 5 um au point de coupe : L10 %.4f mm ; elargis %.4f mm" % (0.05/e[0].max(), 0.05/k[0].max()))
    for t, ent in (("L10", None), ("elargis", LARGE)):
        print(f"  {t:8}: SI le jeu commun {H.JEU['patin']} subsiste : {f([machine(j, 40.0, ent)[0].max() for j in H.JEU['patin']])} um")
    y0, ls = 137.5, LARGE["Y"][0]
    for t, av in (("L10", 90.0), (f"G2, ls {ls}", y0-ls/2-22.5)):
        print(f"  Y {t:10}: avant du plateau y = {av:.1f}, table X jusqu'a y = 70 : jeu {av-10-70:.0f} mm a Y = -10 (poses L10), {av-25-70:.0f} mm a Y = -25 (interface H) ; collision 3D NOT RUN")
    r = machine(0.01, 40.0, LARGE, {"Y": (-(y0+(ls-48)/2), 0, 192)})
    print(f"  Y elargi vers l'arriere (patins avant L10 gardes) : jeu {f(r[0])} ; raideur {f(r[1])} ; centre de gravite {30.6+(ls-48)/2:.0f} mm derriere le centre, demi-entraxe {ls/2:.0f}")
    print(f"\n(b) 688 seul : jeu radial {H.JEU['roulement_radial']} -> jeu AXIAL {f([H.axial(H.PALIER_VIS, i) for i in range(3)])} mm")
    for h in (30, 20, 10):
        c = [console(E, 42, 20, h) for E in E_PLA]
        print(f"  support imprime 42 x 20, hauteur de vis {h} mm : {f(c)} N/um chacun ; chaine V2 centrale {serie(k_moteur_vis(2), E_ACIER*math.pi*5.5**2/800/1000, 20, 100, c[1], c[1]):.2f} N/um")
    print("  raideur ramenee du moteur :", ", ".join(f"pas {p} : {k_moteur_vis(p):.1f} N/um" for p in (2, 4, 8)))
    for nom, eff in {"ADMIS 5 N (ADR-002)": F, **{"sensib. "+n: e for n, e in SENSIBILITE.items()}}.items():
        print(f"  precharge requise, {eff:4.0f} N {nom:46}: X, Y {f([precharge_requise(eff, 4*x) for x in FROTT_PATIN])} N ;"
              f" Z effort montant tenu par le poids seul : {'oui' if tient(AXES['Z']['W'], eff, 4*FROTT_PATIN[1]) else 'NON'}")
    for nom, pas, dm in (("Tr8x2", 2, 7.0), ("Tr8x8", 8, 7.0)):
        t = [couple_vis(40, pas, dm, m)+max(0.0, couple_vis(40, pas, dm, m, monte=False)) for m in MU]
        z = [couple_vis(AXES["Z"]["W"], pas, dm, m, monte=False) for m in MU]
        print(f"  {nom} : couple ajoute par 40 N de precharge {f(t)} N.m ; couple pour DESCENDRE Z {f(z)} N.m (negatif : Z tombe hors tension)")
    print(f"  precharge installee {PRECHARGE:.0f} N (ecrou ET paire de paliers) : tient a 23 N {tient(PRECHARGE, 23, 4*FROTT_PATIN[2])} (besoin 31 N)")
    print("  Tr8 : seuil de frottement d'irreversibilite :", ", ".join(f"pas {p} : {seuil_irreversible(p, 7.0):.3f}" for p in (2, 8)), ": NON DEMONTREE")
    print("  retenue de Z sans aucun frottement :", " ; ".join(f"pas {p} : {couple_retenue(AXES['Z']['W'], p)*1000:.1f} N.mm" for p in (2, 4, 8)))
    print(f"  1204 (rendement 0,9) : le poids de Z entraine la vis avec {AXES['Z']['W']*0.004/(2*math.pi)*0.9:.4f} N.m : retenue exigee")
    kv = next(s for s in S if s["id"] == "V2")["k"]
    print(f"  inversion : frottement {f([4*x for x in FROTT_PATIN])} N sur chaine {f(kv)} N/um : demi-hysteresis {f([4*FROTT_PATIN[i]/kv[2-i] for i in range(3)])} um")
    print(f"  glissiere a lardon : frottement 4 x 20 N x mu + poids = {f([m*(80+31) for m in MU])} N ; hysteresis centrale {MU[1]*111/kv[1]:.1f} um")
    print("\n(c) Courroies (boucles et poulies : FORMATS SUPPOSES)")
    larg, xv = G.largeur_poulie()
    print(f"  poulie a vis de moyeu hors denture : largeur >= {larg:.1f} mm, vis M3 a {xv:.1f} mm de la joue libre (L10 : 10 a 13 mm)")
    for axe, ((R, r, c), _) in COURROIES.items():
        m = montage_courroie(axe)
        print(f"  {axe:7} L10 {2*R*math.pi/G.PAS:.2f}/{2*r*math.pi/G.PAS:.2f} dents -> {m['z1']}/{m['z2']} boucle {m['L']} : entraxe {m['c']:.3f} (L10 {c:.0f}) ;"
              f" {m['prise']:.1f} dents en prise ; effort {m['F']:.0f} N, tension >= {m['T0']:.0f} N ; tendeur -{m['retrait']:.1f} / +{m['avance']:.1f} mm")
        print("          autres :", " ; ".join(f"{a}/{b} L{L} c={x:.2f}" for _, a, b, L, x in G.choisir(*RECHERCHE[axe]) if (a, b, L) != (m["z1"], m["z2"], m["L"])))
        if axe in D_TANGENT:
            v = [maintien_courroie(G.rayon(m["z1"]), G.rayon(m["z2"]), m["c"], D_TANGENT[axe], i) for i in range(3)]
            print(f"          moteur seul au bec ({D_TANGENT[axe]:.0f} mm) : jeu {f([x[0] for x in v])} um ; raideur {f(tri(x[1] for x in v))} N/um")
    print("  boucles retenues :", ", ".join(f"{a} {q[1][2]}" for a, q in COURROIES.items()))
    print("\n(d) Maintien")
    for axe, g in INCLINES.items():
        Ru = rayon_utile(axe)
        print(f"  {axe} : rayon exterieur admissible {Ru+RETRAIT_BORD:.1f} mm (corps moteur, lumiere au retrait, garde 2) ; rayon utile {Ru:.1f}")
        grav, coupe = g["W"]*g["bras"], F*g["d"]/1000
        print(f"  {axe} : balourd {grav:.2f} N.m, coupe 5 N {coupe:.2f} N.m, moteur 80/16 {0.4*5:.1f} N.m ; serrage frein (marge et mu communs, hypotheses.py) :",
              " ; ".join(f"{e:.0f} N -> {effort_frein(moment_max(axe, e), Ru):.0f} N" for e in (F, *SENSIBILITE.values())))
        for id, R, kk in (("frein", Ru, [console(E, **BRIDE) for E in E_PLA]), ("goupille", Ru, [k_goupille(E) for E in E_PLA])):
            print(f"     {id} : raideur au bec {f([au_bec(x, R, g['d']) for x in kk])} N/um")
        print(f"     1 minute d'arc = {g['d']*math.radians(1/60)*1000:.1f} um ; angle pour 5 um : {math.degrees(0.005/g['d'])*60:.2f} min")


def chaine(S, guide, vis, maintien, tete, i):
    """Souplesse (um/N) des modules en serie, selon x, y, z machine, Bp = Bo = 0, au niveau i. Termes nommes.
    Bo (axe y, bec 80 mm dessous) et Bp (axe y, 30 mm) comptes en x seulement. EXCLUS : bati, plateaux, berceau, corps
    de tete, broches et paliers, paliers de Bp et Bo, mandrin, piece."""
    q = {s["id"]: s for s in S}
    t = {"guidages": 1/machine(0.0, (20.0, 40.0, 63.0)[i], LARGE if guide == "G2" else None)[1],
         "vis": np.array([1/q[vis]["k"][i]]*3)}
    if maintien == "B0-L10":
        b = [1/maintien_courroie(R, r, c, D_TANGENT[a], 2-i)[1] for a, ((R, r, c), _) in COURROIES.items() if a in INCLINES]
    else:
        b = [1/au_bec(console(E_PLA[i], **BRIDE), rayon_utile(a), D_TANGENT[a]) for a in INCLINES]
    t["maintien Bp + Bo"] = np.array([sum(b), 0.0, 0.0])
    t["porte-outil"] = np.array([1/porte_outil(tete)[i]]*3)
    return t


def tableau_chaine(S):
    f = lambda a: " / ".join(f"{x:6.3f}" for x in a)
    print("\n(e) Chaine en serie : souplesse um/N selon x / y / z (raideurs SI les precharges sont prouvees)")
    for nom, cas in (("L10 SANS blocage : G0, V0, moteur seul, TPO-0", ("G0-L10", "V0-L10", "B0-L10", "TPO-0")), ("G2, V2, frein B1, TPO-5", ("G2", "V2", "B1", "TPO-5")), ("G2, V2, frein B1, TPO-1", ("G2", "V2", "B1", "TPO-1"))):
        print(" ", nom)
        for i, n in enumerate(("bas", "central", "haut")):
            t = chaine(S, *cas, i)
            tot = sum(t.values())
            if n == "central":
                for k, x in t.items():
                    print(f"     {k:18} {f(x)}   part en x {100*x[0]/tot[0]:3.0f} %, y {100*x[1]/tot[1]:3.0f} %, z {100*x[2]/tot[2]:3.0f} %")
            print(f"     TOTAL {n:12} {f(tot)} um/N ; raideur {f(1/tot)} N/um ; fleche a 5 N {f(5*tot)} um")
    print(f"     fraise Ø6 non comptee : + {1/OUTIL_K:.2f} um/N en x et y")


def autotest(S):
    G.autotest()
    proche = lambda a, b, t=1e-6: abs(a-b) <= t*max(1, abs(b))
    I.controle()
    # les entraxes d'axes sont ceux des interfaces communes
    assert (2*I.v("guidages", "x_patins")[0], 2*I.v("guidages", "x_patins")[1]) == (AXES["X"]["ls"], AXES["X"]["lt"])
    assert (2*I.v("guidages", "y_patins")[1], 2*I.v("guidages", "y_patins")[0]) == (AXES["Y"]["ls"], AXES["Y"]["lt"])
    assert proche(AXES["X"]["outil"][2], I.v("porte_piece", "bp_z")+I.v("porte_piece", "face_finie_z")-I.v("guidages", "x_z"))
    # formules
    assert proche(k_moteur_vis(2), 197.392, 1e-4) and proche(k_moteur_vis(2)/k_moteur_vis(8), 16)
    assert proche(k_arbre(12, 200)*2, 48*210e3*1017.876/8e6/1000, 1e-4)
    assert H.PALIER_VIS == "r688" and 0.04 < H.axial("r688", 1) < 0.06     # tres superieur au jeu radial
    v0 = next(s for s in S if s["id"] == "V0-L10")["J"]
    assert all(proche(v0[i], H.JEU["ecrou_tr8"][i]+H.axial("r688", i)) for i in range(3))
    # au seuil de frottement, le couple pour descendre s'annule ; sans frottement il vaut W.pas/2pi
    assert abs(couple_vis(18, 2, 7, seuil_irreversible(2, 7), monte=False)) < 1e-9 and abs(seuil_irreversible(2, 7)-0.088) < 5e-4
    assert proche(-couple_vis(18, 2, 7, 0.0, monte=False), couple_retenue(18, 2))
    assert F == I.v("commun", "effort_N") == 5.0 and tient(PRECHARGE, 23, 4*FROTT_PATIN[2])
    assert not any(e <= F for e in SENSIBILITE.values()) and not effort_percage(3, 0.01)["admis"]
    # chaine : le total est moins raide que chacun de ses maillons
    t = chaine(S, "G2", "V2", "B1", "TPO-5", 1)
    assert all((sum(t.values()) >= x).all() for x in t.values()) and len(t) == 4
    assert couple_vis(18, 2, 7, 0.15, monte=False) > 0 > couple_vis(18, 2, 7, 0.05, monte=False) and 0 > couple_vis(18, 8, 7, 0.15, monte=False)
    # sans frottement le couple est celui du travail : P.pas/2pi
    assert proche(couple_vis(100, 2, 7, 0.0), 100*0.002/(2*math.pi))
    assert not tient(5, 5, 0) and tient(40, 23, 8) and not tient(40, 74, 4)
    e, k = maintien_courroie(20.0, 5.0, 60.0, 40.0)
    # a la main : 20.(20/5)^2 = 320 N.m/rad en serie avec 2.EA.R2/brin = 2e4/58,09.400 N.mm = 137,7 N.m/rad ; / d2
    assert proche(e, 100.0) and proche(k, serie(320, 137.71)/1600, 1e-3)
    # ADR-003 : moteur seul a travers 14/8 : 61 N.m/rad, soit 74 um a 30 mm sous 5 N
    assert abs(5/(KT_MOTEUR*(14/8)**2/30**2)-74) < 1
    # poulies retenues : coherentes avec leur propre controle, vis hors denture, course de tendeur
    larg, xv = G.largeur_poulie()
    for axe in COURROIES:
        m = montage_courroie(axe)
        assert G.controle_courroie(m["c"], m["z1"], m["z2"], m["L"], xv, 3.0, (m["retrait"], m["avance"]), (m["retrait"], m["avance"])) == [], axe
    # la reference L10 doit etre refusee pour ses dents non entieres
    for axe, ((R, r, c), _) in COURROIES.items():
        dents = (R*math.pi/1, r*math.pi/1)
        assert axe == "C" or any(abs(x-round(x)) > 0.1 for x in dents), axe
    # monotonie : entraxe plus grand = moins de jeu et plus de raideur
    a, b = machine(0.01, 40.0), machine(0.01, 40.0, LARGE)
    assert (b[0] < a[0]).all() and (b[1] > a[1]).all()
    # controle des statuts, puis defauts injectes
    assert controle(S) == [], controle(S)
    ref = {s["id"]: s for s in S}
    for id, mutation in (("V2", dict(err=(1, 30, 60))), ("V4", dict(k=(0.01, 0.1, 0.2))), ("B1", dict(statut="CANDIDATE")), ("G2", dict(statut="CANDIDATE")), ("B3", dict(statut="ECARTEE")), ("G4", dict(err=(0, 1, 2), k=(5, 6, 7))), ("V2", dict(preuve=""))):
        assert len(controle([dict(ref[id], **mutation)])) >= 1, id
    print("autotest modele : PASS (7 defauts de statut vus)")


def main():
    S = solutions()
    if "--csv" in sys.argv:
        (ICI/"solutions.csv").write_text(texte_csv(S), encoding="utf-8")
    tableaux(S)
    tableau_chaine(S)
    print()
    autotest(S)
    p = ICI/"solutions.csv"
    if not p.is_file() or p.read_text(encoding="utf-8") != texte_csv(S):
        print("ECHEC : solutions.csv ne correspond pas au modele (relancer avec --csv)")
        return 1
    lignes = list(csv.DictReader(p.open(encoding="utf-8")))
    vides = [(r["id"], c) for r in lignes for c in COLONNES if not r.get(c)]
    if vides or len(lignes) != len(S):
        print("ECHEC : champs vides", vides)
        return 1
    print("solutions.csv : conforme au modele, aucun champ vide")
    return 0


if __name__ == "__main__":
    sys.exit(main())
