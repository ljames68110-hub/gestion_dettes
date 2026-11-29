# -*- coding: utf-8 -*-
"""
patch_contacts_front.py  (v4.35 - interface)
Ajoute Snapchat / WhatsApp / Messenger dans le formulaire client et dans la fiche.
Sans node. Idempotent, CRLF/LF preserves (remplacements mono-ligne).
A lancer dans le dossier du projet : python patch_contacts_front.py
"""
import os, sys

F = "web/index.html"
MARK = "id=\"cSnap\""

FIELDS = (
 '<div class="form-group"><label>Snapchat</label><input type="text" id="cSnap" placeholder="pseudo Snap"></div>'
 '<div class="form-group"><label>WhatsApp</label><input type="text" id="cWhatsapp" placeholder="numéro ou lien"></div>'
 '<div class="form-group"><label>Messenger</label><input type="text" id="cMessenger" placeholder="pseudo / lien Messenger"></div>'
)

CH = [
 ("champs formulaire",
  '<option value="exterieur">Extérieur</option><option value="cd">CD</option></select></div>',
  '<option value="exterieur">Extérieur</option><option value="cd">CD</option></select></div>' + FIELDS),

 ("reset nouveau client",
  "['cNom','cEmail','cTel','cNotes','cBatiment','cEtage'].forEach",
  "['cNom','cEmail','cTel','cNotes','cBatiment','cEtage','cSnap','cWhatsapp','cMessenger'].forEach"),

 ("remplissage edition",
  "if(document.getElementById('cEtage'))document.getElementById('cEtage').value=c.etage||'';",
  "if(document.getElementById('cEtage'))document.getElementById('cEtage').value=c.etage||'';"
  "if(document.getElementById('cSnap'))document.getElementById('cSnap').value=c.snap||'';"
  "if(document.getElementById('cWhatsapp'))document.getElementById('cWhatsapp').value=c.whatsapp||'';"
  "if(document.getElementById('cMessenger'))document.getElementById('cMessenger').value=c.messenger||'';"),

 ("corps saveClient",
  "type_client:(document.getElementById('cType')||{}).value||'exterieur',",
  "type_client:(document.getElementById('cType')||{}).value||'exterieur',"
  "snap:(document.getElementById('cSnap')||{}).value||'',"
  "whatsapp:(document.getElementById('cWhatsapp')||{}).value||'',"
  "messenger:(document.getElementById('cMessenger')||{}).value||'',"),

 ("affichage fiche",
  "((clientData.batiment||clientData.etage)?(' · Bât '+(clientData.batiment||'-')+' · Ét. '+(clientData.etage||'-')):'')+'</div>'",
  "((clientData.batiment||clientData.etage)?(' · Bât '+(clientData.batiment||'-')+' · Ét. '+(clientData.etage||'-')):'')+'</div>'"
  "+ (((clientData.snap||clientData.whatsapp||clientData.messenger))?('<div style=\"font-size:12px;color:var(--text3);margin-top:4px\">'+[clientData.snap?('👻 '+clientData.snap):'',clientData.whatsapp?('💬 '+clientData.whatsapp):'',clientData.messenger?('📨 '+clientData.messenger):''].filter(Boolean).join(' · ')+'</div>'):'')"),
]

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
    for label, old, new in CH:
        n = t.count(old)
        if n != 1:
            print("  [X] ancre '%s' trouvee %dx (attendu 1) -- rien modifie" % (label, n)); sys.exit(1)
    for label, old, new in CH:
        t = t.replace(old, new, 1)
        print("  [+] %s" % label)
    write(F, t)
    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (interface contacts client).")

if __name__ == "__main__":
    main()
