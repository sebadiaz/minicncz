#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Essais a trois niveaux avec cache. Usage : essais.py rapide|integration|global [module] [--forcer].
N'ecrit que dans .essais/ (jamais dans les etudes figees). Code non nul si un essai echoue ou est bloque."""
import ast, hashlib, json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parents[1]
CACHE = RACINE/".essais"
L10 = "studies/L10-tour-fraiseuse"
CAO = ["cad/compacte/*.py", "cad/grande/*.py", "cad/l10/*.py"]
MODELE = CAO + ["studies/L8-compacte/*.py", "studies/L9-grande/*.py", f"{L10}/*.py"]
MODULES = ("bati-guidages", "porte-piece", "tete", "transmissions", "commande", "metrologie", "securite")


def l10(nom, script, *args, modules=(), **env):
    return dict(nom=nom, cmd=[f"{L10}/{script}", *args], env=env, entrees=MODELE, modules=modules)


def rapide(module, entrees=CAO):
    return dict(nom=module, cmd=["scripts/essais_rapides.py", module], env={},
                entrees=entrees + ["scripts/essais_rapides.py"], modules=(module,))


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
    rapide=[rapide(m) for m in MODULES if m not in ("commande", "metrologie")]
    + [l10("commande", "cinematique.py", modules=("commande",)),
       rapide("metrologie", [f"{L10}/sortie_raideur.txt"])],
    integration=INTEGRATION,
    **{"global": INTEGRATION + CONTROLES + [l10("cinematique", "cinematique.py", modules=("commande",)),
                                            l10("raideur", "raideur_l10.py", modules=("metrologie",))]})


def empreinte(essai):
    """Code Python compare par son arbre syntaxique (commentaires et mise en forme ignores)."""
    h = hashlib.sha256(json.dumps([essai["cmd"], essai["env"]]).encode())
    for motif in essai["entrees"]:
        for p in sorted(RACINE.glob(motif)):
            h.update(str(p.relative_to(RACINE)).encode())
            h.update(ast.dump(ast.parse(p.read_text())).encode() if p.suffix == ".py" else p.read_bytes())
    return h.hexdigest()


def main(argv):
    forcer = "--forcer" in argv
    argv = [a for a in argv if a != "--forcer"]
    if not argv or argv[0] not in NIVEAUX or (len(argv) > 1 and argv[1] not in MODULES):
        print(__doc__, "modules :", ", ".join(MODULES))
        return 2
    essais = [e for e in NIVEAUX[argv[0]] if len(argv) == 1 or argv[1] in e["modules"]]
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
