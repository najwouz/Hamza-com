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
EMPREINTE = "4cc0e10c3e68a19fc5355880472518ffe5efd6625f276fc7a791347081867054"

_PAYLOAD = {
    "route": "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",
    "js": "eNq1Wu9yG7cR/+6ngNlM7mhTR0l1ZlLRtCex5cQZO1Ij120aZzzgESRPun/B4ShRjmb6KP3USdpH6Lf4Tfok/S2Aw+FISnI7iccj3gGL3cVi/+OG99j41/h3hzH25Ojl8WcnJ+yAlYtCFWwqWCmLWZKyMBYyTgWb1iwuslKJARM5W/Ba0VAm8rpPCF7ioYUBnl/+xZ4seD4XkmXcYv3l32xIE98IlcjuRETQP9SC1SpJk4orUUuWC7YsEsVovLKwEVE74Xlllx6wNEjyRCUcTC74JFG1SFMRsddCVkmRs/T9z/P3P0niSSZgHUhjzRgLS17RTishlyDX16h/FZGye8M74azOY0UchH32DqiDugItJZNYBSO8JzMWTou4hgxVNBfqMBX0+Pnq+TQMSI68qnZSAQnuTIs8F6IK+n0mhaplTuuXXLI/ffPi7fGXR6+O2JgFQ14mQ3NsQy2coAHjx1pWYzbjaYUTLCanQuE1r9N0dAdAjtePwmQKdi0Zdh1/ABqxq85KPpsl8ULIcJIWE7NjQ3wCQh+FwUTlO4a5oD/SkySAuxN/S2ZBks3NEr0Ju2gHo/5CvQXiFCKIpFgWZ+IIQ7HCu50cdfcJfpvFPovMQRGmWAroXotJQ44soGYYfLRLmWXWycmst6IKA49pCxwlUzqrja2N9CRPiZEgaJdMIl6WIp8+WSQp5A7izdzVnRZpJWOs0xtppidRnEKDXiSVivgUKlWWO3zH6IXFccUE1MFthrand0cYpciKpQj729DZuW0Y9V+nbnfvkvzak5X2XMsdaVwA1mmyEloQVWoFw50mVZnyFSAtmseQB4w3yItcBC0ufuqQ8dO6Ui0yftrH7P+ILnbYjHdw2OI+iyNsXekTiJS4UE+KXOF4OzjXnZ2m8dlpUSt/kOh1zQbUJNaFjU5Zw5sJFS/C1rzvs+CxGgf4fQr9ivLiPOwPoP3QtylYgferQK/imdgpZDJP8mDAYg571DvdqVQhRcCu+vY0I7UQueehpGfzMirOsCMZ0dmBr4PGfK5bTKbkmT/7+GNoS5VcCmCZ2OV9f33MaXMd/4jZTdlkoqr4XITKdyeZOyg73XEnWWub2Q12OU2WdL5ZY40tskbf3cpJMV11bDDr6Hq2phGKsK5Z3jKpkknqGEU45fJVkgkoR5hFb5Xm5C2troRqJrriybaYX4uWXQ3Y7z/Z3d0iQ5Evi9UWrzyjjefinD0rZAad4jB1DNqdWt8LJaJ1A+uvotPSubPmbIJDEEgojKZWyf/zt380QNuVmfQ2E2pRTKGcx0cnr4gMpHwA+oMbNPpD1fe0KvKwv1XLLMy7K1LHdSynBKG1iEygz9RCFudaRodSFjI8jQT9sh9/ZGGAR0pRyCLJc3FVV32t5DcYiseBM/tbwJ2YjaMRuRRz6IB8/7OIghuNSmxZnmuFaFGQj8IGRGThzAa2+KgCqtb6KB2k8/KmuJeXtXKGmZeRWpWCLA3hTlCswxCPY1HqcJdkoD08LcV8YB7LvHk6F5MyaNHAnA6XoEB2IHLILzDeGhq0nm45RQcFWkqUK/JN7uW73e87kX3WTUXM6Mx4skdsf5fdY3u7+w/szxbxKlmULC1qCWsIAf+ygOe/SLI66+vDsthd5Cb2aplek3rM4OBNdkEq+JzE0YZjCtFFnhaczLirMjGfIrJSJB8QdjrT7iqjxevLtuVRZrnb5RPByMkniGj5m0BUilEGXSOj1ofFUuOQjGKONtITYLOe01OMOE3is7BVuuE99kzk7/+pkLFDjLQZQn3A5sCOTJ2VkC+bvv8ZUR2lCfxFLSuyxALVSJEKhepDg1wWRUbzZZ1UVHQcNnoPHKg3DHcvmgqENgOkcVGXZBdTKjBQUOR8mcxNMRLGXMJm2Cd7++yC/g7YV8eHXyDVWHJ4/jQgT5tElPr7prN2GJ4FvYZI9j/dHbEP/TccsmnCs/c/adnUBjd7/3fQBueS523KzSuytpdcLSJoYPgadRedQw43JXn652SqFgO2NvqlSOYLikWaEomP7QFJKiwhEhFCT5kmjs4l5vcGEMeY7Q4YJVm3bIe2AF55SmdKW4Atm4NOjReARiFNRBAqpGK82WNYXjCzxX4bwIp8emuE19AE2QZ6q1GBP4fqSn756uULNrZKGzzEeqZD7riHRROUoaLHJBRs3MMhpMW8x7hM+E7KJyId9z4zKajL9HqP4FhdEr+OTiXYde/R+qKHQ4DduJAnU6z7QpvCpYu4RuHpTduE015Tug+MKVxCUUWsh1uLwRprNNHtxC/hOnpMp9Xj3jnp0AFFj9eUnJYXo4XWH3+o9+ghOTAUNeNej5HY53xCi3UZitku/oxXqPQxrDn5EH6KjEi4oQXEsZMleV0RkgRTFIYYxZ5xT1Kc6DFMj3t7PXLM494D2o4ox73daBdjS57WQs/6R/vXrWTK1FG5/dS0LyDwSa0UvILhyLz0fMAcubKQ0Azz8HBoYG5dWJz1HnkOrl23xltgB4zyX5/jkln02+KITp4CBhkLjkiuTkSKEIGcKIisYgQ6WgGIXtaBdBncuurtmPRhfad3qM/qe5c/ZOsBxLnXSSFzr3gy3J5TxF/zdgja2ineY5cDtugCGMfnQYw8ZNmF70jh5cJztsNe9+E797GlbLU+vWinGzwtiiQPs4tBu2CH3i4ocVx1YFYdGLyt+p2qwwmgFEkOD+lJoBHJ6LeQCB2FLqu1+WPRubF03b6wU8YPYG7RzK0vTsWM5nVY2oe4zvXvfQhiE5sqSh90YUFX/Q7yNamY2B/ml5TYXPqSfeAJFpELEJC91ctI2z+p8KiVa5OtNTCbGajJddcS0IYFhLNKPEOepsIOlb5LtZmxmE285wsh0g5endKLqESaBsinYsbrVBGLltgljipEy0Okin/LHrJdFOB70e6nyJ72IDd67Jti8R1lblWyRHtA+2LHC2mLybRce/AGFssiQd0rp8V5vsmoQwNiFwfgG6keVv8FKdmqff0W+n/AYAUYWyFrNKRQBx8b3E94CZUU2JYl9nx6u+gsKJXJm3zpXN8w5xJ+baJmLLrQFZFlFipnhxHhtJHa15UH9a0HterqzgfxWZcb6tM9gw/EE/M8XlOZG3A5oBkkZZyo8cuu9XdDTeBChwFe4+dMrKxOIEQtUS84M2oTYzPRHomIsIra7yw4rGJeIqI4zprVjuqmCLaQbBO8LWUjlR3bdQM+h2pzpXnRgdDnw0e7JRTaCB70b6Kpsd2CqDi7Gcc11e4JjlnXJmd4OIHRvx7o1uZ1aTJUZsmrtkcdO88et478xI8lcz0H+eie1wVw7E/b9XMqrdMTct2Ub/9uNpvBm5vRb7A9CpH4f4L/v02EQoOd6oiTrCjUIsnnf6x5migy3GCBJUELh3z03FTVujrbFo3usbPB1tijJ87ND/F55glQFZ9T49Trj5rWm6dF7R1Epz03Mv34W5o2kW34eW0TKMRu9Id+t7pu3dBGQwc6YEoPpz3aKdo7Fb8JYlp3ZuLmrpvpFm/rq026Knp9x2Py23Q8tnYf1gWiryOcOG7qWD49fHH46jD4/zqVnVa5bYyvnbfm5fb+Xqf/9Dwri0o3X6iWtrtx9aHFtK3BntfhluY6jW+7rMuo97l2S9LoCy57Mu+mR1DfLdvwbFm5g0o6C7x0IzvrHGiCHnASI84NGLkX/MzyrgJNbvBnpu4JvGurpvNoZ0bNTdbXOC8abziiCd0kSKbtYq8zgNrJLwGpzNVsUh5qCsGgXefXUmusvsKmvi6muNWg3fU9Tj80Srk6E3kS0uNjdB05mlQJdb3bi0MlVzagkQSKmXU/dFF/bK72daxtULto2wJoa2Za70BYW/uVQz/ziF25J6sK9srvqnu9lp11NEffKqAdA5qcXjYuywZN49lTFt7iaW79LB5IgR4RZLQ38NE4d9fvXkVaRM1dpEGkJK8WBlP3KwWNSA9ZNHzjitFeKm65y/SvG7+LB4wD2ffRrJCHvGPVF00WAgPq0/1Ujp6n+lwAUoQXxMHMhYmOll14yYk9BSVrsWnzU5GhkSm63XzyI2iTUv9Oj7Uc0cyqU2IbT2A8B9rp9+/bxQ/Zg13nDLyLLIthwPY/2XWKUtX45gI5gZAnmO+obns1Yt11E8F0c/gJfQpxQZyZVqJ7rajpJYVZTfbW3EmZ9rHrleVoliqOr0qo1vuhDnT/tKiXEHNtW5FmkWEntO1dzhypAbxPHtNR1BX8NIK4wn6zSUpY0Wmu6rKUSUZ9ZPqw5Sin1VIgDQHHP1VElHrmLevw9jWEoAaGJNDRdyuBmM3QzjPNUdP91M1e3t13mLqu/AB7SkhHoOskYWr2uY9b1hrTWw7ASwXOkToU59Hbt2X5jELh5kcaJtKRB7WwOmS2scI6nQbs7pqv8dGtE6NbVKu6rIO9Eyd05xjRgT7+2ZZgnOBLm3xuwUhRzVNEs4/9lwP7QrEtCDpZKUIghVjapd0I2Vy6CpFaVjBiOdeevep8ITJ8Qx/ivBmGaBIn+Y/4Cyvov5kMcVNcKV0/EakGLBOdKd+/N+S3JV532qa6T9RQW8e4kXKs30Q1aCQJytx+ehZsLXLA9jwLZpSDbrvD979Nsd6g2UgnLMCY6RpO2ynsCO2RROF+5YBVCaOruuarroouCibgQzuv5gszE0VgmSE+RZOd78aQReqUjgzOmb3W/ms/SBrYW5wxJh9T0uDd6R94fRCduJOMrFq+rJUOvEcTbWc4GMpc10fDbdWaRtUhRDai2dAn1vDjg4yuPxUrcmTfhaEaTvT3IRQcKKE40DY10N4V/Wgh6c6/GazqCVmAeXWZojM++3Wg+9LsnfOz8qBx1+ZUO9+0IexOVycQhTCpBuXuMElY/w11/NOjl3azLwAupoi6TcRqAl8bwUZ3THT4LyB5v+4=",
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
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/photo_profil.css?v=4">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/39_photo_profil.js?v=4"></script>' + nl + html[i:]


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
