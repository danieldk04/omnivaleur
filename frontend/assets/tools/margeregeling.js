/* Btw-margeregeling: btw wordt berekend over de marge (verkoop min inkoop), en de marge is
 * inclusief btw, dus de btw is 21/121 van de marge. Gewone btw is 21/121 van de verkoopprijs
 * (prijs inclusief btw). Alleen 21%; geen btw bij verlies. */
(function (root) {
  'use strict';
  var TARIEF = 0.21;
  function marge(inkoop, verkoop) { return verkoop - inkoop; }
  function btwMarge(inkoop, verkoop) { var m = marge(inkoop, verkoop); return m > 0 ? m * TARIEF / (1 + TARIEF) : 0; }
  function btwGewoon(verkoop) { return verkoop * TARIEF / (1 + TARIEF); }
  var api = { TARIEF: TARIEF, marge: marge, btwMarge: btwMarge, btwGewoon: btwGewoon };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.Margeregeling = api;
  if (typeof document === 'undefined') return;

  var G = root.ToolsGedeeld, nl = G.taal === 'nl';
  var T = nl ? { fout: 'Dit is geen bedrag.', leeg: 'Voorbeeld: inkoop € 400, verkoop € 700. Vul je eigen bedragen in.', kortM: 'Margeregeling', kortG: 'Gewone btw', marge: 'Marge (verkoop min inkoop)', btwM: 'Btw over de marge (margeregeling)', btwG: 'Btw bij gewone btw over de hele prijs', scheelt: 'Voordeel tegenover gewone btw', na: 'Marge na btw', verlies: 'Geen marge, dus geen btw af te dragen.' }
             : { fout: 'This is not an amount.', leeg: 'Example: bought for € 400, sold for € 700. Enter your own amounts.', kortM: 'Margin scheme', kortG: 'Normal VAT', marge: 'Margin (selling minus purchase)', btwM: 'VAT on the margin (margin scheme)', btwG: 'VAT on the full price (normal VAT)', scheelt: 'Saved compared with normal VAT', na: 'Margin after VAT', verlies: 'No margin, so no VAT to pay.' };
  function teken() {
    var i = G.veld('mr-inkoop', T.fout), v = G.veld('mr-verkoop', T.fout), uit = G.el('mr-resultaten');
    // Zolang er niets is ingevuld: een uitgerekend voorbeeld in plaats van een leeg vak.
    var voorbeeld = i === null || v === null || isNaN(i) || isNaN(v);
    if (voorbeeld) { i = 400; v = 700; }
    var m = marge(i, v), bm = btwMarge(i, v), bg = btwGewoon(v), max = Math.max(bm, bg, 0.01);
    function kpi(naam, bedrag, extra) { return '<div class="kr-kpi' + (extra || '') + '"><span>' + naam + '</span><strong>' + G.euro(bedrag) + '</strong></div>'; }
    function balk(naam, bedrag) { return '<div><span>' + naam + '</span><i style="width:' + Math.round(bedrag / max * 100) + '%"></i><span class="kr-num">' + G.euro(bedrag) + '</span></div>'; }
    uit.innerHTML = (voorbeeld ? '<div class="kr-leeg kr-voorbeeld"><p class="kr-voorbeeld-label">' + T.leeg + '</p>' : '<div>') +
      '<div class="kr-kpis">' + kpi(T.btwM, bm, ' kr-uitgelicht') + kpi(T.scheelt, bg - bm, ' kr-winst') + kpi(T.na, m - bm) + '</div>' +
      '<div class="kr-vergelijk">' + balk(T.kortM, bm) + balk(T.kortG, bg) + '</div>' +
      (m <= 0 ? '<p class="meta">' + T.verlies + '</p>' : '') + '</div>';
  }
  G.bijWijziging(['mr-inkoop', 'mr-verkoop'], teken);
})(typeof window !== 'undefined' ? window : globalThis);
