# -*- coding: utf-8 -*-
"""
installer_eer_logique.py : Focus EER, retour à l'ancienne logique des EER activées.

  • Carte « EER activées » (et taux d'activation) : reprise depuis le fichier des EER brutes
    (perf_strat / feuille EER, colonne « Production Clients En Nombre Actives »).
  • Tableau « Tendance des EER » et courbe d'évolution d'activation : INCHANGÉS,
    ils continuent de lire le fichier des EER activées.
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
EMPREINTE = "94e4e9ef85bacf2293f3672c4d5be8a846fbf73c409c84b4d380ed0b15fb9f2b"
_PAYLOAD = {"bloc": "eNqdVs1u4zYQvvsppsqhEmBrc3bjAEbqXSyQOIvYu5cgEGhp5BCVSJak3BhB9hV672mPDfoCBXpbv0lfoK/QISnb8U/aooItkkNyvvkfncD5+TlcXF99GE4mvdHopnczenc5mkDMhbGsqlBnSP9KzvmPDaZqmUCvBwJBMQO1LHjJUcPqC1QMasZFp8ASslzWtG/8VY3zCk2c5RVRMOl3gJ4oit7KvDFAkBBIPciZtghff/NEllu+WD2jga9/QB80Ks0NQoGq4cahldhwko8ogctMN5amsUJdZsZqZuGN20i6nj1ALisphAf4oGXREIAUcFFxFJZYCBjLeqYRhg454MZM5LRNl1oDJPBdK6xlswpZ47hNURR0cCsK3URLeI2eEfFbrwrzaH3gIr9nYr56JlH3VdjovIWZa6bunTD7VlFMg8F5TcIHC1nZWCBmC1k1NQIaC6wseX6/eu4SnWzG54IGw4RZ32wtYyQxIT9p2SjPvHBnCHL4cXpDwTAZvbsajacTAkrJc/4Wr5XUlsQg3Q3QL1OF38ik5nNOJhtA6/N0jtaHglkKS8pgYFAC0Zm1Ol5f6UK0CZ0QNlEX3rJqEzbu0WgbLQLUp/ffk3gDeIzoYDQejv1wPR758ePlpRt7fvFmGI6490m7Oo2eOp6RC9p9IWODVdmFQg/G0olWaKXaaZO3EzZH8nu7qJnO7zcLyU07NegSI2zs6GGciVrVt2iFbrHcy2M1+QYpDBusMLRo7rVFa8dkg2f1cgvulS4J38F6//h4jqNt9jgDUchF/1OoZAeLci+j2F0DZm0uxgXpfOtJF9eX2fBi+v7TaELA/yVBo+4OxD8+xxjiAcO7XaEpQslGVG2c50BqWqVYK7t087VG7Xb/QJYQp87NO1sL53RVpFZmgvJU85yMcNtyu+sCai21GUS5RJ1jlKQllQjB4tNd2YjtbeTC1VcEdMIT47KSzMaL1DR1nBx6gLL+XzxAmZ6R08kDl3yGrjZN2hoTQqElr5536Id2W6ORdYS0r1jIxX+rO529W2sakdLM2KWipLA6Senl/lzFYd4oCtI4OcrOpD/do8b4s0m54SIOFSIhwfdKWXTkPjnDVa1F6gvhbBmbJFjy4ChrbEjfYHB/M1VSxYcwiTPHAZnaQMBLuSjwAZBqHJymp68K5cfbsPpmAKd3qaHymy1Y1VBzZSanHsTFfBCq5ZFgVMTk9jFqC3/Uhx/IKHQdG02LoMdD8gQlxTZtPbyQ0GJt4uTugCkpFgzRP5qIhJky8pUo4pe4B7Z4KUfg93RMAYp34kifCNxlcbZm6MKe6JsL+JCjorD0g0t3ak17sUdfEsLGZfTnL1/++v1n2H6IxHr1q+s6CbXTR3x6ESMvktnT9ptFute3SKipbkKje60L0pmDxtjpHPt2GqG+4g9cJJ0TODs7O/K91vkbden/RQ=="}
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
    print("      tendance des EER    -> inchangée (fichier des EER activées)")
    print("      EER par segment     -> tout le volume, lignes sans segment = AUTRES SEGMENTS")
    print(f"\nSauvegarde : {rel(SAUVEGARDE)}/   (py installer_eer_logique.py --annuler pour défaire)")
    print("Relance Flask, puis Ctrl+F5. Version légère : relance py generer_compass_leger.py.")
    return 0


if __name__ == "__main__":
    sys.exit(annuler() if "--annuler" in sys.argv else installer())
