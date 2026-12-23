// Stemmen op het volgende kanaal (/marketplaces). Serverkant: backend/api/functies.py.
(function () {
  var vak = document.getElementById('stem'); if (!vak) return;
  var nl = vak.dataset.taal === 'nl', el = function (id) { return document.getElementById(id); };
  var lijst = el('stem-lijst'), rijen = [].slice.call(lijst.children), telling = {}, laatste = null;
  var T = nl ? { stem: 'Stem', gestemd: 'Gestemd', dank: 'Je stem op {n} is geteld.', weg: 'Je stem op {n} is ingetrokken.', fout: 'Je stem is niet opgeslagen. Probeer het zo nog eens.', vaak: 'Je hebt al veel gestemd. Probeer het later nog eens.',
      mail: 'Check je inbox en klik op de link om je adres te bevestigen.', mailfout: 'De mail kon niet weg. Controleer je adres of probeer het later.', klaar: 'Je adres is bevestigd. Je krijgt een bericht zodra die marktplaats er is.' }
    : { stem: 'Vote', gestemd: 'Voted', dank: 'Your vote for {n} is counted.', weg: 'Your vote for {n} is withdrawn.', fout: 'Your vote was not saved. Please try again in a moment.', vaak: 'You have voted a lot already. Please try again later.',
      mail: 'Check your inbox and click the link to confirm your address.', mailfout: 'The email could not be sent. Check your address or try again later.', klaar: 'Your address is confirmed. You get a message as soon as that marketplace is there.' };
  function lees(k, anders) { try { return JSON.parse(localStorage.getItem(k)) || anders; } catch (e) { return anders; } }
  function bewaar(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var mijn = lees('ov_stemmen', {});
  // Het nummer ontstaat pas bij de eerste stem, niet bij het bekijken van de pagina.
  var nummer = null;
  function kiezer() {
    nummer = nummer || lees('ov_kiezer', null);
    if (!nummer) {
      var b = new Uint8Array(12); crypto.getRandomValues(b);
      nummer = [].map.call(b, function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      bewaar('ov_kiezer', nummer);
    }
    return nummer;
  }
  function meld(tekst, fout) { var m = el('stem-melding'); m.textContent = tekst; m.hidden = !tekst; m.classList.toggle('fout', !!fout); }
  function teken(li) {
    var k = li.dataset.key, knop = li.querySelector('.stem-knop'), n = li.querySelector('.stem-aantal'), aan = !!mijn[k];
    knop.setAttribute('aria-pressed', aan ? 'true' : 'false');
    knop.querySelector('.stem-tekst').textContent = aan ? T.gestemd : T.stem;
    n.hidden = !telling[k]; n.textContent = telling[k] || '';
  }
  function filter() {
    var z = el('stem-zoek').value.trim().toLowerCase(), land = el('stem-land').value, soort = el('stem-soort').value, over = 0;
    rijen.forEach(function (li) {
      var ok = (!z || li.dataset.naam.toLowerCase().indexOf(z) >= 0) && (!land || li.dataset.landen.split(' ').indexOf(land) >= 0) && (!soort || li.dataset.soort === soort);
      li.hidden = !ok; if (ok) over++;
    });
    el('stem-leeg').hidden = over > 0;
  }
  ['stem-zoek', 'stem-land', 'stem-soort'].forEach(function (id) { el(id).addEventListener('input', filter); });
  function post(pad, body) {
    var h = { 'Content-Type': 'application/json' }, tok = null;
    try { tok = localStorage.getItem('cl_token'); } catch (e) {}
    if (tok && pad === '/api/stem') h.Authorization = 'Bearer ' + tok;   // klanten tellen apart mee
    return fetch(pad, { method: 'POST', headers: h, body: JSON.stringify(body) });
  }
  lijst.addEventListener('click', function (e) {
    var knop = e.target.closest('.stem-knop'); if (!knop || knop.disabled) return;
    var li = knop.closest('li'), k = li.dataset.key, naam = li.dataset.naam, aan = !mijn[k];
    knop.disabled = true;
    post('/api/stem', { kanaal: k, kiezer: kiezer(), aan: aan }).then(function (r) {
      if (!r.ok) throw r.status;
      if (aan) mijn[k] = 1; else delete mijn[k];
      bewaar('ov_stemmen', mijn);
      if (telling[k]) telling[k] = Math.max(0, telling[k] + (aan ? 1 : -1));
      meld((aan ? T.dank : T.weg).replace('{n}', naam)); teken(li);
      el('stem-mail').hidden = !aan; laatste = aan ? k : null; el('stem-mail-kop').textContent = naam + '.';
      if (aan) { li.after(el('stem-mail-plek') || plek()); el('stem-mail-plek').append(el('stem-melding'), el('stem-mail')); if (window.gtag) gtag('event', 'stem_kanaal', { kanaal: k }); }
    }).catch(function (s) { meld(s === 429 ? T.vaak : T.fout, true); })
      .then(function () { knop.disabled = false; knop.focus({ preventScroll: true }); });
  });
  // Bedankje en e-mailveld komen direct onder de rij waarop je klikte, niet bovenaan buiten beeld.
  function plek() { var p = document.createElement('li'); p.id = 'stem-mail-plek'; p.className = 'stem-plek'; return p; }
  el('stem-mail-dicht').onclick = function () { el('stem-mail').hidden = true; };
  el('stem-mail').onsubmit = function (e) {
    e.preventDefault(); if (!laatste) return;
    var b = e.target.querySelector('button'); b.disabled = true;
    post('/api/stem/bericht', { kanaal: laatste, email: el('stem-email').value, taal: nl ? 'nl' : 'en', website: el('stem-website').value })
      .then(function (r) { if (!r.ok) throw r.status; el('stem-mail').hidden = true; meld(T.mail); })
      .catch(function () { meld(T.mailfout, true); }).then(function () { b.disabled = false; });
  };
  rijen.forEach(teken);
  if (/[?&]bevestigd=1/.test(location.search)) meld(T.klaar);
  fetch('/api/stem').then(function (r) { return r.json(); }).then(function (d) {
    telling = d.stemmen || {};
    rijen.map(function (li, i) { return [telling[li.dataset.key] || 0, i, li]; })
      .sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; })
      .forEach(function (x) { lijst.append(x[2]); teken(x[2]); });
  }).catch(function () {});
})();
