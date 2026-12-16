# -*- coding: utf-8 -*-
"""
installer_eer_plafond.py : Focus EER, règle « EER activées ≤ EER brutes ».

  • Si le nombre d'EER activées dépasse le nombre d'EER brutes (cas du filtre TPE),
    la carte « EER activées » affiche la valeur des EER brutes.
  • Le taux d'activation utilise cette valeur : il ne dépasse jamais 100 %.
  • Tous les autres chiffres de l'écran restent inchangés. Fonctionne aussi dans la version légère.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_eer_plafond.py            -> installe
    py installer_eer_plafond.py --annuler  -> retire les ajouts

  1. crée     static/js/42_eer_plafond.js, static/css/eer_plafond.css
  2. modifie  templates/index.html (feuille de style + script) ; sauvegarde dans _sauvegarde_eer_plafond/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_eer_plafond")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "f755780d7c874a0efa935f939908ad6d8e080080cc6bcd61d778efec4be3abd4"

_PAYLOAD = {
    "js": "eNqtU01P20AUvOdXDIeSNVgm9EhKpbYKp7agwg0htF4/h0XO2tqPUBTyf4r6E3ojf6xv7TghVY/4YPn5zZsZz1sfHeD0La4BgC/n3y4+XV7iBGe1Cg6TyY8UdvVrWhEKQlPJsjaGZmQ8120fUnk9Xz2TiwSXGgw19Sy3PDHc6YOchwvN6tlqChYy7AJzGzyjhJIOde7I8hTknFSkLHXlGXl1MUnSKFRJKGk94eX3rgu8/EFjyRQRMpdVVOqtdgpZnP9K8DL8ZOl2Unpdm9agkpUKVa+syLPGmkboCobdrp4b6Rw/1EbhXs6kdjgejfAuaanfZBs4OBqIMhjVGhMJFkw9DKzqvNXKD8dcb/r9YqwoOiSgS4i9Ak9P8I8N1SUK7DHtsM7viccTWPLBGhTjFj6XFjlO8T3M8kiTEdnbLq8khfy304ZG3BtvxLQ700Z7EjLB/j42Zd6WEh+Rb0TPWxMZp6inRiyWKYoUC7xmPmE7yzX9a6vLQWeWnIu5n2IU326jyq006o6N9kFEcMm4B22K+iGLR4PsZ2ktuQnZrf91TGUXU8/HQS3a9uHhWvFD3HUCR/5Kz6gOXvSSKd5zZ7y2O26tdtxldnvb7ahgzT6GbfJT9rdddtxh/81lJpumehT+TrsU168XfZMpPoDSi+ubzFVaUcZntxLSTkP8QRl+nCRsZ9npTHc8sKC3gbrW/6NhyLRNPBG8h+7+F6WXYZY=",
    "css": "eNrT11Jwy08uLVZwdQ1SsFIoyElMy8/LS81NzStRSEmFCCcml2SWHV4J5GkkliaX5ikUl1TmpCoUJBaVZCaX5mSmFmkqaOlzAQDIjxnv",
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


RETRAITS = {"index.html": [r'^[ \t]*<link rel="stylesheet" href="/static/css/eer_plafond\.css[^"]*">[ \t]*\r?\n',
                           r'<script src="/static/js/42_eer_plafond\.js[^"]*"></script>[ \t]*\r?\n']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_eer_plafond/manifeste.json absent).")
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
    print('\nPlafonnement des EER activées retiré (les autres installeurs sont conservés). Ctrl+F5 dans le navigateur.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "eer_plafond.css" in html or "42_eer_plafond.js" in html:
        raise ValueError("index.html contient déjà le plafonnement des EER.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/eer_plafond.css?v=1">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/42_eer_plafond.js?v=1"></script>' + nl + html[i:]


def verifier_integrite():
    texte = (JS + CSS).replace("\r\n", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_eer_plafond.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("puis relance : py installer_eer_plafond.py")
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
    crees = {"static/js/42_eer_plafond.js": JS, "static/css/eer_plafond.css": CSS}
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
    print("  - index.html : feuille de style eer_plafond.css et script 42_eer_plafond.js ajoutés")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_eer_plafond.py --annuler pour tout défaire)")
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit.")
    print("Version légère : relance py generer_compass_leger.py (avec tes options habituelles).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
