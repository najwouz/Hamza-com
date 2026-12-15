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
EMPREINTE = "2d8c1b3bb821e460fa8d28387e06726df2b3dda99b32da5422e82d9adde05e98"
_JS = """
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
+CIlIYDaqlYRxI2vhGL+f5772M8=
"""
_CSS = """
eNrNW82O2zgSvucpiATB2IHl0b9kN3axbo8NzGGSATKHXSz2IFu0zYksaSTZ3Z3BvMseZ3YfYW+b
F9siqR9Somy5O4dtpH9kkVXFYrHqqyrm23coiHBW4Hy6zXM0R/lTXnz5/YhR+E35Ai0//PDj4uNH
NNrh+Mu/igxP0DZKtgf4vQnimHz5PYPhGEXffDjj7Ezwwxi9+/bVmyDSjkkIVNCvKE1yUpAknqMd
ecThHSJxjos50u/QZ43EIX6coxl83aGQ5GkUPMHACD/egXRkH2ukwMd8jrY4LnB2h34+5QXZPWnb
BJ7jonmxgw+0XXAkERAg8QFnpLhDv4myTOFPGBZKQgWbPIlOBRbl2gTbT/ssOcXhHGX7TTAy9Qmy
TPiG31PbGfMhYZak2o5EwH+ONtEpG1npI7wLYnIMSurRmjKcmk6OcJBjhUSbBJYoiZThCKafYfAD
CYvDHB1JPHJcPX2coJl5fgAWx+BRO2CyP4DAvnk+dJRHf2ohyfCW09zCIo+xvLQ3u93u7hVCmyQL
caZlQUhOoGrDTYHAJnnU8kMQJg+gEmTa6SOiEnB9gBr4P1gYSJPA5u8iOvJAwhDHLRXcsxVOrRxt
Txuy1Tb4M8HZaAoKnfqUxgQZY4Vm6M4y1QwxjH2QgugmFT0NwpDEe3j0QWBTZ8sR122urZVt31Gl
JFmphz72GgFTo0KUe2EzcpXu+VNLgY7+tsXw3tNt3f0aFp6Tz3herontcX7ISPyJmW1nBQcQm816
KMX1dF2iYziUTmdenpzyamo50JiyoUkabEkBC5h6DrXCbE9irUhA9aaS0iOQKUdFeAcSBKcikZUT
g3orFbJlSLsiLprZZURiXJu+AaNPWU6HpwnhahJEVAk0P1BrBbHqcYZi2DbJUqqCxpToAeAno7J2
7alazsCzx01UVyqKWoLC1JVWbVJRbIXhGaI1cn1TscHBkbBlkWtvPVvPegX5MyKyAZimyuJEAzCU
69qCGya/nOjSSrmq7a3OhCzWd2tjTTcE9dHhkrWJdPieyZ5EQbxVMF7p/sJYtRmv195qqWDcEJI5
V1S6/jwLzkmXq2159057uavV2lUulxOROVYUOhwLApH56lG36P5UtIyFuTJV56PAjwVunX2Tn/1q
rvWdvXYGnf4QFwGJ1J6kouYt/YW/lKnZSmpnElLJqIQa85yNa2wTq8+KyUh11NChnRIcDgw0Hf+c
gyPBENSKB4zjS0fWF05ndWT44WSWwAxf0ruoJ2flrtxZn+hRsMHRLZGSebKO7+wQTz5RS1aFMslL
C9675ZIA2EmaYBHZrDelslZXba0D5Kv9uSSlv9Yt3aET/vIJP+2y4AhotgRjYI5ZchQjAI2dqEja
QaE9+75EaorpRRbE+S7JjnP+JwA4/LcRjRdjlG9B2tF05o2VbISpPBRSvmydHGqrIHTGtcYVuUmK
IjlWTw2m1qlOS9TimCJqccxe1CKE4ZbyKVC8CqLEiMGO3osQj4xBmenYPRCUabFUUq1ReJdXRsOV
WVuLoHW+P8ZU98byYGpgwZYiceaHJUz7MYkhTJpTm+N6ULqWnArIIXYkJjSbqBloCewWiZmCIUK/
lXkwK443PSkJ8xIaU2S55fwBEgKt3FlT2llT9js6clUwwWg7xdIndwII7Hm9gdw4b9tApZMwG68n
AG9JHSzcd92Z0hGppkPQvjK7Cd/SEefb+ivS305AAfDD0GHXJHPJkgIO90hnp9lz1G8NO8R7NsLv
ma8ZZj2kh4hfDZj10XCqEeAxvn3Xl5NDbl/bLrzJ0TEpcjTKcJqRnH+A8zzYY/rQEGGpvKCdw/GH
pFC7PykJpih03OsSffZS4QcrGtzOlF5xymTDGS4t7YQOBpoejhARCnAE3bdm9Va0BhKzHGIDFvPp
TkmVTgILBj0204XTzxUx9br5LKSz8NMYU598ELJgQEKMNXia7egcZCNN+wTqReBz8nG/DOB/i0GB
Rit1Lu2D22xD6VhKQqjyWhPRVdafcSL1B2rxQLUbKiKcp70ae8pnv11RMXxrYk9c0Bj13g1eozhJ
mVNz2NYvCNh68Qw5XG9imNbEB0lmLxKEofYg1njpDAxzPt9g0CxmCL70i6/ff/jp+/X3y8VP3394
//quzyYl16x0zCjCBWySRrEnR5gyqq4qOyqHWa8RMBaaKZbIQwzH42XY4ViU6phsaVTk8PsI1Z4I
9xqlzY/6K7o9DEXkPQmuLzDk6USZTwgzNydAOXFTh/HFsOfLUW8AIO2W+BxnUn1PLWqUHfQpHqUg
iqCiJVT1OqJOKXTYNQLz8oUchGzTNRd09qtDcYz+HgZFoBUHfMR/ep0nx02GX/8D9ZQLJULGyoSE
jhIaTKcqOMiYzrUca3ETnSr5rPNid7Vc3UiizDkrEktruV4ubyJR5m+tnNtcQa5qNqditlj4C54V
HHFIAjRKM7zDWa5lODxtcUh9fVmCpc9jIKmGg6pocyVqCOAeQrX2wi+UF0n2RCM0K9jRB+0zL1Sq
cP1vrWH1k9JLgWe6UCDX7L7soc499Lvq1Gj4DDTzcvktlwQcIXzuKQ0YNCpB2QSqMc5StxcT1HzC
nVf9SbvK/lNyymDxELKoHw0yAYj3Lp2BTGH9lySr2a/XzsJeiZLVn/Ax40scz6cefm/ce2/hre4U
BtO/c8GuYLnM4I0rg8TVcrWx5u7k6n72S4febIpYS7NkxwpAquZGTd1QZvotu56mASQZUYSBKM4x
r+zVJMwOki8t4lcONLvY2XJ1ATy/qeUe1rCCtEBXNYqgnWHQdoYNDmJmjl+Y/6oaSXIficvMVaVt
gzAb0EmyTd5JslknqQqh9I1X95gO427W6IvF76bV04YcUs5u0ZaRr+gb0QB7yimCwRHUyev08tl9
I0kTmyADI7mUVHNAw2vk/G8J6ahQii2VV5x+xhSGRqVhV+q1FAfP7AUiqPkxtZQNtl7eRMRYJZ6s
2yU6PeqlKeiKZqCKbNmD69Ukr/OUmhRLFRw+D+/d6QP0G5wBDGQNqLJcEQZa7iD3xlba7iB83dac
QvSYZc1XavRTp2f2kJacr/YKyTEtIK3rvHhsxaDLjbgLfTbfucBY3QDsdJYU8x/l9Vq6qv2nUlXE
GwWXe/yKiYPuBqgWKvS4xNMMBggDahBhmFDGoeWgoEAmrwVOqhyAFZzezO6hau0i26EP1kJf6Et2
ZtVOTmpx3cwXQrxllXzvZ66jryq+35m27l/gWze4bubprBe+53Ge5tq1bbvkaeimaywu8Kwwtnp3
uGWZvuB8+ANzUMwB9KSojvO2DSU/FisO4m3n9sDTuizg2aJ78uwh7kkZBAx3/PVcFL+0UJ5KuXug
Uv2BpP3ls+eXKlgfT9iWU5ribMuwzVV1ALICqFEn/A4t1qh6GmWy31qqYfcsVWqkipcOpEX5bFGS
H5qaPaGz20x127UOLnjjTWdOh7qtdrDK9qrVoe8OvT2gxiOtRssw0c4JyS4e1rLbxDfEYuKojuhf
4Ygyn1DjAvdSMK/a2k0Q615vanckqdmqWpKd4GwrW5KD8Y3fvVVVXU9SKro3op76NFvhLl/sChpm
p9kj25t7FXTtgxO78tc1wKxzd60FDj1dlGUmQzy7t8OrYA9cuOU0TU3Leqs+F5VYpUKaGa73ttvy
Kf39DX1dzWZh43Iztxtmfrup8HSlYKPYjiZIDig7sQISAQ2kgKfB81KhGZiYIxwjXtaHp19OBOG8
YJ+Bu8nCCf2TFdvLtwF4d9g86Dclm58xq3kKXMrboJKclNtNoMnjQMKAPhnDDt7CcIwKRywM23CR
w3GEafjG7AKOYKxvAk5t3u69vTAWFW/TuJH3YPDU5mtAmckq12zYsOrVIL7p7jJm0kXMpNeYyXOl
c6vKiS/fcmMzJFz1467EVVXVnDXMeaOsK7X2vKufCkIAyYTbm1K+aLvPB2T2VwRk5S0l5XVOWSkK
gGIMAiiGoySYsgJi59LRoGueEiEot5yO+FJ/p38SIMNYJUU3HMuIz+hHfP3Mpu27Qnx76c1ux4Nv
q4q/FaZYr/2l714keVaR9KBcbHhgK4bBIKsp0PTXK32xUtKMSF6w0lVdQqKXPaqN1F98/VS8IFJ1
9/o2lWL8bkOBA6EGP+kN+r6AHf1xL4tp1USWbq5awuU415pZTv/8svfbN91eLtaepZ5etAxPV9yE
8dVZjH0li5EKM60UxO7TeFGdBsU1ZtlObnKOurRl4PaEzmiNFGuNKT2eTndwQLGKyjaPAp45RkJX
ruKj96xnmhaX2rsqNz3AZUZw4DllufVamRRSzDirZlywIpA9bp/YpsraNyE/0iZyt1qrMEcJrSvp
bVp2bPfZ8cMBDISZMabg8CEL0l69bYSmbO0G1QoTh17wbnA4mjJm8RQxGQB4RtKyZ33CK7dQKlM2
bon+hxVlgBAS5PqOfPduQ3mdXUoVKghz0w3SmzrNLeB2C47/77/R++R0xhATvvwBj/9BI/AEaZIF
EAryCQUiv5y++fJPuCuMoC+3PQSAEBA019ltsRAuvn35A+fja+A9Bh6D8KtTF/+qet+9XeFXz1qY
M3qE4UGnF597643x+TJ+FRsO/OF6zY8xGhg0JZ/K3Q1kQUXlV+0Xwdz4DE2bcI+fH4O6d0qkeghX
+gtwE0go4WdXKmi69v8HfrbMHtlVeNl6bkGP0lMU9EpP25rvSCU9Sux/NdWp1Q==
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
