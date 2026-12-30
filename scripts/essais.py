#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Essais a trois niveaux avec cache. Usage : essais.py rapide|integration|global [module] [--forcer].
N'ecrit que dans .essais/ (jamais dans les etudes figees). Code non nul si un essai echoue ou est bloque."""
import ast, hashlib, json, os, platform, subprocess, sys
from importlib import metadata
from pathlib import Path
sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parents[1]
CACHE = RACINE/".essais"
L10 = "studies/L10-tour-fraiseuse"
CAO = ["cad/compacte/*.py", "cad/grande/*.py", "cad/l10/*.py", "studies/L8-compacte/*.py", "studies/L9-grande/*.py"]
MODELE = CAO + [f"{L10}/*.py"]
MODULES = ("bati-guidages", "porte-piece", "tete", "transmissions", "commande", "metrologie", "securite")


BUDGET = ["studies/budget-cotes/*", "bom/besoins.csv", "studies/modules/tete-porte-outil/solutions.csv", "studies/conventions/*.py", "studies/modules/metrologie/*",
          "studies/modules/FORMAT.md", "cad/modules/interfaces.py", "studies/comparaison-architectures/modele.py",
          "studies/comparaison-equitable/modele.py", "studies/modules/guidages-transmissions/modele.py"]


def l10(nom, script, *args, modules=(), **env):
    return dict(nom=nom, cmd=[f"{L10}/{script}", *args], env=env, entrees=MODELE, modules=modules)


def rapide(module, entrees=CAO):
    return dict(nom=module, cmd=["scripts/essais_rapides.py", module], env={},
                entrees=entrees + ["scripts/essais_rapides.py", f"{L10}/*.py"], modules=(module,))


TOUS_MECA = ("bati-guidages", "porte-piece", "tete", "transmissions")
INTEGRATION = [l10("montage_mutations", "test_montage_mutations.py", modules=("porte-piece", "tete"))] + \
    [l10(f"montage_{m}", "montage_l10.py", m, modules=TOUS_MECA) for m in ("fraisage", "tournage", "alesage")]
CONTROLES = [l10("mutations", "test_mutations.py", modules=("commande",))] + \
    [l10(f"controle_{m}", "controle.py", m, modules=TOUS_MECA) for m in ("tournage", "alesage", "fraisage")] + \
    [l10(f"controle_{m}_T1", "controle.py", m, modules=TOUS_MECA, L10_PIECE="T1")
     for m in ("tournage", "alesage", "fraisage")] + \
    [l10(f"controle_{m}_D63", "controle.py", m, modules=TOUS_MECA, L10_MANDRIN="63")
     for m in ("tournage", "alesage", "fraisage")]
NIVEAUX = dict(
    rapide=[rapide(m) for m in ("bati-guidages", "porte-piece", "tete", "transmissions", "securite")]
    + [dict(nom="interfaces", cmd=["scripts/essais_rapides.py", "interfaces"], env={},
            entrees=CAO + ["scripts/essais_rapides.py", "cad/modules/*.py"], modules=("porte-piece", "tete")),
       l10("commande", "cinematique.py", modules=("commande",)),
       dict(nom="metrologie", cmd=["studies/budget-cotes/budget.py", "--strict"], env={},
            entrees=BUDGET, modules=("metrologie",)),
       dict(nom="budget_autotest", cmd=["studies/budget-cotes/budget.py", "--autotest"], env={},
            entrees=BUDGET, modules=("metrologie",)),
       dict(nom="conventions", cmd=["studies/conventions/jeux.py"], env={},
            entrees=["studies/conventions/*.py"], modules=MODULES),
       dict(nom="courroies", cmd=["studies/modules/guidages-transmissions/geometrie.py"], env={},
            entrees=["studies/modules/guidages-transmissions/*.py", "studies/conventions/*.py"], modules=("transmissions",)),
       dict(nom="import_fiches", cmd=["bom/importer_fiches.py", "--autotest"], env={},
            entrees=["bom/*.py", "bom/*.csv"], modules=("securite",)),
       dict(nom="fiches_essais", cmd=["studies/essais-non-motorises/analyse.py", "--autotest"], env={},
            entrees=["studies/essais-non-motorises/*.py", "studies/essais-non-motorises/fiches/*"], modules=("metrologie",)),
       dict(nom="familles_achat", cmd=["bom/familles.py"], env={},
            entrees=["bom/familles.py", "bom/amazon-a-verifier.csv"], modules=("transmissions",)),
       dict(nom="matrice_modules", cmd=["scripts/check_modules.py"], env={},
            entrees=["scripts/check_modules.py", "studies/modules/*.md", "studies/modules/*/solutions.csv"], modules=MODULES),
       *[dict(nom=f"etude_{d}", cmd=[f"studies/modules/{d}/modele.py"], env={},
              entrees=[f"studies/modules/{d}/*", "studies/modules/tete-porte-outil/percage.py",
                       "studies/modules/tete-porte-outil/solutions.csv", "studies/conventions/*.py", "cad/modules/interfaces.py"],
              modules=(m,)) for d, m in (("porte-piece", "porte-piece"), ("tete-porte-outil", "tete"),
                                         ("guidages-transmissions", "bati-guidages"))],
       dict(nom="comparaison", cmd=["studies/comparaison-equitable/modele.py", "--controles"], env={},
            entrees=["studies/comparaison-equitable/*.py", "studies/comparaison-architectures/modele.py",
                     "studies/conventions/*.py", "cad/modules/interfaces.py"], modules=("bati-guidages",)),
       dict(nom="harnais", cmd=["scripts/test_essais.py"], env={}, entrees=["scripts/*.py"], modules=MODULES)],
    integration=INTEGRATION,
    **{"global": INTEGRATION + CONTROLES + [l10("cinematique", "cinematique.py", modules=("commande",)),
                                            l10("raideur", "raideur_l10.py", modules=("metrologie",))]})


def versions_outils():
    """Versions qui peuvent changer un resultat sans qu'aucune source ne change."""
    v = dict(python=platform.python_version())
    for paquet in ("numpy", "scipy", "gmsh", "manifold3d", "trimesh", "python-fcl"):
        try:
            v[paquet] = metadata.version(paquet)
        except metadata.PackageNotFoundError:
            v[paquet] = ""
    try:
        v["ccx"] = subprocess.run(["ccx", "-v"], capture_output=True, text=True).stdout.strip()
    except OSError:
        v["ccx"] = ""
    return v


def empreinte(essai, racine=RACINE, versions=None):
    """Code Python compare par son arbre syntaxique (commentaires et mise en forme ignores), plus les versions."""
    versions = versions_outils() if versions is None else versions
    h = hashlib.sha256(json.dumps([essai["cmd"], essai["env"], versions], sort_keys=True).encode())
    for motif in essai["entrees"]:
        fichiers = sorted(racine.glob(motif))
        if not fichiers:
            sys.exit(f"entree introuvable : {motif}")
        for p in fichiers:
            h.update(str(p.relative_to(racine)).encode())
            h.update(ast.dump(ast.parse(p.read_text())).encode() if p.suffix == ".py" else p.read_bytes())
    return h.hexdigest()


def main(argv):
    forcer = "--forcer" in argv
    argv = [a for a in argv if a != "--forcer"]
    if not argv or argv[0] not in NIVEAUX or (len(argv) > 1 and argv[1] not in MODULES):
        print(__doc__, "modules :", ", ".join(MODULES))
        return 2
    essais = [e for e in NIVEAUX[argv[0]] if len(argv) == 1 or argv[1] in e["modules"]]
    if not essais:
        print("BLOCKED aucun essai pour cette selection : rien n'est verifie")
        return 3
    CACHE.mkdir(exist_ok=True)
    f = CACHE/"cache.json"
    cache = json.loads(f.read_text()) if f.exists() else {}
    mauvais = 0
    for e in essais:
        cle, nom = empreinte(e), f"{argv[0]}:{e['nom']}"
        if not forcer and cache.get(nom, {}).get("cle") == cle:
            statut, origine = cache[nom]["statut"], "cache"
        else:
            r = subprocess.run([sys.executable, "-u", *e["cmd"]], cwd=RACINE, env={**os.environ, **e["env"]},
                               capture_output=True, text=True)
            (CACHE/f"{e['nom']}.txt").write_text(r.stdout + r.stderr)
            statut = {0: "PASS", 3: "BLOCKED"}.get(r.returncode, "FAIL")
            origine = "calcule"
            cache[nom] = dict(cle=cle, statut=statut)
            f.write_text(json.dumps(cache, indent=1))
        mauvais += statut != "PASS"
        print(f"{statut:8s}{e['nom']:28s}({origine} ; .essais/{e['nom']}.txt)", flush=True)
    return 1 if mauvais else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
