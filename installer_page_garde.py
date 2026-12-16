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
EMPREINTE = "7ddaf518d8c5b398b0aa82bbaa48522412611599f4057ebae8825f44e2b6b43d"

_PAYLOAD = {
    "js": "eNq1Wt1u2zgWvu9TsC5QyRPLcdKfaeMkRZJmMAXSNGjaBQaZ7ECWaJutLKkU5TjbBJh32BfYq8Vm9mbv9mLumjeZJ9nvkPqhbCfNzs4GiGyRh4fn/xweevUbtvVH/N1jjO29eX20c3zMNlic5FMeRZyl/oizkLORL/F030y5nAp+1ibw19e/TAAxTlTCuGITes1YkOQRz2XGPuWcRY4fBDkXEfMDlfOowyYi44zHBvGXf7K3++92Xh2wL7+yDcLJmMeiZJRUtKyw6yslgEspXgB3gCyQSTDWCI5ElCguWeSzlMthIid+HPAu24mVCASGuuzl9VUgQvq2MxJ4fvm13Grgx6HmLxiL4VAS+dH1VUYEglOJqeurNIlEh2W52UJz6059w6PkqQRDekEoJA8UkGXz2EJLEO1ya5D+PuZsKjKRxOzR096Xf2nABhtaLiwHnMqFVodkMh9IEggLczbhcc7cIKJ3ybYY1CYFCHXAsfTjjtmMYRw0JdhKEoqJYBGIMzBZsWuFNnOgrnPiCKREeSaIU032AWffv3t9wEInkWIkQFXs8EwBZcYmSSiG4voK5GI5jU787FOOAZiGvL7KlYhEhldXi7CjtdypJNXu0gZ/iCWzb1bvucM8DhQJ1m2zz0Dt5DC7TEkRKKeP9ykE+WrvzeH+MaR2osV0sop5X61C2U469pQvR1w5px1MBMlkwmVQTgVjXypv4Eszm8oE1i0uJI982rMEG8O4srH/kQOs2CFJT66v+KnUcBd8OBSBH1x8yv1IVBuPuC+9TMzKrWMyBqEuYGhQTwmVjQWPQpDCg481fqnRZ9zPL4LIzzIOA1H1El9yL+bqLJEfK9LDHLRP7c2dU2A7JSlVUhQgg7sKsmSghuxfMgHJ9fr42Cwk2Y14PFJjDK2stJkYMteMn4jTk95pV8EogKINp1G5jFk9uXbaLwc1nZAHTMIbJrl0+uzSJoRngZsRGQX8MVQaj9wMpsPiPIrYC+Y4sEEYFHwz8gPurp483NxuOaero06Nxw0sJJ+Z89DZwMOfpH0HgtjUb5HSL9v6ZWReWvrlU57o15bTotcHj573HXZ5EoCPy/YcxQGpwYhOQWIFwYpdXIDSdhevExcfyUFyxuWeD9h2JQ3VJVPbUW6PIN6naQmBsKi6WSTA3preEDuufsO86q9y56wKEzqK5xQ1vW0TTjJ7AbzGorpaXviP8ZjYn4KFMAlysqsuBZ3zYx4h7CXSdR5kCLIDA+a0+3oVWcF9vFdaPzntV+gQEBDU4X+wRaQNCmCkQwOwI6V/3oWBqkSdp7wLu9v3g3E38KPIBcbm7jsYdLoY9jKuOegw/TZQ+OaXX522bQI8KnkzdPKoq53mAGR1YfDKF3HmOhZSp12vYCXJ0KtQkm8UmgYWxWdqD+shI8sM/1z4fhnbtcsd1bGeiIsEj7MNCIRd9qt9tJi6aZ6NXdqyXc5cMh4hqhHpmpSHDzHQTYbDjKsjeFCs2P3CLWyyjeQHoJxondOhlhTRD3LIRCEjm52amx+zFXIoh1U2XBNMFGGHtpZQV/NkyP9MG2/QowPMG4wKAoSWDeYuIUV007Eh4vNl22jm0EfBUThORQmR5/14bMjBgstaQPqzfC8M0EhzKCIUDVaakFY8KGku45nBsMTJ5quGGXD7scrIw0xp0SgbbvS2Eo87zXmpqoKWBTfQhBsvAPQyLyixeQG5ePlKb037D2qrKDa7Hyz1ABGHIksTyBYmhqS4l0zSXPHwWJ1HHGi6NB3559rcnBipwukXou9O/NRdumVthsGCEWKcSEWVtXQa4zQtgqWzGIZnGevpsFAtBQp9svB+k/3aPJFG8GxYvjFypBbH0ZRtaPJe0PMGuN9+/qtDVG4QpS/wsIx4gzIda9QSoBVEbRDFL/C4afMyMkC2C0Y8s4x4RlKsbVebbl6ZGsuo8jNlLHOPDnfLcq3DDo+OUf9TPQudx2IQ8d9+/nvbKvV8KlvGKOX6KFXjEAaPcpIRIyNdbzAsNucFleRqztSpDoShB3Za8afcqPJWhlZ/DFdNETEjC2j35z2b0BQ+CwlqpAjKletWWLVnUiFruxvRQUSU9NkeaeeycocqoTlOg4hgzuJnC07mbIZiyrQpbLXSkfcxFa3tTVGOOMjtVOXMYMiU5x1MroptWrS9uNKDJFrb9RoSDC3aXCV4jFdBecm2HizEXqxj9gpo1u5BpRTbzCaINNtf/s1qMJosNjGzjjZMa1/7WYeCD4mIXcdpL2oEoQa1d44DVKPcgOztcgORZz/SFrZ7/ip0HTqIeuNkosMalApYWoEYtRAY4fEAiAWXvFGZYLBS5NBHNq2Lk0C7Xg6kALoRm1eAzWNdWACJj7lM7ApCR0A6625Vm4H24us8gmw6OvGl8L3IH/Boq1Wcj1sonTBVhzJCOoiSwBZcIDlUVsjOdaCVGp5grbiE+F1S2oAQccylPvxt3WhRxEtr++uWN/ElmANklkJp9ThOX0IRAhpfmIWWfAFbNz2AEuirm+narMVkEvGt1pj7IarvFjOS5FOS5Fpr+4YewuZAGjK2b24m3EJIapGRJXnW2j7woZQ4RhnI/Jxl1EsJ+OKpn/bFqRmFe0qEUadEH02vr0ZUk2PPdLtSjy62IPm2UdQSu6NZFEx+StF6byyiUC+A1pGpD5MQpxNZRzmdKHS7wrRYUGHqQosaAur6F6X7DqW91p2ADd1SQAMoA7nU/BHUO0FAp4SAQEpprMocpl8CWEjF5IeSkwIxhf3SEeqKxA/h9WCo9rkKCHUKl2qXQ4TcJUF0qqmhkJnSbBdHM/rTlTP5qS0VWmdLYQDyMhgOcRIkdGifcnb9NxbKRKhKb7q0q5jQ/kds3dX/ALvgf+XGTgMKZf2OQiUwQO3lOtqExyIMeUwHU1LhHFbLZ2GNiBKMIuZuMttqeWtrPaYf6+v6vzVnu4GQqBeZ3Go9f9piUCMchQq7Flli8hG+JEcD311/8qRT/nefPGmX096ZCNUYvtV9Ug2FPjUgUM1utdbZt9VwBOsJ/BQIkzwOW6s3EvLt47sS8myRkOcLiGlfNlvbavVa7HyNRNJ71mKzdTOAD+/Z43qTB8PhcB7nY+BcQEOLLCQa6deQ3ECYoejc4J6VFJ0b5HcnTC+qkRikd0PSJGxkxTNfjNBBiCiKoz96PkIST5HeFWYfPe54j3vseec58/AdX73nHe95qbwH+721p2s7ROJtKxtLdr/tPe49pSWroxvto7JTzQ3BwuTrOLng7HCRZtbUB7a7ui0BL/otjd68I83WW+Z8SWijRuKwmc2LDvEdCTPQC5SZYWcOqhkhmonTgBT5s0iD7w/32Z9eHb96c1g0rF/us4MddrT/9rs3b1/vHO7tN9LhfCrWPadWsy40Ykp1u4JyUTOSGyJ0ddeNcR46xnEECbzg1gTzif9hlyRLfTN8f6d3MU20SRoJ6TZPCRQo7eM8hfDGJYdZpqomOlKbrvau/4Fjkz/CSCiQE6njQu3yem6l7KolaPWnlO/o/KOTxNjHFyxonoUM1y85zBaHKKsfVfVYUygGnREDWCgcpy6qE1N92q5sYpCE530NnzbBm/UmFZsLJ/i03U1w3TGMkrMf7LLCTagjzxwQnzjUdyneM5QGUWTaAWnXvH3PxWis2DbtH1D7RJmRqrxObZ0VY2W3r9EwrdT2/z8JdMgRbgeufWeuwid53Kfl+hMr7cZbyXV9nKCbm615jdPxo6ONozhmgLFdSoOw8T0txLegQ7eHUzqYEZIXhKQQ+jsMb7Az9GeSs2Loh3a958DPjspti3U3bTBIlEomNTITGbQGrSMRNQOA7rWvxl2drt1iC88w4ZE8C0EUBuGxp/hfXy/IIiYzMrruRMQFSIFw4s/cx896HbONPk2mM6dyVSIAZbfW3G4Rqkv7qWynjgW/13i+ag0mxjeMYVHbY6NPq81Qw4+1EzVYaSKY53JciK4RrqtBI82yA4eJ8grEbsQ1k41KRiO4PeUFagN5ZbMDdeT9cbsh8bfvd3WDfl7KZZS1xKxuuxqohMy6VSZoCHGJy5DlWvcQMAxtfXJJh6Vueul8BduZLfRwi/7Dhb2tomYGblSQUwk39BJEc9qYAyGAfiEWWUIYHZD3ywTnOHXuOp5HZXll2Gsd6iqbzlG7XGbrc4ErdA6XtI5Q+ytMUyt4q2VeWvMptkWNRN8Tppckih5S1WBC31GP6yu9QmB2o0kn8LrbU88Xud2uv9ymmNk2WyPzmz/w4xhm+kwleJNX3AJ8sG8obmyV0eKCuw+Guw/z3JWER2ifJfquwPRZcfJIzjxJAcexuK3Bi+aXM1edNDpXdmfNankZPdzW6ar8AnXe/hRfyA85tO86SJa4wW3cSzW8St/7owromgtpOrVn1Iml2565seV+Vtr7ct/UVwbLlnXpJyCSuuTl1du8z5EDzXQVohe0od06xiCLo6ZwnQpL3a41/m6WLPN5ONfJiqGhdD1xai2Vi8vIMJYIqeh/YNJ2enrX17F6i1tJLm6CTlboo6Lmw2lX3xVCcfVlbdlboB2aF0g6rqzpKFWg692GYJ6sMlrXZN0zl1p2SA45umqSN6smasbo+qZnmHeta/TMP7egy+a23YeFga2sFCg22dNeVclBBO/EhKO2dQs8Hbb+pNc8tNw559oF533dkLeVWxQegUnLC/m4cdXVxIU14KAoZ17nSv/k4s2Amm4cFhTzMzY/6pblA+phMwQsHWpF0fmNlLGhjw/0a6ABoiIvX+nuAyc3Ll/CQspBv+zVZGbEupj8fXfphi9a918z1vg5jK3AKpV3GGmQglfJOjb6Ou8WUyfPeije1nv0fILn6ZK4oea2b9J1h5Mcu+wwZcUSVgpiMbDCLMRfeCOy6rZihJ+4lPsXi3/6KR29BVb7FcqxCC0o6LC1Qky2Sv4XXdD6ZnVW37tSM2DK6cpgGSWPDCFVnqoUNyUtfV6wP8siv9P3bPidgaO3dU4rhi7bbnVhSKRV9omWQ3h+rOheSJ8Bo0S30pECb8ltL9+8Lm4wDwDOQ7rjLAIVaNc92Dpw9e+Zzf8DRvPVbA==",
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
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/page_garde.css?v=2">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/43_page_garde.js?v=2"></script>' + nl + html[i:]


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
