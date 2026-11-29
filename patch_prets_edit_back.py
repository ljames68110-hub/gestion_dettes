# -*- coding: utf-8 -*-
"""
patch_prets_edit_back.py  (v4.33 - backend)
Prets : pouvoir MODIFIER un pret (erreur de saisie) et CHOISIR ce qui est rendu
(article + quantite, y compris retour partiel), avec mise a jour du stock.
  - db.py  : update_pret() + rendre_pret() (retour choisi/partiel)
  - api.py : PUT /api/prets/<id> (modif) + /api/prets/<id>/rendu accepte un corps
             {qte, catalogue_id, type_tabac}
Idempotent, LF/CRLF preserves, verifie la syntaxe. A lancer dans le dossier du projet.
"""
import os, sys, py_compile

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)
def eol_of(t): return "\r\n" if "\r\n" in t else "\n"
def J(lines, eol): return eol.join(lines)

DB_FUNCS = '''def update_pret(pid, type_tabac, qte_pretee, qte_rendre, date_echeance, catalogue_id):
    """Modifie un pret et re-ajuste le stock (uniquement si le pret est en cours)."""
    _ensure_prets_table()
    with get_conn() as conn:
        old = conn.execute("SELECT type_tabac, qte_pretee, catalogue_id, statut FROM prets WHERE id=?", (int(pid),)).fetchone()
        if not old:
            return False
        o_type = (old[0] or ""); o_pretee = float(old[1] or 0); o_cat = old[2]; statut = old[3]
        n_type = (type_tabac or "").strip(); n_pretee = float(qte_pretee or 0); n_rendre = float(qte_rendre or 0)
        n_cat = int(catalogue_id) if catalogue_id else None
        ech = date_echeance or None
        if statut == "en_cours":
            try:
                if o_cat:
                    conn.execute("UPDATE catalogue SET stock = COALESCE(stock,0) + ? WHERE id=?", (o_pretee, int(o_cat)))
                elif o_type:
                    conn.execute("UPDATE types_tabac SET stock = stock + ? WHERE nom=?", (o_pretee, o_type.strip()))
                if n_cat:
                    conn.execute("UPDATE catalogue SET stock = COALESCE(stock,0) - ? WHERE id=?", (n_pretee, n_cat))
                elif n_type:
                    conn.execute("UPDATE types_tabac SET stock = stock - ? WHERE nom=?", (n_pretee, n_type))
            except Exception:
                pass
        conn.execute("UPDATE prets SET type_tabac=?, qte_pretee=?, qte_rendre=?, date_echeance=?, catalogue_id=? WHERE id=?",
                     (n_type, n_pretee, n_rendre, ech, n_cat, int(pid)))
        conn.commit()
    return True

def rendre_pret(pid, qte_rendue=None, catalogue_id=None, type_tabac=None):
    """Enregistre un retour : on choisit l'article rendu et la quantite (retour partiel
    possible). Remet au stock l'article REELLEMENT rendu. Si tout est rendu -> statut rendu,
    sinon le pret reste en cours avec la quantite restante."""
    _ensure_prets_table()
    with get_conn() as conn:
        row = conn.execute("SELECT type_tabac, qte_rendre, catalogue_id, statut FROM prets WHERE id=?", (int(pid),)).fetchone()
        if not row or row[3] != "en_cours":
            return False
        o_type = (row[0] or ""); o_rendre = float(row[1] or 0); o_cat = row[2]
        try:
            q = float(qte_rendue) if qte_rendue is not None else o_rendre
        except Exception:
            q = o_rendre
        if q <= 0:
            q = o_rendre
        r_cat = int(catalogue_id) if catalogue_id else (int(o_cat) if o_cat else None)
        r_type = (type_tabac or o_type or "").strip()
        try:
            if r_cat:
                conn.execute("UPDATE catalogue SET stock = COALESCE(stock,0) + ? WHERE id=?", (q, r_cat))
            elif r_type:
                conn.execute("UPDATE types_tabac SET stock = stock + ? WHERE nom=?", (q, r_type))
        except Exception:
            pass
        reste = o_rendre - q
        if reste > 0.001:
            conn.execute("UPDATE prets SET qte_rendre=? WHERE id=?", (reste, int(pid)))
        else:
            conn.execute("UPDATE prets SET statut='rendu', date_rendu=datetime('now'), qte_rendre=0 WHERE id=?", (int(pid),))
        conn.commit()
    return True

'''

API_RENDU_OLD = [
"def prets_rendu(pid):",
"    db.marquer_pret_rendu(pid)",
"    return ok({\"id\": pid})",
]
API_RENDU_NEW = [
"def prets_rendu(pid):",
"    data = request.json or {}",
"    if data:",
"        db.rendre_pret(pid, qte_rendue=data.get(\"qte\"), catalogue_id=data.get(\"catalogue_id\"), type_tabac=data.get(\"type_tabac\"))",
"    else:",
"        db.marquer_pret_rendu(pid)",
"    return ok({\"id\": pid})",
"",
'@app.route("/api/prets/<int:pid>", methods=["PUT"])',
"@require_auth",
"def prets_update(pid):",
"    data = request.json or {}",
'    db.update_pret(pid, data.get("type_tabac",""), data.get("qte_pretee",0), data.get("qte_rendre",0), data.get("date_echeance"), data.get("catalogue_id"))',
'    return ok({"id": pid})',
]

def repl(t, eol, old_lines, new_lines, label):
    old = J(old_lines, eol); new = J(new_lines, eol)
    n = t.count(old)
    if n != 1:
        print("  [X] %s : ancre trouvee %dx (attendu 1)" % (label, n)); sys.exit(1)
    return t.replace(old, new, 1)

def main():
    for f in ("db.py", "api.py"):
        if not os.path.exists(f):
            print("ERREUR : lance depuis le dossier du projet (%s manquant)" % f); sys.exit(1)

    # db.py
    t = read("db.py"); eol = eol_of(t)
    if "def update_pret(" in t:
        print("  [=] db.py : deja patche")
    else:
        anchor = "def reset_client_data(client_id):"
        if t.count(anchor) != 1:
            print("  [X] db.py : ancre reset_client_data %dx" % t.count(anchor)); sys.exit(1)
        t = t.replace(anchor, J(DB_FUNCS.split("\n"), eol) + anchor, 1)
        write("db.py", t)
        print("  [+] db.py : update_pret + rendre_pret")

    # api.py
    t = read("api.py"); eol = eol_of(t)
    if "def prets_update(" in t:
        print("  [=] api.py : deja patche")
    else:
        t = repl(t, eol, API_RENDU_OLD, API_RENDU_NEW, "api.py rendu+update")
        write("api.py", t)
        print("  [+] api.py : /api/prets/<id> PUT + rendu avec choix")

    print("Verification syntaxe...")
    for f in ("db.py", "api.py"):
        try:
            py_compile.compile(f, doraise=True); print("  [ok] %s" % f)
        except py_compile.PyCompileError as e:
            print("  [X] %s : %s" % (f, e)); sys.exit(1)
    print("\nTermine (backend prets : modifier + retour choisi).")

if __name__ == "__main__":
    main()
