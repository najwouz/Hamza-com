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
EMPREINTE = "8779db8cb1961a866ea4dcee5cfe71005bb9b1c7dd7c996aca02a52a676f0e75"
_JS = """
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
"""
_CSS = """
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
+fOr/wH+epg0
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
