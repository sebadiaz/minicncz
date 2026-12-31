#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Importe des fiches Amazon relevees A LA MAIN par le mainteneur. N'ouvre jamais aucune URL.

  --modele                       regenere fiches-amazon-modele.csv depuis amazon-a-verifier.csv
  --importer FICHES --importateur NOM
  --grille ID                    ecrit sur la sortie standard la grille vierge du verificateur (CSV)
  --valider ID --verificateur NOM --reponses GRILLE_REMPLIE
  --controler                    reverifie toutes les fiches importees (sans effet s'il n'y en a aucune)
  --autotest                     fausses fiches et fraudes, dans un dossier temporaire uniquement

Copier le modele sous un autre nom, le remplir, puis l'importer : statut A_VERIFIER_PAR_UN_SECOND_AGENT. Le verificateur
remplit la grille en lisant la PREUVE : il releve de nouveau titre, prix, vendeur, expediteur et cotes, et repond a chaque
caracteristique et a chaque critere de rejet. Statut final : RELEVE_RELU_PAR_SECOND_AGENT, qui porte sur le releve seulement,
jamais sur l'authenticite de l'annonce, la compatibilite ou la qualite. Une ligne SECURITE n'est jamais validable : au mieux
RELEVE_RELU_REVUE_QUALIFIEE_REQUISE. Aucun achat n'est autorise.
Un produit (ASIN) ou une preuve ne sert qu'a un article ; un lot (rails et patins) s'importe sous un seul article.
Limites : les noms sont declaratifs ; le contenu d'une capture n'est pas lu par le script (une image presque uniforme est
refusee, mais pas un PDF blanc charge de donnees, ni une image sans rapport avec l'article) ; les empreintes decelent une
retouche, pas une falsification complete par quelqu'un qui relance le script.
Codes : 0 = tout accepte ; 1 = au moins un refus ; 2 = usage ou fichier incorrect."""
import argparse, csv, datetime, hashlib, io, json, math, random, re, shutil, struct, subprocess, sys, tempfile, unicodedata, zlib
from pathlib import Path
from urllib.parse import urlsplit

BOM = Path(__file__).resolve().parent
ATTENTE, VALIDEE, REJETEE = "A_VERIFIER_PAR_UN_SECOND_AGENT", "RELEVE_RELU_PAR_SECOND_AGENT", "REJETEE"
SECURITE = "RELEVE_RELU_REVUE_QUALIFIEE_REQUISE"
MODELE = ["id_article", "id_besoin", "fonction", "url", "titre_exact", "marque", "reference_fabricant", "vendeur",
          "expediteur", "prix_ttc_eur", "conditionnement", "disponibilite", "date_releve", "cotes_relevees",
          "preuve_fichier", "preuve_texte", "remarques"]
PREREMPLIES = {"id_article", "id_besoin", "fonction", "cotes_relevees"}
SORTIE = ["id_fiche", "statut", "importateur", "date_import", "verificateur", "date_validation", "constat",
          "cotes_exigees", "vendeur_tiers", "avertissements", "empreinte", "empreinte_validation"] + MODELE + ["grille"]
GRILLE = ["rubrique", "question", "reponse", "observation"]
PREUVES = "preuves-amazon"
TEXTE_MIN = 60
UNIFORME = 5_000           # octets une fois recompresse ; hypothese : en dessous, image unie ou bourrage
CAPTURE_MIN = 10_000       # octets ; hypothese : une capture lisible est plus grosse
AGE_MAX = 30               # jours entre le releve et l'import, puis la validation
FAUX = re.compile(r"\b(demo|demonstration|exemple|fictif|fictive|factice|lorem|a remplir)\b")


FIN_NOM = r"\s*(?:$|\||;|\)|\.(?:\s|$)|(?:et )?(?:vendue?|vendeur|expediee?|expediteur|expedition|retours?|paiement)\b)"
INDISPONIBLE = re.compile(r"\b(?:indisponible|non disponible|pas disponible|plus disponible|en rupture|rupture de stock|epuisee?)\b")
LETTRES = set("abcdefghijklmnopqrstuvwxyzàâäæçéèêëîïôöœùûüÿøªºµ")


def lettres_etrangeres(s):
    """Lettres ou chiffres hors latin et accents francais (homoglyphes cyrilliques ou grecs...)."""
    return sorted({c for c in unicodedata.normalize("NFC", s) if (c.isalpha() or unicodedata.category(c) == "Nd")
                   and c.lower() not in LETTRES and not c.isascii()})


def interdit(mot, titre):
    """Le motif figure dans le titre, quels que soient les separateurs : C3, C-3, C 3, ZZC3."""
    corps = r"[\W_]*".join(re.escape(c) for c in serre(mot))
    avant = "" if re.fullmatch(r"c\d", serre(mot)) else r"(?<![a-z0-9])"
    return re.search(avant+corps+r"(?![a-z0-9])", plat(titre)) is not None


def plat(s):
    s = unicodedata.normalize("NFKD", (s or "").replace("€", " eur ")).encode("ascii", "ignore").decode()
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
    """'a_mm=5/8 | b_mm>=3 | c:relever' -> [(nom, operateur, valeur)] ; '~' = contient. ValueError si illisible."""
    res = []
    for bout in s.split("|"):
        m = re.fullmatch(r"\s*(\w+)\s*(?:(:)\s*relever|(<=|>=|=|~)\s*(\S.*?))\s*", bout)
        if not m:
            raise ValueError(f"exigence illisible : {bout!r}")
        if m[3] in ("<=", ">=") and nombre(m[4]) is None:
            raise ValueError(f"seuil non numerique : {bout!r}")
        res.append((m[1], m[2] or m[3], m[4] or ""))
    return res


def numerique(nom, op, valeur):
    return op in ("<=", ">=") or (op == "=" and all(nombre(v) is not None for v in valeur.split("/"))) or (
        op == ":" and re.search(r"_(mm|mm2|kg|V|A|W|Ncm|N|N_mm|um|deg|arcmin|C|ml|m|tr_min)$", nom) is not None)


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
    return plat(v) in ("", "inconnu", "inconnue", "?", "-", "na", "n/a", "nc", "non", "non indique", "non precise", "absent",
                       "absente", "aucun", "aucune", "sans", "neant", "rien", "x")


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


def serre(s):
    return re.sub(r"\W", "", plat(s))


def segments(s):
    return [x.strip() for x in s.split(" ; ") if x.strip()]


def est_securite(art, besoins):
    return "SECURITE" in art["motif_blocage"] or any("SECURITE" in besoins.get(i, "") for i in art["id_besoin"].split())


def contradictions(texte, titre, prix, vendeur):
    """Defauts d'un texte copie de la fiche, compare au releve."""
    if plat(titre) in plat(texte):
        r = []
    else:
        r = ["le texte de preuve ne contient pas le titre"]
    t = plat(re.sub(r"[\r\n]+", " | ", texte))
    e, c = f"{prix:.2f}".split(".")
    montant = r"(\d{1,3}(?:[ .]\d{3})+|\d+)(?:(?:[.,]|\s*eur\s*)(\d{2})(?!\d)|(?=\s*eur))"
    valeur = lambda a, b: (re.sub(r"\D", "", a), b or "00")
    # un nombre a deux decimales suivi d'une unite de mesure n'est pas un montant
    lus = {valeur(a, b) for a, b in re.findall(r"(?<![\d.,])"+montant+r"(?!\s*(?:mm|cm|m|kg|g|v|a|w|n)\b)", t)}
    nommes = {valeur(a, b) for a, b in re.findall(r"\bprix(?: ttc| actuel| total)?[\s:|]*"+montant, t)}
    if (e, c) not in lus:
        r.append("le texte de preuve ne contient pas le prix")
    elif nommes - {(e, c)}:
        r.append("le texte de preuve affiche un autre prix")
    elif len(lus) > 1 and not nommes:
        r.append("plusieurs montants dans le texte de preuve, aucun libelle 'prix'")
    amz, v = r"amazon(?:\.fr)?(?: eu(?: s\.?\s?a\.?\s?r\.?\s?l\.?)?)?", re.escape(plat(vendeur))
    exp = re.findall(r"(?:\bexpediteur(?:\s*/\s*vendeur)?[\s:|]+|(?:\bexpediee?|\bexpedition)(?: et vendue?)? par[\s:|]+)(?=(.{1,120}))", t)
    if not exp:
        r.append("le texte de preuve ne nomme pas l'expediteur")
    elif any(not re.match(amz+FIN_NOM, x) for x in exp) or re.search(r"\b(?:non|pas|jamais) (?:expedie|vendu et expedie)", t):
        r.append("le texte de preuve contredit l'expediteur Amazon")
    ven = re.findall(r"(?:\bvendue?(?: et expediee?)? par[\s:|]+|\bexpediee? et vendue? par[\s:|]+|(?<!/ )(?<!/)\bvendeur\s*[:|][\s:|]*"
                     r"|\bexpediteur\s*/\s*vendeur[\s:|]+)(?=(.{1,120}))", t)
    if not ven:
        r.append("le texte de preuve ne nomme pas le vendeur")
    elif any(not re.match((amz if amazon(vendeur) else v)+FIN_NOM, x) for x in ven):
        r.append("le texte de preuve contredit le vendeur")
    if INDISPONIBLE.search(t):
        r.append("article indisponible d'apres le texte de preuve")
    return list(dict.fromkeys(r))


def conforme(op, exige, lu):
    if op == ":":
        return True
    if op == "=":
        return any(nombre(e) == nombre(lu) if nombre(e) is not None else plat(e) == plat(lu) for e in exige.split("/"))
    if op == "~":
        return any(serre(e) in serre(lu) for e in exige.split("/"))
    return nombre(lu) <= nombre(exige) if op == "<=" else nombre(lu) >= nombre(exige)


def controler(l, besoins, articles, base, reference=None):
    """Liste des motifs de refus ; vide = importable. L'age du releve se juge a la date de reference (aujourd'hui)."""
    reference = reference or datetime.date.today()
    r = []
    art = articles.get(l["id_article"])
    ids = l["id_besoin"].split()
    if not ids or any(i not in besoins for i in ids):
        r.append("besoin inconnu")
    if art is None:
        r.append("article inconnu")
    elif art["id_besoin"].split() != ids:
        r.append("besoin different de celui de l'article")
    if art is not None and l["titre_exact"]:
        mots = {m for m in re.split(r"\W+", plat(art["mots_cles_exacts"]+" "+art["fonction"]))
                if len(m) >= 4 or re.fullmatch(r"\d{3}|[a-z]+\d+", m)}
        if not mots & set(re.split(r"\W+", plat(l["titre_exact"]))):
            r.append("titre sans rapport avec les mots-cles de l'article")
        for m in filter(None, art["mots_interdits"].split("/")):
            if interdit(m, l["titre_exact"]):
                r.append(f"titre portant un motif de rejet : {m}")
    a = asin(l["url"])
    if not a:
        r.append("URL qui n'est pas une page produit amazon.fr")
    elif len(set(a)) <= 2:
        r.append("ASIN factice")
    if not l["titre_exact"]:
        r.append("titre absent")
    if any(FAUX.search(plat(l[c])) for c in ("titre_exact", "marque", "vendeur", "preuve_texte", "remarques")):
        r.append("ligne de demonstration")
    etrangeres = lettres_etrangeres("".join(l[c] for c in MODELE if c not in ("url", "fonction", "preuve_fichier")))
    if etrangeres:
        r.append(f"lettres hors alphabet latin francais : {' '.join(etrangeres)}")
    if manque(l["disponibilite"]):
        r.append("disponibilite absente")
    elif INDISPONIBLE.search(plat(l["disponibilite"])):
        r.append("article indisponible")
    if manque(l["vendeur"]):
        r.append("vendeur absent")
    elif len(serre(l["vendeur"])) < 2:
        r.append("vendeur tronque")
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
    elif (reference-d).days > AGE_MAX:
        r.append(f"releve de plus de {AGE_MAX} jours")
    if l["preuve_fichier"]:
        try:
            preuve(base, l["preuve_fichier"])
        except (OSError, ValueError) as e:
            r.append(f"preuve inutilisable : {e}")
    if l["preuve_texte"] and p and l["titre_exact"]:
        r += contradictions(l["preuve_texte"], l["titre_exact"], p, l["vendeur"])
    if not l["preuve_fichier"] and len(l["preuve_texte"]) < TEXTE_MIN:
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
        for nom, val in lues.items():
            x = nombre(val)
            if x is not None and (x < 0 or (x == 0 and not nom.startswith("etendue_min_"))):
                r.append(f"cote negative ou nulle : {nom}")
    return r


def verifier_capture(o):
    """ValueError si ce n'est pas une vraie image PNG ou JPEG, ou un PDF, de taille plausible."""
    if len(o) < CAPTURE_MIN:
        raise ValueError(f"capture de moins de {CAPTURE_MIN} octets")
    taille, contenu = None, o
    if o.startswith(b"\x89PNG\r\n\x1a\n"):
        i, fin, donnees = 8, False, b""
        while i+12 <= len(o) and not fin:
            n = struct.unpack(">I", o[i:i+4])[0]
            nom, corps = o[i+4:i+8], o[i+8:i+8+n]
            if o[i+8+n:i+12+n] != struct.pack(">I", zlib.crc32(nom+corps)):
                raise ValueError("PNG corrompu")
            if nom == b"IHDR":
                taille = struct.unpack(">II", corps[:8])
            elif nom == b"IDAT":
                donnees += corps
            fin, i = nom == b"IEND", i+12+n
        try:
            contenu = zlib.decompress(donnees)
        except zlib.error:
            fin = False
        if not fin:
            raise ValueError("PNG incomplet")
    elif o.startswith(b"\xff\xd8\xff"):
        i = 2
        while i+9 < len(o) and o[i] == 0xFF and taille is None:
            if o[i+1] in (0xC0, 0xC1, 0xC2):
                taille = struct.unpack(">HH", o[i+5:i+9])[::-1]
            i += 2+struct.unpack(">H", o[i+2:i+4])[0]
        if b"\xff\xd9" not in o[-64:]:
            raise ValueError("JPEG incomplet")
    elif o.startswith(b"%PDF-"):
        if b"%%EOF" not in o[-1024:]:
            raise ValueError("PDF incomplet")
        taille = (200, 200)     # sans objet
    else:
        raise ValueError("ni PNG, ni JPEG, ni PDF")
    if not taille or min(taille) < 200:
        raise ValueError("image trop petite pour etre lisible")
    if len(zlib.compress(contenu)) < UNIFORME:
        raise ValueError("capture uniforme ou presque vide")


def preuve(base, nom):
    """Octets de la capture ; elle doit se trouver dans bom/preuves-amazon/."""
    dossier = (Path(base)/PREUVES).resolve()
    f = (dossier/nom).resolve()
    if dossier not in f.parents or not f.is_file():
        raise ValueError(f"{nom} absent de {PREUVES}/")
    octets = f.read_bytes()
    verifier_capture(octets)
    return octets


def reutilisee(f, autres, base):
    """Motif de refus si le produit ou la preuve sert deja a une autre fiche non rejetee."""
    def sceau(x):
        try:
            return hashlib.sha256(preuve(base, x["preuve_fichier"])).hexdigest() if x["preuve_fichier"] else None
        except (OSError, ValueError):
            return None
    s, texte = sceau(f), plat(f["preuve_texte"])
    for x in autres:
        if (x["id_article"], asin(x["url"])) == (f["id_article"], asin(f["url"])) or x.get("statut") == REJETEE:
            continue
        if asin(x["url"]) == asin(f["url"]):
            return f"produit deja utilise pour {x['id_article']}"
        if (s and s == sceau(x)) or (texte and texte == plat(x["preuve_texte"])):
            return f"preuve deja utilisee pour {x['id_article']}"
    return None


def empreinte(f, art, base):
    """Contenu importe, exigences de l'article et octets de la capture."""
    h = hashlib.sha256("\x1f".join([f[c] for c in ["id_fiche", "importateur", "date_import"]+MODELE] + [art[c] for c in (
        "cotes_exigees", "caracteristiques_indispensables", "criteres_de_rejet", "motif_blocage")]).encode())
    if f["preuve_fichier"]:
        h.update(preuve(base, f["preuve_fichier"]))
    return h.hexdigest()


def empreinte_validation(f):
    return hashlib.sha256("\x1f".join(f[c] for c in (
        "empreinte", "statut", "verificateur", "date_validation", "constat", "grille")).encode()).hexdigest()


def contexte(base):
    base = Path(base)
    besoins = {b["id"]: b["caracteristiques_exigees"] for b in lire(base/"besoins.csv")[1]}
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
        deja = None if motifs else reutilisee(l, fiches.values(), base)
        if deja:
            motifs = [deja]
        if motifs:
            refus.append((n, l["id_article"], motifs))
            continue
        vues.add(ident)
        art = articles[l["id_article"]]
        ok.append(ident)
        l.update(prix_ttc_eur=f"{nombre(l['prix_ttc_eur']):.2f}", date_releve=date(l["date_releve"]).isoformat())
        ancienne = fiches.get(ident)
        if ancienne and ancienne["empreinte"] == empreinte(dict(ancienne, **l), art, base):
            continue            # inchangee : conserver importateur, verificateur et statut ; --controler les juge
        avert = [f"{c} absent" for c in ("marque", "reference_fabricant", "conditionnement") if manque(l[c])]
        f = dict(dict.fromkeys(SORTIE, ""), **l, id_fiche=ident, statut=ATTENTE, importateur=importateur.strip(),
                 date_import=datetime.date.today().isoformat(), cotes_exigees=art["cotes_exigees"],
                 vendeur_tiers="non" if amazon(l["vendeur"]) else "oui", avertissements=" ; ".join(avert))
        f["empreinte"] = empreinte(f, art, base)
        fiches[ident] = f
    ecrire(cible, SORTIE, fiches.values())
    return ok, refus, vides


def grille(art):
    """Questions posees au verificateur, sans montrer le releve."""
    q = [("RELECTURE", c) for c in ("titre_exact", "prix_ttc_eur", "vendeur", "expediteur")]
    q += [("RELECTURE", n) for n in dict.fromkeys(e[0] for e in exigences(art["cotes_exigees"]))]
    q += [("NATURE", f"L'article montre est bien : {art['fonction']} (oui/non)")]
    q += [("CARACTERISTIQUE", f"{x} (oui/non{'/inconnu' if x.startswith('souhaitable') else ''})")
          for x in segments(art["caracteristiques_indispensables"])]
    return q + [("REJET", f"{x} (oui/non)") for x in segments(art["criteres_de_rejet"])]


def distincts(a, b):
    return bool(serre(a)) and bool(serre(b)) and serre(a) != serre(b)


def juger(f, art, besoins, reponses):
    """(statut, constat) d'apres la grille remplie ; ValueError si elle est incomplete."""
    lignes = {(x["rubrique"], x["question"]): x for x in reponses}
    questions = grille(art)
    if len(lignes) != len(reponses) or set(lignes) != set(questions):
        raise ValueError("la grille ne correspond pas a l'article")
    exig, lues, ecarts = exigences(art["cotes_exigees"]), paires(f["cotes_relevees"]), []
    for rubrique, q in questions:
        x = lignes[rubrique, q]
        rep, obs = x["reponse"].strip(), x["observation"].strip()
        if rubrique == "RELECTURE":
            if manque(rep):
                raise ValueError(f"relecture incomplete : {q}")
            v = f[q] if q in MODELE else lues[q]
            if nombre(v) != nombre(rep) if nombre(v) is not None else plat(v) != plat(rep):
                ecarts.append(f"{q} : releve {v}, relu {rep}")
            continue
        rep = plat(rep)
        if rep not in ("oui", "non") and not (rep == "inconnu" and q.startswith("souhaitable")):
            raise ValueError(f"sans reponse oui/non : {q}")
        if len(obs) < 3:
            raise ValueError(f"observation absente (ce que montre la preuve) : {q}")
        if rep == ("oui" if rubrique == "REJET" else "non") and not q.startswith("souhaitable"):
            ecarts.append(f"{rubrique} {q} : {rep}")
    ecarts += [f"{n} = {lues[n]} hors exigence {op}{v}" for n, op, v in exig if not conforme(op, v, lues[n])]
    if ecarts:
        return REJETEE, " ; ".join(ecarts)
    sans_seuil = [n for n, op, _ in exig if op == ":"]
    return (SECURITE if est_securite(art, besoins) else VALIDEE), "releve conforme aux seuils ; authenticite et compatibilite non etablies" + (
        f" ; cotes sans seuil, a juger en CAO : {', '.join(sans_seuil)}" if sans_seuil else "")


def valider(base, ident, verificateur, reponses):
    """Statut obtenu et constat. ValueError si la validation n'est pas recevable (rien n'est ecrit)."""
    base = Path(base)
    cible = base/"fiches-amazon-importees.csv"
    fiches = lire(cible)[1] if cible.exists() else []
    f = next((x for x in fiches if x["id_fiche"] == ident), None)
    if f is None:
        raise ValueError("fiche inconnue")
    if f["statut"] != ATTENTE:
        raise ValueError(f"fiche deja traitee : {f['statut']}")
    if not distincts(verificateur, f["importateur"]):
        raise ValueError("le verificateur doit etre nomme et different de l'importateur")
    besoins, articles = contexte(base)
    motifs = controler(f, besoins, articles, base)
    if motifs:
        raise ValueError("fiche non recevable : " + " ; ".join(motifs))
    art = articles[f["id_article"]]
    if empreinte(f, art, base) != f["empreinte"]:
        raise ValueError("releve, capture ou exigences modifies depuis l'import : reimporter")
    reponses = [{c: x.get(c, "") for c in GRILLE} for x in reponses]
    f["statut"], f["constat"] = juger(f, art, besoins, reponses)
    f["verificateur"], f["date_validation"] = verificateur.strip(), datetime.date.today().isoformat()
    f["grille"] = json.dumps(reponses, ensure_ascii=False)
    f["empreinte_validation"] = empreinte_validation(f)
    ecrire(cible, SORTIE, fiches)
    return f["statut"], f["constat"]


def controler_fiches(base):
    """({id: fiche} dont le releve est relu et intact, erreurs). Aucune fiche : ({}, [])."""
    cible = Path(base)/"fiches-amazon-importees.csv"
    if not cible.exists():
        return {}, []
    besoins, articles = contexte(base)
    valides, erreurs, vus = {}, [], set()
    fiches = [{c: f.get(c, "") for c in SORTIE} for f in lire(cible)[1]]
    for f in fiches:
        final = f["statut"] in (VALIDEE, SECURITE, REJETEE)
        r = []
        if f["id_fiche"] in vus or f["id_fiche"] != f"{f['id_article']}-{asin(f['url'])}":
            r.append("identifiant en double ou incoherent")
        vus.add(f["id_fiche"])
        deja = f["statut"] != REJETEE and reutilisee(f, fiches, base)
        if deja:
            r.append(deja)
        jour = date(f["date_validation"] if final else f["date_import"])
        if jour is None or jour > datetime.date.today():
            r.append("date d'import ou de validation incorrecte")
        art = articles.get(f["id_article"])
        r += controler(f, besoins, articles, base, jour)
        if art and not r and empreinte(f, art, base) != f["empreinte"]:
            r.append("releve, capture ou exigences modifies depuis l'import")
        if final and not r:
            try:
                if not distincts(f["verificateur"], f["importateur"]):
                    r.append("verificateur absent ou identique a l'importateur")
                if empreinte_validation(f) != f["empreinte_validation"]:
                    r.append("validation retouchee")
                if juger(f, art, besoins, json.loads(f["grille"])) != (f["statut"], f["constat"]):
                    r.append("statut different de celui que donne la grille")
            except (ValueError, KeyError, TypeError, AttributeError) as e:
                r.append(f"grille absente ou incorrecte : {e}")
        elif f["statut"] != ATTENTE and not final:
            r.append(f"statut inconnu : {f['statut']}")
        elif not final and (f["verificateur"] or f["grille"]):
            r.append("fiche en attente portant une verification")
        if r:
            erreurs.append(f"{f['id_fiche']} : {' ; '.join(r)}")
        elif f["statut"] == VALIDEE:
            valides[f["id_fiche"]] = f
    return valides, erreurs


def variantes_incoherentes(articles):
    """Variante = 'libelle {cote=val, ..}' conforme aux cotes de sa ligne, 'voir Axxx', ou 'aucune'."""
    r = []
    for a in articles.values():
        exig = exigences(a["cotes_exigees"])
        for v in segments(a["variantes_admissibles"]):
            renvoi = re.fullmatch(r"voir((?: A\d{3})+)", v)
            m = re.fullmatch(r"([^{}]+) \{([^{}]*)\}", v)
            if v == "aucune":
                continue
            if renvoi:
                r += [f"{a['id_article']} : renvoi inconnu {x}" for x in renvoi[1].split() if x not in articles]
            elif not m:
                r.append(f"{a['id_article']} : variante sans cotes : {v}")
            else:
                cotes = paires(m[2].replace(",", "|"))
                if not cotes and re.search(r"\d", m[1].replace("PT100", "")):
                    r.append(f"{a['id_article']} : variante chiffree sans cotes : {v}")
                r += [f"{a['id_article']} : {v} : cote non exigee {n}" for n in cotes if n not in {e[0] for e in exig}]
                r += [f"{a['id_article']} : {v} rejetee par {n}{op}{x}" for n, op, x in exig
                      if n in cotes and not conforme(op, x, cotes[n])]
    return r


def png(graine=1, cote=300, lignes=None):
    """Vraie image PNG de bruit, pour l'autotest ; avec 'lignes', image donnee stockee sans compression."""
    alea = random.Random(graine)
    bloc = lambda n, c: struct.pack(">I", len(c))+n+c+struct.pack(">I", zlib.crc32(n+c))
    niveau = -1 if lignes is None else 0
    lignes = lignes or b"".join(b"\0"+alea.randbytes(cote) for _ in range(cote))
    return (b"\x89PNG\r\n\x1a\n"+bloc(b"IHDR", struct.pack(">IIBBBBB", cote, cote, 8, 0, 0, 0, 0))
            + bloc(b"IDAT", zlib.compress(lignes, niveau))+bloc(b"IEND", b""))


def autotest():
    suivis = ["besoins.csv", "amazon-a-verifier.csv", "fiches-amazon-modele.csv", "fiches-amazon-importees.csv", "achats-amazon.csv"]
    etat = lambda: [(BOM/n).read_bytes() if (BOM/n).exists() else None for n in suivis]
    avant, echecs, nb = etat(), [], 0
    jour = datetime.date.today()
    AUJ = jour.isoformat()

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

    texte = ("Roulement 6001-2RS 12x28x8. Prix : 12,50 €. En stock. Expedie par Amazon. Vendu par Boutique. Alesage 12 mm, "
             "longueur 350 mm, serie ER11, 0,4 kg")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        imp = t/"fiches-amazon-importees.csv"
        ecrire(t/"besoins.csv", ["id", "caracteristiques_exigees"], [
            {"id": "B001", "caracteristiques_exigees": "x"}, {"id": "B002", "caracteristiques_exigees": "x"},
            {"id": "B003", "caracteristiques_exigees": "x SECURITE : aucune"}])
        art = dict(id_article="A001", id_besoin="B001", fonction="roulement", mots_cles_exacts="roulement 6001-2RS 12x28x8",
                   cotes_exigees="alesage_mm=12 | longueur_mm>=300 | serie=ER11 | masse_kg:relever", mots_interdits="C3/C4",
                   caracteristiques_indispensables="matiere ; souhaitable : classe", criteres_de_rejet="jeu C3 ; lot en pouces",
                   motif_blocage="robots", variantes_admissibles="aucune")
        norme = dict(art, id_article="A002", cotes_exigees="norme~14119")
        ecrire(t/"amazon-a-verifier.csv", list(art), [art, norme, dict(art, id_article="A003", id_besoin="B003")])
        (t/PREUVES).mkdir()
        cap = t/PREUVES
        bruit = random.Random(3).randbytes(20_000).replace(b"\xff", b"\0")
        uni = b"".join(b"\0"+b"\xff"*400 for _ in range(400))
        blanc = png(1, 400, uni)
        jpeg = b"\xff\xd8\xff\xc0\x00\x11\x08\x01\x2c\x01\x2c" + bruit + b"\xff\xd9"
        for n, o in (("c.png", png()), ("octet.png", b"x"), ("vide.png", b""), ("texte.png", b"a"*20_000), ("c.jpg", jpeg),
                     ("tronque.png", png()[:-3000]), ("petite.png", png()[:8]+png(1, 150)[8:]), ("c.pdf", b"%PDF-1.4"+bruit+b"%%EOF"), ("blanc.png", blanc), ("vide.pdf", b"%PDF-1.4"+b" "*20_000+b"%%EOF"),
                     ("blanc.jpg", b"\xff\xd8\xff\xc0\x00\x11\x08\x01\x2c\x01\x2c"+b"\x01"*20_000+b"\xff\xd9"),
                     ("faux.pdf", b"%PDF-1.4"+b"a"*20_000)):
            (cap/n).write_bytes(o)
        bon = dict(id_article="A001", id_besoin="B001", url="https://www.amazon.fr/Truc-12/dp/B0AB12CD34/ref=x?th=1",
                   titre_exact="Roulement 6001-2RS 12x28x8", marque="M", reference_fabricant="R", vendeur="Boutique",
                   expediteur="Amazon", prix_ttc_eur="12,50", conditionnement="1", disponibilite="En stock", date_releve=AUJ,
                   cotes_relevees="alesage_mm=12,0 | longueur_mm=350 | serie=er11 | masse_kg=0.4", preuve_fichier="c.png")
        ident = "A001-B0AB12CD34"

        def essai(base=bon, **k):
            imp.unlink(missing_ok=True)
            ecrire(t/"in.csv", MODELE, [dict(base, **k)])
            return importer(t, t/"in.csv", "Alice")

        def fiche():
            return lire(imp)[1][0]

        def retouche(**k):
            ecrire(imp, SORTIE, [dict(fiche(), **k)])

        def reponses(sauf={}, article="A001"):
            """Grille remplie comme il faut pour la fiche 'bon', avec des ecarts choisis par debut de question."""
            f, r = bon, []
            for rub, q in grille(contexte(t)[1][article]):
                v = (f.get(q) or paires(f["cotes_relevees"]).get(q, "")) if rub == "RELECTURE" else "non" if rub == "REJET" else "oui"
                r.append(dict(rubrique=rub, question=q, reponse=v, observation="" if rub == "RELECTURE" else "vu sur la capture"))
                for debut, modif in sauf.items():
                    if q.startswith(debut):
                        r[-1].update(modif)
            return r

        # --- import
        ok, refus, _ = essai()
        verifie("fiche complete acceptee", ok == [ident] and not refus)
        verifie("statut d'import", fiche()["statut"] == ATTENTE)
        verifie("vendeur tiers signale", fiche()["vendeur_tiers"] == "oui")
        seul = dict(preuve_fichier="", preuve_texte=texte)
        for k in (dict(date_releve=jour.strftime("%d/%m/%Y")), dict(expediteur="Amazon EU S.à r.l."), dict(expediteur="Amazon.fr"),
                  dict(preuve_fichier="c.jpg"), dict(preuve_fichier="c.pdf"), seul, dict(preuve_texte=texte),
                  dict(seul, preuve_texte=texte.replace("12,50 €", "12€50")),
                  dict(seul, vendeur="Amazon", preuve_texte=texte.replace("Expedie par Amazon. Vendu par Boutique", "Expéditeur / Vendeur Amazon")),
                  dict(seul, preuve_texte=texte.replace("Expedie par Amazon. Vendu par Boutique.", "\nExpéditeur\nAmazon\nVendeur\nBoutique\n")),
                  dict(seul, preuve_texte=texte.replace("Expedie par Amazon. Vendu par Boutique.", "Vendu par Boutique et expédié par Amazon.")),
                  dict(seul, preuve_texte=texte+" Livraison 4,90 €"), dict(titre_exact="Roulement 6001-2RS Ø12 à gorge")):
            verifie(f"accepte {k}", len(essai(**k)[0]) == 1)
        cotes = bon["cotes_relevees"]
        futur = (jour+datetime.timedelta(days=2)).isoformat()
        vieux = (jour-datetime.timedelta(days=AGE_MAX+1)).isoformat()
        for k, motif in (
                (dict(preuve_fichier=""), "sans preuve"), (dict(preuve_fichier="", preuve_texte="vu"), "sans preuve"),
                (dict(preuve_fichier="absent.png"), "absent de"), (dict(preuve_fichier="vide.png"), "moins de"),
                (dict(preuve_fichier="octet.png"), "moins de"), (dict(preuve_fichier="texte.png"), "ni PNG"),
                (dict(preuve_fichier="tronque.png"), "PNG"), (dict(preuve_fichier="petite.png"), "trop petite"),
                (dict(preuve_fichier="faux.pdf"), "PDF incomplet"), (dict(preuve_fichier="../besoins.csv"), "absent de"),
                (dict(seul, titre_exact="Peluche ours brun", preuve_texte="z"*80), "sans rapport"),
                (dict(titre_exact="Peluche ours brun"), "sans rapport"),
                (dict(seul, preuve_texte="z"*80), "ne contient pas le titre"),
                (dict(seul, preuve_texte=texte.replace("12,50", "19,90")), "ne contient pas le prix"),
                (dict(seul, preuve_texte=texte.replace("12,50", "112,50")), "ne contient pas le prix"),
                (dict(seul, preuve_texte=texte.replace("Prix : 12,50 €", "Prix : 19,90 € au lieu de 12,50 €")), "autre prix"),
                (dict(seul, preuve_texte=texte.replace("Expedie par Amazon. ", "")), "ne nomme pas l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("Expedie par Amazon", "Expédié par Boutique X")), "contredit l'expediteur"),
                (dict(preuve_texte=texte.replace("Expedie par Amazon", "Expédié par Boutique X")), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("Expedie par Amazon", "Expedie par Amazonia")), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("Expedie par", "Non expedie par")), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte+" Expedie par Boutique X"), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("Vendu par Boutique", "Vendu par Autre")), "contredit le vendeur"),
                (dict(titre_exact="Roulement 6001 C3"), "motif de rejet : C3"),
                (dict(date_releve="2001-01-01"), "plus de"), (dict(date_releve=vieux), "plus de"),
                (dict(expediteur="Amazon-Import GmbH"), "non expedie"),
                (dict(seul, preuve_texte=texte.replace("par Amazon", "par Amazon-Import GmbH")), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("par Amazon", "par Amazon Import")), "contredit l'expediteur"),
                (dict(seul, preuve_texte=texte.replace("Prix : 12,50 €", "19,90 € + 12,50 € de livraison")), "plusieurs montants"),
                (dict(titre_exact="Roulement 6001 C-3"), "motif de rejet : C3"), (dict(titre_exact="Roulement 6001 C 3"), "motif de rejet : C3"),
                (dict(titre_exact="Roulement 6001ZZC3"), "motif de rejet : C3"), (dict(titre_exact="Roulement 6001 C\u200b3"), "motif de rejet : C3"),
                (dict(titre_exact="Roulement 6001 \u04213"), "hors alphabet"), (dict(vendeur="B\u043eutique"), "hors alphabet"),
                (dict(preuve_fichier="blanc.png"), "uniforme"), (dict(preuve_fichier="blanc.jpg"), "uniforme"),
                (dict(preuve_fichier="vide.pdf"), "uniforme"),
                (dict(vendeur="B"), "vendeur tronque"), (dict(seul, vendeur="Bout"), "contredit le vendeur"),
                (dict(seul, preuve_texte=texte.replace("Vendu par Boutique. ", "")), "ne nomme pas le vendeur"),
                (dict(cotes_relevees=cotes.replace("=350", "=-350")), "cote negative ou nulle : longueur_mm"),
                (dict(cotes_relevees=cotes.replace("0.4", "0")), "cote negative ou nulle : masse_kg"),
                (dict(disponibilite="Actuellement indisponible."), "article indisponible"), (dict(disponibilite=""), "disponibilite absente"),
                (dict(seul, preuve_texte=texte.replace("En stock", "Temporairement en rupture de stock")), "article indisponible"),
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
                (dict(id_article="A002", cotes_relevees="norme=aucune"), "cote exigee manquante : norme"),
                (dict(cotes_relevees=cotes.replace("0.4", "400 g")), "cote non numerique"),
                (dict(cotes_relevees=cotes+" | alesage_mm=13"), "cote en double"),
                (dict(titre_exact="Exemple de roulement"), "demonstration")):
            ok, refus, _ = essai(**k)
            verifie(f"refuse {k} : {refus}", not ok and len(refus) == 1 and any(motif in m for m in refus[0][2]))
            verifie(f"rien d'ecrit pour {k}", not lire(imp)[1])
        vierge = lignes_modele(contexte(t)[1])
        verifie("modele vierge ignore", essai(vierge[0]) == ([], [], 1))
        ecrire(t/"in.csv", MODELE, [bon, bon])
        verifie("doublon refuse", importer(t, t/"in.csv", "Alice")[1][0][2] == ["fiche en double"])
        refuse("importateur vide", lambda: importer(t, t/"in.csv", " "), "importateur absent")
        ecrire(t/"in.csv", MODELE[:-2], [])
        refuse("colonnes absentes", lambda: importer(t, t/"in.csv", "Alice"), "colonnes absentes")

        # --- meme produit ou meme preuve pour deux articles
        autre = dict(bon, id_article="A003", id_besoin="B003")
        (cap/"copie.png").write_bytes(png())
        (cap/"d.png").write_bytes(png(4))
        url2 = "https://www.amazon.fr/dp/B0ZZ12CD34"
        for nom, k, motif in (("meme produit", dict(preuve_fichier="d.png"), "produit deja"), ("meme capture recopiee", dict(url=url2, preuve_fichier="copie.png"), "preuve deja"),
                              ("autre produit, autre capture", dict(url=url2, preuve_fichier="d.png"), "")):
            imp.unlink()
            ecrire(t/"in.csv", MODELE, [bon, dict(autre, **k)])
            ok, refus, _ = importer(t, t/"in.csv", "Alice")
            verifie(f"{nom} : {refus}", (len(ok) == 1 and motif in refus[0][2][0]) if motif else len(ok) == 2)
        f1, f2 = lire(imp)[1]
        ecrire(imp, SORTIE, [f1, dict(f2, url=f1["url"], id_fiche="A003-B0AB12CD34")])
        verifie("meme produit decele au controle", sum("produit deja" in e for e in controler_fiches(t)[1]) == 2)

        # --- validation
        essai()
        for nom in ("Alice", " ALICE ", "a-lice", ""):
            refuse(f"verificateur {nom!r}", lambda: valider(t, ident, nom, reponses()), "importateur")
        refuse("fiche inconnue", lambda: valider(t, "X", "Bob", reponses()), "fiche inconnue")
        refuse("grille vide", lambda: valider(t, ident, "Bob", []), "grille")
        refuse("critere de rejet omis", lambda: valider(t, ident, "Bob", reponses()[:-1]), "grille")
        refuse("critere sans reponse", lambda: valider(t, ident, "Bob", reponses({"jeu C3": dict(reponse="")})), "sans reponse")
        refuse("indispensable inconnu", lambda: valider(t, ident, "Bob", reponses({"matiere": dict(reponse="inconnu")})), "sans reponse")
        refuse("sans observation", lambda: valider(t, ident, "Bob", reponses({"lot en": dict(observation="")})), "observation")
        refuse("relecture incomplete", lambda: valider(t, ident, "Bob", reponses({"masse_kg": dict(reponse="")})), "relecture incomplete")
        (cap/"c.png").write_bytes(png(2))
        refuse("capture remplacee avant validation", lambda: valider(t, ident, "Bob", reponses()), "modifies depuis l'import")
        (cap/"c.png").write_bytes(png())
        retouche(importateur="Carole")
        refuse("importateur retouche", lambda: valider(t, ident, "Alice", reponses()), "modifies depuis l'import")
        essai()
        retouche(date_releve="2001-01-01")
        refuse("releve de 2001 a la validation", lambda: valider(t, ident, "Bob", reponses()), "plus de")
        essai()
        verifie("controle d'une fiche en attente", controler_fiches(t) == ({}, []))
        verifie("validation", valider(t, ident, "Bob", reponses({"souhaitable": dict(reponse="inconnu")}))[0] == VALIDEE)
        verifie("statut limite au releve", fiche()["statut"].startswith("RELEVE_") and "non etablies" in fiche()["constat"])
        verifie("fiche validee controlee", list(controler_fiches(t)[0]) == [ident] and not controler_fiches(t)[1])
        refuse("deja traitee", lambda: valider(t, ident, "Bob", reponses()), "deja traitee")
        ecrire(t/"in.csv", MODELE, [bon])
        importer(t, t/"in.csv", "Alice")
        verifie("reimport identique conserve", fiche()["statut"] == VALIDEE)
        bonne = fiche()
        (cap/"c.png").write_bytes(png(2))
        verifie("capture remplacee apres validation", "modifies" in "".join(controler_fiches(t)[1]) and not controler_fiches(t)[0])
        (cap/"c.png").write_bytes(png())
        for k in (dict(prix_ttc_eur="1.00"), dict(verificateur="Alice"), dict(verificateur="Zoe"), dict(grille=""), dict(grille="[]"),
                  dict(date_validation="2001-01-01"), dict(constat="tout est bon"), dict(statut="VERIFIEE"), dict(expediteur="Boutique")):
            ecrire(imp, SORTIE, [dict(bonne, **k)])
            verifie(f"retouche decelee {k}", controler_fiches(t)[1] and not controler_fiches(t)[0])
        ecrire(t/"in.csv", MODELE, [dict(bon, prix_ttc_eur="13")])
        importer(t, t/"in.csv", "Alice")
        verifie("reimport modifie remet en attente", fiche()["statut"] == ATTENTE)
        essai()
        retouche(statut=VALIDEE)
        verifie("statut force a la main", controler_fiches(t)[1] and not controler_fiches(t)[0])
        retouche(statut=VALIDEE, verificateur="Bob", date_validation=AUJ)
        verifie("statut et verificateur forces", controler_fiches(t)[1] and not controler_fiches(t)[0])
        for nom, sauf in (("relecture divergente", {"longueur_mm": dict(reponse="305")}), ("titre relu different", {"titre": dict(reponse="Peluche")}),
                          ("expediteur relu different", {"expediteur": dict(reponse="Boutique X")}), ("mauvaise nature", {"L'article": dict(reponse="non")}),
                          ("critere de rejet present", {"jeu C3": dict(reponse="oui")}), ("indispensable absente", {"matiere": dict(reponse="non")})):
            essai()
            verifie(nom, valider(t, ident, "Bob", reponses(sauf))[0] == REJETEE and controler_fiches(t) == ({}, []))
        for faux in ("alesage_mm=10", "longueur_mm=299", "serie=ER16"):
            n, v = faux.split("=")
            essai(cotes_relevees=re.sub(rf"{n}=[^ ]+", faux, cotes))
            verifie(f"hors exigence {faux}", valider(t, ident, "Bob", reponses({n: dict(reponse=v)}))[0] == REJETEE)
        essai(id_article="A002", cotes_relevees="norme=EN 999")
        verifie("autre norme", valider(t, "A002-B0AB12CD34", "Bob", reponses({"norme": dict(reponse="EN 999")}, "A002"))[0] == REJETEE)
        essai(id_article="A003", id_besoin="B003")
        verifie("SECURITE jamais validable", valider(t, "A003-B0AB12CD34", "Bob", reponses(article="A003"))[0] == SECURITE
                and controler_fiches(t) == ({}, []))
        imp.unlink()
        verifie("controle sans fiche", controler_fiches(t) == ({}, []))
        mauvaise = dict(art, variantes_admissibles="autre {alesage_mm=10} ; sans cotes ; chiffree 12 {} ; voir A999 ; x {inconnue=1}")
        verifie("variantes incoherentes decelees", len(variantes_incoherentes({"A001": mauvaise})) == 5)

        # --- liste_courses.py : une ligne Amazon VERIFIEE exige une fiche relue et intacte
        d = t/"liste"
        d.mkdir()
        for n in ("besoins.csv", "classement.csv", "achats-castorama.csv", "achats-amazon.csv", "l10-nomenclature.csv", "liste_courses.py",
                  "importer_fiches.py"):
            shutil.copy(BOM/n, d/n)
        (d/PREUVES).mkdir()
        (d/PREUVES/"c.png").write_bytes(png())
        reel = dict(art, id_besoin="B098")
        ecrire(d/"amazon-a-verifier.csv", list(art), [reel])
        ent, achats = lire(d/"achats-amazon.csv")
        ligne = dict.fromkeys(ent, "") | dict(
            id_besoin="B098", module="m", designation_exacte="Roulement", nombre_de_lots="1", vendeur="Boutique", expediteur="Amazon",
            url_directe=bon["url"], prix_ttc_eur="12.50", cout_total_eur="12.50", statut_commercial="VERIFIEE", attente_architecture="non")

        def liste(**k):
            ecrire(d/"achats-amazon.csv", ent, achats+[dict(ligne, **k)] if k is not None else achats)
            c = subprocess.run([sys.executable, "-B", str(d/"liste_courses.py")], capture_output=True, text=True)
            return c.returncode, (d/"liste-courses.md").read_text()

        code, md = liste()
        verifie("achat Amazon VERIFIEE sans fiche refuse", code == 1 and bon["url"] not in md)
        ecrire(t/"in.csv", MODELE, [dict(bon, id_besoin="B098")])
        importer(d, t/"in.csv", "Alice")
        verifie("achat Amazon sur fiche en attente refuse", liste()[0] == 1)
        valider(d, ident, "Bob", reponses())
        code, md = liste()
        verifie("achat Amazon sur fiche relue accepte", code == 0 and bon["url"] in md)
        for k in (dict(expediteur="Boutique"), dict(prix_ttc_eur="1", cout_total_eur="1"), dict(id_besoin="B001"), dict(vendeur="Autre"),
                  dict(url_directe="https://www.amazon.fr/dp/B0ZZ12CD34")):
            code, md = liste(**k)
            verifie(f"achat Amazon different de la fiche {k}", code == 1 and "| [Roulement]" not in md)
        (d/PREUVES/"c.png").write_bytes(png(2))
        verifie("achat Amazon, capture remplacee", liste()[0] == 1)
        ecrire(d/"achats-amazon.csv", ent, achats)
        (d/"fiches-amazon-importees.csv").unlink()
        col, cast = lire(d/"achats-castorama.csv")
        ecrire(d/"achats-castorama.csv", col, cast+[dict(ligne, id_besoin="B001", expediteur="", url_directe="https://www.castorama.fr/x")])
        c = subprocess.run([sys.executable, "-B", str(d/"liste_courses.py")], capture_output=True, text=True)
        md = (d/"liste-courses.md").read_text()
        verifie("avertissement et totaux separes gardes avec un composant chiffre", c.returncode == 0 and "Coût de la machine : INCONNU" in md
                and "jamais le coût de la machine" in md and "| Composants de la machine (partiel) | 12,50 €" in md)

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
    decisifs = ["A019", "A013", "A051", "A007", "A026", "A124", "A040", "A132", "A133", "A043"]
    verifie("articles decisifs en tete", list(articles)[:len(decisifs)] == decisifs)
    verifie("identifiants uniques", len(articles) == len(lire(BOM/"amazon-a-verifier.csv")[1]))
    verifie(f"variantes coherentes {variantes_incoherentes(articles)}", not variantes_incoherentes(articles))
    verifie("securite marquee dans le motif", all("SECURITE" in a["motif_blocage"] for a in articles.values() if est_securite(a, besoins)))
    verifie("modele vierge et a jour", lire(BOM/"fiches-amazon-modele.csv")[1] == [
        {c: l.get(c, "") for c in MODELE} for l in lignes_modele(articles)])
    erreurs = controler_fiches(BOM)[1]
    verifie(f"fiches reelles {erreurs}", not erreurs)
    print(f"autotest : {nb-len(echecs)}/{nb}" + "".join(f"\n  ECHEC {e}" for e in echecs))
    return 1 if echecs else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--modele", action="store_true")
    g.add_argument("--importer", metavar="FICHES")
    g.add_argument("--valider", metavar="ID_FICHE")
    g.add_argument("--grille", metavar="ID_FICHE")
    g.add_argument("--controler", action="store_true")
    g.add_argument("--autotest", action="store_true")
    p.add_argument("--importateur", default="")
    p.add_argument("--verificateur", default="")
    p.add_argument("--reponses", default="", metavar="GRILLE_REMPLIE")
    a = p.parse_args()
    try:
        if a.autotest:
            return autotest()
        if a.modele:
            ecrire(BOM/"fiches-amazon-modele.csv", MODELE, lignes_modele(contexte(BOM)[1]))
            return 0
        if a.grille:
            art = contexte(BOM)[1].get(a.grille.split("-")[0])
            if art is None:
                raise ValueError("article inconnu")
            w = csv.writer(sys.stdout, lineterminator="\n")
            w.writerows([GRILLE]+[[r, q, "", ""] for r, q in grille(art)])
            return 0
        if a.controler:
            valides, erreurs = controler_fiches(BOM)
            for e in erreurs:
                print(f"ERREUR {e}")
            for i, f in valides.items():
                if (datetime.date.today()-date(f["date_releve"])).days > AGE_MAX:
                    print(f"AVERTISSEMENT {i} : prix releve il y a plus de {AGE_MAX} jours, a relever de nouveau")
            print(f"{len(valides)} releves relus et intacts, {len(erreurs)} en erreur")
            return 1 if erreurs else 0
        if a.valider:
            statut, constat = valider(BOM, a.valider, a.verificateur, lire(a.reponses)[1])
            print(f"{a.valider} : {statut} ; {constat}")
            return 0 if statut in (VALIDEE, SECURITE) else 1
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
