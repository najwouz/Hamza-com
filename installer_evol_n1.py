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
EMPREINTE = "6600dd6adfa5709ec12b05ba870154653f709a9c462f7b2a7d6718c1ab6a579a"

_PAYLOAD = {
    "js": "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",
    "css": "eNqlktFOwjAUhu99iiNGTYiFLoERRjQRkZcwXpT1sDbp2qUrGwnhgbj3DfZidsgMm4aYeNme8/39T/8z7MOLUUZrzIHfV4fCqI2TRgP3F46tFLLNFhbVIas+XA538KoTlmCK2p/6w6sBZ46RYyM4MUDPEx3ADkohHZI8YzFGoE1pWTaDfbufN/2kYMoza6MdKVEmwkUwofQCkJncA7G3biO4oeNpGE7hWqaZsY5pd4HUmJyR8wkd0bBDCpeqty9a+FEfe7lJVxZ77/AnN6PlIngO/qvZ9rlchvNw0dG8GvabjMAHItFCIXNZC+VM+0Crw1qqY1idrL5faZJ7gAtV7o1kjHOpE6JwXYeTbVtemqo9Zdcp7y++jYyDs5FiuSOxkMqfxM8NsilTM1BSIxGnFQkGwfgo3ihimvl5601SuCVcWozrZY7qb9ykuuupgz0Bl4WHU6lJKbkTEdAWcroMKL39jT8Pctdt/gSkoyig",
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
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/evol_n1.css?v=2">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/40_evol_n1.js?v=2"></script>' + nl + html[i:]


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
