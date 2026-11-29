# -*- coding: utf-8 -*-
"""
patch_prets_edit_front.py  (v4.33 - interface)
Prets : bouton Modifier (crayon) sur chaque pret, et le bouton Rendu ouvre un
petit modal pour CHOISIR l'article et la quantite rendus (retour partiel possible).
Sans node. Idempotent, CRLF/LF preserves. A lancer dans le dossier du projet.
"""
import os, sys

F = "web/index.html"
MARK = "openRenduPret"

# --- modal (une seule ligne), injecte avant modalSim ---
MODAL = (
 '<div class="modal-bg" id="modalPret" onclick="if(event.target===this)pretModalCancel()">'
 '<div class="modal" style="max-width:440px">'
 '<div class="modal-title" id="pretModalTitle">Prêt</div>'
 '<div class="modal-sub" id="pretModalSub"></div>'
 '<div style="margin:10px 0">'
 '<label style="font-size:11px;color:var(--text3);text-transform:uppercase;letter-spacing:1px">Article</label>'
 '<select id="pretMArticle" style="width:100%;padding:10px 12px;margin:6px 0 14px;border-radius:8px;border:1px solid var(--border);background:var(--bg3);color:var(--text);font-size:14px"></select>'
 '<div id="pretMPreteWrap"><label style="font-size:11px;color:var(--text3);text-transform:uppercase;letter-spacing:1px">Quantité prêtée</label>'
 '<input type="number" id="pretMPretee" min="0" step="1" style="width:100%;padding:10px 12px;margin:6px 0 14px;border-radius:8px;border:1px solid var(--border);background:var(--bg3);color:var(--text);font-size:14px"></div>'
 '<label id="pretMQteLbl" style="font-size:11px;color:var(--text3);text-transform:uppercase;letter-spacing:1px">Quantité à rendre</label>'
 '<input type="number" id="pretMRendre" min="0" step="1" style="width:100%;padding:10px 12px;margin:6px 0 14px;border-radius:8px;border:1px solid var(--border);background:var(--bg3);color:var(--text);font-size:14px">'
 '<div id="pretMEchWrap"><label style="font-size:11px;color:var(--text3);text-transform:uppercase;letter-spacing:1px">Échéance (retour prévu)</label>'
 '<input type="date" id="pretMEch" style="width:100%;padding:10px 12px;margin:6px 0 0;border-radius:8px;border:1px solid var(--border);background:var(--bg3);color:var(--text);font-size:14px"></div>'
 '</div>'
 '<div class="modal-actions"><button class="btn" onclick="pretModalCancel()">Annuler</button>'
 '<button class="btn primary" id="pretMValider" onclick="pretModalSave()">Valider</button></div>'
 '</div></div>'
)

BTN_OLD = '<button class="btn" style="font-size:11px;padding:6px 10px" onclick="marquerRendu(\'+p.id+\')">Rendu</button>'
BTN_NEW = ('<button class="btn" style="font-size:11px;padding:6px 10px" onclick="openRenduPret(\'+p.id+\')">Rendu</button>'
           '<button class="btn" style="font-size:11px;padding:6px 8px;margin-left:4px" title="Modifier" onclick="openEditPret(\'+p.id+\')">✎</button>')

MAP_LIST_OLD = 'list.map(function(p){var late=p.date_echeance&&p.date_echeance<today;'
MAP_LIST_NEW = 'list.map(function(p){window._pretsMap=window._pretsMap||{};window._pretsMap[p.id]=p;var late=p.date_echeance&&p.date_echeance<today;'
MAP_ENC_OLD = 'enc.map(function(p){var late=p.date_echeance&&p.date_echeance<today;'
MAP_ENC_NEW = 'enc.map(function(p){window._pretsMap=window._pretsMap||{};window._pretsMap[p.id]=p;var late=p.date_echeance&&p.date_echeance<today;'

JS = r"""
/* ===== PRETS : modifier + retour choisi ===== */
var _pretMode='edit', _pretEditId=0;
function _fillPretArticles(sel, selId){
  if(!sel) return;
  sel.innerHTML='';
  (catalogueCache||[]).forEach(function(it){
    var o=document.createElement('option'); o.value=it.id;
    var st=(it.stock!==undefined&&it.stock!==null)?(' (stock '+parseFloat(it.stock).toFixed(0)+')'):'';
    o.textContent=it.nom+st; sel.appendChild(o);
  });
  if(selId) sel.value=selId;
}
function openEditPret(pid){
  var p=(window._pretsMap||{})[pid]; if(!p){ if(typeof notify==='function')notify('Pret introuvable','error'); return; }
  _pretMode='edit'; _pretEditId=pid;
  document.getElementById('pretModalTitle').textContent='Modifier le pret';
  document.getElementById('pretModalSub').textContent="Corrige l'article, les quantites ou l'echeance";
  document.getElementById('pretMPreteWrap').style.display='block';
  document.getElementById('pretMEchWrap').style.display='block';
  document.getElementById('pretMQteLbl').textContent='Quantite a rendre';
  _fillPretArticles(document.getElementById('pretMArticle'), p.catalogue_id||'');
  document.getElementById('pretMPretee').value=p.qte_pretee||0;
  document.getElementById('pretMRendre').value=p.qte_rendre||0;
  document.getElementById('pretMEch').value=p.date_echeance||'';
  document.getElementById('modalPret').classList.add('open');
}
function openRenduPret(pid){
  var p=(window._pretsMap||{})[pid]; if(!p){ if(typeof notify==='function')notify('Pret introuvable','error'); return; }
  _pretMode='rendu'; _pretEditId=pid;
  document.getElementById('pretModalTitle').textContent='Enregistrer un retour';
  document.getElementById('pretModalSub').textContent='Choisis ce que la personne te rend';
  document.getElementById('pretMPreteWrap').style.display='none';
  document.getElementById('pretMEchWrap').style.display='none';
  document.getElementById('pretMQteLbl').textContent='Quantite rendue';
  _fillPretArticles(document.getElementById('pretMArticle'), p.catalogue_id||'');
  document.getElementById('pretMRendre').value=p.qte_rendre||0;
  document.getElementById('modalPret').classList.add('open');
}
function pretModalCancel(){ var m=document.getElementById('modalPret'); if(m)m.classList.remove('open'); }
async function pretModalSave(){
  var artSel=document.getElementById('pretMArticle');
  var iid=artSel?parseInt(artSel.value):0;
  var it=(catalogueCache||[]).find(function(x){return x.id===iid;});
  var nom=it?it.nom:'';
  var rendre=parseFloat(document.getElementById('pretMRendre').value)||0;
  var btn=document.getElementById('pretMValider'); if(btn)btn.disabled=true;
  try{
    if(_pretMode==='edit'){
      var pretee=parseFloat(document.getElementById('pretMPretee').value)||0;
      var ech=document.getElementById('pretMEch').value||null;
      var r=await api('/api/prets/'+_pretEditId,{method:'PUT',body:{type_tabac:nom,catalogue_id:(iid||null),qte_pretee:pretee,qte_rendre:rendre,date_echeance:ech}});
      if(r&&r.ok){ if(typeof notify==='function')notify('Pret modifie'); } else { if(typeof notify==='function')notify((r&&r.error)||'Erreur','error'); if(btn)btn.disabled=false; return; }
    } else {
      if(rendre<=0){ if(typeof notify==='function')notify('Quantite invalide','error'); if(btn)btn.disabled=false; return; }
      var r2=await api('/api/prets/'+_pretEditId+'/rendu',{method:'PUT',body:{qte:rendre,catalogue_id:(iid||null),type_tabac:nom}});
      if(r2&&r2.ok){ if(typeof notify==='function')notify('Retour enregistre'); } else { if(typeof notify==='function')notify((r2&&r2.error)||'Erreur','error'); if(btn)btn.disabled=false; return; }
    }
    pretModalCancel();
    if(typeof renderPretsEnCours==='function') renderPretsEnCours();
    if(typeof loadCatalogue==='function'){ loadCatalogue().then(function(){ if(typeof renderPosGrid==='function')renderPosGrid(''); }); }
    var ss=document.getElementById('soldeClientSel');
    if(ss&&ss.value&&typeof loadSolde==='function') loadSolde();
  }catch(e){ if(typeof notify==='function')notify('Erreur','error'); }
  if(btn)btn.disabled=false;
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

    # 1) modal
    a = '<div class="modal-bg" id="modalSim"'
    if t.count(a) != 1:
        print("  [X] ancre modalSim %dx" % t.count(a)); sys.exit(1)
    t = t.replace(a, MODAL + a, 1); print("  [+] modal pret")

    # 2) map (2 fonctions)
    for lbl, o, n in [("map list", MAP_LIST_OLD, MAP_LIST_NEW), ("map enc", MAP_ENC_OLD, MAP_ENC_NEW)]:
        if t.count(o) != 1:
            print("  [X] ancre %s %dx" % (lbl, t.count(o))); sys.exit(1)
        t = t.replace(o, n, 1); print("  [+] %s" % lbl)

    # 3) boutons (2 occurrences identiques)
    if t.count(BTN_OLD) != 2:
        print("  [X] ancre bouton Rendu %dx (attendu 2)" % t.count(BTN_OLD)); sys.exit(1)
    t = t.replace(BTN_OLD, BTN_NEW); print("  [+] boutons Rendu + Modifier (x2)")

    # 4) JS
    pos = t.rfind("</body>")
    if pos < 0:
        print("  [X] </body> introuvable"); sys.exit(1)
    block = "<script>" + eol + eol.join(JS.split("\n")) + eol + "</script>" + eol
    t = t[:pos] + block + t[pos:]
    write(F, t)
    print("  [+] module JavaScript injecte")

    if read(F).count(MARK) < 1:
        print("  [!] verification inattendue"); sys.exit(1)
    print("\nTermine (interface prets : modifier + retour choisi).")

if __name__ == "__main__":
    main()
