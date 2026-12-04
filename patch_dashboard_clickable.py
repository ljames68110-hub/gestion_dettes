# -*- coding: utf-8 -*-
"""
patch_dashboard_clickable.py
Tableau de bord / Recap : cliquer sur la ligne d'un client ouvre sa fiche
(Soldes & Dettes) avec toutes ses transactions. Les lignes de sous-total ne sont
pas cliquables. web/index.html seulement. Idempotent, CRLF/LF preserves.
"""
import os, sys

F = "web/index.html"
MARK = "/* ligne client cliquable */"

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
def eol_of(t): return "\r\n" if "\r\n" in t else "\n"
def J(lines, eol): return eol.join(lines)

def repl(t, eol, old_lines, new_lines, label):
    old = J(old_lines, eol); new = J(new_lines, eol)
    n = t.count(old)
    if n != 1:
        print("  [X] %s : ancre %dx (attendu 1)" % (label, n)); sys.exit(1)
    return t.replace(old, new, 1)

BUILD_OLD = ["    return Object.keys(map).map(function(cid){var v=map[cid];var c=cumul[cid]||{e:0,q:0};return {nom:v.nom,vendu:v.vendu,rembourse:v.rembourse,dette:v.vendu-v.rembourse,cumul:c.e,venduQ:v.venduQ,rembourseQ:v.rembourseQ,detteQ:v.venduQ-v.rembourseQ,cumulQ:c.q};}).filter(function(r){return Math.abs(r.vendu)>0.001||Math.abs(r.rembourse)>0.001||Math.abs(r.venduQ)>0.001||Math.abs(r.rembourseQ)>0.001;}).sort(function(a,b){return b.dette-a.dette;});"]
BUILD_NEW = ["    return Object.keys(map).map(function(cid){var v=map[cid];var c=cumul[cid]||{e:0,q:0};return {cid:cid,nom:v.nom,vendu:v.vendu,rembourse:v.rembourse,dette:v.vendu-v.rembourse,cumul:c.e,venduQ:v.venduQ,rembourseQ:v.rembourseQ,detteQ:v.venduQ-v.rembourseQ,cumulQ:c.q};}).filter(function(r){return Math.abs(r.vendu)>0.001||Math.abs(r.rembourse)>0.001||Math.abs(r.venduQ)>0.001||Math.abs(r.rembourseQ)>0.001;}).sort(function(a,b){return b.dette-a.dette;});"]

ROW_OLD = [
"    rows.forEach(r=>{",
"      const tr=document.createElement('tr');",
"      if(pq){",
]
ROW_NEW = [
"    rows.forEach(r=>{",
"      const tr=document.createElement('tr');",
"      if(r.cid&&typeof openClientSolde==='function'){tr.style.cursor='pointer';tr.onclick=function(){openClientSolde(parseInt(r.cid));};}/* ligne client cliquable */",
"      if(pq){",
]

def main():
    if not os.path.exists(F):
        print("ERREUR : %s introuvable" % F); sys.exit(1)
    t = read(F); eol = eol_of(t)
    if MARK in t:
        print("  [=] deja patche, rien a faire"); sys.exit(0)
    t = repl(t, eol, BUILD_OLD, BUILD_NEW, "build() cid")
    print("  [+] cid ajoute aux lignes")
    t = repl(t, eol, ROW_OLD, ROW_NEW, "ligne cliquable")
    print("  [+] ligne client cliquable")
    write(F, t)
    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (lignes clients cliquables).")

if __name__ == "__main__":
    main()
