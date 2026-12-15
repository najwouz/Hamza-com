# -*- coding: utf-8 -*-
"""
installer_photo_profil.py : photo de profil dans COMPASS.

  • Menu du compte (cercle en haut à gauche) : « Ajouter ma photo » / « Changer ma photo » / « Recadrer ma photo » / « Retirer ma photo ».
  • Fenêtre « Ajuster ma photo » : glisser pour placer la photo dans le cercle, zoom au curseur ou à la molette.
  • La photo remplace l'initiale dans le cercle ; chaque utilisateur met et ne voit que SA photo.
  • Photos rangées dans photos_profil/ (racine du projet), hors du dossier static : visibles seulement après connexion.
    Recadrées en carré 256 x 256 et réenregistrées en JPEG (JPG, PNG ou WEBP acceptés, 5 Mo maximum).
  • Version légère : rien ne change (initiale habituelle).

À placer à la racine du projet (à côté de app.py), puis :
    py installer_photo_profil.py            -> installe
    py installer_photo_profil.py --annuler  -> retire les ajouts

  1. crée     routes/photo_profil.py          (routes /api/profil/photo : lire, envoyer, retirer)
              static/js/39_photo_profil.js    (cercle du compte + menu)
              static/css/photo_profil.css
  2. modifie  templates/index.html            (feuille de style + script)
              app.py                          (blueprint photo_profil enregistré)
  3. sauvegarde les fichiers modifiés dans _sauvegarde_photo_profil/ ; rien n'est écrit si une vérification échoue.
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_photo_profil")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "76699bde351ef10b3e351272ae203ea6a9ce4bd0b4cad3c0c3a51af7e14bfbc5"

_PAYLOAD = {
    "route": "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",
    "js": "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",
    "css": "eNqNVtF2ozYQfc9XTE9OT+Mc4wCJnQ08bdvkub8gkABthMRKwnGyJx+07Sf0bfNjHQlwbMDbxCe2Eczozp17R766hL8qZRVQBo1WBReQgGZ1I0jOQPzGJbecCAaUSAP4mTOdu8sWclU3lsHl1dl5ZmXQR3+DRhmMUdLlEcTyLUtBbZkuhHpKoOKUMpnC62HUqmkCEjQeCCYglHJZJhCmkJH8sdSqlTSB86Io4BdeN0pbIu1Pcpy3humgx44Zt9zwjAtun08AgHMf2F8FvC6PCiGZUaK1WAiXhlmP7IlTWyUQheGvKVSMl5UdrlT2heU2KDiu5K50rENpipA0obw1CazdY5QbpBkhZULljx4R1lAzY0jJjvYv+I7RFOkvbB+bKWtVnUD8qdmlYDV2p1AaF/xXpJ1dBPjgEuKw2S0QUkNyXz4ibxSXFsGwLZMWwUglsbIX5IuyXQJ3+JeewTH10ef4Pr5NsRyhdNeKFAolbWD4C8PCrx0Ov/DUc7EJ3V5DLyPEAZFHO+LC3fH7qV1gKkKdSkKIYnz+2gUFPlSXGbkIl+61ulkv+pp7fvrqYBUbYMSw5Tsj+7URvyuvCeF43nMT/ZTJcOFSXF3CH2MLNKI1UOLjFL627h0FRYqC5xWDVuJ9L8qLjGiNniL27bt2ltKsEfztO0PHWcIFrlQk47Zl+HXhfJUp+pxIZS9WhlOG4YFmtOUW7540Ty/L9QY5O/TKoNDJjZrL4CCor/GBybe/LcL98Q98/tIa1AvUpK/kx7/e9bhvTqg+IdZ3p+yVhe4IR572bY1Cp9MlRJslrDbx4sAahWAIiQheygALr1EvOXPqTcGh4sVzkKPocOn9xusRNEdPpjAWQY6nybueB32PtekFuxdx7EQZ3+yV3PN2feMkjPzsBibv4u3TVNNezhuv6Xis6fW0avceUK5xlnhiEWtbyxNslKRJvGl6Fxak5gJTcVkxze0cK5a7Bn87svHtxMafXMu6LQ0TRQcuMJbo2aQElTrK6UENRK//3Dxs7k5nFFyyYD9O0epzm7zgxPrwSTNuqYczP9xabRxItHKGo0C1eRWQnvxuSPpzBUFjS4aleXSJi9s6kIdJM1TRyXpOHzoHwur2nJ/g07w1MV9b9r9H2dzhdKxc98JjYdDskWHXTrqqta5zaBF8BnfgtHsyXq+Xw//qbvFx6C9K1Qj8I4Ogk354YMjuGB5L7sQmXDatdZIVfkbhJrnLHAzhv9+GN+FmVuteG2YK8wDRoc4N+s3m1czo8g5gkrpe6xInslWY4aYbx6e2zVr8DSDdWPP9m2tlh2E/v1wDo83E4rfO4pPDfBBu37FZJFK2Ak+G0WS9v3+IHsLpcJ0mUI/j2IHtox8ar2f/AdzOjNQ=",
}


def _charger(nom):
    return zlib.decompress(base64.b64decode(_PAYLOAD[nom])).decode("utf-8")


ROUTE = _charger("route")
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


RETRAITS = {'index.html': ['^[ \\t]*<link rel="stylesheet" href="/static/css/photo_profil\\.css[^"]*">[ \\t]*\\r?\\n',
                           '<script src="/static/js/39_photo_profil\\.js[^"]*"></script>[ \\t]*\\r?\\n'],
            'app.py': ['\\r?\\n[ \\t]*from routes\\.photo_profil import bp as bp_photo_profil[ \\t]*(?=\\r?\\n|\\Z)',
                       '\\r?\\n[ \\t]*app\\.register_blueprint\\(bp_photo_profil\\)[ \\t]*(?=\\r?\\n|\\Z)']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_photo_profil/manifeste.json absent).")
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
    print('\nPhoto de profil retirée (les autres installeurs sont conservés ; les photos déjà envoyées restent dans photos_profil/). Relance Flask puis Ctrl+F5.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "photo_profil.css" in html or "39_photo_profil.js" in html:
        raise ValueError("index.html contient déjà la photo de profil.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    if 'id="btn-profil"' not in html:
        print("  (attention : cercle du compte id=\"btn-profil\" non trouvé dans index.html ; la photo ne pourra pas s'afficher)")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/photo_profil.css?v=3">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/39_photo_profil.js?v=3"></script>' + nl + html[i:]


def patcher_app(py):
    if "bp_photo_profil" in py:
        raise ValueError("le blueprint photo_profil est déjà enregistré")
    nl = fin_de_ligne(py)
    i = re.search(r"^[ \t]*from[ \t]+routes\.bancassurance[ \t]+import[ \t]+bp[ \t]+as[ \t]+bp_bancassurance[ \t]*(?=\r?$)", py, re.M)
    r = re.search(r"^([ \t]*)app\.register_blueprint\(bp_bancassurance\)[ \t]*(?=\r?$)", py, re.M)
    if not i or not r:
        raise ValueError("lignes d'import / d'enregistrement de bp_bancassurance introuvables dans app.py")
    py = py[:r.end()] + nl + r.group(1) + "app.register_blueprint(bp_photo_profil)" + py[r.end():]
    return py[:i.end()] + nl + "from routes.photo_profil import bp as bp_photo_profil" + py[i.end():]


def diagnostiquer(avant, apres, chemin):
    try:
        compile(apres, chemin, "exec")
    except SyntaxError as e:
        try:
            compile(avant, chemin, "exec")
        except SyntaxError as e0:
            raise ValueError(f"{rel(chemin)} contient DEJA une erreur de syntaxe avant l'installation "
                             f"(ligne {e0.lineno} : {e0.msg}). Corrige-la d'abord ; l'installeur n'y touche pas.")
        raise ValueError(f"{e.msg} dans {rel(chemin)}, ligne {e.lineno} (l'erreur vient de l'ajout).")


def verifier_integrite():
    texte = (ROUTE + JS + CSS).replace("\r\n", "\n").replace("\r", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_photo_profil.py n'est plus identique a l'original (il a ete modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("sans l'ouvrir pour le modifier ni le copier-coller, puis relance : py installer_photo_profil.py")
        return False
    return True


def installer():
    if not verifier_integrite():
        return 1
    retire = os.path.exists(MANIFESTE)
    if retire:
        print("Une version précédente est installée : retrait, puis réinstallation.\n")
        if annuler() != 0:
            return 1
        print()
    index = trouver("templates/index.html")
    app_py = trouver("app.py")
    manquants = [n for n, p in (("templates/index.html", index), ("app.py", app_py)) if not p]
    if not os.path.isfile(os.path.join(RACINE, "auth.py")):
        manquants.append("auth.py")
    if manquants:
        print("Fichiers introuvables : " + ", ".join(manquants))
        print("Place ce script à la racine du projet, à côté de app.py.")
        return 1
    crees = {"routes/photo_profil.py": ROUTE, "static/js/39_photo_profil.js": JS, "static/css/photo_profil.css": CSS}
    try:
        nouveaux = {index: patcher_index(lire(index)), app_py: patcher_app(lire(app_py))}
        diagnostiquer(lire(app_py), nouveaux[app_py], app_py)
        compile(ROUTE, "routes/photo_profil.py", "exec")
        for r in crees:
            if os.path.exists(os.path.join(RACINE, r)):
                raise ValueError(f"{r} existe déjà")
    except Exception as e:
        print(f"[ARRÊT] {e}\nAucun fichier n'a été modifié par cette installation.")
        if retire:
            print("ATTENTION : la version précédente a été retirée juste avant : le projet est revenu à son état d'ORIGINE.")
        return 1
    try:
        import PIL  # noqa: F401
        pil = True
    except ImportError:
        pil = False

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
    os.makedirs(os.path.join(RACINE, "photos_profil"), exist_ok=True)

    print("Installation terminée :")
    print("  - index.html : feuille de style photo_profil.css et script 39_photo_profil.js ajoutés")
    print("  - app.py : blueprint photo_profil enregistré")
    for r in crees:
        print(f"  - créé : {r}")
    print("  - dossier des photos : photos_profil/")
    if not pil:
        print("  (Pillow n'est pas installé : les photos JPG, PNG et WEBP sont gardées telles quelles, recadrées à l'affichage. Optionnel : py -m pip install pillow)")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_photo_profil.py --annuler pour tout défaire)")
    print("Relance Flask (le backend Python a changé), puis Ctrl+F5. Menu du compte : « Ajouter ma photo ».")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
