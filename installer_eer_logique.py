# -*- coding: utf-8 -*-
"""
installer_eer_logique.py : Focus EER, retour à l'ancienne logique des EER activées.

  • Carte « EER activées » (et taux d'activation) : reprise depuis le fichier des EER brutes
    (perf_strat / feuille EER, colonne « Production Clients En Nombre Actives »).
  • Tableau « Tendance des EER » : les colonnes des mois continuent de lire le fichier des EER activées ;
    la colonne « Total » des EER activées N et N-1 est reprise des feuilles EER / EER N-1
    (cumul jusqu'au mois affiché) et le % d'évolution du total est recalculé.
  • Courbe d'évolution d'activation : inchangée (fichier des EER activées).
  • Graphes « EER activées par segment » : tout le volume est affiché ; les lignes sans segment
    sont regroupées dans « AUTRES SEGMENTS » (le total des graphes = la carte EER activées).

À placer à la racine du projet (à côté de app.py), puis :
    py installer_eer_logique.py            -> installe (relancer Flask ensuite)
    py installer_eer_logique.py --annuler  -> retire l'ajout

  Modifie uniquement dashboard_eer.py : un bloc est ajouté À LA FIN du fichier, entre deux repères
  « COMPASS-EER-REGLES ». Le reste du fichier n'est pas touché. Sauvegarde dans _sauvegarde_eer_logique/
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
SAUVEGARDE = os.path.join(RACINE, "_sauvegarde_eer_logique")
MANIFESTE = os.path.join(SAUVEGARDE, "manifeste.json")
EMPREINTE = "f2b48e41d2cce01b427cda58f6073c7e220c188aaf7a4a14bd87317782e190ed"
_PAYLOAD = {"bloc": "eNrNWMtu20YU3fsrpjSKkoHE2FvVCiC4ShDAVoLYyUYwCJocyWz4yszQteC6v9B9V1nW6A8U6C7+k/5Af6HnzgwpiZRsJ82iQqwh53HPvXfu40S77NmzZ+zw1fHr0clJfzx+038zfnE0PmFukksVpikXAcdfWsyTDxX3y4XH+n2Wc1aGkmVFnMwSLtjdR5aGLAuTfCfmMxZERYZ1qY8KPk+5dIMoxQz3BjsMH8dxnhdRJRkgmZnqsygUirNPf+jJMFLJ5d0tl+zTX2zABC9FIjmLeVklktBmvEqgH2aMlHNRKTy6JRezQCoRKvaUFryeFs9YVKRFnmuA16KIKwAUOTtME54riMjZpMjOBWcjQja4bphHWMYh6wCPfW+VVeF5ysOKpJ3yPMbGpSpa46yAntvVbezrNYqdFvB4fYT2aP3ZpL/foEZFJc4h5Dt9PNQWDFiSRxdhPoc05m7FWao+F2F5QQa2PV2Ggkk+z+AQY4MqKsUg7LJIq4wzLhULZ7Mkuri77WEehiXzHIMMc1mftN6WBYTg7kVRlVp4THsAOXp7+gYBdjJ+cTyenJ4AyEc06FNJVhZCQQ34UzL8C8pYLwSFSOYJXDRkNo78OVc6vOQiVzCGGwEzhvlQKeHWR3rMacLRhKLTY8/DtAlF+giuKpEbqHcvf4B6Q3btYKMzGU308Goy1uPboyMa+/rl6chsoe9d+7bn3OxoQZQIbSVdydNZj8ViOClItViUpX2sIvsQzjliyb5koYgumhdElH2UnJLNLKzZIclF1vQlWiwsFn1prCpqkMzQYJnBotHXEs2OXoOnxGIJro2eAZ9g9f3oHHGdZUaSgxByzhcq5a1hIW0CxG4NGNg0cmPYPNVTh6+OgtHh6ct34xMAPybpnd4axL2fTQJ5R+DZutKIUPgI+U03xwqBN59npVrQc22RXR50dDFxSte8tnRJl17GviqCHHkqkghOmFppZz3GhSiEHDpRwUXEHc+foUTkobu3rhvETh0KV10ROCkPwbO0CJV76csqc73uDSDrH7gBZHqAS8cNHCXnnGrTia0xJhTs9N3t2nzXbzUavJMXaouHKP6t7dh7VlvqwOhQqkWJpFDC8/FFf0npmueqRJC63kZx0v/pggvu/iL9RCa5ayqEB8VbpczZcB6XQVXr0teF8HzhSs94srM1rJRJX+NwfdIvi9Ltwnjkjs402oDB85M85leMo8axPX9vq1J6nJq3b4Zs78yXKL/BZZhWaNihjNDXknw+NNVyQzCWEDK9dmzhdwbsPZyC47wSeDF2XHk3bIbYxtLVioaKZ9L1zjpCYZhxxGBjIgLTD3FXeeyu4nZ8saqHkXezyQDEOySCdiSUxUEtkMIe880BfhXxEmGpB0p3tKZW7IGd5MqdOX//9vGfP39lS3Ljirvfqet4aKfX/GYlRlaSWc+1m4Xf6ltQ6lRUptFt64LY02mM+sAuaBuI2+lDrMWmMLgdz2VF2SpX6AXoFXV/onxdftGzQG2yZWgNpHeOsAnjSvObNr3DmiUyLSa0iuE+pqKDXlVZlbIfK/mh+g6ma15WsxiQIvYt6NTdLVEcLUnwKEyjCvXIX+MegdrAPpR14rLl2+IpAw1rW7C1xTRVqtGYSlIKy5Xm/XDvbMQ8eVIf3/k/dMPP7oRf3gVt0tDC0nG65vtRUS5W6mo8dYJLncrt1vh5nZE265jpeBaOdY6xQtWGdrQsbA6uNCwGatsEwbpl2TZNafsGVdd5F7lgmqFBQXmP/czcjB0MG6SVQmsdaIqz9VHd2zu8tQ7vr8RbtzLVQH0lrnoPNa19Ud+jfk9DUI/AuJzSjtiBqwXV9ED3Wn2Nup+uBZ696EbyVt7Wxib/xlzkKKT6esnZbm042VwbXFu6fttUKOIkwv39dxatcrqHTUXLMvWVktU+uX/fUarW9x23/3WkTiu16x0zgzPTFvkj/pASeTA7BptYQ2pkvC8Tx2PDoVFhtOw0jk49WHsvfdSKTR1FLUvXDpV39vD0EXCw3QLufzbi/rqbCyrq16uAgxrenPLaDrr5Uu+V+HkBrE8hbhzvEbqagsjRO11TULBkJLW971Fl3wNpvn8f3GZ3el+HfdUV7GH6ta21r1CqZbff2fQT15iL4+Qqyb2dXXZwcLDhZ7WdfwEnBOZX"}
BLOC = zlib.decompress(base64.b64decode(_PAYLOAD["bloc"])).decode("utf-8")
MOTIF = re.compile(r"\r?\n*# >>> COMPASS-EER-REGLES.*?# <<< COMPASS-EER-REGLES[^\n]*\r?\n?", re.S)
CANDIDATS = ["dashboards/dashboard_eer.py", "dashboard_eer.py", "dashboards/eer.py"]


def lire(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def ecrire(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def rel(p):
    return os.path.relpath(p, RACINE).replace("\\", "/")


def trouver():
    for c in CANDIDATS:
        p = os.path.join(RACINE, *c.split("/"))
        if os.path.isfile(p) and "class EerMixin" in lire(p):
            return p
    for dossier, _, fichiers in os.walk(RACINE):
        if "_sauvegarde" in dossier or "COMPASS_leger" in dossier:
            continue
        for f in fichiers:
            if f.endswith(".py") and f != os.path.basename(__file__):
                p = os.path.join(dossier, f)
                try:
                    if "class EerMixin" in lire(p):
                        return p
                except Exception:
                    pass
    return None


def verifier_integrite():
    if hashlib.sha256(BLOC.replace("\r\n", "\n").encode("utf-8")).hexdigest() != EMPREINTE:
        print("[ARRET] Ce fichier installer_eer_logique.py n'est plus identique a l'original (modifie, recopie ou coupe).")
        print("Aucun fichier du projet n'a ete touche. Retelecharge-le depuis la conversation puis relance : py installer_eer_logique.py")
        return False
    return True


def annuler():
    if not os.path.exists(MANIFESTE):
        print("Rien à annuler : aucune installation trouvée (_sauvegarde_eer_logique/manifeste.json absent).")
        return 1
    m = json.loads(lire(MANIFESTE))
    p = os.path.join(RACINE, m["fichier"])
    if os.path.exists(p):
        actuel = lire(p)
        propre = MOTIF.sub("\n", actuel).rstrip() + ("\r\n" if "\r\n" in actuel else "\n")
        if propre.strip() != actuel.strip():
            try:
                compile(propre, p, "exec")
                ecrire(p, propre)
                print(f"  ajout retiré : {m['fichier']} (le reste du fichier est conservé)")
            except SyntaxError:
                shutil.copyfile(os.path.join(SAUVEGARDE, m["fichier"]), p)
                print(f"  restauré depuis la sauvegarde : {m['fichier']}")
        else:
            print(f"  inchangé : {m['fichier']} (aucun ajout trouvé)")
    shutil.rmtree(SAUVEGARDE, ignore_errors=True)
    print("\nFocus EER remis comme avant cet installeur. Relance Flask puis Ctrl+F5.")
    return 0


def installer():
    if not verifier_integrite():
        return 1
    if os.path.exists(MANIFESTE):
        print("Une version précédente est installée : retrait, puis réinstallation.\n")
        if annuler() != 0:
            return 1
        print()
    p = trouver()
    if not p:
        print("[ARRÊT] Fichier du Focus EER introuvable (aucun fichier .py ne contient « class EerMixin »).")
        print("Place ce script à la racine du projet, à côté de app.py. Aucun fichier n'a été modifié.")
        return 1
    texte = lire(p)
    if "COMPASS-EER-REGLES" in texte:
        texte = MOTIF.sub("\n", texte)
    if "def get_eer_synthese" not in texte:
        print(f"[ARRÊT] {rel(p)} ne contient pas get_eer_synthese. Aucun fichier n'a été modifié.")
        return 1
    nl = "\r\n" if "\r\n" in texte else "\n"
    nouveau = texte.rstrip() + nl + nl + nl + BLOC.replace("\n", nl)
    try:
        compile(nouveau, p, "exec")
    except SyntaxError as e:
        print(f"[ARRÊT] Résultat invalide ({e.msg}). Aucun fichier n'a été modifié.")
        return 1
    r = rel(p)
    os.makedirs(os.path.dirname(os.path.join(SAUVEGARDE, r)), exist_ok=True)
    shutil.copyfile(p, os.path.join(SAUVEGARDE, r))
    ecrire(MANIFESTE, json.dumps({"fichier": r}, indent=2))
    ecrire(p, nouveau)
    print("Installation terminée :")
    print(f"  - {r} : règles Focus EER ajoutées à la fin du fichier")
    print("      carte EER activées  -> fichier des EER brutes (Production Clients En Nombre Actives)")
    print("      tendance des EER    -> mois : fichier des EER activées ; Total : feuilles EER / EER N-1")
    print("      EER par segment     -> tout le volume, lignes sans segment = AUTRES SEGMENTS")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_eer_logique.py --annuler pour défaire)")
    print("Relance Flask, puis Ctrl+F5. Version légère : relance py generer_compass_leger.py.")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
