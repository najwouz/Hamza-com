# -*- coding: utf-8 -*-
"""
installer_page_garde.py : nouvelle page de garde COMPASS (Overview), même photo et mêmes couleurs.

  • Bannière : logo COMPASS + étiquette RETAIL, « Piloter la performance. Anticiper. Décider. Agir. »,
    « La donnée au service de la performance et du pilotage stratégique. »
  • Chiffres clés en bande sur la photo (valeurs reprises en direct de l'accueil ; un chiffre sans valeur n'est pas affiché).
  • « Une vision 360° de la performance » : une tuile par rubrique du menu ; clic = ouvrir l'écran
    (ou choisir parmi les écrans de la rubrique). Une rubrique ajoutée au menu crée sa tuile toute seule.
  • Le HTML d'origine n'est pas modifié (il est masqué et réutilisé) : --annuler remet l'ancienne page de garde.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_page_garde.py            -> installe
    py installer_page_garde.py --annuler  -> retire les ajouts

  1. crée     static/js/43_page_garde.js, static/css/page_garde.css
  2. modifie  templates/index.html (feuille de style + script) ; sauvegarde dans _sauvegarde_page_garde/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_page_garde")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "60fac854da9336eeec95f16c21623af91ece8d5ebe15e86823be8985d49bebcc"

_PAYLOAD = {
    "js": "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",
    "css": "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",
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


RETRAITS = {"index.html": [r'^[ \t]*<link rel="stylesheet" href="/static/css/page_garde\.css[^"]*">[ \t]*\r?\n',
                           r'<script src="/static/js/43_page_garde\.js[^"]*"></script>[ \t]*\r?\n']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_page_garde/manifeste.json absent).")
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
    print('\nNouvelle page de garde retirée, ancienne page remise (les autres installeurs sont conservés). Ctrl+F5 dans le navigateur.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "page_garde.css" in html or "43_page_garde.js" in html:
        raise ValueError("index.html contient déjà la nouvelle page de garde.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/page_garde.css?v=1">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/43_page_garde.js?v=1"></script>' + nl + html[i:]


def verifier_integrite():
    texte = (JS + CSS).replace("\r\n", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_page_garde.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("puis relance : py installer_page_garde.py")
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
    crees = {"static/js/43_page_garde.js": JS, "static/css/page_garde.css": CSS}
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
    print("  - index.html : feuille de style page_garde.css et script 43_page_garde.js ajoutés")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_page_garde.py --annuler pour tout défaire)")
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit.")
    print("Version légère : relance py generer_compass_leger.py (avec tes options habituelles).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
