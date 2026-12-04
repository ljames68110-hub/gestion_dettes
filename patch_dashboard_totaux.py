# -*- coding: utf-8 -*-
"""
patch_dashboard_totaux.py  (v4.37)
Tableau de bord / Recap : un sous-total par CATEGORIE (Argent, Tabac, Cantine) a la
fin de chaque section, au lieu d'un seul total global en bas.
web/index.html seulement. Idempotent, CRLF/LF preserves.
A lancer dans le dossier du projet : python patch_dashboard_totaux.py
"""
import os, sys

F = "web/index.html"
MARK = "/* sous-total par categorie */"

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
def eol_of(t): return "\r\n" if "\r\n" in t else "\n"
def J(lines, eol): return eol.join(lines)

SUB_OLD = [
"    });",
"    if(sp[0]!=='tabac'){gv+=rows.reduce((s,r)=>s+r.vendu,0);gr+=rows.reduce((s,r)=>s+r.rembourse,0);gd+=rows.reduce((s,r)=>s+r.dette,0);}",
]
SUB_NEW = [
"    });",
"    (function(){ /* sous-total par categorie */",
"      var _nom=sp[1].replace(/&#?\\w+;/g,'').trim();",
"      var _tr=document.createElement('tr');_tr.style.cssText='border-top:2px solid var(--gold2);background:var(--bg3)';",
"      if(pq){",
"        var svQ=rows.reduce((s,r)=>s+r.venduQ,0),srQ=rows.reduce((s,r)=>s+r.rembourseQ,0),sdQ=rows.reduce((s,r)=>s+r.detteQ,0),scQ=rows.reduce((s,r)=>s+r.cumulQ,0),sce=rows.reduce((s,r)=>s+r.cumul,0);",
"        var dc=sdQ>0?'var(--green)':sdQ<0?'var(--red)':'var(--text3)',cc=scQ>0?'var(--green)':scQ<0?'var(--red)':'var(--text3)';",
"        _tr.innerHTML='<td style=\"font-weight:700;color:var(--gold2)\">Total '+_nom+'</td>'+'<td style=\"text-align:right\" class=\"mono\">'+(Math.abs(svQ)>0.001?pqf(svQ):'\\u2014')+'</td>'+'<td style=\"text-align:right\" class=\"mono\">'+(Math.abs(srQ)>0.001?pqf(-srQ):'\\u2014')+'</td>'+'<td style=\"text-align:right\"><span class=\"mono\" style=\"color:'+dc+';font-weight:700\">'+pqf(sdQ)+'</span></td>'+'<td style=\"text-align:right\"><span class=\"mono\" style=\"color:'+cc+';font-weight:700\">'+pqf(scQ)+'</span><span style=\"color:var(--text3);font-size:11px\"> ('+(sce>=0?'+':'')+fmt(sce)+')</span></td>';",
"      } else {",
"        var sv=rows.reduce((s,r)=>s+r.vendu,0),srr=rows.reduce((s,r)=>s+r.rembourse,0),sd=rows.reduce((s,r)=>s+r.dette,0),sc=rows.reduce((s,r)=>s+r.cumul,0);",
"        var dc=sd>=0?'var(--green)':'var(--red)',cc=sc>=0?'var(--green)':'var(--red)';",
"        _tr.innerHTML='<td style=\"font-weight:700;color:var(--gold2)\">Total '+_nom+'</td>'+'<td style=\"text-align:right\" class=\"mono\">'+(sv>0?'+'+fmt(sv):'\\u2014')+'</td>'+'<td style=\"text-align:right;color:var(--red)\" class=\"mono\">'+(srr>0?'-'+fmt(srr):'\\u2014')+'</td>'+'<td style=\"text-align:right\"><span class=\"mono\" style=\"color:'+dc+';font-weight:700\">'+(sd>=0?'+':'')+fmt(sd)+'</span></td>'+'<td style=\"text-align:right\"><span class=\"mono\" style=\"color:'+cc+';font-weight:700\">'+(sc>=0?'+':'')+fmt(sc)+'</span></td>';",
"      }",
"      tbody.appendChild(_tr);",
"    })();",
"    if(sp[0]!=='tabac'){gv+=rows.reduce((s,r)=>s+r.vendu,0);gr+=rows.reduce((s,r)=>s+r.rembourse,0);gd+=rows.reduce((s,r)=>s+r.dette,0);}",
]

# retrait du total global (remplace par vide)
TOT_OLD = [
"  const dc=gd>=0?'var(--green)':'var(--red)';const cc=gc>=0?'var(--green)':'var(--red)';",
"  document.getElementById('mensualTotal').innerHTML='<span style=\"color:var(--text3);font-size:11px;text-transform:uppercase;letter-spacing:1px\">Totaux (\u20ac, hors paquets)</span><span class=\"mono\">'+(gv>0?'+':'')+fmt(gv)+'</span><span class=\"mono\" style=\"color:var(--red)\">'+(gr>0?'-':'')+fmt(gr)+'</span><span class=\"mono\" style=\"color:'+dc+'\">'+(gd>=0?'+':'')+fmt(gd)+'</span><span class=\"mono\" style=\"color:'+cc+';font-weight:700\">'+(gc>=0?'+':'')+fmt(gc)+'</span>';",
]
TOT_NEW = [
"  document.getElementById('mensualTotal').innerHTML='';",
]

def repl(t, eol, old_lines, new_lines, label):
    old = J(old_lines, eol); new = J(new_lines, eol)
    n = t.count(old)
    if n != 1:
        print("  [X] %s : ancre %dx (attendu 1)" % (label, n)); sys.exit(1)
    return t.replace(old, new, 1)

def main():
    if not os.path.exists(F):
        print("ERREUR : %s introuvable" % F); sys.exit(1)
    t = read(F); eol = eol_of(t)
    if MARK in t:
        print("  [=] deja patche, rien a faire"); sys.exit(0)
    t = repl(t, eol, SUB_OLD, SUB_NEW, "sous-total par categorie")
    print("  [+] sous-total par categorie")
    t = repl(t, eol, TOT_OLD, TOT_NEW, "retrait total global")
    print("  [+] total global retire")
    write(F, t)
    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (sous-totaux par categorie).")

if __name__ == "__main__":
    main()
