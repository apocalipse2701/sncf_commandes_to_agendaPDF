function (R) {
  /* Remplissage du relevé de déplacements : une fiche par clic, jamais d'envoi pour validation.
     R = {mois, total, ids, noms, l: [{d, r, v: {cle: valeur}, x: [cases], o: [boutons radio]}]}
     Script commun PC / téléphone (planning_pdf.py page_releve, modele.js pageReleve). Pas de commentaire « // ». */
  var I = R.ids, doc = document, J = window.jQuery;
  function el(id) { return doc.getElementById(id); }
  function txt(e) { return (e && (e.innerText || e.textContent) || "").replace(/\s+/g, " ").trim(); }
  function visible(e) { return !!(e && (e.offsetWidth || e.offsetHeight || (e.getClientRects && e.getClientRects().length))); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function boite(html, boutons) {
    var v = el("__releve_pc"); if (v) v.parentNode.removeChild(v);
    var z = doc.createElement("div"); z.id = "__releve_pc";
    z.style.cssText = "position:fixed;z-index:2147483647;top:16px;right:16px;width:430px;max-width:92vw;max-height:80vh;overflow:auto;background:#fff;color:#111;border:2px solid #1c4f8f;border-radius:10px;box-shadow:0 8px 30px rgba(0,0,0,.35);font:14px Arial,sans-serif;padding:14px;line-height:1.4";
    z.innerHTML = html + '<div class="__b" style="margin-top:10px;text-align:right"></div>';
    var b = z.querySelector(".__b");
    (boutons || [["Fermer"]]).forEach(function (x) {
      var k = doc.createElement("button"); k.type = "button"; k.textContent = x[0];
      k.style.cssText = "padding:6px 12px;margin-left:6px;cursor:pointer" + (x[2] ? ";font-weight:bold" : "");
      k.onclick = function () { if (x[1]) x[1](); else z.parentNode.removeChild(z); };
      b.appendChild(k);
    });
    doc.body.appendChild(z);
    return z;
  }
  function fermer() { var v = el("__releve_pc"); if (v) v.parentNode.removeChild(v); }
  var tab = el(I.table), btn = el(I.enregistrer);
  if (!tab) {
    boite("<b>Relevé de " + esc(R.mois) + "</b><p>Ouvrez d'abord sur le site le relevé de " + esc(R.mois) + " (page « Vos déplacements de " + esc(R.mois) + " »), puis cliquez à nouveau sur le favori.</p>");
    return;
  }
  if (txt(doc.body).toLowerCase().indexOf(("vos déplacements de " + R.mois).toLowerCase()) < 0) {
    boite("<b>Ce n'est pas le relevé de " + esc(R.mois) + "</b><p>Ce favori sert au relevé de " + esc(R.mois) + ". Ouvrez ce relevé sur le site, ou préparez la page du bon mois dans l'application.</p>");
    return;
  }
  var deja = {}, i, m;
  for (i = 1; i < tab.rows.length; i++) { m = txt(tab.rows[i]).match(/\d\d\/\d\d\/\d{4}/); if (m) deja[m[0]] = 1; }
  var reste = [];
  for (i = 0; i < R.l.length; i++) if (!deja[R.l[i].d]) reste.push(R.l[i]);
  if (!reste.length) {
    boite("<b>Les " + R.l.length + " déplacements de " + esc(R.mois) + " sont saisis.</b><p>Vérifiez la liste. L'envoi reste à faire par vous : cochez « Je confirme l'exactitude des informations… » puis cliquez sur « Envoyer pour validation ».</p>");
    return;
  }
  var L = reste[0], num = 0;
  for (i = 0; i < R.l.length; i++) if (R.l[i] === L) num = i + 1;
  function evt(e, n) { var v; try { v = new Event(n, { bubbles: true }); } catch (x) { v = doc.createEvent("HTMLEvents"); v.initEvent(n, true, true); } e.dispatchEvent(v); }
  var manque = [];
  function nom(k) { return (R.noms && R.noms[k]) || k; }
  function poser(k, v) {
    var e = el(I[k]);
    if (!e) { manque.push(nom(k)); return; }
    if (e.tagName === "SELECT") {
      e.value = v;
      if (e.value !== String(v)) { manque.push(nom(k)); return; }
    } else {
      try { e.focus(); } catch (x) {}
      e.value = v;
      evt(e, "input"); evt(e, "keyup");
    }
    evt(e, "change");
    if (J) { try { J(e).val(v).trigger("change"); } catch (x) {} }
    evt(e, "blur");
  }
  function cocher(k) { var e = el(I[k]); if (!e) { manque.push(nom(k)); return; } if (!e.checked) e.click(); }
  function verifier() {
    var k, e, faux = [];
    for (k in L.v) if (L.v.hasOwnProperty(k)) { e = el(I[k]); if (e && String(e.value) !== String(L.v[k]) && manque.indexOf(nom(k)) < 0) faux.push(nom(k)); }
    return faux;
  }
  function remplir() {
    var k, ordre = ["modeAller", "modeRetour", "cv", "motif"];
    for (i = 0; i < (L.x || []).length; i++) cocher(L.x[i]);
    for (i = 0; i < ordre.length; i++) if (L.v.hasOwnProperty(ordre[i])) poser(ordre[i], L.v[ordre[i]]);
    setTimeout(function () {
      for (k in L.v) if (L.v.hasOwnProperty(k) && ordre.indexOf(k) < 0) poser(k, L.v[k]);
      for (i = 0; i < (L.o || []).length; i++) cocher(L.o[i]);
      setTimeout(fin, 400);
    }, 300);
  }
  function fin() {
    var faux = verifier(), pb = manque.concat(faux), auto = false;
    try { auto = localStorage.getItem("releve_pc_auto") === "1"; } catch (x) {}
    var html = "<b>Déplacement " + num + " sur " + R.l.length + " rempli</b><p style=\"margin:6px 0\">" + esc(L.r) + "</p>" +
      (pb.length ? "<p style=\"color:#b3261e;margin:6px 0\"><b>À compléter ou corriger à la main :</b> " + esc(pb.join(", ")) + "</p>" : "") +
      "<p style=\"margin:6px 0\">Vérifiez la fiche, puis enregistrez. Après l'enregistrement, cliquez à nouveau sur le favori pour le déplacement suivant (" + (reste.length - 1) + " restant" + (reste.length > 2 ? "s" : "") + ").</p>" +
      "<label style=\"display:block;margin-top:6px\"><input type=\"checkbox\" class=\"__a\"" + (auto ? " checked" : "") + "> Enregistrer tout seul les prochaines fois (après 3 secondes)</label>";
    var minuteur = null;
    var z = boite(html, [["Fermer", function () { if (minuteur) clearInterval(minuteur); fermer(); }], ["Enregistrer ce déplacement", enregistrer, 1]]);
    z.querySelector(".__a").onchange = function () { try { localStorage.setItem("releve_pc_auto", this.checked ? "1" : "0"); } catch (x) {} };
    function enregistrer() {
      if (minuteur) clearInterval(minuteur);
      var b = el(I.enregistrer);
      if (!b) { boite("<b>Bouton « Enregistrer » introuvable</b><p>Enregistrez la fiche à la main.</p>"); return; }
      fermer(); b.click();
    }
    if (auto && !pb.length) {
      var n = 3, p = doc.createElement("p"); p.style.cssText = "margin:6px 0;font-weight:bold"; z.insertBefore(p, z.querySelector(".__b"));
      p.textContent = "Enregistrement dans " + n + " s…";
      minuteur = setInterval(function () { n--; if (n <= 0) { enregistrer(); } else p.textContent = "Enregistrement dans " + n + " s…"; }, 1000);
    }
  }
  var premier = el(I.lieuDepart);
  if (visible(premier)) { remplir(); return; }
  var cible = null, cand = doc.querySelectorAll("a,button,input[type=button],span,div,td");
  for (i = 0; i < cand.length; i++) { if (txt(cand[i]) === I.nouveau || cand[i].value === I.nouveau) { cible = cand[i]; break; } }
  if (!cible) { boite("<b>« " + esc(I.nouveau) + " » introuvable</b><p>Cliquez vous-même sur « " + esc(I.nouveau) + " », puis à nouveau sur le favori.</p>"); return; }
  cible.click();
  var essais = 0, attente = setInterval(function () {
    premier = el(I.lieuDepart);
    if (visible(premier)) { clearInterval(attente); remplir(); }
    else if (++essais > 40) { clearInterval(attente); boite("<b>La fiche ne s'est pas ouverte</b><p>Si la page s'est rechargée, cliquez à nouveau sur le favori.</p>"); }
  }, 150);
}
