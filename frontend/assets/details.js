// De secties van /beheer/details. Elke sectie haalt zijn cijfers pas op als hij opengaat.
const OUD = { nu: 'klanten', klanten: 'klanten', groei: 'website', overzicht: 'website', website: 'website', video: 'website', seo: 'website', marketing: 'social', week: 'mail', systeem: 'klanten', werkplaats: 'klanten', creators: 'creators', live: 'klanten', proef: 'klanten' };
const geladen = new Set();
const slaap = (ms) => new Promise((r) => setTimeout(r, ms));
const tegels = (lijst) => `<div class="tegels">${lijst.map(([w, t]) => `<div><b>${veilig(w)}</b>${veilig(t)}</div>`).join('')}</div>`;
const leeg = (t) => `<div class="leeg">${veilig(t)}</div>`;
// Balken: [naam, waarde, tekst rechts, zwak bewijs]
function balken(lijst) {
  const max = Math.max(1e-9, ...lijst.map((r) => r[1] || 0));
  return lijst.map(([naam, w, rechts, zwak]) => `<div class="br ${zwak ? 'zwak' : ''}" title="${veilig(naam)}${zwak ? ' (te weinig data voor een conclusie)' : ''}"><span>${veilig(naam)}</span><div class="spoor"><i style="width:${(w || 0) / max * 100}%"></i></div><span class="w">${veilig(rechts ?? nl(w))}</span></div>`).join('') || leeg('Nog niets.');
}
function zuilen(waarden, links, rechts) {
  const max = Math.max(1, ...waarden.map((v) => v || 0));
  return `<div class="zuilen">${waarden.map((v) => `<i style="height:${(v || 0) / max * 100}%" title="${nl(v)}"></i>`).join('')}</div><div class="zuil-as"><span>${veilig(links)}</span><span>${veilig(rechts)}</span></div>`;
}
const tabelHtml = (koppen, rijen) => `<div class="schuif"><table><tr>${koppen.map((k, i) => `<th class="${i ? 'n' : ''}">${k}</th>`).join('')}</tr>${rijen.map((r) => `<tr>${r.map((c, i) => `<td class="${i ? 'n' : ''}" ${i ? `data-k="${koppen[i]}"` : ''}>${c}</td>`).join('')}</tr>`).join('')}</table></div>`;

// De weekberekening kost de eerste keer ongeveer een minuut; daarna staat hij klaar.
let weekBelofte = null;
function week() {
  weekBelofte ||= (async () => {
    for (let i = 0; i < 60; i++) {
      const d = await vraag('/api/beheer/week');
      if (d.kaarten) return d;
      if (d.fout) throw new Error(d.fout);
      await slaap(4000);
    }
    throw new Error('berekening duurt te lang, probeer zo nog eens');
  })().catch((e) => { weekBelofte = null; throw e; });
  return weekBelofte;
}

// ── Tests en lessen ─────────────────────────────────────────────────────────
// Elke test is een kaart met A en B. Klik op een kant om te zien wat daar anders is.
const KAARTEN = {};
function testKaart(id, t) {
  KAARTEN[id] = t;
  return `<div class="test" data-test="${veilig(id)}"><div class="kop"><div><b>${veilig(t.titel)}</b><br><span class="muted">${veilig(t.soort)}${t.sinds ? ' · sinds ' + veilig(t.sinds.split('-').reverse().join('-')) : ''} · ${veilig(t.vraag || '')}</span></div><span class="chip ${t.kleur || ''}">${veilig(t.status)}</span></div>
    <div class="armen">${t.armen.map((a, i) => `<button type="button" class="arm ${a.wint ? 'wint' : ''}" data-arm="${i}" aria-expanded="false"><span>${veilig(a.naam)}</span><b>${veilig(a.cijfer || '—')}</b><small>${veilig(a.onder || '')}</small></button>`).join('')}</div>
    <div class="verschil" hidden></div>${t.les ? `<p class="les">${veilig(t.les)}</p>` : ''}${voorstelHtml(t)}</div>`;
}
// Een nieuwe uitdager: oud en nieuw naast elkaar, en niets gebeurt zonder akkoord.
function voorstelHtml(t) {
  const v = t.voorstel; if (!v) return '';
  const oud = t.armen[v.kant === 'a' ? 0 : 1], winnaar = t.armen[v.kant === 'a' ? 1 : 0];
  const knop = (status, tekst, klas) => `<button type="button" class="${klas}" data-besluit="${status}" data-id="${veilig(t.id)}">${tekst}</button>`;
  return `<div class="voorstel"><b>${v.stand === 'akkoord' ? 'Goedgekeurd: zet deze tekst in de tab Mailteksten, rij ' + v.kant.toUpperCase() + '1 en ' + v.kant.toUpperCase() + '2' : 'Nieuwe uitdager voor kant ' + v.kant.toUpperCase() + ', wacht op jou'}</b>
    <details><summary>Oud (gaat eruit): ${veilig(oud.naam)}</summary>${verschilHtml(oud, winnaar)}</details>
    <details open><summary>Nieuw: ${veilig(v.naam)} (gemarkeerd: anders dan de winnaar)</summary>${verschilHtml(v, winnaar)}</details>
    <div class="formrij">${v.stand === 'akkoord' ? knop('live', 'Staat erin, start de ronde', 'knop') : knop('akkoord', 'Akkoord', 'knop')}${knop('afgewezen', 'Niet doen', 'pil')}</div></div>`;
}
function mailTest(def, m) {
  const armen = ['a', 'b'].map((k) => ({ ...def[k], wint: m && m.winnaar === k,
    cijfer: m && m[k].warm_pct !== null ? nl(m[k].warm_pct, 1) + '% warm' : '—',
    onder: m ? `${nl(m[k].warm)} warm van ${nl(m[k].benaderd)} · ${nl(m[k].reacties)} antwoorden · ${nl(m[k].aangemeld)} aangemeld` : 'cijfers laden…' }));
  return { titel: def.titel, soort: def.soort, vraag: def.vraag, sinds: m && m.sinds, armen,
    status: !m ? 'laden' : m.winnaar ? 'winnaar: ' + m.winnaar.toUpperCase() : m.genoeg ? 'nog geen verschil' : 'loopt', kleur: m && m.winnaar ? 'goed' : '',
    voorstel: def.voorstel, id: def.id, winnaar: m && m.winnaar,
    les: !m ? '' : m.winnaar ? `${m.winnaar.toUpperCase()} krijgt aantoonbaar meer warme antwoorden.` + (def.voorstel || def.id !== 'mail-opening' ? '' : ' De nieuwe uitdager wordt bij de maandagronde geschreven.')
      : !m.genoeg ? `Een winnaar kan pas bij ${nl(m.min_per_kant)} leads per kant en ${m.min_dagen} dagen (nu ${nl(Math.min(m.a.benaderd, m.b.benaderd))} en ${m.dagen}).`
      : m.nodig_per_groep ? `Nog niet zeker. Bij dit verschil zijn ongeveer ${nl(m.nodig_per_groep)} leads per kant nodig.` : 'Geen verschil te zien.' };
}
// Alinea's die aan de andere kant niet voorkomen krijgen een markering.
function verschilHtml(arm, ander) {
  if (!arm.mails) return `<p>${veilig(arm.wat)}</p>`;
  const stukken = (s) => String(s || '').split(/\n+/).filter(Boolean);
  const merk = (s, anders) => anders ? `<mark>${veilig(s)}</mark>` : veilig(s);
  return `<p>${veilig(arm.wat)}</p>` + arm.mails.map((m) => {
    const o = (ander.mails || []).find((x) => x.n === m.n) || {}, oud = new Set(stukken(o.tekst));
    return `<h3>Mail ${m.n}: ${merk(m.onderwerp, m.onderwerp !== o.onderwerp)}</h3><div class="brief">${stukken(m.tekst).map((s) => `<p>${merk(s, !oud.has(s))}</p>`).join('')}</div>`;
  }).join('') + '<p class="muted">Gemarkeerd is wat aan de andere kant anders is. In de tab Mailteksten kan de tekst later aangepast zijn.</p>';
}
function seoTest(w) {
  const dagen = Object.keys(w.metingen || {}).map(Number).sort((x, y) => y - x), m = dagen.length ? w.metingen[dagen[0]] : null;
  const lijst = (s) => (s || []).map((x) => veilig(x.replace(/-/g, ' '))).join('<br>');
  const titels = (w.paginas || []).map((p) => `<p><span class="muted">Oud:</span> ${veilig(p.oud)}<br><span class="muted">Nieuw:</span> <mark>${veilig(p.nieuw)}</mark></p>`).join('');
  return { titel: `Google: ${w.soort} van ${w.slugs.length} pagina’s`, soort: 'SEO', vraag: w.reden, sinds: w.datum,
    status: m ? m.oordeel : 'loopt', kleur: m && m.oordeel === 'werkt' ? 'goed' : m && m.oordeel === 'werkt averechts' ? 'slecht' : '',
    les: m && m.kans !== undefined ? `Na ${dagen[0]} dagen: ${m.kans}% kans dat het helpt.` : w.volgende_meting ? 'Eerste meting vanaf ' + w.volgende_meting.split('-').reverse().join('-') + '.' : '',
    armen: [{ naam: 'A: gewijzigd', cijfer: m && m.klikken_test ? `${m.klikken_test[0]} → ${m.klikken_test[1]} klikken` : w.slugs.length + ' pagina’s', html: titels + `<p>${lijst(w.slugs)}</p>` },
      { naam: 'B: niet gewijzigd', cijfer: m && m.klikken_controle ? `${m.klikken_controle[0]} → ${m.klikken_controle[1]} klikken` : (w.controle || []).length + ((w.controle || []).length === 1 ? ' pagina' : ' pagina’s'), html: `<p>Geloot als vergelijking, bewust niets aan veranderd:</p><p>${lijst(w.controle)}</p>` }] };
}
function klikTest(e) {
  const b = e.target.closest('button[data-besluit]');
  if (b) {
    if (b.dataset.besluit === 'live' && !confirm('Staat de nieuwe tekst echt in de tab Mailteksten? Vanaf vandaag telt de nieuwe ronde.')) return;
    b.disabled = true;
    vraag('/api/beheer/test-besluit', { test: b.dataset.id, status: b.dataset.besluit })
      .then(() => { weekBelofte = null; return SECTIES.tests(b.closest('.in')); })
      .catch((err) => { b.disabled = false; alert('Niet opgeslagen: ' + err.message); });
    return;
  }
  const knop = e.target.closest('button.arm'); if (!knop) return;
  const kaart = knop.closest('.test'), t = KAARTEN[kaart.dataset.test], i = +knop.dataset.arm, vak = kaart.querySelector('.verschil');
  const open = knop.getAttribute('aria-expanded') === 'true';
  kaart.querySelectorAll('button.arm').forEach((b) => b.setAttribute('aria-expanded', 'false'));
  vak.hidden = open;
  if (open) return;
  knop.setAttribute('aria-expanded', 'true');
  vak.innerHTML = t.armen[i].html || verschilHtml(t.armen[i], t.armen[1 - i] || {});
}

const SECTIES = {
  async tests(doel) {
    const d = await vraag('/api/beheer/tests');
    const mailDefs = d.tests.filter((t) => t.id.startsWith('mail-'));
    doel.innerHTML = '<h3>Koude mail</h3><div id="t-mail"></div><h3>Social en overig</h3><div id="t-rest"></div><h3>Gepland</h3><div id="t-gepland"></div><h3>Website en Google</h3><div id="t-seo"></div><h3>Voor en na</h3><div id="t-voorna"></div><h3>Wat we geleerd hebben</h3><div id="t-lessen"></div>';
    doel.onclick = klikTest;
    const lessen = d.tests.filter((t) => t.les).map((t) => [t.les, t.status || '', t.soort])
      .concat(d.tests.flatMap((t) => (t.lessen_rondes || []).map((l) => [l, 'bewezen', t.soort])));
    const toonLessen = () => { el('t-lessen').innerHTML = lessen.map(([les, sterkte, soort]) => `<div class="item"><div class="kop"><span>${veilig(les)}</span><span class="chip">${veilig(soort)}${sterkte ? ' · ' + veilig(sterkte) : ''}</span></div></div>`).join('') || leeg('Nog geen lessen.'); };
    const teken = (m) => { el('t-mail').innerHTML = mailDefs.map((def) => testKaart(def.id, mailTest(def, m && m.find((x) => x.id === def.id)))).join(''); };
    teken(null); toonLessen();
    const kaart = (t) => testKaart(t.id, { ...t, armen: [t.a, t.b], les: t.les || t.waarom, sinds: t.sinds });
    el('t-rest').innerHTML = d.tests.filter((t) => !t.id.startsWith('mail-') && t.status !== 'gepland').map(kaart).join('');
    el('t-gepland').innerHTML = d.tests.filter((t) => t.status === 'gepland').map((t) => kaart({ ...t, status: 'start ' + t.start })).join('') || leeg('Niets gepland.');
    for (const id of ['t-seo', 't-voorna']) el(id).innerHTML = leeg('Laden…');
    // Elk blok vult zichzelf zodra het binnen is, zodat het trage mailblok niets ophoudt.
    week().then((w) => {
      const m = (w.onderzoek && w.onderzoek.mail && w.onderzoek.mail.tests) || [];
      teken(m);
      mailDefs.forEach((def) => { const x = m.find((y) => y.id === def.id); if (x && x.winnaar) lessen.unshift([`${def.titel}: ${def[x.winnaar].naam} wint.`, 'bewezen', 'Koude mail']); });
      toonLessen();
    }).catch((e) => { el('t-mail').innerHTML = leeg('Mailcijfers niet geladen: ' + e.message); });
    vraag('/api/beheer/seo').then((s) => {
      const proeven = s.wijzigingen.filter((w) => w.opzet === 'test' && w.datum);
      el('t-seo').innerHTML = proeven.map((w) => testKaart('seo-' + w.id, seoTest(w))).join('') || leeg('Geen lopende proef.');
      (s.lessen || []).filter((l) => l.gemeten).forEach((l) => lessen.push([`${l.soort}: ${l.doen}`, l.stand, 'SEO']));
      toonLessen();
    }).catch((e) => { el('t-seo').innerHTML = leeg('Niet geladen: ' + e.message); });
    vraag('/api/beheer/groei-scherm').then((g) => {
      el('t-voorna').innerHTML = (g.experimenten || []).map((x) => { const f = x.effect || {}; return `<div class="item"><div class="kop"><span><b>${veilig(x.titel)}</b><br><span class="muted">${veilig(x.metriek_naam)} · voor ${nl(f.voor, 1)} → na ${nl(f.na, 1)}</span></span><span class="chip ${f.status === 'beter' ? 'goed' : f.status === 'slechter' ? 'slecht' : ''}">${veilig(f.status || '')}</span></div></div>`; }).join('') || leeg('Nog niets vastgelegd.');
    }).catch((e) => { el('t-voorna').innerHTML = leeg('Niet geladen: ' + e.message); });
  },

  async creators(doel) {
    const d = await vraag('/api/referrals/admin/overzicht'), t = d.totaal, g = d.gebruikers || {};
    doel.innerHTML = tegels([[nl(t.klikken), 'kliks op creatorlinks'], [nl(t.aanmeldingen), 'aanmeldingen'], [nl(t.betalend), 'betalend'], ['€ ' + t.commissie_eur, 'commissie te betalen'], [t.cac_eur ? '€ ' + t.cac_eur : '—', 'kosten per betaler']])
      + '<div class="kol"><div><h3>Aanmeldingen per creator</h3>' + balken(d.creators.map((r) => [r.creator_name || r.code, r.aanmeldingen, `${nl(r.aanmeldingen)} · ${nl(r.betalend)} betaalt`])) + '</div>'
      + '<div><h3>Kliks per creator</h3>' + balken(d.creators.map((r) => [r.creator_name || r.code, r.klikken])) + '</div></div>'
      + '<h3>Links en kosten</h3>' + tabelHtml(['Creator', 'Link', 'Uitgegeven', 'Per klant'], d.creators.map((r) => [
        /^https:\/\//.test(r.profile_url || '') ? `<a href="${veilig(r.profile_url)}" target="_blank" rel="noopener">${veilig(r.creator_name || r.code)}</a>` : veilig(r.creator_name || r.code),
        veilig(r.link), '€ ' + r.uitgegeven_eur, r.cac_eur ? '€ ' + r.cac_eur : '—']))
      + '<h3>Klanten die klanten aanbrengen</h3>' + tegels([[nl(g.codes), 'eigen links'], [nl(g.klikken), 'kliks'], [nl(g.aanmeldingen), 'aanmeldingen'], [nl(g.betalend), 'betalend'], [nl(g.maanden_weggegeven), 'maanden weggegeven']]);
  },

  async mail(doel) {
    const d = await week(), m = d.onderzoek && d.onderzoek.mail, t = d.tabel;
    if (!m) { doel.innerHTML = leeg('Mailcijfers niet beschikbaar.'); return; }
    const tr = m.trechter;
    const seg = (titel, lijst, veld, woord) => lijst && lijst.length ? `<div><h3>${titel}</h3>${balken(lijst.map((x) => [x.segment, x[veld], `${nl(x[veld], 1)}% ${woord} · ${nl(x.benaderd)}`, !x.betrouwbaar]))}</div>` : '';
    doel.innerHTML = tegels([[nl(tr.benaderd), 'benaderd'], [nl(tr.reactie), 'reageerde'], [nl(tr.warm), 'warm'], [nl(tr.aangemeld), 'aangemeld'], [nl(tr.betalend), 'betaalt']])
      + '<div class="kol"><div><h3>Verstuurd per week</h3>' + zuilen(t.mails, d.weken[0].label, 'nu') + '</div><div><h3>Antwoorden per week</h3>' + zuilen(t.antwoorden, d.weken[0].label, 'nu') + '</div>'
      + '<div><h3>Welke mail opent het gesprek</h3>' + balken(m.per_beurt.map((b) => [b.beurt, b.reactie_pct, `${nl(b.reactie_pct, 1)}% · ${nl(b.verstuurd)}`])) + '</div>'
      + seg('Grootte van de verkoper', m.per_grootte, 'aangemeld_pct', 'aangemeld') + seg('Kanaal van de lead', m.per_kanaal, 'reactie_pct', 'reactie')
      + seg('Aanspreekvorm', m.per_toon, 'reactie_pct', 'reactie') + seg('Variant', m.per_variant, 'reactie_pct', 'reactie')
      + seg('Dag van versturen', m.per_dag, 'reactie_pct', 'reactie') + seg('Tijdstip', m.per_uur, 'reactie_pct', 'reactie')
      + seg('Leadbron', m.per_bron, 'aangemeld_pct', 'aangemeld') + '</div><p class="muted">Vage balken: te weinig data om er iets uit te concluderen.</p>';
  },

  async website(doel) {
    const d = await vraag('/api/beheer/website'), a = d.analytics, z = d.zoekverkeer;
    let h = '';
    if (!a.gekoppeld) h += leeg('Analytics: ' + a.reden);
    else h += tegels([[nl(a.bezoeken_7d), `bezoeken, was ${nl(a.bezoeken_vorige_7d)}`], [nl(a.nieuw_7d), 'nieuwe bezoekers (7 d)'], ...(z.gekoppeld ? [[nl(z.klikken), `Google-klikken, was ${nl(z.klikken_vorige)}`], [nl(z.vertoningen), `vertoningen, was ${nl(z.vertoningen_vorige)}`]] : [])])
      + '<h3>Bezoeken per dag</h3>' + zuilen(a.per_dag.map((x) => x.aantal), '30 dagen geleden', 'vandaag')
      + '<div class="kol"><div><h3>Waarlangs (7 d)</h3>' + balken(a.kanalen.map((x) => [x.sessionDefaultChannelGroup, x.sessions])) + '</div>'
      + '<div><h3>Waar ze binnenkomen</h3>' + balken(a.landingspaginas.slice(0, 8).map((x) => [x.landingPagePlusQueryString, x.sessions])) + '</div></div>';
    if (!z.gekoppeld) h += leeg('Google zoeken: ' + z.reden);
    else h += '<div class="kol"><div><h3>Zoektermen met klikken</h3>' + balken(z.zoektermen.slice(0, 8).map((x) => [x.term, x.klikken, `${nl(x.klikken)} · plek ${nl(x.positie, 1)}`])) + '</div>'
      + '<div><h3>Pagina’s met klikken</h3>' + balken(z.paginas.slice(0, 8).map((x) => [x.pagina.replace(/^https?:\/\/[^/]+/, '') || '/', x.klikken])) + '</div></div>';
    doel.innerHTML = h + '<div id="seo"></div>';
    try {
      const s = await vraag('/api/beheer/seo');
      const weken = (s.historie && s.historie.weken) || [], kansen = (s.kansen && s.kansen.paginas) || [];
      const stand = (w) => { const dagen = Object.keys(w.metingen || {}).map(Number).sort((x, y) => y - x); return dagen.length ? w.metingen[dagen[0]].oordeel : w.status || 'loopt'; };
      el('seo').innerHTML = (weken.length ? '<h3>Google-klikken per week</h3>' + zuilen(weken.map((w) => w.klikken), weken[0].tot, weken[weken.length - 1].tot) : '')
        + '<div class="kol"><div><h3>Grootste kansen (gemiste klikken)</h3>' + balken(kansen.slice(0, 6).map((p) => [p.slug.replace(/-/g, ' '), p.verwacht - p.klikken, nl(p.verwacht - p.klikken)])) + '</div>'
        + '<div><h3>Laatste wijzigingen en effect</h3>' + [...s.wijzigingen].filter((w) => w.datum).sort((x, y) => y.datum.localeCompare(x.datum)).slice(0, 6).map((w) => `<div class="item" title="${veilig(w.reden)}"><div class="kop"><span>${veilig(w.datum.split('-').reverse().join('-'))} · ${veilig(w.soort)} · ${w.slugs.length} pagina’s</span><span class="chip ${stand(w) === 'werkt' ? 'goed' : stand(w) === 'werkt averechts' ? 'slecht' : ''}">${veilig(stand(w))}</span></div></div>`).join('') + '</div></div>';
    } catch (e) { el('seo').innerHTML = leeg('SEO-kennis niet op te halen: ' + e.message); }
  },

  gesprekken: (doel) => gesprekkenDetails(doel),

  async social(doel, ververs) {
    doel.innerHTML = leeg(ververs ? 'Ophalen, dit duurt een halve minuut…' : 'Laden…');
    const d = await vraag('/api/beheer/social' + (ververs ? '?ververs=true' : ''));
    const posts = (d.top_posts || []).slice(0, 10);
    doel.innerHTML = (d.gekoppeld === false || d.connected === false) ? leeg(d.reden || d.error || 'Niet gekoppeld.')
      : '<h3>Weergaven per bericht, afgelopen week</h3>' + balken(posts.map((p) => [`${p.platform || ''} · ${String(p.text || '').slice(0, 60)}`, p.views, `${nl(p.views)} · ${nl(p.likes)} likes`]));
    doel.insertAdjacentHTML('beforeend', '<p><button class="pil" type="button">Opnieuw ophalen (kost Apify-tegoed)</button></p>');
    doel.querySelector('p button').onclick = () => SECTIES.social(doel, true).catch((e) => { doel.innerHTML = leeg(e.message); });
  },

  async klanten(doel) {
    const d = await week(), kp = d.klantprofielen, f = d.functies && d.functies.weken;
    const w = f && f[f.length - 2];
    let h = '';
    if (w) h += '<h3>Gebruik in de laatste volle week</h3>' + balken([['Crosslisten', w.crosslisten_pct], ['Auto-delisten', w.auto_delisten_pct], ['Verversen', w.refreshen_pct], ['Herplaatsen', w.relisten_pct]].map(([n, p]) => [n, p, nl(p) + '% van actief']));
    if (d.opzegredenen) h += '<h3>Waarom ze opzeggen (12 weken)</h3>' + balken(d.opzegredenen.map((r) => [r.reden, r.aantal]));
    if (!kp) { doel.innerHTML = h + leeg('Klantprofielen niet beschikbaar.'); return; }
    h += '<h3>Wie betaalt</h3><div class="kol">' + Object.entries(kp.icp.dimensies).map(([naam, lijst]) => `<div><h3>${veilig(naam)}</h3>${balken(lijst.slice(0, 6).map((x) => [x.segment, x.pct, `${x.betalend} van ${x.klanten}`, x.weinig_data]))}</div>`).join('') + '</div>';
    h += '<h3>Alle klanten</h3><div class="filters" id="kf"></div><input type="search" id="kz" placeholder="Zoek op adres, land of product" aria-label="Zoek klant"><div id="kl"></div>';
    doel.innerHTML = h;
    let groep = 'Alle';
    const teken = () => {
      const q = el('kz').value.toLowerCase();
      el('kf').innerHTML = ['Alle', ...Object.keys(kp.groepen)].map((g) => `<button type="button" class="pil ${g === groep ? 'aan' : ''}" data-g="${veilig(g)}">${veilig(g)} ${g === 'Alle' ? kp.klanten.length : kp.groepen[g]}</button>`).join('');
      const rijen = kp.klanten.filter((k) => (groep === 'Alle' || k.groep === groep) && `${k.email} ${k.land} ${k.producten}`.toLowerCase().includes(q));
      el('kl').innerHTML = tabelHtml(['Klant', 'Status', 'Artikelen', 'Online', 'Verkocht', 'Kanalen', 'Gevonden via'], rijen.slice(0, 100).map((k) => [
        `<span title="${veilig(k.waarom || '')}">${veilig(k.email)}</span><br><span class="muted">${veilig(k.producten)} · ${veilig(k.land)}</span>`,
        veilig(k.groep), nl(k.items), nl(k.live), nl(k.verkocht), veilig(k.kanalen.join(', ')), veilig(k.ontdekt)])) + (rijen.length > 100 ? `<p class="muted">Eerste 100 van ${rijen.length}; zoek om te verfijnen.</p>` : '');
    };
    el('kf').onclick = (e) => { const b = e.target.closest('[data-g]'); if (b) { groep = b.dataset.g; teken(); } };
    el('kz').oninput = teken;
    teken();
  },

  async versturen(doel) {
    doel.innerHTML = `<div class="kol"><div><h3>Update-mail</h3>
      <div class="formrij"><select id="vb-groep" aria-label="Groep"><option value="trial">In proef</option><option value="inactive">Niet actief</option><option value="customer">Klant</option></select>
      <select id="vb-bron" aria-label="Inhoud"><option value="evergreen">Vaste inhoud</option><option value="update">Wekelijkse update (concept)</option></select></div>
      <div class="formrij"><input type="text" id="vb-testadres" placeholder="Testadres, leeg = naar jezelf" aria-label="Testadres"></div>
      <div class="formrij"><button class="pil" data-a="groepen">Toon groepen</button><button class="pil" data-a="concept">Toon concept</button><button class="pil" data-a="test">Testmail</button><button class="pil" data-a="vb-proef">Proefronde</button><button class="knop" data-a="vb-echt">Versturen</button></div>
      <div id="vb-uit"></div></div>
      <div><h3>Slapende klanten terughalen</h3>
      <div class="formrij"><button class="pil" data-a="kandidaten">Toon kandidaten</button></div><div id="th-lijst"></div>
      <div class="formrij">Groep <select id="th-groep" aria-label="Groep"><option>A</option><option>B</option><option>C</option></select> proef +<input id="th-dagen" type="number" value="21" style="width:5em" aria-label="Dagen verlengen"> dagen</div>
      <textarea id="th-emails" rows="4" placeholder="E-mailadressen" aria-label="E-mailadressen"></textarea>
      <div class="formrij"><button class="pil" data-a="th-proef">Proefronde</button><button class="knop" data-a="th-echt">Verlengen en versturen</button></div><div id="th-uit"></div></div></div>`;
    doel.onclick = async (e) => {
      const b = e.target.closest('button[data-a]'); if (!b) return;
      const a = b.dataset.a, uit = el(a === 'kandidaten' ? 'th-lijst' : a.startsWith('th') ? 'th-uit' : 'vb-uit');
      const vb = () => new URLSearchParams({ groep: el('vb-groep').value, bron: el('vb-bron').value });
      const th = (dry) => new URLSearchParams({ groep: el('th-groep').value, emails: el('th-emails').value, verleng_dagen: el('th-dagen').value || '21', dry_run: dry });
      if (a === 'vb-echt' && !confirm(`Groep ${el('vb-groep').value}: de update-mail nu echt versturen naar iedereen in deze groep?`)) return;
      if (a === 'th-echt' && !confirm(`Groep ${el('th-groep').value}: proef verlengen en de mail nu echt versturen?`)) return;
      uit.innerHTML = leeg('Bezig…'); b.disabled = true;
      try {
        if (a === 'groepen') {
          const d = await mailVraag('/api/mail-verbinding/admin/segmenten');
          uit.innerHTML = balken([['In proef', d.trial], ['Niet actief', d.inactive], ['Klant', d.customer]].map(([n, g]) => [n, g ? g.aantal : 0]));
        } else if (a === 'concept') {
          const d = await mailVraag('/api/mail-verbinding/admin/weekupdate');
          uit.innerHTML = !d.blokjes || d.status === 'leeg' ? leeg('Nog geen conceptupdate klaargezet.') : `<p class="muted">Week van ${veilig(d.week_van || '?')}, ${veilig(d.status)}</p>`
            + ((d.ontbrekende_screenshots || []).length ? `<p class="neer">Versturen is geblokkeerd, schermafbeelding ontbreekt voor: ${d.ontbrekende_screenshots.map(veilig).join(', ')}</p>` : '')
            + d.blokjes.map((x) => `<p><b>${veilig(x.titel_en)}</b><br>${veilig(x.tekst_en)}<br><span class="muted">${veilig(x.titel_nl)}. ${veilig(x.tekst_nl)}</span></p>`).join('');
        } else if (a === 'test') {
          const q = vb(); q.set('naar', el('vb-testadres').value.trim());
          const d = await mailVraag('/api/mail-verbinding/admin/test?' + q, true);
          uit.innerHTML = leeg('Testmail onderweg naar ' + d.sent_to);
        } else if (a === 'vb-proef' || a === 'vb-echt') {
          const q = vb(); q.set('dry_run', a === 'vb-proef');
          const d = await mailVraag('/api/mail-verbinding/admin/verstuur?' + q, true);
          uit.innerHTML = d.dry_run ? `<p>${d.aantal_in_groep} in de groep, ${d.overgeslagen_recent_gemaild} overgeslagen (al binnen 3 dagen gemaild), <b>${d.zou_versturen_aan}</b> krijgen hem nu.</p><p class="muted">${(d.voorbeeld || []).map(veilig).join(', ')}</p>`
            : `<p>Verstuurd naar ${d.verstuurd}.</p>` + ((d.mislukt || []).length ? `<p class="neer">Mislukt: ${d.mislukt.map((m) => veilig(m.email)).join(', ')}</p>` : '');
        } else if (a === 'kandidaten') {
          const d = await mailVraag('/api/billing/admin/terughaal/kandidaten'), g = d.groepen || {};
          uit.innerHTML = `<p class="muted">${d.aantal} slapende klanten. Vet = sieraden of antiek zilver. A/B/C is een gok, corrigeer met de hand.</p>` + [['A: geprobeerd, niets geplaatst', g.A], ['B: opdrachten grotendeels mislukt', g.B], ['C: nooit begonnen', g.C], ['Rest: jij beslist', g.rest]]
            .map(([titel, r]) => `<h3>${titel} (${(r || []).length})</h3>` + ((r || []).length ? tabelHtml(['E-mail', 'Opdr.', 'Mislukt', 'Geplaatst'], r.map((x) => [`<span style="${x.sieraden ? 'font-weight:700' : ''}" title="${veilig((x.categorien || []).join(', '))}">${veilig(x.email)}</span>`, x.opdrachten, x.mislukt, x.geplaatst])) : leeg('Geen.'))).join('');
        } else {
          const d = await mailVraag('/api/billing/admin/terughaal/verstuur?' + th(a === 'th-proef'), true);
          const vl = d.proef_verlengd || {}, aan = (d.ontvangers || []).map(veilig).join(', ');
          uit.innerHTML = d.dry_run ? `<p>${d.aantal} ontvangers, proef +${d.verleng_dagen} dagen.</p><b>${veilig(d.voorbeeld.onderwerp)}</b><pre>${veilig(d.voorbeeld.tekst)}</pre><p class="muted">Aan: ${aan}</p>`
            : `<p>Verstuurd naar ${d.verstuurd} via Resend. Proef verlengd tot ${veilig((vl.verlengd_tot || '').slice(0, 10))} voor ${(vl.gelukt || []).length}. ${(vl.niet_gevonden || []).length ? 'Niet gevonden: ' + vl.niet_gevonden.map(veilig).join(', ') : ''}</p><p class="muted">Aan: ${aan}</p>` + ((d.mislukt || []).length ? `<p class="neer">Mislukt: ${d.mislukt.map((m) => veilig(m.email)).join(', ')}</p>` : '');
        }
      } catch (err) { uit.innerHTML = `<p class="neer">${veilig(err.message)}</p>`; }
      b.disabled = false;
    };
  },
};

// Verstuuracties: de foutuitleg van de server tonen, en bij een verlopen sessie niet blind opnieuw posten.
async function mailVraag(pad, post) {
  if (post && (await vernieuw()) === 'uit') { toonInlog(); throw new Error('niet ingelogd'); }
  const r = await fetch(API + pad, { method: post ? 'POST' : 'GET', headers: { Authorization: 'Bearer ' + TOKEN } });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.detail || 'server ' + r.status);
  return d;
}

async function open_(s) {
  if (!s.open || geladen.has(s.id)) return;
  geladen.add(s.id);
  const doel = s.querySelector('.in');
  doel.innerHTML = leeg(['mail', 'klanten'].includes(s.id) ? 'Laden, de eerste keer ongeveer een minuut…' : 'Laden…');
  try { await SECTIES[s.id](doel); }
  catch (e) { geladen.delete(s.id); doel.innerHTML = leeg('Niet geladen: ' + e.message + '. Klap dicht en weer open om het opnieuw te proberen.'); }
}
function start() {
  el('inlog').style.display = 'none'; el('scherm').hidden = false;
  const h = location.hash.slice(1), doel = el(SECTIES[h] ? h : OUD[h] || 'tests');
  document.querySelectorAll('details.sectie').forEach((s) => s.addEventListener('toggle', () => open_(s)));
  doel.open = true; open_(doel);
  if (h) doel.scrollIntoView();
}
if (TOKEN) start(); else toonInlog();
