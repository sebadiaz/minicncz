# SPDX-License-Identifier: GPL-3.0-only
"""Module A : décomposition de la souplesse, architectures, sensibilités, efforts 10 à 100 N, résonance.
Lit resultats/{structure_a,modes,equilibrage}.json et la r6.  python3 analyse.py -> resultats/analyse.json, RESULTATS.md"""
import json
import math
import subprocess
import sys
from pathlib import Path
import verif

ICI = Path(__file__).resolve().parent
R6 = ICI.parent/"cube-200-r6"
sys.path.insert(0, str(R6/"calc"))
import assemblage as AS   # noqa: E402

J = lambda n: json.loads((ICI/"resultats"/n).read_text())
P = json.loads((ICI/"params.json").read_text())
S, MO, EQ = J("structure_a.json"), J("modes.json"), J("equilibrage.json")
for nom, x in (("structure", S), ("modes", MO), ("equilibrage", EQ)):
    assert x.get("empreinte") == verif.empreinte(nom), nom+" : résultat périmé ou sans empreinte, relancer"
fine = S["mailles"][min(S["mailles"], key=int)]
K_BER1, K_BER2, K_SUP = fine["berceau_1_cote"], fine["berceau_2_cotes"], fine["support_stator"]
serie = lambda *k: 1/sum(1/v for v in k)
RED = P["reducteurs_kNm_par_rad"]
K_MOT = lambda nm, rapport: 50*nm*rapport**2/1000          # kN.m/rad : couple de maintien d'un pas à pas, 50 pôles
EFFORTS = (10, 20, 50, 100)


def cable():
    c = P["cable"]
    k = 2*c["brins_par_sens"]*c["EA_N_par_brin"]/c["longueur_libre_mm"]
    rapport = c["rayon_secteur_mm"]/c["rayon_tambour_mm"]
    return serie(k*c["rayon_secteur_mm"]**2/1e6, K_MOT(P["moteur_maintien_Nm"]["NEMA34"], rapport), K_BER1), rapport


def courroie():
    c = P["courroie"]
    etage = 2*c["EA_N"]/c["brin_mm"]*c["rayon_mm"]**2/1e6
    return serie(RED["taille_32_hypothese_r6"]*c["rapport"]**2, etage, K_SUP, K_BER1)


def entrainement(red, cotes, mot=True):
    """kN.m/rad : réducteur(s), support(s), moteur ramené, torsion du berceau."""
    k = serie(RED[red], K_SUP, K_MOT(P["moteur_maintien_Nm"]["NEMA23"], 100))
    return serie(cotes*k, K_BER1 if cotes == 1 else K_BER2)


ARCH = {
    "1 x taille 32 (r6)": dict(k=entrainement("taille_32_hypothese_r6", 1), cotes=1, cas="1 x taille 32, hypothèse r6 (33,5)", usd=316),
    "2 x taille 32": dict(k=entrainement("taille_32_hypothese_r6", 2), cotes=2, cas="2 x taille 32 (33,5)", usd=632),
    "1 x taille 40 (pessimiste)": dict(k=entrainement("taille_40_moitie_K1", 1), cotes=1, cas="1 x taille 40, moitié du K1 (65)", usd=None),
    "1 x taille 40 (fabricant)": dict(k=entrainement("taille_40_K1_fabricant_extrait", 1), cotes=1, cas="1 x taille 40, K1 fabricant (130)", usd=None),
    "2 x taille 40 (pessimiste)": dict(k=entrainement("taille_40_moitie_K1", 2), cotes=2, cas="2 x taille 40 (65)", usd=None),
    "2 x taille 40 (fabricant)": dict(k=entrainement("taille_40_K1_fabricant_extrait", 2), cotes=2, cas="2 x taille 40 (130)", usd=None),
    "câbles sur secteur R160, tambour Ø40, NEMA34": dict(k=cable()[0], cotes=0, cas=None, usd=None),
    "taille 32 + courroie 3:1": dict(k=courroie(), cotes=1, cas=None, usd=None, reduction_jeu=P["courroie"]["rapport"])}


def main():
    D = AS.charge()
    for c in (50, 100, 200):
        AS.CF[("r6", c)] = AS.configs("r6", c)
    garde = AS.REVS["r6"]["kd"]

    def avec(k, c, mode):
        AS.REVS["r6"]["kd"] = (k*1e6, garde[1])
        try:
            l = AS.lignes(D, "r6", c, mode)
            return l, AS.resume(l), AS.pesanteur(D, "r6", c)
        finally:
            AS.REVS["r6"]["kd"] = garde

    out = dict(statut="CALCUL et SIMULATION sur HYPOTHÈSES ; aucune mesure", structure_kNm_par_rad=fine, architectures={})
    for nom, a in ARCH.items():
        res = dict(K_kNm_par_rad=round(a["k"], 1), prix_reducteurs_USD_extrait=a["usd"], bruts={})
        if a["cas"]:
            m = MO["brut_200"][a["cas"]]
            res["mode_brut_200_Hz"] = min(v["mode_Hz"] for v in m.values())
        for c in (50, 100, 200):
            b = {}
            for mode, court in (("continu", "5 axes"), ("indexe", "3+2")):
                l, r, pes = avec(a["k"], c, mode)
                pire = max(l, key=lambda x: AS.norme(x["T"]))
                rA = max(x["brasA_m"] for x in l)*1000                      # même bras pour toutes les architectures
                perdu = rA*math.radians(P["mouvement_perdu_arcmin"][1]/60)*1000/a.get("reduction_jeu", 1) if a["cotes"] == 1 else 0.0
                b[court] = dict(um_par_N=r["um_par_N_pire"], flexion_um={F: round(r["um_par_N_pire"]*F) for F in EFFORTS},
                                mouvement_perdu_A_um=round(perdu), pesanteur_um=pes["total_um"], bras_A_mm=round(rA))
            f1 = math.sqrt(a["k"]*1000/D_I[str(c)])/(2*math.pi)
            b["frequence_A_seule_Hz"] = round(f1, 1)
            res["bruts"][str(c)] = b
        out["architectures"][nom] = res
    # décomposition à la pire pose, brut 200, 50 N, 5 axes, un seul réducteur
    l, _, _ = avec(ARCH["1 x taille 32 (r6)"]["k"], 200, "continu")
    pire = max(l, key=lambda x: AS.norme(x["T"]))
    r = pire["brasA_m"]                                           # m
    um = lambda k: 50*r*r/(k*1000)*1e6
    ef = json.loads((R6/"resultats/efforts.json").read_text())
    joints = sum(a["efforts"]["50"]["rotation_um_au_coin"] for a in ef["assemblages"]
                 if a["nom"].startswith(("pont + ailes", "joue", "stator A", "palier / semelle / banc (droite)")))
    res_Nm = EQ["solutions"]["200"]["verin_r6"]["residuel_Nm"]
    theta = lambda am: r*math.radians(am/60)*1e6
    out["decomposition_200_50N_um"] = {
        "basculement du roulement de sortie (éléments finis, au coin)": round(50*(MO["roulements_A_rigide_x100"]["nominal"]["um_par_N"]-MO["roulements_A_rigide_x100"]["basculement_sortie_reducteur"]["um_par_N"]), 1),
        "torsion du réducteur": round(um(RED["taille_32_hypothese_r6"]), 1),
        "torsion du berceau (éléments finis)": round(um(K_BER1), 1), "support du stator (éléments finis)": round(um(K_SUP), 1),
        "moteur maintenu, ramené par le réducteur": round(um(K_MOT(P["moteur_maintien_Nm"]["NEMA23"], 100)), 1),
        "joints vissés du chemin de A (calcul r6)": round(joints, 1),
        "mouvement perdu 1 arcmin (effort alterné)": round(theta(P["mouvement_perdu_arcmin"][1])),
        "pesanteur : torsion sous le couple restant": round(res_Nm/(ARCH["1 x taille 32 (r6)"]["k"]*1000)*r*1e6, 1),
        }
    out["effort_rattrapage_N"] = round(res_Nm/r)
    out["sensibilite_200"] = {}
    for fac in (.5, 1, 2):
        k = serie(serie(RED["taille_32_hypothese_r6"]*fac, K_SUP, K_MOT(P["moteur_maintien_Nm"]["NEMA23"], 100)), K_BER1)
        _, x, p = avec(k, 200, "continu")
        out["sensibilite_200"]["réducteur x%s" % fac] = dict(um_par_N=x["um_par_N_pire"], pesanteur_um=p["total_um"],
                                                           frequence_A_Hz=round(math.sqrt(k*1000/D_I["200"])/(2*math.pi), 1))
    out["bras_decomposition_mm"] = round(r*1000)
    out["sensibilite_mouvement_perdu_um"] = {str(v): round(theta(v)) for v in P["mouvement_perdu_arcmin"]}
    out["cable_rapport"] = cable()[1]
    out["empreintes_entrees"] = {n: verif.empreinte(n) for n in verif.SOURCES}
    (ICI/"resultats/analyse.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
    rapport(out)


def rapport(o):
    t = lambda tetes, lignes: "| "+" | ".join(tetes)+" |\n|"+"---|"*len(tetes)+"\n"+"".join("| "+" | ".join(str(v) for v in l)+" |\n" for l in lignes)
    md = ["# Module A : résultats (générés par `python3 analyse.py`, ne pas éditer)", "",
          "Calculs et simulations sur **hypothèses** de raideur, masses supposées, contacts collés. **Aucune mesure.**", "",
          "## Décomposition à la pire pose (brut 200, 50 N, 5 axes, un réducteur taille 32)", "",
          t(["Source", "µm"], [[k, v] for k, v in o["decomposition_200_50N_um"].items()]),
          "Bras : %s mm. Sous environ %s N d'effort, la pesanteur non équilibrée maintient le jeu d'un seul côté. Les torsions s'ajoutent en série (pas d'autre interaction étudiée)." % (o["bras_decomposition_mm"], o["effort_rattrapage_N"]), "",
          "## Architectures, brut de 200", "",
          t(["Architecture", "K, kN·m/rad", "1ᵉʳ mode côté pièce, Hz (éléments finis)", "5 axes µm/N", "3+2 µm/N", "jeu A µm", "pesanteur µm", "50 N 5 axes µm"],
            [[n, a["K_kNm_par_rad"], a.get("mode_brut_200_Hz", "non calculé"), round(b["5 axes"]["um_par_N"], 2), round(b["3+2"]["um_par_N"], 2), b["5 axes"]["mouvement_perdu_A_um"],
              round(b["5 axes"]["pesanteur_um"]), b["5 axes"]["flexion_um"][50]] for n, a in o["architectures"].items() for b in [a["bruts"]["200"]]]),
          "**Les colonnes µm/N, µm et pesanteur reposent sur la structure r6, palier gauche soudé** (optimiste : 0,48 au lieu de 0,53 µm/N au point testé, torsion du berceau en partie comptée deux fois). Seuls les modes et le tableau d’éléments finis plus bas sont corrigés.", "",
          "Deux réducteurs : jeu supposé **nul** s'ils sont préchargés l'un contre l'autre (non démontré).", "",
          "## Efforts, flexion en µm (5 axes / 3+2)", ""]
    for nom in ("1 x taille 32 (r6)", "2 x taille 32", "1 x taille 40 (fabricant)", "2 x taille 40 (fabricant)"):
        a = o["architectures"][nom]
        md += ["**"+nom+"**", "", t(["Brut"]+["%d N" % F for F in EFFORTS]+["fréquence de A seule, Hz"],
                                     [[c]+["%s / %s" % (b["5 axes"]["flexion_um"][F], b["3+2"]["flexion_um"][F]) for F in EFFORTS]+[b["frequence_A_seule_Hz"]]
                                      for c, b in a["bruts"].items()])]
    md += ["## Sensibilité (brut 200)", "", t(["Cas", "5 axes µm/N", "pesanteur µm", "fréquence de A seule, Hz"],
                                               [[k, round(v["um_par_N"], 2), round(v["pesanteur_um"]), v["frequence_A_Hz"]] for k, v in o["sensibilite_200"].items()]),
           "Mouvement perdu au bras de la décomposition : "+", ".join("%s′ → %s µm" % (k, v) for k, v in o["sensibilite_mouvement_perdu_um"].items())+".", "",
           "## Éléments finis : structure et vérifications", "",
           "Raideurs en torsion (kN·m/rad), maille fine : berceau tenu d'un côté %s, des deux côtés %s, support de stator %s." % (K_BER1, K_BER2, K_SUP), "",
           t(["Cas (A = 0)", "1ᵉʳ mode Hz", "µm/N au coin"],
             [[n, v["0"]["mode_Hz"], v["0"]["um_par_N"]] for n, v in MO["brut_200"].items()]
             + [["défaut r6 (palier plein) : "+n, v["mode_Hz"], v["um_par_N"]] for n, v in MO["avec_le_defaut_r6"].items()]
             + [["maille 16 : "+n, v["mode_Hz"], v["um_par_N"]] for n, v in MO["maillage_16"].items()]
             + [["A rigide, raideur ×100 : "+n, v["mode_Hz"], v["um_par_N"]] for n, v in MO["roulements_A_rigide_x100"].items()])]
    e = EQ
    md += ["## Équilibrage passif, couple restant (N·m)", "",
           t(["Brut", "aucun", "vérin r6", "ressort de longueur nulle (ancrage mm)", "contrepoids à 100 mm (kg)"],
             [[c, round(v["aucun_Nm"], 1), "%.1f (%s N)" % (v["verin_r6"]["residuel_Nm"], v["verin_r6"]["force_N"]),
               "%.1f (%s)" % (v["ressort_longueur_nulle"]["residuel_Nm"], "décroché" if v["ressort_longueur_nulle"]["decroche"] else round(v["ressort_longueur_nulle"]["ancrage_mm"])),
               round(v["contrepoids"]["masse_kg"], 1)] for c, v in e["solutions"].items()]),
           "Brut de 200 de masse réduite, réglage inchangé : "+", ".join("%s %% → %.1f N·m" % (round(float(k)*100), v) for k, v in e["solutions"]["200"]["sensibilite_masse_brut"].items())+".", "",
           "## Pannes : couple à retenir", "", t(["Situation", "N·m"], [[k, round(v, 1)] for k, v in e["pannes"].items()]),
           "Chute libre sans retenue, brut 200 : %.0f J à la butée, %.0f rad/s. Pion dans des trous tous les 15° : choc d'environ %.0f N·m (écarté)."
           % (e["retenue_A"]["chute_libre_115deg"]["energie_J"], e["retenue_A"]["chute_libre_115deg"]["vitesse_rad_s"],
              e["retenue_A"]["pion_a_trous_tous_les_15_deg"]["couple_de_choc_pour_30_kNm_rad_Nm"]), ""]
    (ICI/"RESULTATS.md").write_text("\n".join(md))


D_I = json.loads((R6/"resultats/structure.json").read_text())["inertie_A_kg_m2"]
if __name__ == "__main__":
    main()
    print((ICI/"RESULTATS.md").read_text())
