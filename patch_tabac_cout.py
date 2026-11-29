# -*- coding: utf-8 -*-
"""
patch_tabac_cout.py  (v4.34)
Vente payee en tabac : au lieu d'etre valorisee au prix du type de tabac (souvent 0),
elle est valorisee au PRIX DE REVIENT (prix_achat) de l'article catalogue du meme nom.
Ainsi la vente n'est plus a 0, le tabac recu entre au stock a son cout, et sa revente
degage la marge dans le benefice.
web/index.html seulement. Idempotent, CRLF/LF preserves (remplacement mono-ligne).
A lancer dans le dossier du projet : python patch_tabac_cout.py
"""
import os, sys

F = "web/index.html"
MARK = "/* cout tabac depuis catalogue */"

OLD = "var prix=parseFloat(t.prix)||0;"
NEW = ("var _catT=(catalogueCache||[]).find(function(a){return (a.nom||'').trim().toLowerCase()===(t.nom||'').trim().toLowerCase();});"
       "var prix=_catT?(parseFloat(_catT.prix_achat)||0):(parseFloat(t.prix)||0);/* cout tabac depuis catalogue */")

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)

def main():
    if not os.path.exists(F):
        print("ERREUR : %s introuvable" % F); sys.exit(1)
    t = read(F)
    if MARK in t:
        print("  [=] deja patche, rien a faire"); sys.exit(0)
    n = t.count(OLD)
    if n != 1:
        print("  [X] ancre trouvee %dx (attendu 1) -- rien modifie" % n); sys.exit(1)
    t = t.replace(OLD, NEW, 1)
    write(F, t)
    print("  [+] vente payee en tabac valorisee au prix de revient (catalogue)")
    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (valorisation tabac au cout).")

if __name__ == "__main__":
    main()
