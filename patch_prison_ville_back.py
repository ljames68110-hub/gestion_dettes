# -*- coding: utf-8 -*-
"""
patch_prison_ville_back.py  (backend)
Fiche client : situation (dehors / en prison) + lieu (ville ou prison), memorises en
base, avec un endpoint qui renvoie les villes et prisons deja saisies (autocompletion).
Idempotent, LF/CRLF preserves, verifie la syntaxe.
"""
import os, sys, py_compile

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

GET_LIEUX = [
"def get_lieux():",
"    _ensure_associe_column()",
"    with get_conn() as conn:",
"        v = [r[0] for r in conn.execute(\"SELECT DISTINCT lieu FROM clients WHERE COALESCE(situation,'dehors')!='prison' AND COALESCE(lieu,'')!='' ORDER BY lieu COLLATE NOCASE\").fetchall()]",
"        p = [r[0] for r in conn.execute(\"SELECT DISTINCT lieu FROM clients WHERE situation='prison' AND COALESCE(lieu,'')!='' ORDER BY lieu COLLATE NOCASE\").fetchall()]",
"    return {\"villes\": v, \"prisons\": p}",
"",
"",
]

ROUTE = [
'@app.route("/api/clients/lieux")',
"@require_auth",
"def clients_lieux():",
"    return ok(db.get_lieux())",
"",
]

def main():
    for f in ("db.py", "api.py"):
        if not os.path.exists(f):
            print("ERREUR : lance depuis le dossier du projet (%s manquant)" % f); sys.exit(1)

    # ---------- db.py ----------
    t = read("db.py"); eol = eol_of(t)
    if "ADD COLUMN lieu" in t:
        print("  [=] db.py : deja patche")
    else:
        # migration
        t = repl(t, eol,
          ['        if "messenger" not in cols:',
           "            conn.execute(\"ALTER TABLE clients ADD COLUMN messenger TEXT DEFAULT ''\")",
           "            conn.commit()"],
          ['        if "messenger" not in cols:',
           "            conn.execute(\"ALTER TABLE clients ADD COLUMN messenger TEXT DEFAULT ''\")",
           "            conn.commit()",
           '        if "situation" not in cols:',
           "            conn.execute(\"ALTER TABLE clients ADD COLUMN situation TEXT DEFAULT 'dehors'\")",
           "            conn.commit()",
           '        if "lieu" not in cols:',
           "            conn.execute(\"ALTER TABLE clients ADD COLUMN lieu TEXT DEFAULT ''\")",
           "            conn.commit()"],
          "db.py migration")
        # add_client sig
        t = repl(t, eol,
          ["def add_client(nom, email=None, tel=None, notes=None, associe=0, photo=None, batiment=None, etage=None, type_client=None, snap=None, whatsapp=None, messenger=None):"],
          ["def add_client(nom, email=None, tel=None, notes=None, associe=0, photo=None, batiment=None, etage=None, type_client=None, snap=None, whatsapp=None, messenger=None, situation=None, lieu=None):"],
          "db.py add_client sig")
        # add_client INSERT
        t = repl(t, eol,
          ['            "INSERT INTO clients (nom,email,tel,notes,associe,photo,batiment,etage,type_client,snap,whatsapp,messenger) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",',
           '            (nom, email or "", tel or "", notes or "", int(associe or 0), photo or "", batiment or "", etage or "", type_client or "exterieur", snap or "", whatsapp or "", messenger or "")'],
          ['            "INSERT INTO clients (nom,email,tel,notes,associe,photo,batiment,etage,type_client,snap,whatsapp,messenger,situation,lieu) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",',
           '            (nom, email or "", tel or "", notes or "", int(associe or 0), photo or "", batiment or "", etage or "", type_client or "exterieur", snap or "", whatsapp or "", messenger or "", situation or "dehors", lieu or "")'],
          "db.py add_client INSERT")
        # get_clients SELECT
        t = repl(t, eol,
          ["            \"COALESCE(snap,'') as snap, COALESCE(whatsapp,'') as whatsapp, COALESCE(messenger,'') as messenger, \""],
          ["            \"COALESCE(snap,'') as snap, COALESCE(whatsapp,'') as whatsapp, COALESCE(messenger,'') as messenger, \"",
           "            \"COALESCE(situation,'dehors') as situation, COALESCE(lieu,'') as lieu, \""],
          "db.py get_clients SELECT")
        # update_client sig
        t = repl(t, eol,
          ["def update_client(client_id: int, nom=None, email=None, tel=None, notes=None, photo=None, batiment=None, etage=None, type_client=None, snap=None, whatsapp=None, messenger=None):"],
          ["def update_client(client_id: int, nom=None, email=None, tel=None, notes=None, photo=None, batiment=None, etage=None, type_client=None, snap=None, whatsapp=None, messenger=None, situation=None, lieu=None):"],
          "db.py update_client sig")
        # update_client UPDATE
        t = repl(t, eol,
          ['            "UPDATE clients SET nom=?,email=?,tel=?,notes=?,photo=?,batiment=?,etage=?,type_client=?,snap=?,whatsapp=?,messenger=? WHERE id=?",',
           '            (nom or row["nom"], email or row["email"],',
           '             tel or row["tel"], notes or row["notes"],',
           '             (photo if photo is not None else row["photo"]),',
           '             (batiment if batiment is not None else row["batiment"]),',
           '             (etage if etage is not None else row["etage"]),',
           '             (type_client if type_client is not None else row["type_client"]),',
           '             (snap if snap is not None else row["snap"]),',
           '             (whatsapp if whatsapp is not None else row["whatsapp"]),',
           '             (messenger if messenger is not None else row["messenger"]), client_id)'],
          ['            "UPDATE clients SET nom=?,email=?,tel=?,notes=?,photo=?,batiment=?,etage=?,type_client=?,snap=?,whatsapp=?,messenger=?,situation=?,lieu=? WHERE id=?",',
           '            (nom or row["nom"], email or row["email"],',
           '             tel or row["tel"], notes or row["notes"],',
           '             (photo if photo is not None else row["photo"]),',
           '             (batiment if batiment is not None else row["batiment"]),',
           '             (etage if etage is not None else row["etage"]),',
           '             (type_client if type_client is not None else row["type_client"]),',
           '             (snap if snap is not None else row["snap"]),',
           '             (whatsapp if whatsapp is not None else row["whatsapp"]),',
           '             (messenger if messenger is not None else row["messenger"]),',
           '             (situation if situation is not None else row["situation"]),',
           '             (lieu if lieu is not None else row["lieu"]), client_id)'],
          "db.py update_client UPDATE")
        # get_lieux() avant _ensure_associe_column
        t = repl(t, eol, ["def _ensure_associe_column():"], GET_LIEUX + ["def _ensure_associe_column():"], "db.py get_lieux")
        write("db.py", t)
        print("  [+] db.py : situation/lieu + get_lieux")

    # ---------- api.py ----------
    t = read("api.py"); eol = eol_of(t)
    if "/api/clients/lieux" in t:
        print("  [=] api.py : deja patche")
    else:
        t = repl(t, eol,
          ['        messenger=data.get("messenger", ""),',
           '    )'],
          ['        messenger=data.get("messenger", ""),',
           '        situation=data.get("situation", "dehors"),',
           '        lieu=data.get("lieu", ""),',
           '    )'],
          "api.py clients_create")
        t = repl(t, eol,
          ['    if not db.update_client(cid, **{k: data.get(k) for k in ("nom","email","tel","notes","photo","batiment","etage","type_client","snap","whatsapp","messenger")}):'],
          ['    if not db.update_client(cid, **{k: data.get(k) for k in ("nom","email","tel","notes","photo","batiment","etage","type_client","snap","whatsapp","messenger","situation","lieu")}):'],
          "api.py clients_update")
        t = repl(t, eol,
          ['@app.route("/api/clients", methods=["POST"])'],
          ROUTE + ['@app.route("/api/clients", methods=["POST"])'],
          "api.py route lieux")
        write("api.py", t)
        print("  [+] api.py : situation/lieu + /api/clients/lieux")

    print("Verification syntaxe...")
    for f in ("db.py", "api.py"):
        try:
            py_compile.compile(f, doraise=True); print("  [ok] %s" % f)
        except py_compile.PyCompileError as e:
            print("  [X] %s : %s" % (f, e)); sys.exit(1)
    print("\nTermine (backend prison/ville).")

if __name__ == "__main__":
    main()
