// Gesprekken: wat de sociale rondes doen en leren. Gebruikt door /beheer (kort) en /beheer/details#gesprekken (alles).
// De gegevens komen van scripts/social_naar_beheer.py en bevatten nooit namen van mensen.
const GS_KANAAL = { facebook: ['Facebook', 'var(--gs-fb)'], youtube: ['YouTube', 'var(--gs-yt)'], instagram: ['Instagram', 'var(--gs-ig)'], indiehackers: ['Indie Hackers', 'var(--gs-ih)'], reddit: ['Reddit'], bluesky: ['Bluesky'], appstore: ['App Store'], x: ['X'] };
const GS_SOORT = { klacht: 'antwoord op een klacht', reactie: 'gewone reactie', antwoord: 'gesprek voortgezet', post: 'eigen post' };
const GS_KAN = { ja: ['lossen wij op', 'goed'], deels: ['lossen wij deels op', 'let'], nee: ['wij ook nog niet', 'slecht'] };
let GS = null, GS_FILTER = 'klacht', GS_ALLES = false;
const gsNaam = (p) => (GS_KANAAL[p] || [p])[0], gsKleur = (p) => (GS_KANAAL[p] || [])[1] || 'var(--muted)';
const gsIso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const gsTerug = (n) => { const d = new Date(); d.setDate(d.getDate() - n); return gsIso(d); };
const gsDag = (iso) => iso === gsTerug(0) ? 'vandaag' : iso === gsTerug(1) ? 'gisteren' : new Date(iso + 'T12:00').toLocaleDateString('nl-NL', { day: 'numeric', month: 'short' });
const gsAantal = (n, een, meer) => `${nl(n)} ${n === 1 ? een : meer}`;
const gsAanmeldingen = (d) => d.aanmeldingen ? Object.values(d.aanmeldingen).reduce((s, n) => s + n, 0) : null;

function gsUitkomst(b) {
  const [t, k] = b.wacht ? ['wacht op de beheerder', 'let'] : b.zichtbaar === false ? ['niet zichtbaar', 'slecht'] : b.antwoorden ? [gsAantal(b.antwoorden, 'antwoord', 'antwoorden'), 'goed']
    : b.likes ? [gsAantal(b.likes, 'like', 'likes'), 'goed'] : [b.gemeten ? 'geen reactie' : 'nog niet gemeten', ''];
  return `<span class="chip ${k}">${t}</span>`;
}
const gsBericht = (b) => `<div class="gs-bericht"><div class="gs-wie"><b><i style="background:${gsKleur(b.platform)}"></i>${veilig(gsNaam(b.platform))}</b><span>${veilig([b.waar, GS_SOORT[b.soort]].filter(Boolean).join(' · '))}</span><time>${gsDag(b.datum)} ${veilig(b.tijd)}</time></div>
  <p>${veilig(b.tekst)}</p>${gsUitkomst(b)}${/^https:\/\//.test(b.url) ? ` <a href="${veilig(b.url)}" target="_blank" rel="noopener">bekijk</a>` : ''}</div>`;

function gsKlachten(d, hoeveel) {
  const max = Math.max(1, ...d.klachten.map((k) => k.aantal));
  return d.klachten.slice(0, hoeveel).map((k) => `<details class="gs-klacht"><summary><span>${veilig(k.onderwerp)}${GS_KAN[k.kan] ? ` <em class="chip ${GS_KAN[k.kan][1]}">${GS_KAN[k.kan][0]}</em>` : ''}</span>
    <span class="spoor"><i style="width:${k.aantal / max * 100}%"></i></span><b>${k.aantal}</b></summary>
    <div class="gs-vb">${k.wij ? `<p><b>${veilig(k.wij)}.</b></p>` : ''}${k.voorbeelden.map((v) => `<p>${veilig(v.wat)} <span class="muted">${veilig(v.over)} · ${veilig(gsNaam(v.waar))} · ${gsDag(v.datum)}</span></p>`).join('')}</div></details>`).join('') || '<div class="leeg">Nog geen klachten genoteerd.</div>';
}

// Stilstand moet opvallen: een scherm dat oude berichten toont lijkt anders gewoon te werken.
function gsStand(d) {
  const uur = (Date.now() - new Date(d.bijgewerkt)) / 36e5, vandaag = d.berichten.filter((b) => b.datum === gsTerug(0)).length;
  return uur > 30 ? `<span class="chip slecht">staat stil sinds ${Math.round(uur / 24)} d</span>` : `<small>${vandaag ? gsAantal(vandaag, 'bericht', 'berichten') + ' vandaag' : 'vandaag nog niets'}</small>`;
}

async function toonGesprekkenKort() {
  try {
    const d = await vraag('/api/beheer/gesprekken');
    if (d.leeg) throw new Error('nog niets doorgegeven');
    el('gs-klachten').innerHTML = gsKlachten(d, 8);
    el('gs-stand').innerHTML = gsStand(d);
    // Antwoorden op klachten eerst: daar zit de kans op een klant.
    const recent = d.berichten.filter((b) => b.datum >= gsTerug(6));
    el('gs-recent').innerHTML = [...recent.filter((b) => b.soort === 'klacht'), ...recent.filter((b) => b.soort !== 'klacht')].slice(0, 3).map(gsBericht).join('') || '<div class="leeg">Deze week nog niets geplaatst.</div>';
  } catch (e) { el('gs-klachten').innerHTML = el('gs-recent').innerHTML = `<div class="leeg">Niet geladen: ${veilig(e.message)}</div>`; }
}

function gsLijst() {
  const alle = GS.berichten, past = (f) => (b) => f === 'alles' || b.soort === f || b.platform === f;
  const keuzes = [['klacht', 'Op klachten'], ['alles', 'Alles'], ...[...new Set(alle.map((b) => b.platform))].map((p) => [p, gsNaam(p)])];
  el('gs-filters').innerHTML = keuzes.map(([k, n]) => `<button type="button" class="pil ${k === GS_FILTER ? 'aan' : ''}" aria-pressed="${k === GS_FILTER}" data-gs="${veilig(k)}">${veilig(n)} ${alle.filter(past(k)).length}</button>`).join('');
  const rijen = alle.filter(past(GS_FILTER));
  el('gs-lijst').innerHTML = rijen.slice(0, GS_ALLES ? undefined : 8).map(gsBericht).join('') + (!GS_ALLES && rijen.length > 8 ? `<p><button type="button" class="pil" data-meer="1">Toon alle ${rijen.length}</button></p>` : '');
}

function gsLes(l) {
  const t = { lengte: { kort: 'korte berichten, tot 20 woorden', middel: 'berichten van 21 tot 40 woorden', lang: 'berichten boven 40 woorden' }[l.waarde.split(' ')[0]],
    'eindigt op vraag': l.waarde === 'ja' ? 'eindigen met een vraag' : 'zonder vraag eindigen', 'opent met korte reactie': l.waarde === 'ja' ? 'openen met een uitroep' : 'meteen ter zake komen',
    'post leeftijd': 'reageren op een post van ' + l.waarde + ' oud', facebookgroep: 'de groep ' + l.waarde, cat: { V: 'over verkopen praten', S: 'over ondernemen praten', B: 'over software bouwen praten', antwoord: 'een gesprek voortzetten' }[l.waarde] }[l.kenmerk];
  return `<div class="tegel"><span class="chip ${l.goed ? 'goed' : 'slecht'}">${l.goed ? 'werkt beter' : 'werkt minder'}</span><div class="les">${veilig(t || l.kenmerk + ': ' + l.waarde)}</div><div class="muted">${l.n} metingen, een richting</div></div>`;
}

async function gesprekkenDetails(doel) {
  const d = GS = await vraag('/api/beheer/gesprekken');
  if (d.leeg) { doel.innerHTML = '<div class="leeg">Nog niets doorgegeven.</div>'; return; }
  const klacht = d.berichten.filter((b) => b.soort === 'klacht'), terug = Math.max(klacht.filter((b) => b.antwoorden).length, d.antwoord_gekregen || 0);
  const pad = [[d.klachten.reduce((s, k) => s + k.aantal, 0), 'klachten gezien'], [klacht.length, 'mensen benaderd'], [terug, 'schreven terug'], [gsAanmeldingen(d), 'aanmeldingen via social, sinds 22 dec']];
  const dagen = Array.from({ length: 14 }, (_, i) => gsTerug(13 - i)), per = dagen.map((dag) => d.berichten.filter((b) => b.datum === dag));
  const max = Math.max(1, ...per.map((r) => r.length)), soorten = Object.keys(GS_KANAAL).filter((p) => per.some((r) => r.some((b) => b.platform === p)));
  doel.innerHTML = `<div class="gs-pad">${pad.map(([n, t]) => `<div><b>${nl(n)}</b>${t}</div>`).join('')}</div>
    <p class="muted">${d.klaar_om_te_plaatsen ? gsAantal(d.klaar_om_te_plaatsen, 'antwoord staat', 'antwoorden staan') + ' klaar voor de volgende ronde. ' : ''}${gsStand(d)}</p>
    <h3>Waar mensen over klagen</h3>${gsKlachten(d)}
    <h3>Geplaatst, laatste 14 dagen</h3>
    <div class="gs-dagen">${per.map((r, i) => `<div title="${gsDag(dagen[i])}: ${r.length}"><em>${r.length || ''}</em>${soorten.map((p) => { const n = r.filter((b) => b.platform === p).length; return n ? `<i style="height:${n / max * 80}px;background:${gsKleur(p)}"></i>` : ''; }).join('')}<small>${Number(dagen[i].slice(8))}</small></div>`).join('')}</div>
    <div class="gs-legenda">${soorten.map((p) => `<span><i style="background:${gsKleur(p)}"></i>${gsNaam(p)}</span>`).join('')}</div>
    <h3>Alle berichten</h3><div class="filters" id="gs-filters"></div><div id="gs-lijst"></div>
    <h3>Wat ik ervan leer</h3><div class="radar">${d.lessen.map(gsLes).join('') || '<div class="leeg">Nog te weinig metingen.</div>'}</div>`;
  gsLijst();
  el('gs-filters').onclick = (e) => { const b = e.target.closest('[data-gs]'); if (b) { GS_FILTER = b.dataset.gs; GS_ALLES = false; gsLijst(); } };
  el('gs-lijst').onclick = (e) => { if (e.target.closest('[data-meer]')) { GS_ALLES = true; gsLijst(); } };
}
