# -*- coding: utf-8 -*-
"""
installer_evol_n1.py : Dépôts & Engagements, évolution par rapport à la même période de l'année dernière.

  • Tableaux « Encours moyens cumulés » et « Encours fin de période », dépôts ET engagements :
      nouvelle colonne « EVOL / N-1 % » = (mois choisi de l'année N - même mois de N-1) / même mois de N-1
      la colonne existante devient « EVOL / DÉC. % » (évolution depuis décembre N-1, inchangée)
  • Calcul fait à partir des montants déjà affichés dans les tableaux.
    Version légère : prise en compte à la prochaine génération.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_evol_n1.py            -> installe
    py installer_evol_n1.py --annuler  -> retire les ajouts

  1. crée     static/js/40_evol_n1.js, static/css/evol_n1.css
  2. modifie  templates/index.html (feuille de style + script) ; sauvegarde dans _sauvegarde_evol_n1/
"""
import base64
import hashlib
import json
import os
import re
import shutil
import sys
import zlib

RACINE = os.path.dirname(os.path.abspath(__file__))
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_evol_n1")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "958799a94159b57e23e88260a109bce47291f8f932f8f6d5d2ae3dac9b3b2440"

_PAYLOAD = {
    "js": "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",
    "css": "eNqtlM2O0zAQx+/7FMOuxEeF26RNsmxWHFhKXwJx8NZuYsmxje02FYh34do7b5AXY5LdwiZUoQkcIvlj/uOf5z/ObALvtdRKcQfsRXXYabn1QitguODpveR0u4dldTDVD+/gOXxQGc14wRXOJrOLKaOekiYQfD7lqCcqhK9Q5sJz4gxd8xSULi01t/CtHc+O8WRHJWo2WnlScpHlPoXrIOgRGO1QsEZ0m8JVEN8kyQ08E4XR1lPle5SKZ0+Ud9dBFCQdZe4L+fFBneNV3146XdxbfvkJzqKJVsvwXfivOducq1Vylyw7OS9mk98eoSOCWwc74QQuOVijYxyq74+DtMnVGG25c9za6oBjQy1+spG+xHtUBwd063VBvfi8bYx+VRt9tRO8JIwbjcY/Qf7Fe+wBThl4m0rqPFnnQuIs/7MfbEHlLUihOMkfDQ+nYVzf6q8n1eychJj3NZwfzBDCUMaEyojkGzzwjdm3CnrctQ883e2zyeZDyOanyOJ+sngs2WII2eIUWdRP1t1uXrQTX9DzMJyO5o6GcEenuBf93Is+7rHU8RDq+D9TB+OrXbdkuhH2+IAHdUxLOMDfcSfGHeHpH02rDIVQpBTM51ikeWD2dWF+AmtMcDs=",
}


def _charger(nom):
    return zlib.decompress(base64.b64decode(_PAYLOAD[nom])).decode("utf-8")


JS = _charger("js")
CSS = _charger("css")


def lire(chemin):
    with open(chemin, encoding="utf-8", newline="") as f:
        return f.read()


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        f.write(texte)


def rel(chemin):
    return os.path.relpath(chemin, RACINE).replace("\\", "/")


def fin_de_ligne(texte):
    return "\r\n" if "\r\n" in texte else "\n"


def trouver(*candidats):
    for c in candidats:
        p = os.path.join(RACINE, *c.split("/"))
        if os.path.isfile(p):
            return p
    return None


RETRAITS = {"index.html": [r'^[ \t]*<link rel="stylesheet" href="/static/css/evol_n1\.css[^"]*">[ \t]*\r?\n',
                           r'<script src="/static/js/40_evol_n1\.js[^"]*"></script>[ \t]*\r?\n']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_evol_n1/manifeste.json absent).")
        return 1
    m = json.loads(lire(MANIFESTE))
    for r in m["modifies"]:
        p = os.path.join(RACINE, r)
        src = os.path.join(SAUVEGARDE, r)
        if not os.path.exists(p):
            if os.path.exists(src):
                shutil.copyfile(src, p)
                print(f"  restauré : {r}")
            continue
        actuel = lire(p)
        propre = _retirer_ajouts(r, actuel)
        if propre == actuel:
            print(f"  inchangé : {r} (aucun ajout de cet installeur trouvé)")
            continue
        if r.endswith(".py"):
            try:
                compile(propre, p, "exec")
            except SyntaxError as e:
                if os.path.exists(src):
                    shutil.copyfile(src, p)
                    print(f"  restauré depuis la sauvegarde : {r} (retrait ligne à ligne impossible : {e.msg})")
                continue
        ecrire(p, propre)
        print(f"  ajouts retirés : {r} (le reste du fichier, y compris les autres installeurs, est conservé)")
    for r in m["crees"]:
        p = os.path.join(RACINE, r)
        if os.path.exists(p):
            os.remove(p)
            print(f"  supprimé : {r}")
    shutil.rmtree(SAUVEGARDE, ignore_errors=True)
    print('\nColonne EVOL / N-1 retirée (les autres installeurs sont conservés). Ctrl+F5 dans le navigateur.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "evol_n1.css" in html or "40_evol_n1.js" in html:
        raise ValueError("index.html contient déjà la colonne EVOL / N-1.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/evol_n1.css?v=3">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/40_evol_n1.js?v=3"></script>' + nl + html[i:]


def verifier_integrite():
    texte = (JS + CSS).replace("\r\n", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_evol_n1.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("puis relance : py installer_evol_n1.py")
        return False
    return True


def installer():
    if not verifier_integrite():
        return 1
    if os.path.exists(MANIFESTE):
        print("Une version précédente est installée : retrait, puis réinstallation.\n")
        if annuler() != 0:
            return 1
        print()
    index = trouver("templates/index.html")
    if not index:
        print("Fichier introuvable : templates/index.html. Place ce script à la racine du projet, à côté de app.py.")
        return 1
    crees = {"static/js/40_evol_n1.js": JS, "static/css/evol_n1.css": CSS}
    try:
        nouveaux = {index: patcher_index(lire(index))}
        for r in crees:
            if os.path.exists(os.path.join(RACINE, r)):
                raise ValueError(f"{r} existe déjà")
    except Exception as e:
        print(f"[ARRÊT] {e}\nAucun fichier n'a été modifié par cette installation.")
        return 1
    modifies = [rel(p) for p in nouveaux]
    os.makedirs(SAUVEGARDE, exist_ok=True)
    for r in modifies:
        dest = os.path.join(SAUVEGARDE, r)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(RACINE, r), dest)
    ecrire(MANIFESTE, json.dumps({"modifies": modifies, "crees": list(crees)}, indent=2))
    for p, t in nouveaux.items():
        ecrire(p, t)
    for r, t in crees.items():
        ecrire(os.path.join(RACINE, r), t)
    print("Installation terminée :")
    print("  - index.html : feuille de style evol_n1.css et script 40_evol_n1.js ajoutés")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_evol_n1.py --annuler pour tout défaire)")
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit.")
    print("Version légère : relance py generer_compass_leger.py (avec tes options habituelles).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
