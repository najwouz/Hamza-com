# -*- coding: utf-8 -*-
"""
installer_alertes.py : système d'alertes COMPASS.

  • Bannière de l'Overview : les 7 messages habituels (les notifications ne s'y affichent plus).
  • Notifications uniquement dans les stories : icône en bas à droite (badge = nombre de TRO en retard)
    et cercle du compte. Plus de fenêtre à l'ouverture des écrans, plus de notion de « retard sur 3 semaines ».
  • Stories « Nouveautés » (temporaires) : présentées avant les stories des TRO, jusqu'au chargement d'une nouvelle
    date de données ; ensuite il ne reste que les stories des TRO. Liste NOUVEAUTES / NOUV_VERSION dans 37_alertes.js.
  • Stories par performance (clic sur le cercle du compte) : Performance stratégique, Performance commerciale,
    Bancassurance, Efficacité opérationnelle, Conformité, Proactivité. Chaque story liste tous les TRO suivis,
    en rouge ce qui est en retard et en vert ce qui atteint l'objectif (règle du rapport : TRO >= 100 %).
  • Story : le cercle du compte connecté (initiale, en haut du menu) s'entoure d'un anneau quand il y a des alertes
    (rouge animé = alertes critiques non vues, orange = vigilance, gris = déjà vues). Un clic ouvre les alertes en story
    plein écran : une alerte par page, défilement automatique, clic à droite / à gauche pour avancer / reculer,
    maintien du clic = pause, bouton « Voir l'écran », icône « Mon compte » pour le menu habituel.
    Sans alerte, le clic ouvre le menu du compte comme avant.

Règles (réglables en haut de static/js/37_alertes.js) :
  🔴 créances en souffrance : encours fin de période au-dessus du budget proraté
  🟠 retard de la semaine   : TRO < 90 % cette semaine ; DNR, DR ou créances saines < 95 % du budget proraté
  🟢 bonne nouvelle         : TRO >= 110 %
  + les entités du niveau du dessous sous 70 % (ex. en vue Banque : les délégations ; en vue DRPP : les UC)

Aucun calcul de COMPASS n'est modifié : les alertes lisent les mêmes données que les écrans.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_alertes.py            -> installe
    py installer_alertes.py --annuler  -> retire les alertes et remet les messages qui défilent

  crée     static/js/37_alertes.js , static/css/alertes.css
  modifie  templates/index.html (1 feuille de style + 1 script ; le script des anciens messages défilants est retiré
           tant que les alertes sont installées) — copie de sauvegarde dans _sauvegarde_alertes/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_alertes")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "f549508e62d0c73038c55b7deeb317cec8c549ef3cdb58da5b0be09146359c0d"
_JS = """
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
/H9E4lpQ
"""
_CSS = """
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
"""
LIEN = '<link rel="stylesheet" href="/static/css/alertes.css">'
SCRIPT = '<script src="/static/js/37_alertes.js"></script>'
RE_LIEN = r'[ \t]*<link[^>]*/alertes\.css[^>]*>[ \t]*\r?\n?'
RE_SCRIPT = r'[ \t]*<script[^>]*37_alertes\.js[^>]*></script>[ \t]*\r?\n?'
RE_HERO = r'[ \t]*<script[^>]*31_hero_messages\.js[^>]*></script>[ \t]*\r?\n?'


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
            print("   - messages défilants de la bannière remis")
        if n != t:
            ecrire(ix, n, e)
            print("   - %s : alertes retirées" % rel(ix))
    for r in ("static/js/37_alertes.js", "static/css/alertes.css"):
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
    for r, contenu in (("static/js/37_alertes.js", js), ("static/css/alertes.css", css)):
        p = os.path.join(RACINE, r)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenu)
        print("   - créé :", r)
    ecrire(ix, n, e)
    print("   - %s : alertes ajoutées%s" % (rel(ix), " (messages défilants remplacés par les alertes)" if man.get("hero") else ""))
    print("\nInstallation terminée. Sauvegarde : %s/   (py installer_alertes.py --annuler pour retirer)" % rel(SAUVEGARDE))
    print("Pas besoin de relancer Flask : Ctrl+F5 dans le navigateur suffit. Version légère : py generer_compass_leger.py")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
