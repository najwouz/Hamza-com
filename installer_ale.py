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
EMPREINTE = "3e59695ec72a259b06a87e8d78743146b170f428b5c4cdadf1b8f3cca84ae49f"
_JS = """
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
r1rJEDe/EI75/wHLbFJb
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
