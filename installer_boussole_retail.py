# -*- coding: utf-8 -*-
"""
installer_boussole_retail.py : page de garde d'origine + boussole 3D à droite de la photo + trait « RETAIL » sous COMPASS.

  • Boussole 3D (lunette métallique, cadran, aiguille en relief, verre bombé) à droite de la photo,
    légèrement inclinée, qui flotte doucement ; masquée sur les petits écrans.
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
EMPREINTE = "227aa7f532e88812a22a91dde442979235b7401ea0f12f1b1a88c0aa33ab58da"

_PAYLOAD = {
    "js": "eNqtWFtz27YSfs+v2CrTkowliqSuriN1dHPbGTvJHGfOO0SCEuZQhAKCvrST/3JeM+cn9K3+Y2cBkhJJSVEutceWAOwudr9d7C7QfgWjf+LnBQDM3t6+m9zdwc+wJSsKAYUVEfg/MLhgKxZTuIAlT5OERxQ6c3j+LwSCM6lJIwLbNZccaaQgTMLf/4N/Ld5Pfr+Bv/+CBNkAuSK+4mqrGwqCJnvOyn6mFtSEDU0SXEjgQ8ogeP4UsojGsgn+moUhsjfhDx7TxILYQFkoJIEND1jInj/ZapN/BBh41X5hhmnsS8ZjMC34E0UbaUIhkYL50rjC8T0RcPfvX2EEhgEXam8wXif3K7hn9GHKH0eNlus5oP95Xf3XgMdNFCejxlrK7c/t9sPDg/3QsblYtT3HcdrI3RjvhQU0THZDNRGhP4j4VZCAISjAglFjmbSiNKZSUhTujhq4x1P28eiNGi6O9EdJjFZT8i3wMEyo1LRq3PJ5xMWo8fJa/zTa4yqZ3enVCGeXc3feQcLPCLf7NabBbDgZzg6kuzWyRX8xXWiydtXqLwfEyxBxM0TcDBEnQ8T5OkS61/3rwSEidUCGi8vp5fysbd1Jb9C7PGebmiNR3TafBILEDfAxvuwumug/KdcMG4CS7UHvq+zqLHpOr3No16BG53kdx7s+a5fbdedu5rOq8l/gM8HTFW35nwlidNm5uO1NeufRXzhu3518W2RlWobfo+V04HSd/lktBxPHc7rfpuUyIrH/vVgezQF1LefzRWfR+R4tvwvLSWfqTjtntexPB9PB/NvOG3mk+WFT6S87bNlZG34jhgdZY9aZzWZflTU+c7qOWyFoGFFZGJLb4Xl50jhnSBiG+QzfEp9JxdzrHRrW7X0BozM8a+kRNuec3dgnSCoKe/lmKVRBxBrccX7EaCq+PLBArnHHvhqsKVutZT4avw7pXPDt3ZoE/AGCR41DgJwdpUwwp/eMqH5g1PCUC8OI82CnMlbvYqqOUTtTrVTX25XC3n4FecGCzfMnSaKIfUixIQpo+ggkxnjFzy1PheqlBI0YDS3VoGSyfCZ8NY9WuOhP3CsaNVIRmS/3hdAqlegKh+Oe4PBOsVx26xxZQTpPH2PbpoAU/D+0ACwblRDLIkhP5p4qtxeI1Ap9n2o3JHsMVuBHJEm05xUB+rK9KnNtOYtlAj52mixWcJZYQx7LVkg2LEIF3vHtlsXYZE4EBloTEhInrYQKhgGpCR/ykBlof6uZhP2B9rhYMiV9lC3MaWsVERsWBBEtjH+5GF472M5UQlbRQxZmKj77zo76+ro/7c8b4zev24poXCMdeI3xXX2p39dr/cZ4UV9q7dfeFmtVgAhbpbg1BRrnIYYXAn9NVCAuhbKJAgGMDQiJTxXcTCCx3E8l+sgd90khXduHR2EfPJrJqsKy5dHTCtvuzGloc7M19MBpqla603Tq8Zc3DioAT7AqLsV/nDO0Kg3ssf3z7Y/tnpfaE7sjY+vU7nn5qx6ckleqR7vOjWXJOgkn6rLn3R3AfedRcvw9Fei1JTI+fzqWVA7Pe1ZKqmpviVwDZt5baA3QTXjZmQDarnDDXxdwojXon8gEebavZYLOQSbYT6gi7pPtqIEejIMqgHiFGuP1DIe7+1spZ5ir7C6X3d7W+u52pcchF2CqSYaTzhV+vIaBh58XFwVLxkRwncEr6OHfLdptv/sd2uAOnabaKA708o84oa6i6Hi8nj7hqcpm+9nkVUmecHHtEumEh18yEb/AoI8HMOP8BYYuDoa9gmsNF6O8q9K9E1oPplYlYbFJsDigUMuW/Jo90sB0LVw3sv5Kk7Y0rc+T07SqCTsm1quS7u8ZWcN2VLx3KH7n+zwtHrhfCyqwMOzLnlGCw7AHamjYXaMirwiUCnOnxOjh91yF9jj3+0f9f2UzLLTit/e3N+iEtVr6WIkhLAqqMlNhlgNoSZRjA+6nG+xHbMyW4umORtSXXJjGS/UQ0FrzDQUbKWNGBTWsbFsWgvkDTlqYbmUqYkyiUUKvimOJWh5/dMmPaMFe39JWiSVnNKxq4C7LqvqCEkkXEVUj0wjYfaEZwNLWqfsNQcUx0Moi9yTYuE0kPoYsU0lNg2C5bK2x5NHYaIIhRUrL8srg4rMGuy8VB52zWihdVW1cGtfWfS62ia4Q+rXlQvdPSLbTpXy8l8cAUQQIxk4dhI1stzQOZmsWBebSKkcCgu9Z+WvWRfGYVX7J2r2Y5a5Q0PrYCNA4ReuO+iT3fSsnK8dAwfnTT/BD/v2YCRsiPqQHHtXqjOAEH2bCvQ8U+eZLA2BzEAD5/nuCqkeTLR6Evcs0esqdan5cX8WAJwy9nWGbE+1EK1C0XYiI+rS3RKCGbzi+EarcmRtr7azGk0mFnFJM4NTcNDOmGHucO7bEFLnaWUXxgJ3kKuZDJhKp42LHVyxpC25YIm0SBKZChdxTf+eachDlZ1odgyyVlDJJQJFD1BJJDLuqsH93VC+hTxlhduDLSQjhubiIsUj1HQvwML5nG8pTaeZMTfB6jnUFHy3TKlRQMnb+R/cHT3cSY0DDakQcL1UxRsw+RNDMxT1+UTZTdLdpzN/ezjQa8gbJaYBnvTAH99IA7827epFt/n8GyJ74",
    "css": "eNqNVttu4zYQffdXTHcRVE5NRfJFcSS0aLbbAAUabNHtwxZFHyiJkolQopaknBvyL30t+gl92/2xDiVbkZQ42wSwTWp4OOfM4VAnx/DDu8tfzt+/hxBiWWstBYPFW/j8F6RKcsMgZSAoVBtpJHwDRlFu4NM/8OuPv53/9DN8+hc0LgNcJWQuwalo3qzJqcLP9GupeM5LBoksNVPbz3+zKRyfTCYnx0C6vx3sDrM3j5FuTMuSM8UIQhhW1m6sCd2yhBRUfawZfAcp3/6hza1gx9++uuap2YTBsrp59Sfc4yNdCXobQikxia94UUllaGkieJhYoB1GLzAT7CYCKnheEuRf6BAShhurCDlVIfgIHQGuQ1o4Cqob8GDeTNKSF9RwifOxPq8q2rByzzQkdcwTErM7JOK485m7nuGnPwV3pVF3s9nn0wpxDy0N8M88C7xhPN+YEJpdYppc5UrWZRrC6zen3tILcFKi3IoomvIaM57bwBZRMUO5QMgM5SOa37E9h2biegd96nkRVtEgUaIrmvAyD8H1l6yIsHZCKtwsy7IIKpqmzcMFMvdXTUbN5gjr4hD9IHgKry8ugjfB2yeZrccUVB5TZ76eLRezZTBzV6upzXzkj741x/bQpHt6D5XUvK0AjXGqNiyCO8LLlN2gKhGolm1wFIGRWM2Vd/Qo7+nyyFb2huwnFl4jP9UVSwxSQGRkGU3AGrbUmVRF2P4U1LDfHYJwmH7FVLOCb1HrsxajktyaiLAtmkm3fjzkGN/1X7LMYmiZRKpK9yzj9Sm1oy5b0hyTECrF7GlkZJFGfS5KGiTywfGDlOXT3RB5zT07tsQzLoytNXaHiugNTeW144GPZYU5uq4tpzez/+5qOh3Foe8gGEUtMGykxIWQaEQINDCqGZaPyNoALzNeclvRPnG9zV8m353sWMjkKgK5ZSoT8jqELdc8Fh2eLGLsMuiaAz4SLLOg1iQ7GzW/sRZGonbEH+w9P3rifWs2lHDgfnxEBcntNxrDSYTUTNtzmrLZQKblajprS4UuwVDUbF+LWNTKQWnHMr6zhL6kIuV5zUVzeB5tEks8Lggv7K++f9p23lBpz87QwXus0+GevrvUg40n31+x20zRgunHct+DdzRritbP5Uum7J8/z/aOJrfnAeZDgN24f4DXjYoPmOIgw1bJQwnqhArm+LhQ2s5pbm2TeC6RNtA960e6p6tnNjx/rMpLojiLhoIFWByIWHURwYGIeRexnh/YZb2PGKe5b1l4vShZ4FfHy4sONEnUIGk6Jb5O2Otz2gDj28X9QL4XO+zD+PrubEhKTK3fTS+jQ0lf/v+sP6BZgp01Xsq07eoPjcMLhkcbHHuf7LuTb++CKS4f3VqDt5SdzLvl2KkzvE7wGk/rhKWkkO1ha8djrBl0jbH92fW0drg/7O3oqXrPvSfBw+Q/08ZPqQ==",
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
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/boussole_retail.css?v=1">' + nl + "</head>", 1)
    i = html.rfind("</body>")
    return html[:i] + '<script src="/static/js/44_boussole_retail.js?v=1"></script>' + nl + html[i:]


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
