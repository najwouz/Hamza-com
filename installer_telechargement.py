# -*- coding: utf-8 -*-
"""
installer_telechargement.py : ajoute des boutons de téléchargement Excel dans les bandeaux des dashboards :
  Focus EER                         -> « EER non activées » : feuille EER N, EER brutes toujours dans le stock et non activées
                                       (stock client = 1 et production clients activées différente de 1)
  Focus forfaits                    -> « Zoom forfaits » : suivi hebdomadaire des packs
  Efficacité opérationnelle / QS    -> « Ouvertures agences et caisses en retard » : feuilles Ouvertures agences et
                                       Ouverture caisse, uniquement les lignes « retard »
  Stock clients & attrition        -> bande « Synthèse » : bouton « CDC inactif » (feuille Stock client CDC inactif, Perf Strat)
                                       bande « Attrition clients » : bouton « Attrition CDC » (feuille Attrition CDC, Perf Com)
  Intensité relationnelle          -> bouton « Vus O-N » (feuille Vus O-N, Perf Com)
Lignes détaillées de l'année, pour les filtres choisis.
Sécurité : le périmètre RLS du compte connecté est toujours imposé par le serveur (un directeur d'agence ne peut
télécharger que son agence, même en modifiant l'adresse) ; chaque téléchargement est noté dans telechargements_journal.csv.

À placer à la racine du projet (à côté de app.py), puis :
    py installer_telechargement.py            -> installe
    py installer_telechargement.py --annuler  -> remet le projet exactement comme avant

  1. crée     dashboards/telechargement_eer.py   (extraction des données + fichier Excel)
              routes/telechargement.py           (route /api/telecharger/<eer|packs|ouvertures>, contrôle du périmètre, journal)
              static/js/33_telechargement.js     (bouton ; en version légère, Excel construit dans le navigateur)
              static/css/telechargement.css      (style clair et sombre)
  2. modifie  templates/index.html               (feuille de style + script)
              app.py                             (blueprint telechargement enregistré)
  3. sauvegarde les fichiers modifiés dans _sauvegarde_telechargement/ ; rien n'est écrit si une vérification échoue.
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_telechargement")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "8a7cfe15e625a0eecf861c560956cca0c7f77931c9ba06238b37925f55be7ada"

_PAYLOAD = {
    "mod": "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",
    "route": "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",
    "js": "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",
    "css": "eNqFUsFu2zAMvfcriPaSFnMaN4lT2BgwDOg+YNhlGHagLcoWIouGJC/rgn1QsE/Yrfmx0mk6Nzu0F0F6Ih/fI3l9BR+5j+zg4Q982e/sflc16GvyYCmAYuf2O7k8/IXJJ676AHd3ny/h6vpsGqiKhl0STbQE00iWqiYpo4MttEJhXGJJxxxQ+AtQJnQW73MwzhpHibb0swC0pnaJidSGHCpykXwBNXY5ZJ18d6iUcfXhBenNAJXsFfnEozK95NwKdgag2cUkmF+UQ5pOl0PgAdqQqRvRsJrNCqjYss/hQmstPFita8+9U4Is5qtymT2TC4eUC2yNGr+q3ochu2NzUClFo0cXzNCE/Omu2bcwTZcBCAO9e1FjRAvYNOI3CR1WotbxxmNXwO9XGpo3/EMGsj3VPM+y5QKLsfJRhMVIXyeJWLh8g1ZGgqUlJcwsakyU6UxXo9UNmnjC79jRgfNIErn3jiT9/+GWlqu1TNeZFo/9ecrwHCENMAShl2htnDRj4PywpnvtsZVlexG7hcjDMWoQVAxO5tlMUT04lNwmtvabwohJbKil9+eB29LT+Xd4dUtP2nmjlzjX//breVcW+lZli0HgIyfZGJU=",
}


def _charger(nom):
    return zlib.decompress(base64.b64decode(_PAYLOAD[nom])).decode("utf-8")


MOD = _charger("mod")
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


RETRAITS = {'index.html': ['^[ \\t]*<link rel="stylesheet" href="/static/css/telechargement\\.css[^"]*">[ \\t]*\\r?\\n', '<script src="/static/js/33_telechargement\\.js[^"]*"></script>[ \\t]*\\r?\\n'], 'app.py': ['\\r?\\n[ \\t]*from routes\\.telechargement import bp as bp_telechargement[ \\t]*(?=\\r?\\n|\\Z)', '\\r?\\n[ \\t]*app\\.register_blueprint\\(bp_telechargement\\)[ \\t]*(?=\\r?\\n|\\Z)']}


def _retirer_ajouts(r, texte):
    for motif in RETRAITS.get(os.path.basename(r), []):
        texte = re.sub(motif, "", texte, flags=re.M)
    return texte


def annuler():
    """Retire uniquement ce que cet installeur a ajouté : les ajouts des AUTRES installeurs faits depuis sont conservés
    (avant, le fichier entier était remis dans son état d'avant l'installation, ce qui effaçait leurs ajouts)."""
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_telechargement/manifeste.json absent).")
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
    print('\nAjouts téléchargement retirés (les autres installeurs sont conservés ; le journal telechargements_journal.csv aussi). Relance Flask puis Ctrl+F5.')
    return 0


def patcher_index(html):
    nl = fin_de_ligne(html)
    if "telechargement.css" in html or "33_telechargement.js" in html:
        raise ValueError("index.html contient déjà le bouton de téléchargement.")
    if "</head>" not in html:
        raise ValueError("balise </head> introuvable dans templates/index.html")
    html = html.replace("</head>", '    <link rel="stylesheet" href="/static/css/telechargement.css?v=7">' + nl + "</head>", 1)
    balise = '<script src="/static/js/33_telechargement.js?v=7"></script>'
    m = re.search(r'<script src="/static/js/17_chargement_a_la_demande\.js[^"]*"></script>', html)
    if m:
        html = html[:m.start()] + balise + nl + html[m.start():]
    else:
        i = html.rfind("</body>")
        if i < 0:
            raise ValueError("ni 17_chargement_a_la_demande.js ni </body> trouvés dans templates/index.html")
        html = html[:i] + balise + nl + html[i:]
    return html


def patcher_app(py):
    if "bp_telechargement" in py:
        raise ValueError("le blueprint telechargement est déjà enregistré")
    nl = fin_de_ligne(py)
    i = re.search(r"^[ \t]*from[ \t]+routes\.bancassurance[ \t]+import[ \t]+bp[ \t]+as[ \t]+bp_bancassurance[ \t]*(?=\r?$)", py, re.M)
    r = re.search(r"^([ \t]*)app\.register_blueprint\(bp_bancassurance\)[ \t]*(?=\r?$)", py, re.M)
    if not i or not r:
        raise ValueError("lignes d'import / d'enregistrement de bp_bancassurance introuvables dans app.py")
    py = py[:r.end()] + nl + r.group(1) + "app.register_blueprint(bp_telechargement)" + py[r.end():]
    return py[:i.end()] + nl + "from routes.telechargement import bp as bp_telechargement" + py[i.end():]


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
    texte = (MOD + ROUTE + JS + CSS).replace("\r\n", "\n").replace("\r", "\n")
    if hashlib.sha256(texte.encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_telechargement.py n'est plus identique a l'original (il a ete modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation, place-le tel quel a la racine du projet,")
        print("sans l'ouvrir pour le modifier ni le copier-coller, puis relance : py installer_telechargement.py")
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
    ba_py = trouver("dashboards/bancassurance.py", "dashboard_bancassurance.py")
    app_py = trouver("app.py")
    manquants = [n for n, p in (("templates/index.html", index),
                                ("dashboards/bancassurance.py (repère de l'emplacement des dashboards)", ba_py),
                                ("app.py", app_py)) if not p]
    if manquants:
        print("Fichiers introuvables : " + ", ".join(manquants))
        print("Place ce script à la racine du projet, à côté de app.py.")
        return 1
    if not os.path.isfile(os.path.join(RACINE, "partage.py")):
        print("[ARRÊT] partage.py introuvable à la racine du projet (il fournit data_service aux routes).")
        return 1
    chemin_m = os.path.join(os.path.dirname(ba_py), "telechargement_eer.py")
    module = os.path.relpath(chemin_m, RACINE)[:-3].replace("\\", "/").replace("/", ".")
    route = ROUTE.replace("__MODULE__", module)
    crees = {rel(chemin_m): MOD, "routes/telechargement.py": route,
             "static/js/33_telechargement.js": JS, "static/css/telechargement.css": CSS}
    try:
        nouveaux = {index: patcher_index(lire(index)), app_py: patcher_app(lire(app_py))}
        diagnostiquer(lire(app_py), nouveaux[app_py], app_py)
        compile(MOD, "telechargement_eer.py", "exec")
        compile(route, "routes/telechargement.py", "exec")
        try:
            import openpyxl  # noqa: F401
        except ImportError:
            raise ValueError("le module openpyxl n'est pas installé (py -m pip install openpyxl)")
        for r in crees:
            if os.path.exists(os.path.join(RACINE, r)):
                raise ValueError(f"{r} existe déjà")
    except Exception as e:
        print(f"[ARRÊT] {e}\nAucun fichier n'a été modifié par cette installation.")
        if retire:
            print("ATTENTION : la version précédente a été retirée juste avant : le projet est revenu à son état d'ORIGINE.")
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
    print("  - index.html : feuille de style telechargement.css et script 33_telechargement.js ajoutés")
    print("  - app.py : blueprint telechargement enregistré")
    for r in crees:
        print(f"  - créé : {r}")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_telechargement.py --annuler pour tout défaire)")
    print("Relance Flask (le backend Python a changé), puis Ctrl+F5. Boutons : « EER non activées » (Focus EER), « Zoom forfaits » (Focus forfaits), « Ouvertures agences et caisses en retard » (qualité de service) ; Stock clients : « CDC inactif » (bande Synthèse) et « Attrition CDC » (bande Attrition) ; Intensité relationnelle : « Vus O-N ».")
    print("Journal des téléchargements : telechargements_journal.csv (racine du projet).")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
