# -*- coding: utf-8 -*-
"""
patch_prison_ville_front.py  (interface)
Fiche client : Situation (Dehors / En prison) + Lieu (ville ou prison) avec
autocompletion depuis les valeurs deja saisies. Sans node. Idempotent, CRLF/LF OK.
"""
import os, sys

F = "web/index.html"
MARK = 'id="cSituation"'

FIELDS = (
 '<div class="form-group"><label>Situation</label>'
 '<select id="cSituation" onchange="_onSituationChange()" style="width:100%;padding:10px;border-radius:var(--radius2);border:1px solid var(--border);background:var(--bg3);color:var(--text);font-size:14px">'
 '<option value="dehors">Dehors</option><option value="prison">En prison</option></select></div>'
 '<div class="form-group"><label id="cLieuLabel">Ville</label>'
 '<input type="text" id="cLieu" list="dlVilles" placeholder="Ville">'
 '<datalist id="dlVilles"></datalist><datalist id="dlPrisons"></datalist></div>'
)

CH = [
 ("champ formulaire",
  '<div class="form-group"><label>Messenger</label><input type="text" id="cMessenger" placeholder="pseudo / lien Messenger"></div>',
  '<div class="form-group"><label>Messenger</label><input type="text" id="cMessenger" placeholder="pseudo / lien Messenger"></div>' + FIELDS),

 ("reset nouveau client",
  "if(document.getElementById('cType'))document.getElementById('cType').value='exterieur';",
  "if(document.getElementById('cType'))document.getElementById('cType').value='exterieur';"
  "if(document.getElementById('cLieu'))document.getElementById('cLieu').value='';"
  "if(document.getElementById('cSituation'))document.getElementById('cSituation').value='dehors';"
  "if(typeof loadLieux==='function')loadLieux();if(typeof _onSituationChange==='function')_onSituationChange();"),

 ("remplissage edition",
  "if(document.getElementById('cType'))document.getElementById('cType').value=c.type_client||'exterieur';",
  "if(document.getElementById('cType'))document.getElementById('cType').value=c.type_client||'exterieur';"
  "if(document.getElementById('cSituation'))document.getElementById('cSituation').value=c.situation||'dehors';"
  "if(document.getElementById('cLieu'))document.getElementById('cLieu').value=c.lieu||'';"
  "if(typeof loadLieux==='function')loadLieux();if(typeof _onSituationChange==='function')_onSituationChange();"),

 ("corps saveClient",
  "messenger:(document.getElementById('cMessenger')||{}).value||'',",
  "messenger:(document.getElementById('cMessenger')||{}).value||'',"
  "situation:(document.getElementById('cSituation')||{}).value||'dehors',"
  "lieu:(document.getElementById('cLieu')||{}).value||'',"),

 ("affichage fiche",
  "clientData.messenger?('\U0001F4E8 '+clientData.messenger):''].filter(Boolean).join(' · ')+'</div>'):'')",
  "clientData.messenger?('\U0001F4E8 '+clientData.messenger):''].filter(Boolean).join(' · ')+'</div>'):'')"
  "+ ((clientData.lieu||clientData.situation==='prison')?('<div style=\"font-size:12px;color:var(--text3);margin-top:4px\">'+(clientData.situation==='prison'?('\U0001F512 Prison : '+(clientData.lieu||'-')):('\U0001F4CD '+(clientData.lieu||'-')))+'</div>'):'')"),
]

JS = r"""
/* ===== PRISON / VILLE ===== */
async function loadLieux(){
  try{
    var r=await api('/api/clients/lieux');
    if(r&&r.ok&&r.data){
      var dv=document.getElementById('dlVilles'), dp=document.getElementById('dlPrisons');
      function _opts(arr){return (arr||[]).map(function(x){return '<option value="'+(''+x).replace(/"/g,'&quot;')+'">';}).join('');}
      if(dv) dv.innerHTML=_opts(r.data.villes);
      if(dp) dp.innerHTML=_opts(r.data.prisons);
    }
  }catch(e){}
}
function _onSituationChange(){
  var s=(document.getElementById('cSituation')||{}).value||'dehors';
  var lbl=document.getElementById('cLieuLabel'), inp=document.getElementById('cLieu');
  if(s==='prison'){ if(lbl)lbl.textContent='Prison'; if(inp){inp.setAttribute('list','dlPrisons');inp.placeholder='Nom de la prison';} }
  else { if(lbl)lbl.textContent='Ville'; if(inp){inp.setAttribute('list','dlVilles');inp.placeholder='Ville';} }
}
"""

def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f: return f.read()
def write(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f: f.write(t)

def main():
    if not os.path.exists(F):
        print("ERREUR : %s introuvable" % F); sys.exit(1)
    t = read(F); eol = "\r\n" if "\r\n" in t else "\n"
    if MARK in t:
        print("  [=] deja patche, rien a faire"); sys.exit(0)
    for label, old, new in CH:
        n = t.count(old)
        if n != 1:
            print("  [X] ancre '%s' trouvee %dx (attendu 1)" % (label, n)); sys.exit(1)
    for label, old, new in CH:
        t = t.replace(old, new, 1); print("  [+] %s" % label)
    pos = t.rfind("</body>")
    block = "<script>" + eol + eol.join(JS.split("\n")) + eol + "</script>" + eol
    t = t[:pos] + block + t[pos:]
    write(F, t)
    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (interface prison/ville).")

if __name__ == "__main__":
    main()
