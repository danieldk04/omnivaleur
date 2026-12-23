// Uitklapmenu's in de kopregel (frontend/templates/_nav.html). Muis: openen bij aanwijzen. Toets en vinger: de pijl.
// Op een smal scherm klapt een tik op de naam het onderdeel open in het hamburgermenu.
(function () {
  var nav = document.querySelector('.site-nav'); if (!nav) return;
  var items = [].slice.call(nav.querySelectorAll('.nav-item')), smal = matchMedia('(max-width: 1120px)'), muis = matchMedia('(hover: hover)'), klok;
  function beelden(it) { [].forEach.call(it.querySelectorAll('img[data-src]'), function (i) { i.src = i.dataset.src; i.removeAttribute('data-src'); }); }
  function zet(doel) {
    clearTimeout(klok);
    if (doel) beelden(doel);
    nav.classList.toggle('mega-wissel', !!doel && !!nav.querySelector('.nav-item.open'));   // van menu naar menu: niet opnieuw infaden
    items.forEach(function (it) {
      var aan = it === doel; it.classList.toggle('open', aan);
      it.querySelector('.nav-pijl').setAttribute('aria-expanded', aan ? 'true' : 'false');
    });
  }
  items.forEach(function (it) {
    var pijl = it.querySelector('.nav-pijl');
    it.addEventListener('pointerenter', function (e) {
      if (smal.matches || !muis.matches || e.pointerType !== 'mouse') return;
      clearTimeout(klok); beelden(it);
      klok = setTimeout(function () { zet(it); }, nav.querySelector('.nav-item.open') ? 120 : 70);
    });
    it.addEventListener('pointerleave', function (e) {
      if (smal.matches || e.pointerType !== 'mouse') return;
      clearTimeout(klok); klok = setTimeout(function () { zet(null); }, 220);
    });
    pijl.addEventListener("click", function (e) { zet(it.classList.contains('open') && !(muis.matches && !smal.matches && it.matches(':hover') && e.detail) ? null : it); });
    it.querySelector('.nav-top').addEventListener('click', function (e) {
      if (smal.matches || !muis.matches) { if (!it.classList.contains('open')) { e.preventDefault(); zet(it); } else if (smal.matches) { e.preventDefault(); zet(null); } }
    });
    // Een link naar een plek op dezelfde pagina laadt niet opnieuw: zelf dichtklappen.
    it.querySelector('.mega').addEventListener('click', function (e) { if (e.target.closest('a')) { zet(null); var t = document.getElementById('nav-toggle'); if (t) t.checked = false; } });
  });
  addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return; var o = nav.querySelector('.nav-item.open'); if (!o) return;
    zet(null); if (o.contains(document.activeElement)) o.querySelector('.nav-pijl').focus();
  });
  document.addEventListener('pointerdown', function (e) { if (!smal.matches && !e.target.closest('.nav-item')) zet(null); });
  nav.addEventListener('focusout', function (e) { if (!smal.matches && e.relatedTarget && !e.relatedTarget.closest('.nav-item.open')) zet(null); });
})();
