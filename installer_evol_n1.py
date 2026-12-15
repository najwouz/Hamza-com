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
EMPREINTE = "4fb2e3b6e56d8d5f46ad728955f97cef7c5415fbfd48f3f085348a4c09865ae4"

_PAYLOAD = {
    "js": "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",
    "css": "eNrT11Jwzs/Jz8tLVTi0WsE1zN9HQV/BT9dQQVXh0G6FlNRihZLEpJzUxNIKBZfDKwsObykpVlBTcM1LT0xPzU3NA/K09Ln0UhJLEnXBChVKMvRSy/JzdPMMFaoVyjMyS1J1iwsSk1OtFPLyy4sSC6wVarkAS3IogA==",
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
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/evol_n1.css?v=1">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/40_evol_n1.js?v=1"></script>' + nl + html[i:]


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
