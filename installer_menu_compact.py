# -*- coding: utf-8 -*-
"""
installer_menu_compact.py : menu de gauche visible en entier, sans barre de défilement.

  • Les espaces entre les rubriques du menu sont réduits juste ce qu'il faut pour que tout le menu
    tienne dans la hauteur de l'écran (par paliers : espaces, hauteur des lignes, puis taille du texte).
  • Sur un grand écran où tout tient déjà, rien ne change.
  • Stable : même taille de menu sur tous les écrans de COMPASS ; recalculé seulement si la fenêtre change de taille.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_menu_compact.py            -> installe
    py installer_menu_compact.py --annuler  -> retire les ajouts

  1. crée     static/js/41_menu_compact.js, static/css/menu_compact.css
  2. modifie  templates/index.html (feuille de style + script) ; sauvegarde dans _sauvegarde_menu_compact/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_menu_compact")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "664557095b3bd31c21d6914ec2c539cb716bdc4db374c1480d7c525cc5bfee22"

_PAYLOAD = {
    "js": "eNqtVtFu2zYUfe9X3GJAJTWO6nToHuJmQ5plWIEGKZq+DMMeaIm22dKkS1JO3DX/ssemv+Ef27mkJCvNsgFDg0aNRPLy8J5zz+WTx3T0LX4eENHJ+dnr44sLOqSlNA3VkuaiqRaS1sqrqZYkDf4FJd2IvDCepsI5yfPq7c1MaYllgQOdG3LSe8mjWnpyzdSpDw3+WgmHX40QnnLpV6LCR6zCxH7SiFaN8rQQTZCNQ3hPWs0NBjh2HAtCaeCpGwryKsiC3jX+Q5Nt/6JKEmJQsE3A1ukgQGwMZjNkLQaBSWfbm8oJU3LkiyD4kIf9urlwPEfQcvtlKbtNPZYivI8nS8s9x+qyN8HZK6GrRm9vyMsmpYW84kgzabZf+LTVQph5zF0KGxF8Eybp8ZMH+awxVVDWUF7QnwidNR7Ig1NVyCZ4X4OH18evXp6+uaAjesaf+iVGrHkVjhEaZ6i2VcMnKJFXt7mQWlbBujz7zqtaQgE8PysmdI0YTx7TSoNTqpVfWRNF0+UiZe6r/A8ykstABtu3s1YC6RGzmaoWWFvQISeImBu3vfGNDiKQ9InkSA/g6ci9tyr0zJJt1tIFTsrgiABuwW1uUnZSPgQfCNnoDzyX4TSx92Lzss6z9sBZMSIcAQrH5PEkrlczyuP6go6dE5ty5WywYbOS5cy6U1EtSuRBpzlltVC6dtKMdojyqoOSglUsBjL06RNVZWUNVGI88BYtLZN2LgNHFo4IYE/scoXU1hdhoyUCTgbxfChX1qu4F0fOxNRbjdkZb3FndKauZN0NMZlabNIIKJLZ1yjadOwdAaydzbwMv0o1X4Q0ft0iYaxMPtCmXP9EZyIsyqW4ysej9I2T/sI2plZmfgKfMOEN9JYXZbAr2qNLZWp7WfrKWa1/gyo6Ajh2FB2Ct5MUit4lHLSfNt5vkaY1UGunRWhKto7CyY721yQXyBFte7OSBv4RZOcaQblU10nFldUW2xVJZwmOAxRz33lGME/Wj+ODje6h0LSJ+1dJmXvllITUEvJaOIb7kFXVaF20+/cE4HUE9u5L/9SGYJdc5gMyu1QdxWD76TBgybQEvY1v8Hwvf9FWhKhCUXPwFzEeC2zcBmztpov5Y0vnHh3weOsu7NFKqwBrjT6degnB3WcCVc/lv+QA6DKJMCbHoxfFpLwTS6GiWWMzC9rR0NDC1Pazi80tmTKvqlv7KMqk8JeaTMZ2M/D2WsZe9HF742wynn+0+LUTqlNKJ7fcyZo/MiwTdTSijxb5LZOA1n2bZIsZ9etav+lpRtFKl78futh06GBTW29SdiEZynlcYfxggv+eH3UdAG97exBEWWnh/SsFloKdzyHAjCtgPzby/QxUqBGvh4Tet6T1IN93JPXYEg/5EJvhiuDusjPNh9HiHkLEUW2pXG/byyXkjfbQbvW871uPHg18vGhz0c6Caoo7iDruBqgYQiwB2GF+r28g9QU2ftrh6s+WAO7YuRuhTVPEBqXfWnndMr1UpgvApTm53amWfMnaIf7vzW6Da2eh6k7XSDCzK7Egz2CD6qPMhqbBnlFpKdxbiBM3qLxDxsB3IOEm3YRdSkf09Nl44A8o1t21T7zDZFhsugDyxantGEtbN/F15baf+UrFVePmyVoPCaDWKC81U3J4lcqURr03ob9lwvvFGnXLd4aBA/d6G5HhujDoOOb2PeYYDpqVmLQ/DTDQ+JeXMR/oSFlRamnmYbFrNKwYw9prE3vW4CaC2edTIMFVo4AZXdLXX+9cyDqIV7FJ/B9Iw+5+lXx9ygTGk14NlBZ1xl24tAlNjjggmrsGy+GQgmskelAzBScyvfY8/v5sDAM6iM/vx/z8IT4P8Bz/0bWiwfkCgxhIJOEYUejFwXgYdW9TTop6A2tHe413DPQK7hG4ZvRT7ur35/Ozk9grwitMx21l1BcLdpLay0HxTB5cF/z8G+mOTO0=",
    "css": "eNqtVV1SwjAQfvcUK75otUVKQX6UG3gCx4e0XSEzbRKT1BEZD8Q5vJgpgkIpXZjxodNMNvn2+5lu2x48oiggRZiyIpkhaDQGtf5agmLaPRlHbeAyyZjbN6Ck+Vq6NyuszJnlrwXmKCyYQsN9LNP55Aq89lm5elrd8R5a7kDhl6Dot57hwvAUY4ct2BssXIc05WLqW6lGMFDvcM5zJbVlwo5/i7G0rt1+/fPoRhPw4No9C8iZnnLx06+zh7cCDLaAOn84gQPyYyuqrIcE62Et66YmBhPLpaiy7VeA1sVNn4hWE9Jq7gg11XrGBfoz5NOZdRSDsE5feJy+sFlfl9bXpfX1CX39Zn2d3hhepLC+4R/oNrpkuHWcuGO1jdI/GeWAhbfNFoa0hdE+3Zu9Qz3a54jwOSJ83rU5DHqkRVGd0cdxr+ZxerN1HnS7+uAGzbnVDKq256a2Fm48r6c0jCDOZAKF5Rk3zKIbyWhBcUzL+V5SApUVBhKZK5ZYsxnUdLA7SRzIdSWjS4ROfy1bBCYQKOfzv/wjDmlcL/yVSwtIuVEZm49ASIHl3W+JS3km",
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


RETRAITS = {"index.html": [r'^[ \t]*<link rel="stylesheet" href="/static/css/menu_compact\.css[^"]*">[ \t]*\r?\n',
                           r'<script src="/static/js/41_menu_compact\.js[^"]*"></script>[ \t]*\r?\n']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_menu_compact/manifeste.json absent).")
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
    print('\nMenu compact retiré (les autres installeurs sont conservés). Ctrl+F5 dans le navigateur.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "menu_compact.css" in html or "41_menu_compact.js" in html:
        raise ValueError("index.html contient déjà le menu compact.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/menu_compact.css?v=2">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/41_menu_compact.js?v=2"></script>' + nl + html[i:]


def verifier_integrite():
    texte = (JS + CSS).replace("\r\n", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_menu_compact.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("puis relance : py installer_menu_compact.py")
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
    crees = {"static/js/41_menu_compact.js": JS, "static/css/menu_compact.css": CSS}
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
    print("  - index.html : feuille de style menu_compact.css et script 41_menu_compact.js ajoutés")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_menu_compact.py --annuler pour tout défaire)")
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit.")
    print("Version légère : relance py generer_compass_leger.py (avec tes options habituelles).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
