# -*- coding: utf-8 -*-
"""
installer_fiche_agence.py : RAPPORT DE PERFORMANCE au niveau UC et agence (classements à la place des radars).

  • DR / DRPP : le rapport habituel avec ses radars, inchangé.
  • UC choisie : le même rapport (couverture + Performance stratégique, Performance commerciale, Forfaits,
    Bancassurance, Proactivité / RP / Qualité de service), mais chaque carte affiche le classement des agences de l'UC
    sur l'indicateur (TRO de chaque agence, du meilleur au moins bon), avec le TRO de l'UC en haut à droite et TOP / FLOP.
  • Agence choisie : uniquement les indicateurs suivis par gestionnaire, chaque carte classant les gestionnaires
    de l'agence : Performance commerciale (OCP), Forfaits & proactivité (Start, Dynamic, Signature, intensité
    relationnelle) et, si la synthèse bancassurance a le détail par gestionnaire, la bancassurance.
  • Plus de fiche à part ni de niveau gestionnaire : le filtre Gestionnaire, le Mois et la Semaine sont masqués sur
    l'écran du rapport ; UC et Agence y sont visibles.
  • Même mise en page, pieds de page, commentaires et bouton « Télécharger le rapport » que le rapport.
Aucune donnée n'est recalculée : la page lit les mêmes API que les écrans de COMPASS.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_fiche_agence.py            -> installe
    py installer_fiche_agence.py --annuler  -> retire la fiche agence

  crée     static/js/38_fiche_agence.js , static/css/fiche_agence.css
  modifie  templates/index.html (1 feuille de style + 1 script) — copie de sauvegarde dans _sauvegarde_fiche_agence/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_fiche_agence")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "643aea523e8b1e168f8502f8b4f1230776c5d813c820c53f476de5d195375e60"
_JS = """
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
SwIaTvY2lrXxiVTQ/wN5Q3Yt
"""
_CSS = """
eNqdVU1z2zYQvedXbO3JVPKItCTL1gcnB9mVckknmWl76nQ6ELgSERMEA4CS3Ez+S69pf0Jv8R/r
giAtUXLajC62JOy+ffv2LXB5AUvBE/ydrTDjGHJjYAKa5bnSFmKEHPVSacnoEFgBmVgj/fvlDi7B
p0CLp8wYlJhZA49/QsogTxkdxGgIKWbatOHi8sXlBcxFajX9agoN6fePn7lmGcTFU72JA0YLU4+8
FkYsUoqP4DUaK1SWMaGxAz8qYVzcTyiZyBAkMx+Kx8/GlUmsTGGh4odfY2ZZsC7w1VmFf/YbhMuS
wiRhpnXuPqMOCt7unJDm22/DR4iFoY4fJrBMcQvfCemyWGYj+PRtuCFJxbglbU8k9hWAHUWVMy4s
Uew1+OVKZC4Q1256E5qwVac00Ki6oln9L/Fzn1gGn6K+JAucNDbjPdOYW6bIRM22nV3vmLYIX/6G
ncPhyz/kUvn4l0TgLNYIHwoE51HugivDd9wSpMJQtkbptyFFfxa+AIA39bHivMgRcEvT8wV261P4
BGi9Z0TZQM50QHM2hYGf376jBZy/efuuTXRc+VSsMrdZ6MKsG3wJldBEsdCh24yQhAlKyFKQcMkC
zVMnBHPZgSAG5AFDilmeRPC+oJ1bPgRckUcyu3eSszgW2YrcJCV0I1BruiVStZlAIuIYswikyIIE
xSqhtK7Ts6pGxTYitgmldrsvI6hj/LeDrKf5rLSIo/JvYEs9LQZabYisxhyZba2ZbgUBlcg6BNXu
OCTJtq0ufV3qdrs0dlT1udcPSRXRPCg0aDI57oirVOkJnPcHg6urH/ZaCtJ9Kz1HlVILmRHbXniD
8oAb9AcvYRD2UUbNOXB0q0lYLC8zJQWk5Nwd07B3faTZfiv9cOBQP/nJlwZtTt47Ak1Bbv5IqXpF
YFbl5WCbLYZ6RSFLki7YVPCjbncny/BuNB3dRWBxa4OyDxqOizuAyaSzQEI9BobuJHTLtyEaz0le
Yu1+xjQVuRGmOrD0eBj3Nk2gyOmZ4szgQbGFpmK5MsK9Hc4sNA66I3e2C29K3ReM36+0KrKYOpnN
5r05dbZQOqb7ghZGFDSO8TjfHsOLRgG2MDRqSwVSXPp5lGqWaNYqWX38FuBQ3RN2g1l/PpwO5hQL
h7H36jD2djwYDqbHuMVXCJc8A2/Dmmv1tVrYHXPfXHh1TdsfM5NgTPWG3UH3phpNjFxp5ku4u7VJ
Y0EUnrHJsbeetUkDyYtUe7A3H81vpk19Fl6bOqSmuYcS0lNyqN78djacDY9GVW7FMU9VWLeYThJS
hBQVJMhsfDu+bQzAkF/rHTLiDxc/unYC1+RG0/F07FZ6bxGfVrgCWYsY9/qpU/b1rC8ODzOp7j7/
kvtn0ib01rw6M0ouNLrHuHoyg5weDgO7u/o/Lr2nrjCvtvqQk2/UPqTUqbBEjh9vbu2OfwHmqYj9
"""
LIEN = '<link rel="stylesheet" href="/static/css/fiche_agence.css">'
SCRIPT = '<script src="/static/js/38_fiche_agence.js"></script>'
RE_LIEN = r'[ \t]*<link[^>]*/fiche_agence\.css[^>]*>[ \t]*\r?\n?'
RE_SCRIPT = r'[ \t]*<script[^>]*38_fiche_agence\.js[^>]*></script>[ \t]*\r?\n?'
RE_HERO = r'(?!x)x'


def charger(b):
    return zlib.decompress(base64.b64decode("".join(b.split()))).decode("utf-8")


def rel(p):
    return os.path.relpath(p, RACINE).replace("\\", "/")


def index_html():
    for c in (os.path.join(RACINE, "templates", "index.html"), os.path.join(RACINE, "index.html")):
        if os.path.isfile(c):
            return c
    return None


def lire(p):
    with open(p, "rb") as f:
        b = f.read()
    for e in ("utf-8-sig", "utf-8", "cp1252"):
        try:
            return b.decode(e), ("utf-8" if e == "utf-8-sig" else e)
        except UnicodeDecodeError:
            pass
    return b.decode("latin-1"), "latin-1"


def ecrire(p, t, e="utf-8"):
    with open(p, "w", encoding=e, newline="") as f:
        f.write(t)


def annuler():
    ix = index_html()
    man = {}
    if os.path.isfile(MANIFESTE):
        with open(MANIFESTE, encoding="utf-8") as f:
            man = json.load(f)
    if ix:
        t, e = lire(ix)
        nl = "\r\n" if "\r\n" in t else "\n"
        n = re.sub(RE_SCRIPT, "", re.sub(RE_LIEN, "", t))
        hero = man.get("hero")
        if hero and not re.search(RE_HERO, n):
            i = n.rfind("</body>")
            n = n[:i] + hero.strip() + nl + n[i:]
            pass
        if n != t:
            ecrire(ix, n, e)
            print("   - %s : fiche agence retirée" % rel(ix))
    for r in ("static/js/38_fiche_agence.js", "static/css/fiche_agence.css"):
        p = os.path.join(RACINE, r)
        if os.path.isfile(p):
            os.remove(p)
            print("   - supprimé :", r)
    shutil.rmtree(SAUVEGARDE, ignore_errors=True)
    print("\nAnnulation terminée. Ctrl+F5 dans le navigateur.")
    return 0


def installer():
    js, css = charger(_JS), charger(_CSS)
    if hashlib.sha256((js + css).encode("utf-8")).hexdigest() != EMPREINTE:
        print("❌ Ce script a été modifié ou abîmé (ouverture dans un éditeur ?). Redemandez le fichier d'origine.")
        return 1
    ix = index_html()
    if not ix or not os.path.isdir(os.path.join(RACINE, "static")):
        print("❌ templates/index.html ou static/ introuvable : place ce script à la racine du projet (à côté de app.py).")
        return 1
    t, e = lire(ix)
    nl = "\r\n" if "\r\n" in t else "\n"
    n = re.sub(RE_SCRIPT, "", re.sub(RE_LIEN, "", t))
    if "</head>" not in n or "</body>" not in n:
        print("❌ index.html : balises </head> ou </body> introuvables. Rien n'a été modifié.")
        return 1
    man = {}
    if os.path.isfile(MANIFESTE):
        with open(MANIFESTE, encoding="utf-8") as f:
            man = json.load(f)
    m = re.search(RE_HERO, n)
    if m:
        man["hero"] = m.group(0)
        n = n[:m.start()] + n[m.end():]
    i = n.rfind("</head>")
    n = n[:i] + "    " + LIEN + nl + n[i:]
    i = n.rfind("</body>")
    n = n[:i] + SCRIPT + nl + n[i:]
    os.makedirs(SAUVEGARDE, exist_ok=True)
    if not os.path.isfile(os.path.join(SAUVEGARDE, "index.html")):
        shutil.copy2(ix, os.path.join(SAUVEGARDE, "index.html"))
    with open(MANIFESTE, "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False)
    for r, contenu in (("static/js/38_fiche_agence.js", js), ("static/css/fiche_agence.css", css)):
        p = os.path.join(RACINE, r)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenu)
        print("   - créé :", r)
    ecrire(ix, n, e)
    print("   - %s : fiche agence ajoutée%s" % (rel(ix), "" if man.get("hero") else ""))
    print("\nInstallation terminée. Sauvegarde : %s/   (py installer_fiche_agence.py --annuler pour retirer)" % rel(SAUVEGARDE))
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit. Version légère : py generer_compass_leger.py")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
