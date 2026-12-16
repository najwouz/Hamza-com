# -*- coding: utf-8 -*-
"""
installer_boussole_retail.py : page de garde d'origine + flèche rouge et arc à droite de la photo + trait « RETAIL » sous COMPASS.

  • En haut à droite de la photo : arc lumineux, cercle pointillé et flèche rouge en relief
    pointée vers le haut à droite (comme sur la maquette) ; masqué sur les petits écrans.
  • Sous le logo COMPASS : trait rouge + étiquette « RETAIL » (à la place du petit trait rouge).
  • Rien d'autre ne change : photo, messages qui défilent, chiffres clés et zones restent comme avant.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_boussole_retail.py            -> installe
    py installer_boussole_retail.py --annuler  -> retire les ajouts

  1. crée     static/js/44_boussole_retail.js, static/css/boussole_retail.css
  2. modifie  templates/index.html (feuille de style + script) ; sauvegarde dans _sauvegarde_boussole_retail/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_boussole_retail")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "167e5b99fb30e927cf9439b407ab90a39b23e1911550ecced1371cad13453e06"

_PAYLOAD = {
    "js": "eNqtVt1u2zYUvu9TnKpYJTX+kWzHSZrIgNuk3YCkGeZ2F7ujRcoiJosqSdlJh77LLhfsEXbXvNgOKcly3GbJgCZQIpHn5zvf+SH7LyD6Hj9PAOD15cXP09kMXkJBFgwogwWR+Je6QvIFzxnsQZLd/hWnDKQoUYRpIDKGrFzibnkFt38ClYJrq5wRKFKhBWppSbiGL3/DL2fvpz+dw5d/QIlSQYZSYiGM83O0yVSreQeBZw11YMmUwg0FH0sO9PYm4RnLdQfilCcJqnfgk8iZ8iF30RYaUbAUlCf89qZnnHwXquBF/4mXlHmsucjB8+EPNO2WioHSksfaPcbv/gtgyzmStWwiWpKPJdMY4Ms7nCF4JmMkohA81zzLbm8MrTs850hOxlliA7eSDFZMWgZTUuot5hEdwIpImP36FiJwT9RqASvO1q/EVeQEEMBwYB8HrpZZriIn1bp42e+v1+veetgTctEfBEHQRz1nckJZoiYAJxmiJfKtJJQj5cBp5CRZFyNxYFEvfsi5RnPIhJwVJGaX+QfF0EsYOSP0do3/Q+t2EDnDwKzUL2gfPSgtChBJophGnA6Y724sMiEj51mSJPWKQNNcXxuR/uSuUm+4/7Bab3//K8XwEWpHA6PWv8vD/cw8jpfwsCZmtMvLEdLy35S8eTOajk4fjOUsCMfh9H9hTx6FfTCssY9r7IOjGns4fBD8q4NgFIwfBH8wDQbB6B7w2P2ayQa0QBCR0x0GPyCI5mXNqU7R7Nh8pIwvUl1/TU4SdipFMUsJFWugqDt0gKLm2GCgp2zFienwyMGiSjIh6AZVYJJULbX1MbJl1a9A4YttnJOC6BQQ4AUMAzgIYArheN8+phNDGIaHEB4YD9j6kZPj+DLupfidtXVovrY8HW7W6vCGmwVKVEqkJKY9eiEcbTYMezEpIgcHSk4N0hbZCIEgDAPt0D41tADHRDDG9UGwb5/A/tbivzWYS5l5z6pZ4BvDC6g4aHeEb1ocN+KMKKymueomGcPxhlkoRHa9wDlqh5oyRTTuhCPk5LAzHsFgOO4cDnY9WT9o8B7dSgkG+wF+BbvKiQXZX9QPTrkJTmycmZuRznOlSZYxWc/2apzOSY7jlIq4XGL99XCYy+sZwzC0kJ77zEzYbipw3PdQMudMMtc/tto8Ae8pLvo4xHUpc0hIpli1h+dE6LdHRTP29+wZsTPUW0u73nvI6BwPVCUy9NqgrnFvo44lI5qdZcx8eS7lqwYkwLxn0/OOIA48N7ZNtiLYpVONx9y81MxzieSkm3JKWe52wNWyZNv2eJ4z+eP7i3N7DqGzrQKIhSyUM3ExVHNQ7aFAHyUmrS8MkxQFy+nrlGfUm9eGPze8Dfz6XrHXXCu27xSb20xNnaEiFnhu5iWi+SaHddq6tdh2+hrN58/haf3+rRwsifxYfpUBCyeCe/SwAFvOjPjysQlbfpWw2n8rcDcDqsAablNg2XNMD+D6ZHcXa5XwzJlU3NZCG9OGFBsXMmL+9woiEeE7gZcdc0eqg/U3UWNTMalfsURI5i07lVLOrvSMz3E4LTZRMeyNe7Wa9YRLpW1dbPSaLRvBOVe6Ryj1DCtkxeJNaraLqG5HU7Zm+fP2EKAMNeTODDATIKgstDdAcye9rgSrBt2eH0jP3l4OJzAOfMDmec+XTJTaq5U6Zkr5x/DZ9/wGgrGxyT+mn17PNNaApdXNBJ5/OVZMWyIY5tkKX0zMDNPtuaeXF68tG/ocxRnF3mzCQV+W4Da84yeV838BGbHIiA==",
    "css": "eNqVVM1u00AQvucphlYVafG6zm9bWyBaoBISFYhyQEIc1vbYWdXeNbvrNG3Ud+EI4hG4tS/G2E7SJP0Bctjsjme/+Wbmm93dgVfvTz4cnp6CD1xHkJW5kFhO4Bkk2c2PaISgVZki3HyHWCthEWKEjEMxUlaRl9VcWLj+BR/ffDp8+w6uf4NRpYGMvFSqoF3wtL6Tck1r/FRpkVIIiJQ0qMc3P3EbdnZbrd0dYIvfDHaGuWQnTzfkUgrUyAjCoizd0DA+xojlXH8rEV5ALMZfjL3IcOf5xrmI7cgf9ovJxleY0idTZPzCB6mIxBORF0pbLm0AV60KaIax5JhkOAmAZyKVjPLPjQ8RUmAdUE6FDx2CDoDuUVp0GhYT8KBbG7kUObdCkT00h0XB66zcAwNRGYqIhXhJibTdruPuO7R2tsEdGAiVHc35NIWYQpMGdA68CniEIh1ZH+ooIY/OUuqSjH3YPNrz+t6QjIrKrZnmsSiJcbdybBA1Wi4ygkyofMyIS5znUBvOZ9B7nhdQFy0lykzBIyFTH9xOH/OAepcpTcGSJAmg4HFcf+xR5p1BzagOTrAuHUkPmYhh8/h4eDR8fYfZ/noKOg15u7vv9HtOf+i4g8F2xXxNH5iHJM8c/yZblKAxE5hAm7YjXtr7lbx9R2SGhaRj4l6JoVBGNH3kIZlKiwFcMiFjnFBtA9BNzbruYCsAq0gVva3bLu13tyqBTNjc0BvWXeSmwMhSJQiaihW0gAKJSloMxyQx06j0IR113M5jQuqtCilSujBLQvK8JYbNadnRjNPHnRfzEWYqOgtAjVEnmTr3YSyMCDOc49H8VP2YrmZx3FhJ7cgNUimZKquU+gaETIQUtgZ4eYYXieY5mts7U/C2nJoFbWk+pEmUzv1mm3GLbc8Br1INDB72IWU6wGitHdciLWpMU6JVTn+qGgFL6dJU3IvHqhly6kmqEel1XLrVWbnVdPVq/clZFIhJ4rHc65PgIYYn/07xM3Ec/he71sscY8GhXYl3rgUqPIHQ9bUZWXlZZzWdXS80JqirpycuI4xZrhoZNOd1LAduZdPs71bovvcbrlp/AIGRPRg=",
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


RETRAITS = {"index.html": [r'^[ \t]*<link rel="stylesheet" href="/static/css/boussole_retail\.css[^"]*">[ \t]*\r?\n',
                           r'<script src="/static/js/44_boussole_retail\.js[^"]*"></script>[ \t]*\r?\n']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_boussole_retail/manifeste.json absent).")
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
    print('\nBoussole 3D et trait RETAIL retirés (les autres installeurs sont conservés). Ctrl+F5 dans le navigateur.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "boussole_retail.css" in html or "44_boussole_retail.js" in html:
        raise ValueError("index.html contient déjà la boussole 3D.")
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("balise </head> ou </body> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/boussole_retail.css?v=3">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/44_boussole_retail.js?v=3"></script>' + nl + html[i:]


def verifier_integrite():
    texte = (JS + CSS).replace("\r\n", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_boussole_retail.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("puis relance : py installer_boussole_retail.py")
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
    crees = {"static/js/44_boussole_retail.js": JS, "static/css/boussole_retail.css": CSS}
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
    print("  - index.html : feuille de style boussole_retail.css et script 44_boussole_retail.js ajoutés")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_boussole_retail.py --annuler pour tout défaire)")
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit.")
    print("Version légère : relance py generer_compass_leger.py (avec tes options habituelles).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
