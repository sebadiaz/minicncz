#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Importe des fiches Amazon relevees A LA MAIN par le mainteneur. N'ouvre jamais aucune URL.

  --modele                       regenere fiches-amazon-modele.csv depuis amazon-a-verifier.csv
  --importer FICHES --importateur NOM
  --valider ID --verificateur NOM --relu "prix_ttc_eur=.. | vendeur=.. | expediteur=.. | alesage_mm=.."
  --autotest                     fausses fiches, dans un dossier temporaire uniquement

Copier le modele sous un autre nom, le remplir, puis l'importer. L'import donne au mieux le statut
A_VERIFIER_PAR_UN_SECOND_AGENT. La validation compare la RELECTURE du verificateur (faite sur la preuve) au releve, puis
aux cotes exigees ; elle ne prouve ni la compatibilite CAO, ni la qualite physique, et n'autorise aucun achat.
Le nom du verificateur est declaratif : le script ne peut pas prouver que ce sont deux personnes ou agents distincts.
Codes : 0 = tout accepte ; 1 = au moins un refus ; 2 = usage ou fichier incorrect."""
import argparse, csv, datetime, hashlib, io, math, re, sys, tempfile, unicodedata
from pathlib import Path
from urllib.parse import urlsplit

BOM = Path(__file__).resolve().parent
ATTENTE, VALIDEE, REJETEE = "A_VERIFIER_PAR_UN_SECOND_AGENT", "RELEVE_VALIDE_PAR_SECOND_AGENT", "REJETEE"
MODELE = ["id_article", "id_besoin", "fonction", "url", "titre_exact", "marque", "reference_fabricant", "vendeur",
          "expediteur", "prix_ttc_eur", "conditionnement", "disponibilite", "date_releve", "cotes_relevees",
          "preuve_fichier", "preuve_texte", "remarques"]
PREREMPLIES = {"id_article", "id_besoin", "fonction", "cotes_relevees"}
SORTIE = ["id_fiche", "statut", "importateur", "date_import", "verificateur", "date_validation", "constat",
          "cotes_exigees", "vendeur_tiers", "avertissements", "empreinte"] + MODELE
PREUVES = "preuves-amazon"
TEXTE_MIN = 60
FAUX = re.compile(r"\b(demo|demonstration|exemple|fictif|fictive|factice|lorem|a remplir)\b")


def plat(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().casefold()


def nombre(s):
    """Nombre fini, virgule ou point ; None sinon. Pas d'unite, pas de separateur de milliers."""
    s = (s or "").strip().replace(",", ".")
    if not re.fullmatch(r"[+-]?\d+(\.\d+)?", s):
        return None
    return float(s) if math.isfinite(float(s)) else None


def lire(chemin):
    """CSV en UTF-8 (BOM admis), separateur virgule ou point-virgule (export de tableur)."""
    texte = Path(chemin).read_text(encoding="utf-8-sig")
    entete = texte.split("\n", 1)[0]
    lecteur = csv.DictReader(io.StringIO(texte, newline=""), delimiter=";" if entete.count(";") > entete.count(",") else ",")
    lignes = list(lecteur)
    return lecteur.fieldnames or [], [{k: (v or "").strip() for k, v in l.items() if k is not None} for l in lignes]


def ecrire(chemin, colonnes, lignes):
    with Path(chemin).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, colonnes, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)


def exigences(s):
    """'a_mm=5/8 | b_mm>=3 | c:relever' -> [(nom, operateur, valeur)] ; ValueError si illisible."""
    res = []
    for bout in s.split("|"):
        m = re.fullmatch(r"\s*(\w+)\s*(?:(:)\s*relever|(<=|>=|=)\s*(\S.*?))\s*", bout)
        if not m:
            raise ValueError(f"exigence illisible : {bout!r}")
        if m[3] in ("<=", ">=") and nombre(m[4]) is None:
            raise ValueError(f"seuil non numerique : {bout!r}")
        res.append((m[1], m[2] or m[3], m[4] or ""))
    return res


def numerique(nom, op, valeur):
    return op in ("<=", ">=") or (op == "=" and all(nombre(v) is not None for v in valeur.split("/"))) or (
        op == ":" and re.search(r"_(mm|mm2|kg|V|A|W|Ncm|N|um|deg|arcmin|C|ml|m|tr_min)$", nom) is not None)


def paires(s):
    """'nom=valeur | nom=valeur' -> dict ; une valeur vide est omise, un nom repete est une erreur."""
    d = {}
    for bout in filter(str.strip, s.split("|")):
        nom, egal, val = bout.partition("=")
        nom, val = nom.strip(), val.strip()
        if not egal or not re.fullmatch(r"\w+", nom):
            raise ValueError(f"cote illisible : {bout.strip()!r}")
        if nom in d:
            raise ValueError(f"cote en double : {nom}")
        d[nom] = val
    return {k: v for k, v in d.items() if v}


def manque(v):
    return plat(v) in ("", "inconnu", "inconnue", "?", "-", "na", "n/a", "non indique", "absent")


def asin(url):
    try:
        u = urlsplit(url)
        port = u.port
    except ValueError:
        return None
    if u.scheme != "https" or u.hostname not in ("www.amazon.fr", "amazon.fr") or port or u.username is not None:
        return None
    m = re.match(r"^/(?:[^/]+/)?(?:dp|gp/product)/([A-Z0-9]{10})(?:/|$)", u.path)
    return m[1] if m else None


def amazon(nom):
    return re.fullmatch(r"amazon(\.fr)?( eu( s\.?\s?a\.?\s?r\.?\s?l\.?)?)?", plat(nom)) is not None


def date(s):
    for f in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def conforme(op, exige, lu):
    if op == ":":
        return True
    if op == "=":
        return any(nombre(e) == nombre(lu) if nombre(e) is not None else plat(e) == plat(lu) for e in exige.split("/"))
    return nombre(lu) <= nombre(exige) if op == "<=" else nombre(lu) >= nombre(exige)


def controler(l, besoins, articles, base):
    """Liste des motifs de refus ; vide = importable."""
    r = []
    art = articles.get(l["id_article"])
    ids = l["id_besoin"].split()
    if not ids or any(i not in besoins for i in ids):
        r.append("besoin inconnu")
    if art is None:
        r.append("article inconnu")
    elif art["id_besoin"].split() != ids:
        r.append("besoin different de celui de l'article")
    a = asin(l["url"])
    if not a:
        r.append("URL qui n'est pas une page produit amazon.fr")
    elif len(set(a)) <= 2:
        r.append("ASIN factice")
    if not l["titre_exact"]:
        r.append("titre absent")
    if any(FAUX.search(plat(l[c])) for c in ("titre_exact", "marque", "vendeur", "preuve_texte", "remarques")):
        r.append("ligne de demonstration")
    if manque(l["vendeur"]):
        r.append("vendeur absent")
    if manque(l["expediteur"]):
        r.append("expediteur absent")
    elif not amazon(l["expediteur"]):
        r.append("non expedie par Amazon")
    p = nombre(l["prix_ttc_eur"])
    if p is None or p <= 0:
        r.append("prix non numerique ou nul")
    d = date(l["date_releve"])
    if d is None:
        r.append("date absente ou illisible")
    elif d > datetime.date.today():
        r.append("date future")
    if l["preuve_fichier"]:
        try:
            preuve(base, l["preuve_fichier"])
        except (OSError, ValueError) as e:
            r.append(f"preuve inutilisable : {e}")
    elif len(l["preuve_texte"]) < TEXTE_MIN:
        r.append(f"sans preuve (fichier de capture, ou texte copie d'au moins {TEXTE_MIN} caracteres)")
    if art is not None:
        try:
            lues = paires(l["cotes_relevees"])
        except ValueError as e:
            return r + [str(e)]
        for nom, op, val in exigences(art["cotes_exigees"]):
            if manque(lues.get(nom)):
                r.append(f"cote exigee manquante : {nom}")
            elif numerique(nom, op, val) and nombre(lues[nom]) is None:
                r.append(f"cote non numerique : {nom}")
    return r


def preuve(base, nom):
    """Octets de la capture ; elle doit se trouver dans bom/preuves-amazon/."""
    dossier = (Path(base)/PREUVES).resolve()
    f = (dossier/nom).resolve()
    if dossier not in f.parents or not f.is_file():
        raise ValueError(f"{nom} absent de {PREUVES}/")
    octets = f.read_bytes()
    if not octets:
        raise ValueError(f"{nom} vide")
    return octets


def empreinte(l, base, exig):
    h = hashlib.sha256("\x1f".join([exig] + [l[c] for c in MODELE]).encode())
    if l["preuve_fichier"]:
        h.update(preuve(base, l["preuve_fichier"]))
    return h.hexdigest()


def contexte(base):
    base = Path(base)
    besoins = {b["id"] for b in lire(base/"besoins.csv")[1]}
    articles = {a["id_article"]: a for a in lire(base/"amazon-a-verifier.csv")[1]}
    for a in articles.values():
        exigences(a["cotes_exigees"])
    return besoins, articles


def lignes_modele(articles):
    return [dict(id_article=a["id_article"], id_besoin=a["id_besoin"], fonction=a["fonction"],
                 cotes_relevees=" | ".join(f"{n}=" for n in dict.fromkeys(e[0] for e in exigences(a["cotes_exigees"])))) for a in articles.values()]


def importer(base, source, importateur):
    """(acceptees, refusees[(numero, article, motifs)], non remplies). Ajoute aux fiches deja importees."""
    base = Path(base)
    if not plat(importateur):
        raise ValueError("importateur absent")
    besoins, articles = contexte(base)
    entete, lignes = lire(source)
    absentes = [c for c in MODELE if c not in entete]
    if absentes:
        raise ValueError(f"colonnes absentes : {absentes}")
    cible = base/"fiches-amazon-importees.csv"
    fiches = {f["id_fiche"]: f for f in lire(cible)[1]} if cible.exists() else {}
    ok, refus, vides, vues = [], [], 0, set()
    for n, l in enumerate(lignes, 2):
        l = {c: l.get(c, "") for c in MODELE}
        try:
            cotes = paires(l["cotes_relevees"])
        except ValueError:
            cotes = True
        if not cotes and not any(l[c] for c in MODELE if c not in PREREMPLIES):
            vides += 1
            continue
        motifs = controler(l, besoins, articles, base)
        ident = f"{l['id_article']}-{asin(l['url'])}"
        if not motifs and ident in vues:
            motifs = ["fiche en double"]
        if motifs:
            refus.append((n, l["id_article"], motifs))
            continue
        vues.add(ident)
        exig = articles[l["id_article"]]["cotes_exigees"]
        e = empreinte(l, base, exig)
        ok.append(ident)
        if ident in fiches and fiches[ident]["empreinte"] == e:
            continue            # inchangee : conserver importateur, verificateur et statut
        avert = [f"{c} absent" for c in ("marque", "reference_fabricant", "conditionnement", "disponibilite") if manque(l[c])]
        fiches[ident] = dict(l, id_fiche=ident, statut=ATTENTE, importateur=importateur.strip(),
                             date_import=datetime.date.today().isoformat(), verificateur="", date_validation="", constat="",
                             cotes_exigees=exig, vendeur_tiers="non" if amazon(l["vendeur"]) else "oui",
                             avertissements=" ; ".join(avert), empreinte=e, prix_ttc_eur=f"{nombre(l['prix_ttc_eur']):.2f}",
                             date_releve=date(l["date_releve"]).isoformat())
    ecrire(cible, SORTIE, fiches.values())
    return ok, refus, vides


def valider(base, ident, verificateur, relu):
    """Statut obtenu et constats. ValueError si la validation n'est pas recevable (rien n'est ecrit)."""
    base = Path(base)
    cible = base/"fiches-amazon-importees.csv"
    fiches = lire(cible)[1] if cible.exists() else []
    f = next((x for x in fiches if x["id_fiche"] == ident), None)
    if f is None:
        raise ValueError("fiche inconnue")
    if f["statut"] != ATTENTE:
        raise ValueError(f"fiche deja traitee : {f['statut']}")
    if not plat(verificateur) or not plat(f["importateur"]):
        raise ValueError("verificateur ou importateur absent")
    if re.sub(r"\W", "", plat(verificateur)) == re.sub(r"\W", "", plat(f["importateur"])):
        raise ValueError("le verificateur doit etre different de l'importateur")
    besoins, articles = contexte(base)
    motifs = controler(f, besoins, articles, base)      # le fichier importe a pu etre modifie a la main
    if motifs:
        raise ValueError("fiche non recevable : " + " ; ".join(motifs))
    if articles[f["id_article"]]["cotes_exigees"] != f["cotes_exigees"]:
        raise ValueError("exigences modifiees depuis l'import : reimporter")
    exig, lues, relues = exigences(f["cotes_exigees"]), paires(f["cotes_relevees"]), paires(relu)
    attendus = {"prix_ttc_eur": f["prix_ttc_eur"], "vendeur": f["vendeur"], "expediteur": f["expediteur"],
                **{n: lues[n] for n, _, _ in exig}}
    oublis = [n for n in attendus if manque(relues.get(n))]
    if oublis:
        raise ValueError("relecture incomplete : " + ", ".join(oublis))
    ecarts = [f"{n} : releve {v}, relu {relues[n]}" for n, v in attendus.items()
              if (nombre(v) != nombre(relues[n]) if nombre(v) is not None else plat(v) != plat(relues[n]))]
    ecarts += [f"{n} = {lues[n]} hors exigence {op}{v}" for n, op, v in exig if not conforme(op, v, lues[n])]
    sans_seuil = [n for n, op, _ in exig if op == ":"]
    f["statut"] = REJETEE if ecarts else VALIDEE
    f["verificateur"], f["date_validation"] = verificateur.strip(), datetime.date.today().isoformat()
    f["constat"] = " ; ".join(ecarts) or "cotes conformes aux seuils" + (
        f" ; relevees sans seuil, a juger en CAO : {', '.join(sans_seuil)}" if sans_seuil else "")
    ecrire(cible, SORTIE, fiches)
    return f["statut"], f["constat"]


def autotest():
    suivis = ["besoins.csv", "amazon-a-verifier.csv", "fiches-amazon-modele.csv", "fiches-amazon-importees.csv"]
    etat = lambda: [(BOM/n).read_bytes() if (BOM/n).exists() else None for n in suivis]
    avant, echecs, nb = etat(), [], 0

    def verifie(nom, vrai):
        nonlocal nb
        nb += 1
        if not vrai:
            echecs.append(nom)

    def refuse(nom, f, attendu):
        try:
            f()
        except ValueError as e:
            verifie(f"{nom} ({e})", attendu in str(e))
        else:
            verifie(nom, False)

    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        ecrire(t/"besoins.csv", ["id"], [{"id": "B001"}, {"id": "B002"}])
        ecrire(t/"amazon-a-verifier.csv", ["id_article", "id_besoin", "fonction", "cotes_exigees"],
               [dict(id_article="A001", id_besoin="B001", fonction="f",
                     cotes_exigees="alesage_mm=12 | longueur_mm>=300 | serie=ER11 | masse_kg:relever")])
        (t/PREUVES).mkdir()
        (t/PREUVES/"c.png").write_bytes(b"x")
        (t/PREUVES/"vide.png").write_bytes(b"")
        bon = dict(id_article="A001", id_besoin="B001", url="https://www.amazon.fr/Truc-12/dp/B0AB12CD34/ref=x?th=1",
                   titre_exact="Piece 12 mm", marque="M", reference_fabricant="R", vendeur="Boutique", expediteur="Amazon",
                   prix_ttc_eur="12,50", conditionnement="1", disponibilite="En stock", date_releve="2026-01-02",
                   cotes_relevees="alesage_mm=12,0 | longueur_mm=350 | serie=er11 | masse_kg=0.4", preuve_fichier="c.png")

        def essai(base=bon, **k):
            (t/"fiches-amazon-importees.csv").unlink(missing_ok=True)
            ecrire(t/"in.csv", MODELE, [dict(base, **k)])
            return importer(t, t/"in.csv", "Alice")

        ok, refus, _ = essai()
        verifie("fiche complete acceptee", ok == ["A001-B0AB12CD34"] and not refus)
        verifie("statut d'import", lire(t/"fiches-amazon-importees.csv")[1][0]["statut"] == ATTENTE)
        verifie("vendeur tiers signale", lire(t/"fiches-amazon-importees.csv")[1][0]["vendeur_tiers"] == "oui")
        for k in (dict(date_releve="02/01/2026"), dict(expediteur="Amazon EU S.à r.l."), dict(expediteur="Amazon.fr"),
                  dict(preuve_fichier="", preuve_texte="Expedie par Amazon. Alesage 12 mm, longueur 350 mm, ER11, 0,4 kg, neuf.")):
            verifie(f"accepte {k}", len(essai(**k)[0]) == 1)
        cotes = bon["cotes_relevees"]
        futur = (datetime.date.today()+datetime.timedelta(days=2)).isoformat()
        for k, motif in (
                (dict(preuve_fichier=""), "sans preuve"), (dict(preuve_fichier="", preuve_texte="vu"), "sans preuve"),
                (dict(preuve_fichier="absent.png"), "preuve inutilisable"), (dict(preuve_fichier="vide.png"), "preuve inutilisable"),
                (dict(preuve_fichier="../besoins.csv"), "preuve inutilisable"),
                (dict(expediteur=""), "expediteur absent"), (dict(expediteur="INCONNU"), "expediteur absent"),
                (dict(expediteur="Boutique"), "non expedie"), (dict(expediteur="Amazonia Tools"), "non expedie"),
                (dict(vendeur=""), "vendeur absent"), (dict(titre_exact=""), "titre absent"),
                (dict(date_releve=""), "date absente"), (dict(date_releve="hier"), "date absente"), (dict(date_releve=futur), "date future"),
                (dict(prix_ttc_eur=""), "prix"), (dict(prix_ttc_eur="environ 12"), "prix"), (dict(prix_ttc_eur="nan"), "prix"),
                (dict(prix_ttc_eur="0"), "prix"), (dict(prix_ttc_eur="-3"), "prix"),
                (dict(url=""), "URL"), (dict(url="https://www.amazon.fr/s?k=roulement"), "URL"),
                (dict(url="https://www.amazon.de/dp/B0AB12CD34"), "URL"), (dict(url="http://www.amazon.fr/dp/B0AB12CD34"), "URL"),
                (dict(url="https://www.amazon.fr.pirate.com/dp/B0AB12CD34"), "URL"),
                (dict(url="https://www.amazon.fr@pirate.com/dp/B0AB12CD34"), "URL"),
                (dict(url="https://www.amazon.fr/dp/B000000000"), "ASIN factice"),
                (dict(id_besoin="B999"), "besoin inconnu"), (dict(id_besoin=""), "besoin inconnu"),
                (dict(id_besoin="B002"), "besoin different"), (dict(id_article="A999"), "article inconnu"),
                (dict(cotes_relevees=""), "cote exigee manquante"),
                (dict(cotes_relevees=cotes.replace("alesage_mm=12,0", "alesage_mm=")), "cote exigee manquante : alesage_mm"),
                (dict(cotes_relevees=cotes.replace("0.4", "INCONNU")), "cote exigee manquante : masse_kg"),
                (dict(cotes_relevees=cotes.replace("0.4", "400 g")), "cote non numerique"),
                (dict(cotes_relevees=cotes+" | alesage_mm=13"), "cote en double"),
                (dict(titre_exact="Exemple de fiche"), "demonstration")):
            ok, refus, _ = essai(**k)
            verifie(f"refuse {k}", not ok and len(refus) == 1 and any(motif in m for m in refus[0][2]))
            verifie(f"rien d'ecrit pour {k}", not lire(t/"fiches-amazon-importees.csv")[1])
        vierge = lignes_modele(contexte(t)[1])
        verifie("modele vierge ignore", essai(vierge[0]) == ([], [], 1))
        ecrire(t/"in.csv", MODELE, [bon, bon])
        verifie("doublon refuse", importer(t, t/"in.csv", "Alice")[1][0][2] == ["fiche en double"])
        refuse("importateur vide", lambda: importer(t, t/"in.csv", " "), "importateur absent")
        ecrire(t/"in.csv", MODELE[:-2], [])
        refuse("colonnes absentes", lambda: importer(t, t/"in.csv", "Alice"), "colonnes absentes")

        ident = "A001-B0AB12CD34"
        relu = "prix_ttc_eur=12.5 | vendeur=boutique | expediteur=Amazon | alesage_mm=12 | longueur_mm=350 | serie=ER11 | masse_kg=0,4"
        essai()
        for nom in ("Alice", " ALICE ", "a-lice", ""):
            refuse(f"verificateur {nom!r}", lambda: valider(t, ident, nom, relu), "importateur")
        refuse("fiche inconnue", lambda: valider(t, "X", "Bob", relu), "fiche inconnue")
        refuse("relecture incomplete", lambda: valider(t, ident, "Bob", relu.replace("| masse_kg=0,4", "")), "relecture incomplete")
        verifie("validation", valider(t, ident, "Bob", relu)[0] == VALIDEE)
        refuse("deja traitee", lambda: valider(t, ident, "Bob", relu), "deja traitee")
        ecrire(t/"in.csv", MODELE, [bon])
        importer(t, t/"in.csv", "Alice")
        verifie("reimport identique conserve", lire(t/"fiches-amazon-importees.csv")[1][0]["statut"] == VALIDEE)
        ecrire(t/"in.csv", MODELE, [dict(bon, prix_ttc_eur="13")])
        importer(t, t/"in.csv", "Alice")
        verifie("reimport modifie remet en attente", lire(t/"fiches-amazon-importees.csv")[1][0]["statut"] == ATTENTE)
        essai()
        verifie("relecture divergente rejetee", valider(t, ident, "Bob", relu.replace("=350", "=305"))[0] == REJETEE)
        for faux, relu2 in (("alesage_mm=10", relu.replace("alesage_mm=12", "alesage_mm=10")),
                            ("longueur_mm=299", relu.replace("=350", "=299")), ("serie=ER16", relu.replace("ER11", "ER16"))):
            n = faux.split("=")[0]
            essai(cotes_relevees=re.sub(rf"{n}=[^ ]+", faux, cotes))
            verifie(f"hors exigence {faux}", valider(t, ident, "Bob", relu2)[0] == REJETEE)

    with tempfile.TemporaryDirectory() as t:
        for n in ("besoins.csv", "amazon-a-verifier.csv"):
            (Path(t)/n).write_bytes((BOM/n).read_bytes())
        ok, refus, vides = importer(t, BOM/"fiches-amazon-modele.csv", "Alice")
        verifie("modele reel vierge : aucune ligne refusee", not ok and not refus and vides == len(contexte(BOM)[1]))
    verifie("fichiers reels intacts", etat() == avant)
    besoins, articles = contexte(BOM)
    verifie("articles rattaches a des besoins connus", all(i in besoins for a in articles.values() for i in a["id_besoin"].split()))
    prio = [int(a["priorite"]) for a in articles.values()]
    verifie("priorites triees", prio == sorted(prio) and set(prio) <= {1, 2, 3})
    verifie("identifiants uniques", len(articles) == len(lire(BOM/"amazon-a-verifier.csv")[1]))
    verifie("modele vierge et a jour", lire(BOM/"fiches-amazon-modele.csv")[1] == [
        {c: l.get(c, "") for c in MODELE} for l in lignes_modele(articles)])
    print(f"autotest : {nb-len(echecs)}/{nb}" + "".join(f"\n  ECHEC {e}" for e in echecs))
    return 1 if echecs else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--modele", action="store_true")
    g.add_argument("--importer", metavar="FICHES")
    g.add_argument("--valider", metavar="ID_FICHE")
    g.add_argument("--autotest", action="store_true")
    p.add_argument("--importateur", default="")
    p.add_argument("--verificateur", default="")
    p.add_argument("--relu", default="")
    a = p.parse_args()
    try:
        if a.autotest:
            return autotest()
        if a.modele:
            ecrire(BOM/"fiches-amazon-modele.csv", MODELE, lignes_modele(contexte(BOM)[1]))
            return 0
        if a.valider:
            statut, constat = valider(BOM, a.valider, a.verificateur, a.relu)
            print(f"{a.valider} : {statut} ; {constat}")
            return 0 if statut == VALIDEE else 1
        ok, refus, vides = importer(BOM, a.importer, a.importateur)
        for n, art, motifs in refus:
            print(f"REFUS ligne {n} ({art}) : {' ; '.join(motifs)}")
        print(f"{len(ok)} acceptees au mieux {ATTENTE}, {len(refus)} refusees, {vides} non remplies")
        return 1 if refus else 0
    except (OSError, ValueError) as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
