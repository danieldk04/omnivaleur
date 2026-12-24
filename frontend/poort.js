/*
 * De startpoort (Daniel, 30-10-2026).
 *
 * WAAROM. Een nieuwe klant zei dat het "niet werkt", terwijl hij de extensie niet
 * had, niet op Marktplaats was ingelogd of nog niets had ingelezen. Het
 * afvinklijstje op het dashboard (onboarding.js) is een advies: je kunt het
 * wegklikken, en het installatievenster had een "Not now"-knop. Dit bestand maakt er
 * een poort van. Zolang de voorbereiding niet klaar is, kom je niet in het
 * dashboard, en wijst een pijl naar de volgende handeling.
 *
 * Vier fasen, puur uit feiten (nooit uit een klik, behalve de keuze van kanalen):
 *   extensie  Chrome-extensie aanwezig en ingelogd   dicht: alles behalve Help en Account
 *   kanalen   gekozen waar hij verkoopt, en daar niet bewezen uitgelogd  dicht: idem
 *   items     minstens één item (importeren of nieuw)   alleen Import, Items, Platforms open
 *   plaatsen  eerste plaatsing: alleen een pijl, niets dicht
 *
 * Wie al bewezen werkt (een gelukte plaatsing, een eBay/Shopify/Woo-koppeling) komt
 * er nooit in. Weten we de feiten niet (server geeft geen antwoord), dan blijft de
 * poort open: een storing van ons mag een klant nooit buitensluiten.
 *
 * Gebruikt OB.feiten (onboarding.js) en de globalen showView, extState, showToast.
 */
(function () {
  "use strict";

  const P = {};
  window.OBPoort = P;

  const KANALEN_SLEUTEL = "ob-poort-kanalen";
  const OK_SLEUTEL = "ob-poort-kanalen-ok";
  const KANALEN = [
    ["marktplaats", "Marktplaats", "https://www.marktplaats.nl"],
    ["2dehands", "2dehands", "https://www.2dehands.be"],
    ["vinted", "Vinted", "https://www.vinted.nl"],
    ["facebook", "Facebook", "https://www.facebook.com/marketplace"],
  ];
  const STORE_URL = "https://chrome.google.com/webstore/detail/gfaogapbhaacfbpdppdcmnkjndlphleh";
  const STAP_NAMEN = ["Chrome extension", "Your marketplaces", "Your items", "First advert"];
  const OPEN = { extensie: ["help", "prijs"], kanalen: ["help", "prijs"], items: ["import", "items", "help", "prijs", "platforms"] };

  const opslag = {
    lees(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    zet(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* privé venster */ } },
  };
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const g = (naam) => { try { return window[naam] !== undefined ? window[naam] : (0, eval)(naam); } catch (e) { return undefined; } };

  // ── Wat moet er nog? Puur uit feiten, los te testen ─────────────────────────
  /**
   * f = { bekend, server:{extensie,kanaal,gepubliceerd,items}, extStatus, items,
   *       gekoppeld[], nietIngelogd[], gekozen[], kanalenOk, telefoon, andereBrowser }
   */
  P.fase = function (f) {
    f = f || {};
    const s = f.server || {};
    if (!f.bekend) return { fase: "vrij" };
    if (s.gepubliceerd) return { fase: "vrij" };
    // Een gelukte opdracht op een kanaal bewijst extensie en login: niets blijft dicht.
    // Is er voorraad maar nog nooit geplaatst, dan wijst de pijl nog wel naar Publish.
    if (s.kanaal) return (s.items || f.items > 0) ? { nr: 4, fase: "plaatsen" } : { fase: "vrij" };
    if ((f.gekoppeld || []).some((p) => ["ebay", "shopify", "woocommerce"].includes(p))) return { fase: "vrij" };
    if (!(s.extensie || f.extStatus === "ready")) {
      let sub = "zoeken";
      if (f.telefoon) sub = "telefoon";
      else if (f.andereBrowser) sub = "andere";
      else if (f.extStatus === "signed-out") sub = "inloggen";
      else if (f.extStatus === "missing") sub = "installeren";
      return { nr: 1, fase: "extensie", sub };
    }
    const gekozen = f.gekozen || [];
    const ontbreekt = (f.nietIngelogd || []).filter((p) => gekozen.includes(p));
    if (!gekozen.length || ontbreekt.length || !f.kanalenOk) {
      return { nr: 2, fase: "kanalen", sub: !gekozen.length ? "kiezen" : ontbreekt.length ? "inloggen" : "bevestigen", ontbreekt };
    }
    if (!(s.items || f.items > 0)) return { nr: 3, fase: "items" };
    return { nr: 4, fase: "plaatsen" };
  };

  P.toegestaan = function (fase, view) {
    const lijst = OPEN[fase];
    return !lijst || lijst.includes(view);
  };
  // Waar je terechtkomt als je ergens heen wilt waar je nog niet mag.
  P.terugval = (fase) => (fase === "items" ? "import" : "dashboard");

  // ── Toestand ────────────────────────────────────────────────────────────────
  let huidig = { fase: "vrij" };
  let laatsteFeiten = null, laatsteServer = 0, bezig = false, sindsKanalen = 0;

  P.actief = () => huidig.fase !== "vrij" && huidig.fase !== "plaatsen";
  P.guard = function (view) {
    if (P.toegestaan(huidig.fase, view)) return view;
    const f = P.terugval(huidig.fase);
    if (view === f) return f;
    try { const t = g("showToast"); if (typeof t === "function") t("Finish the setup first: this screen opens right after."); } catch (e) { /* geen toast */ }
    return f;
  };
  // Een selector op id, opgebouwd uit stukjes zodat de vertaallaag er geen tekst in ziet.
  const ID = (id, rest) => "#" + id + " " + rest;
  const actieveView = () => {
    const el = document.querySelector(".view.active");
    return el ? el.id.replace(/^view-/, "") : "";
  };

  // ── Stijl ───────────────────────────────────────────────────────────────────
  const CSS = `
    #ob-poort{position:fixed;top:0;right:0;bottom:0;left:232px;z-index:90;background:var(--bg,#eaf1f6);overflow:auto;display:none;padding:32px 28px 60px}
    @media(max-width:768px){#ob-poort{left:0;padding:20px 16px 60px}}
    .pt-wrap{max-width:980px;margin:0 auto}
    .pt-kop{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:6px}
    .pt-kop h1{font-size:22px;font-weight:800;letter-spacing:-.3px;margin:0}
    .pt-belofte{font-size:14px;color:var(--muted,#485363);margin:0 0 20px}
    .pt-lijn{display:flex;gap:8px;margin-bottom:22px;flex-wrap:wrap}
    .pt-pas{display:flex;align-items:center;gap:8px;padding:8px 14px;border-radius:6px;background:#fff;border:1.5px solid var(--border,#d0d8e1);font-size:13px;font-weight:650;color:#485363}
    .pt-pas b{width:22px;height:22px;border-radius:50%;background:#d0d8e1;color:#485363;display:flex;align-items:center;justify-content:center;font-size:12px}
    .pt-pas.nu{border-color:#0649c7;color:#0a1936;box-shadow:0 0 0 4px rgba(6,73,199,.12)}
    .pt-pas.nu b{background:#0649c7;color:#fff}
    @keyframes pt-glij{from{margin-left:0}to{margin-left:40%}}
    .pt-pas.klaar{color:#005f3a;border-color:#d8f7e6;background:#d8f7e6}
    .pt-pas.klaar b{background:#005f3a;color:#fff}
    .pt-kaart{background:#fff;border:1px solid var(--border,#d0d8e1);border-radius:8px;padding:28px;display:grid;grid-template-columns:1.1fr 1fr;gap:28px;box-shadow:0 10px 40px rgba(10,25,54,.07)}
    @media(max-width:860px){.pt-kaart{grid-template-columns:1fr;padding:20px}}
    .pt-kaart h2{font-size:21px;font-weight:800;letter-spacing:-.3px;margin:0 0 10px}
    .pt-kaart p{font-size:14px;line-height:1.65;color:#485363;margin:0 0 16px}
    .pt-groot{display:inline-block;padding:14px 26px;background:#0649c7;color:#fff!important;border-radius:6px;font-size:15px;font-weight:750;text-decoration:none;border:0;cursor:pointer;box-shadow:0 4px 16px rgba(6,73,199,.3)}
    .pt-groot[disabled]{opacity:.45;cursor:not-allowed;box-shadow:none}
    .pt-licht{display:inline-block;padding:11px 18px;background:#fff;border:1.5px solid var(--border,#d0d8e1);border-radius:6px;font-size:13px;font-weight:650;color:#15284b;text-decoration:none;cursor:pointer}
    .pt-lijst{margin:0 0 18px;padding:0;list-style:none;display:flex;flex-direction:column;gap:9px}
    .pt-lijst li{display:flex;gap:11px;align-items:flex-start;font-size:13.5px;line-height:1.5;color:#15284b}
    .pt-lijst li i{flex:0 0 24px;height:24px;border-radius:50%;background:#dde8fd;color:#0649c7;font-style:normal;font-weight:800;font-size:12px;display:flex;align-items:center;justify-content:center}
    .pt-wacht{display:flex;align-items:center;gap:9px;font-size:13px;color:#485363;margin-top:16px}
    .pt-puls{width:10px;height:10px;border-radius:50%;background:#0649c7;animation:pt-puls 1.2s infinite}
    @keyframes pt-puls{0%{box-shadow:0 0 0 0 rgba(6,73,199,.5)}100%{box-shadow:0 0 0 12px rgba(6,73,199,0)}}
    .pt-beeld{background:#dde8fd;border-radius:8px;padding:18px;display:flex;align-items:center;justify-content:center;min-height:240px;position:relative;overflow:hidden}
    .pt-chrome{width:100%;max-width:380px;background:#fff;border-radius:8px;box-shadow:0 8px 28px rgba(10,25,54,.14);overflow:hidden;position:relative}
    .pt-balk{display:flex;align-items:center;gap:6px;padding:9px 10px;background:#d0d8e1}
    .pt-balk i{width:9px;height:9px;border-radius:50%;background:#485363}
    .pt-url{flex:1;background:#fff;border-radius:6px;font-size:10px;color:#485363;padding:4px 10px;margin:0 6px}
    .pt-puzzel{width:24px;height:24px;border-radius:6px;background:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;outline:3px solid #0649c7;animation:pt-glow 1.4s infinite}
    @keyframes pt-glow{0%,100%{outline-color:rgba(6,73,199,.9)}50%{outline-color:rgba(6,73,199,.2)}}
    .pt-pagina{padding:18px 14px;font-size:11px;color:#485363;line-height:1.7}
    .pt-pijl-mock{position:absolute;top:44px;right:8px;display:flex;flex-direction:column;align-items:flex-end;animation:pt-op 1s ease-in-out infinite;color:#0649c7;font-size:11px;font-weight:750}
    @keyframes pt-op{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
    .pt-pijl-mock span{background:#0649c7;color:#fff;border-radius:8px;padding:5px 9px;margin-top:2px;white-space:nowrap}
    .pt-chips{display:flex;gap:9px;flex-wrap:wrap;margin-bottom:16px}
    .pt-chip{display:flex;align-items:center;gap:8px;padding:11px 16px;border-radius:8px;border:2px solid var(--border,#d0d8e1);background:#fff;font-size:14px;font-weight:650;cursor:pointer;color:#15284b}
    .pt-chip.aan{border-color:#0649c7;background:#dde8fd;color:#0a1936}
    .pt-rij{display:flex;align-items:center;gap:10px;padding:11px 12px;border-radius:8px;border:1px solid var(--border,#d0d8e1);background:#fff;margin-bottom:9px;font-size:13.5px;flex-wrap:wrap}
    .pt-rij.slecht{border-color:#ffe7e3;background:#ffe7e3}
    .pt-rij b{flex:1;min-width:110px}
    .pt-stat{font-size:12px;font-weight:700;padding:3px 10px;border-radius:6px;background:#eaf1f6;color:#485363}
    .pt-stat.slecht{background:#ffe7e3;color:#a51f1b}
    .pt-stat.goed{background:#d8f7e6;color:#005f3a}
    .pt-hier{color:#a51f1b;font-weight:800;display:inline-block;animation:pt-zij .9s ease-in-out infinite}
    @keyframes pt-zij{0%,100%{transform:translateX(0)}50%{transform:translateX(-7px)}}
    .pt-voet{margin-top:18px;font-size:12.5px;color:#485363;text-align:center}
    .pt-voet a{color:#0649c7;font-weight:650;cursor:pointer;text-decoration:none}
    #ob-coach{position:fixed;bottom:18px;left:calc(232px + 18px);right:18px;max-width:600px;z-index:80;background:#fff;border:2px solid #0649c7;border-radius:8px;padding:14px 18px;box-shadow:0 14px 40px rgba(10,25,54,.22);display:none}
    @media(max-width:768px){#ob-coach{left:12px;right:12px}}
    #ob-coach .pt-cs{font-size:11px;font-weight:800;color:#0649c7;margin-bottom:3px}
    #ob-coach b.pt-ct{display:block;font-size:15px;margin-bottom:3px}
    #ob-coach p{margin:0;font-size:13px;line-height:1.55;color:#485363}
    #ob-coach .pt-cb{margin-top:10px}
    #ob-pijl{position:fixed;z-index:85;display:none;pointer-events:none;align-items:center;gap:6px;color:#fff;font-weight:750;font-size:13px}
    #ob-pijl span{background:#0649c7;border-radius:8px;padding:7px 12px;box-shadow:0 6px 20px rgba(6,73,199,.4);white-space:nowrap}
    #ob-pijl svg{color:#0649c7;filter:drop-shadow(0 3px 5px rgba(6,73,199,.35))}
    #ob-pijl.zij{animation:pt-zij2 .9s ease-in-out infinite}
    #ob-pijl.links{animation:pt-zij3 .9s ease-in-out infinite}
    @keyframes pt-zij3{0%,100%{transform:translateX(0)}50%{transform:translateX(9px)}}
    #ob-pijl.onder{flex-direction:column;animation:pt-op 1s ease-in-out infinite}
    @keyframes pt-zij2{0%,100%{transform:translateX(0)}50%{transform:translateX(-9px)}}
    .pt-wijs{outline:3px solid #0649c7!important;outline-offset:3px;border-radius:8px;animation:pt-glow 1.4s infinite}
    .nav-item.pt-slot{opacity:.45}
    .nav-item.pt-slot::after{content:"\\1F512";margin-left:auto;font-size:11px}
  `;
  function stijl() {
    if (document.getElementById("pt-stijl")) return;
    const s = document.createElement("style");
    s.id = "pt-stijl"; s.textContent = CSS;
    document.head.appendChild(s);
  }

  // ── Het scherm ──────────────────────────────────────────────────────────────
  function beeldChrome(label) {
    return `<div class="pt-beeld"><div class="pt-chrome">
        <div class="pt-balk"><i></i><i></i><i></i><span class="pt-url">omnivaleur.com/app</span><span class="pt-puzzel"></span></div>
        <div class="pt-pagina">Omnivaleur<br>Your items, on every marketplace.<br>One click to publish.</div>
        <div class="pt-pijl-mock"><svg width="26" height="30" viewBox="0 0 24 28" fill="currentColor"><path d="M12 0l11 14h-7v14H8V14H1z"/></svg><span>${label}</span></div>
      </div></div>`;
  }
  const naam = (p) => (KANALEN.find((k) => k[0] === p) || [p, p])[1];
  const logo = (p) => { try { const f = g("platIcon"); return typeof f === "function" ? f(p, 18) : ""; } catch (e) { return ""; } };

  function inhoudExtensie(r) {
    const link = "https://omnivaleur.com/app";
    if (r.sub === "telefoon" || r.sub === "andere") {
      const tel = r.sub === "telefoon";
      return `<div>
          <h2>${tel ? "Continue on your computer" : "Open this page in Chrome"}</h2>
          <p>${tel
            ? "Omnivaleur places your adverts through the Chrome browser on a computer, in your own marketplace accounts. A phone can't do that, so the setup happens there. You can use your phone for everything else afterwards."
            : "Omnivaleur needs Google Chrome on a computer to place your adverts. Safari and Firefox can't run the extension."}</p>
          <ul class="pt-lijst"><li><i>1</i><span>Open <b>omnivaleur.com/app</b> in Chrome on your computer.</span></li><li><i>2</i><span>Sign in with the same account. This page continues from there.</span></li></ul>
          <div style="display:flex;gap:10px;flex-wrap:wrap">
            ${tel ? `<button class="pt-groot" id="pt-link-knop" onclick="OBPoort.mailLink()">Email me the link</button>` : ""}
            <button class="pt-licht" onclick="OBPoort.kopieer()">Copy link</button>
          </div>${tel ? herinnerHtml() : ""}</div>${beeldChrome("Chrome on your computer")}`;
    }
    const inloggen = r.sub === "inloggen";
    return `<div>
        <h2>${inloggen ? "Sign in to the extension" : "Install the Chrome extension"}</h2>
        <p>${inloggen
          ? "The extension is installed, but it isn't signed in yet. Nothing can be published until it is."
          : "Omnivaleur places your adverts through a small Chrome extension, in your own browser, as you. Without it nothing can be published."}</p>
        <ul class="pt-lijst">
          ${inloggen
            ? `<li><i>1</i><span>Click the <b>puzzle piece</b> at the top right of Chrome (see the arrow).</span></li>
               <li><i>2</i><span>Click <b>Omnivaleur</b>, then <b>Sign in</b>. Can't see it? Pin it with the pin icon.</span></li>`
            : `<li><i>1</i><span>Press <b>Add to Chrome</b> and confirm <b>Add extension</b>.</span></li>
               <li><i>2</i><span>Come back to this tab. It continues by itself.</span></li>`}
        </ul>
        ${inloggen ? "" : `<a class="pt-groot" href="${STORE_URL}" target="_blank" rel="noopener">Add to Chrome</a>`}
        <div class="pt-wacht"><span class="pt-puls"></span>${r.sub === "zoeken" ? "Looking for the extension in this browser…" : "Waiting for the extension. This page continues by itself."}</div>
      </div>${beeldChrome(inloggen ? "Click here, then Sign in" : "It appears here")}`;
  }

  function inhoudKanalen(r, f) {
    const gekozen = f.gekozen || [];
    const kanalen = f.kanalen || {};
    const chips = KANALEN.map(([p, n]) => `<button class="pt-chip ${gekozen.includes(p) ? "aan" : ""}" onclick="OBPoort.kies('${p}')">${logo(p)} ${n}${gekozen.includes(p) ? " ✓" : ""}</button>`).join("");
    const rijen = gekozen.map((p) => {
      const uit = r.ontbreekt && r.ontbreekt.includes(p);
      const gemeten = kanalen[p] && kanalen[p].ingelogd !== undefined;
      const url = (KANALEN.find((k) => k[0] === p) || [])[2];
      return `<div class="pt-rij ${uit ? "slecht" : ""}">${logo(p)}<b>${naam(p)}</b>
          <span class="pt-stat ${uit ? "slecht" : gemeten ? "goed" : ""}">${uit ? "Not signed in" : gemeten ? "No problem found" : "Checking…"}</span>
          ${uit ? '<span class="pt-hier">←</span>' : ""}
          <a class="${uit ? "pt-groot" : "pt-licht"}" href="${url}" target="_blank" rel="noopener" style="${uit ? "padding:9px 18px;font-size:13px" : ""}">${uit ? "Sign in here" : "Open"} <span translate="no">${naam(p)}</span></a>
        </div>`;
    }).join("");
    const geblokkeerd = !gekozen.length || (r.ontbreekt || []).length;
    return `<div style="grid-column:1/-1">
        <h2>Which marketplaces do you sell on?</h2>
        <p>Omnivaleur publishes <b>as you</b>, so you need to be signed in to each marketplace in <b>this same Chrome</b>. Marktplaats and 2dehands are separate sites with separate logins. Tick yours, open each one, sign in, and come back: the status updates by itself.</p>
        <div class="pt-chips">${chips}</div>
        ${rijen}
        ${gekozen.includes("facebook") ? `<p style="background:#fbe9c6;color:#7b4800;border-radius:8px;padding:10px 12px;font-size:13px;line-height:1.5;margin:8px 0 0"><b>Facebook Marketplace is in beta.</b> We can't promise it works first time: Facebook decides, not us, so you will probably need to take a few steps yourself when you publish there.</p>` : ""}
        ${(r.ontbreekt || []).length ? `<p style="color:#a51f1b;font-weight:650;margin-top:6px"><span>You are not signed in to ${r.ontbreekt.map(naam).join(" and ")} in this browser.</span> <span>Sign in there, then come back.</span></p>` : ""}
        <button class="pt-groot" ${geblokkeerd ? "disabled" : ""} onclick="OBPoort.bevestig()">${gekozen.length ? "I am signed in, continue" : "Tick at least one marketplace"}</button>
      </div>`;
  }

  // ── Hulp als je vastzit (Daniel, 16-11-2026) ────────────────────────────────
  // Na tien minuten in dezelfde stap komt er een knop: één druk en Daniel krijgt
  // een mail met wie het is en waar hij vastzit.
  const VAST_NA_MS = 10 * 60 * 1000;
  let faseSleutel = "", faseSinds = Date.now(), hulpGevraagd = false;
  function vastZit() { return Date.now() - faseSinds > VAST_NA_MS; }
  function hulpBlok() {
    if (!vastZit()) return "";
    return `<div class="pt-kaart" style="grid-template-columns:1fr;margin-top:16px;padding:18px 22px">
      ${hulpGevraagd ? "<p style='margin:0'><b>Thanks, we got your request.</b> You will get an email soon with the next step.</p>"
        : `<p style="margin:0 0 10px"><b>Stuck on this step?</b> Press the button and we help you get your first advert online.</p>
           <button class="pt-groot" style="padding:10px 20px;font-size:13px" onclick="OBPoort.hulpVragen()">Help me, please</button>`}
    </div>`;
  }
  P.hulpVragen = async function () {
    try {
      const api = g("API"), fetcher = g("apiFetch");
      const res = await fetcher(`${api}/api/account/hulp-vragen`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ fase: huidig.fase || "", sub: huidig.sub || "" }),
      });
      if (!res.ok) throw new Error("http " + res.status);
      hulpGevraagd = true;
    } catch (e) {
      const t = g("showToast"); if (typeof t === "function") t("Could not send your request. Email info@omnivaleur.com instead.");
    }
    P.tik();
  };
  // Wie zich op de telefoon aanmeldt zit zelden naast zijn computer (24-12-2026: 6 van
  // de 20 kregen de extensie, op een computer 78%). Daarom kiest hij zelf wanneer de
  // link komt. Na 19:00 is er geen "vanavond" meer.
  const HERINNER_SLEUTEL = "ob_herinner_computer";
  function herinnerHtml() {
    let op = 0; try { op = Date.parse(opslag.lees(HERINNER_SLEUTEL) || "") || 0; } catch (e) { op = 0; }
    if (op > Date.now()) {
      const vandaag = new Date(op).toDateString() === new Date().toDateString();
      return `<p style="margin:16px 0 0;font-weight:650" role="status">${vandaag
        ? "Done. You get the link tonight at 19:30." : "Done. You get the link tomorrow at 10:00."}</p>`;
    }
    return `<p style="margin:16px 0 8px">Not at your computer now? Pick when you want the link:</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap">
            ${new Date().getHours() < 19 ? `<button class="pt-licht" onclick="OBPoort.herinner(this,'vanavond')">Tonight at 19:30</button>` : ""}
            <button class="pt-licht" onclick="OBPoort.herinner(this,'morgen')">Tomorrow at 10:00</button>
          </div>`;
  }
  P.herinner = async function (knop, moment) {
    const toast = g("showToast");
    if (knop) knop.disabled = true;
    try {
      const res = await g("apiFetch")(`${g("API")}/api/account/herinner-computer`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ moment }) });
      if (!res.ok) throw new Error("http " + res.status);
      opslag.zet(HERINNER_SLEUTEL, (await res.json()).op);
      P.tik();
    } catch (e) {
      if (knop) knop.disabled = false;
      if (typeof toast === "function") toast("That did not work. Use Copy link instead.");
    }
  };

  P.mailLink = async function () {
    const knop = document.getElementById("pt-link-knop");
    const t = g("showToast");
    if (knop) { knop.disabled = true; knop.textContent = "Sending…"; }
    try {
      const api = g("API"), fetcher = g("apiFetch");
      const res = await fetcher(`${api}/api/account/link-naar-computer`, { method: "POST" });
      if (!res.ok) { let d = null; try { d = await res.json(); } catch (e) { /* geen json */ } throw new Error((d && d.detail) || "http " + res.status); }
      if (knop) knop.textContent = "Link sent, check your inbox";
      if (typeof t === "function") t("We emailed you the link. Open it in Chrome on your computer.");
    } catch (e) {
      if (knop) { knop.disabled = false; knop.textContent = "Email me the link"; }
      if (typeof t === "function") t(String(e.message || "Could not send the email. Use Copy link instead."));
    }
  };

  function overlayHtml(r, f) {
    // Voorsprong tonen (endowed progress): "Account created" staat er al afgevinkt, dus de klant
    // begint bij stap 2 van 5 in plaats van bij 1 van 4. Mensen maken liever af wat al half af is
    // (autowasstudie: 19% tegen 34%; tip van een lezer op Indie Hackers, 17-11-2026).
    const pas = `<div class="pt-pas klaar"><b>✓</b>Account created</div>` + STAP_NAMEN.map((t, i) => {
      const nr = i + 1;
      const klas = nr < r.nr ? "klaar" : nr === r.nr ? "nu" : "";
      return `<div class="pt-pas ${klas}"><b>${nr < r.nr ? "✓" : nr + 1}</b>${t}</div>`;
    }).join("");
    return `<div class="pt-wrap">
        <div class="pt-kop"><h1>Welcome to Omnivaleur</h1></div>
        <p class="pt-belofte">Four short steps and your first advert is on another marketplace. The dashboard opens as soon as the first two are done.</p>
        <div class="pt-lijn">${pas}</div>
        <div class="pt-kaart">${r.fase === "extensie" ? inhoudExtensie(r) : inhoudKanalen(r, f)}</div>
        ${hulpBlok()}
        <div class="pt-voet">Stuck? <a onclick="OBPoort.helpOpen()">Open Help</a> or <a href="mailto:info@omnivaleur.com">email us</a>. We reply within one business day.</div>
      </div>`;
  }

  // ── Pijl en coachkaart ──────────────────────────────────────────────────────
  let wijsDoel = null;
  function pijl(selector, tekst, anker) {
    if (verborgenStap && verborgenStap === faseSleutel) { wisPijl(); return; }
    let el = document.getElementById("ob-pijl");
    if (!el) { el = document.createElement("div"); el.id = "ob-pijl"; document.body.appendChild(el); }
    let doel = null;
    try { doel = selector ? document.querySelector(selector) : null; } catch (e) { doel = null; }
    // Staat het doel buiten beeld (op het dashboard zit de tabel onder de startkaart),
    // schuif er dan één keer naartoe, anders wijst de pijl naar niets.
    if (doel && wijsDoel !== doel) {
      const b = doel.getBoundingClientRect();
      if (b.width >= 4 && (b.top > innerHeight - 90 || b.bottom < 60)) doel.scrollIntoView({ block: "center" });
    }
    const r = doel ? doel.getBoundingClientRect() : null;
    if (!doel || r.width < 4 || r.height < 4 || r.bottom < 0 || r.top > innerHeight || r.right <= 0 || r.left >= innerWidth) {
      el.style.display = "none";
      if (wijsDoel) { wijsDoel.classList.remove("pt-wijs"); wijsDoel = null; }
      return;
    }
    if (wijsDoel !== doel) { if (wijsDoel) wijsDoel.classList.remove("pt-wijs"); doel.classList.add("pt-wijs"); wijsDoel = doel; }
    // De pijl hoort bij `anker` als dat er is (de rand van een rij vakjes), anders bij het doel zelf.
    let a = r;
    try { const ae = anker ? document.querySelector(anker) : null; if (ae) a = ae.getBoundingClientRect(); } catch (e) { a = r; }
    const zij = a.right + 250 < innerWidth;
    const links = !zij && a.left > 280;
    el.className = zij ? "zij" : links ? "links" : "onder";
    const naar = zij ? '<svg width="30" height="26" viewBox="0 0 28 24" fill="currentColor"><path d="M0 12L14 1v7h14v8H14v7z"/></svg>'
      : links ? '<svg width="30" height="26" viewBox="0 0 28 24" fill="currentColor"><path d="M28 12L14 1v7H0v8h14v7z"/></svg>'
      : '<svg width="26" height="30" viewBox="0 0 24 28" fill="currentColor"><path d="M12 0l11 14h-7v14H8V14H1z"/></svg>';
    el.innerHTML = links ? `<span>${esc(tekst)}</span>${naar}` : `${naar}<span>${esc(tekst)}</span>`;
    el.style.display = "flex";
    const w = el.offsetWidth, h = el.offsetHeight;
    el.style.left = Math.max(8, Math.min(innerWidth - w - 8, zij ? a.right + 8 : links ? a.left - w - 8 : a.left + a.width / 2 - w / 2)) + "px";
    el.style.top = Math.max(8, Math.min(innerHeight - h - 8, zij || links ? a.top + a.height / 2 - h / 2 : a.bottom + 8)) + "px";
  }
  function wisPijl() {
    const el = document.getElementById("ob-pijl");
    if (el) el.style.display = "none";
    if (wijsDoel) { wijsDoel.classList.remove("pt-wijs"); wijsDoel = null; }
  }
  // Het tipvenster staat onderin over de artikellijst: een klant met honderden artikelen kan de
  // onderste rijen dan niet zien (JSN Modelautos, 28-11-2026: "in het begin irritant"). Daarom een
  // knop om het te verbergen, voor de rest van deze stap. Een nieuwe stap toont zijn eigen tip weer.
  let verborgenStap = "";
  P.verbergTip = function () { verborgenStap = faseSleutel; coach(null); wisPijl(); };
  function coach(html) {
    if (html && verborgenStap && verborgenStap === faseSleutel) html = null;
    if (html && vastZit() && !hulpGevraagd) html += `<div class="pt-cb" style="margin-top:10px"><button class="btn btn-sm btn-outline" onclick="OBPoort.hulpVragen()">Stuck? Help me</button></div>`;
    else if (html && hulpGevraagd) html += `<p style="margin-top:8px"><b>Thanks, we got your request.</b></p>`;
    if (html) html += `<div class="pt-cb" style="margin-top:8px"><button class="btn btn-sm btn-outline" onclick="OBPoort.verbergTip()">Hide this tip</button></div>`;
    let el = document.getElementById("ob-coach");
    if (!html) { if (el) el.style.display = "none"; return; }
    if (!el) { el = document.createElement("div"); el.id = "ob-coach"; document.body.appendChild(el); }
    if (el._h !== html) { el._h = html; el.innerHTML = html; }
    el.style.display = "block";
  }

  // ── Quick win (Daniel, 16-11-2026) ───────────────────────────────────────────
  // Meting: van 22 aanmelders in 30 dagen kwam 45% nooit bij een artikel en duurde
  // het eerste artikel 30 tot 150 minuten. Daarom doet de poort twee dingen zelf:
  // zodra de extensie en de login kloppen begint het inlezen zonder klik, en zodra
  // er voorraad is staat er één artikel klaar met één knop "Place it now".
  const SCANBAAR = ["marktplaats", "2dehands", "vinted"];
  const AUTO_SLEUTEL = "ob-auto-import-om";
  const AUTO_HERHAAL_MS = 10 * 60 * 1000;
  let autoGestart = false;

  function autoImportKan() {
    const bezig = g("importAllesBezig");
    const fn = g("importeerAlleKanalen");
    return typeof fn === "function" && !bezig;
  }
  // Start het inlezen één keer per tien minuten zolang er nog geen artikel is.
  P.autoImport = function (f) {
    try {
      if (autoGestart || !autoImportKan()) return;
      const kanalen = (f.gekozen || []).filter((p) => SCANBAAR.includes(p));
      if (!kanalen.length) return;
      const laatst = Number(opslag.lees(AUTO_SLEUTEL) || 0);
      if (laatst && Date.now() - laatst < AUTO_HERHAAL_MS) return;
      autoGestart = true;
      opslag.zet(AUTO_SLEUTEL, String(Date.now()));
      opslag.zet("importKanalen", JSON.stringify(kanalen));
      const sv = g("showView"); if (typeof sv === "function" && actieveView() !== "import") sv("import");
      const run = g("importeerAlleKanalen");
      Promise.resolve(run()).catch(() => {}).then(() => { autoGestart = false; P.tik(); });
    } catch (e) { autoGestart = false; }
  };

  // Het beste eerste artikel: foto, prijs en omschrijving aanwezig en voor het
  // kanaal niets ontbrekend. Zo ziet de klant nooit meteen een foutmelding.
  P.besteArtikel = function (f) {
    const S = g("state"); const mf = g("missingFieldsForPlatform");
    if (!S || !Array.isArray(S.items) || typeof mf !== "function") return null;
    // Waar mag het heen? Elk kanaal waar de extensie bewezen is ingelogd. Een klant die net zijn
    // Marktplaats las heeft die artikelen daar al staan: de winst zit op een ANDER kanaal
    // (16-11-2026, gemeten op Daniels eigen import van 253 artikelen: allemaal al live op MP).
    const kanalen = (f && f.kanalen) || {};
    const volgorde = ["marktplaats", "2dehands", "vinted"].filter((p) => kanalen[p] && kanalen[p].ingelogd === true);
    const liveOp = (p) => new Set((S.listings || []).filter((l) => l.platform === p && ["active", "pending", "publishing"].includes(l.status)).map((l) => l.item_id));
    const basis = S.items.filter((i) => !i.sold && i.status !== "sold"
      && Number(i.price) > 0 && i.photo_urls && i.photo_urls.length && String(i.description || "").trim());
    // Foto's die nog bij Vinted zelf staan laten zich op Marktplaats niet ophalen
    // (12fc61d0: "None of the 11 photos could be downloaded"). Liever eerst een artikel
    // met eigen foto's, zodat de eerste plaatsing niet op een foutmelding eindigt.
    const vintedFoto = (i) => /vinted\.net/.test(String((i.photo_urls || [])[0] || ""));
    // Marktplaats en 2dehands weigeren te plaatsen zolang de verantwoordelijke partij leeg is
    // (17-11-2026, eerste doorloop als nieuwe klant: de kaart beloofde 2dehands en het venster
    // erna zei "hier niet mogelijk"). De kaart vraagt die drie gegevens dan zelf, op de kaart.
    // Vinted voorrang geven werd geprobeerd en bleek slechter: het Vinted-formulier eist maat,
    // staat en kleur en de eerste plaatsing van het testaccount strandde daar (status error).
    const fabOk = g("fabrikantCompleet");
    const gegevensNodig = (p) => (p === "marktplaats" || p === "2dehands") && typeof fabOk === "function" && !fabOk();
    // Een artikel dat op dit kanaal al een fout gaf niet nog eens als "eerste advertentie" voorstellen.
    const misluktOp = (p) => new Set((S.listings || []).filter((l) => l.platform === p && l.status === "error").map((l) => l.item_id));
    for (const p of volgorde) {
      const live = liveOp(p), fout = misluktOp(p);
      const kandidaten = basis.filter((i) => !live.has(i.id) && !fout.has(i.id));
      const lijst = p === "vinted" ? kandidaten : [...kandidaten].sort((a, b) => vintedFoto(a) - vintedFoto(b));
      for (const i of lijst) {
        let ontbreekt = [1];
        try { ontbreekt = mf(i, p); } catch (e) { /* telt als niet klaar */ }
        if (!ontbreekt.length) return { item: i, kanaal: p, nodigGegevens: gegevensNodig(p) };
      }
    }
    return null;
  };

  // De drie gegevens die Marktplaats en 2dehands eisen, ter plekke gevraagd op de kaart.
  const invul = { n: "", a: "", e: "" };
  P.invulNoteer = function (veld, waarde) { invul[veld] = waarde; };
  P.bewaarEnPlaats = async function () {
    const melding = document.getElementById("pt-fab-melding");
    const say = (t) => { if (melding) melding.textContent = t; };
    const n = invul.n.trim(), a = invul.a.trim(), e = invul.e.trim();
    if (!n || !a || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)) { say("Fill in all three, with a valid email address."); return; }
    const knop = document.getElementById("pt-plaats-knop");
    if (knop) { knop.disabled = true; knop.textContent = "Saving…"; }
    try {
      const api = g("API"), fetcher = g("apiFetch");
      const res = await fetcher(`${api}/api/items/settings`, {
        method: "PUT", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ fabrikant_naam: n, fabrikant_adres: a, fabrikant_email: e }),
      });
      if (!res.ok) throw new Error("save");
      const data = await res.json();
      const S = g("state"); if (S) S.settings = { ...(S.settings || {}), ...data };
    } catch (err) {
      say("Could not save. Check your connection and try again.");
      if (knop) { knop.disabled = false; knop.textContent = "Save and place"; }
      return;
    }
    P.plaatsEerste();
  };

  P.plaatsEerste = async function () {
    const f = laatsteFeiten; const b = f && P.besteArtikel(f);
    if (!b) { const sv = g("showView"); if (typeof sv === "function") sv("items"); return; }
    const knop = document.getElementById("pt-plaats-knop");
    if (knop) { knop.disabled = true; knop.textContent = "Placing…"; }
    try {
      const api = g("API"), fetcher = g("apiFetch");
      const res = await fetcher(`${api}/api/items/${b.item.id}/crosslist`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ platforms: [b.kanaal] }),
      });
      const t = g("showToast");
      if (!res.ok) { herstelKnop(knop); const oc = g("openCrosslist"); if (typeof oc === "function") oc(b.item.id, b.kanaal); return; }
      P.kaartAan = false;
      P.net = { id: b.item.id, kanaal: b.kanaal, titel: b.item.title, foto: (b.item.photo_urls || [])[0] || "", sinds: Date.now() };
      if (typeof t === "function") t("Queued: the extension starts right away");
      const nx = g("nudgeExtension"); if (typeof nx === "function") nx();
      const la = g("loadAll"); if (typeof la === "function") await la();
    } catch (e) {
      herstelKnop(knop);
      const oc = g("openCrosslist"); if (typeof oc === "function") oc(b.item.id, b.kanaal);
    }
    P.tik();
  };
  // Een knop die na een mislukte poging grijs op "Placing…" blijft staan laat de klant vastzitten.
  function herstelKnop(knop) { if (knop) { knop.disabled = false; knop.textContent = "Place it now"; } }

  // Na "Place it now": één kaart die laat zien wat er gebeurt, en bij succes de volgende stap.
  // Zonder dit sprong de kaart meteen naar een volgend artikel en zag de klant nooit dat het gelukt was.
  let laatsteLaad = 0;
  function tekenNet() {
    const n = P.net;
    if (!n || Date.now() - n.sinds > 30 * 60 * 1000) { P.net = null; return false; }
    const S = g("state") || {};
    const namen = { marktplaats: "Marktplaats", "2dehands": "2dehands", vinted: "Vinted" };
    const naam = esc(namen[n.kanaal] || n.kanaal);
    // Eén artikel kan meerdere rijen op een kanaal hebben (bijvoorbeeld een oude "mogelijk verkocht"
    // uit de import naast de nieuwe plaatsing). Een levende rij wint, dan een lopende, anders de fout.
    const rijen = (S.listings || []).filter((l) => l.item_id === n.id && l.platform === n.kanaal);
    const st = rijen.some((l) => l.status === "active") ? "active"
      : (!rijen.length || rijen.some((l) => ["pending", "publishing", "relisting", "queued"].includes(l.status))) ? "pending"
      // Vinted meldt soms "niet geplaatst" terwijl de advertentie wel online komt (17-11-2026, demo-account:
      // status error, daarna door de scan als active herkend, advertentie bestond echt). Vijf minuten
      // geen mislukking tonen, want een klant die "niet gelukt" leest plaatst hem dubbel.
      : (n.kanaal === "vinted" && Date.now() - n.sinds < 5 * 60 * 1000) ? "pending"
      : (n.kanaal === "vinted") ? "onzeker"
      : "error";
    const bezigSt = ["pending", "publishing", "relisting", "queued"].includes(st);
    if (bezigSt && Date.now() - laatsteLaad > 8000) { laatsteLaad = Date.now(); const la = g("loadAll"); if (typeof la === "function") Promise.resolve(la()).catch(() => {}); }
    const foto = n.foto ? `<img src="${esc(n.foto)}" alt="" style="width:64px;height:64px;object-fit:cover;border-radius:6px;flex:none">` : "";
    const kop = (t) => `<b class="pt-ct">${t}</b>`;
    const kaart = (t, tekst, knoppen) => coach(`${kop(t)}
      <div style="display:flex;gap:12px;align-items:center;margin:10px 0 12px">${foto}
        <div style="font-size:13px;line-height:1.4"><b translate="no">${esc(n.titel)}</b><br>${tekst}</div></div>
      <div class="pt-cb">${knoppen}</div>`);
    if (st === "active") {
      // Tijdwinst zichtbaar maken: de site claimt "easily 15 minutes per item" met de hand, dezelfde
      // rekening hier. Telt alleen artikelen die dit kanaal nog niet hebben.
      const live = new Set((S.listings || []).filter((l) => l.platform === n.kanaal && ["active", "pending", "publishing"].includes(l.status)).map((l) => l.item_id));
      const meer = (S.items || []).filter((i) => !i.sold && i.status !== "sold" && !live.has(i.id)).length;
      // Voorzichtige schatting: ~5 minuten per artikel per extra kanaal met de hand (foto's opslaan en
      // uploaden, titel, rubriek, maat, staat, prijs), niet de 15 van de website.
      const min = meer * 5;
      const tijd = min >= 90 ? Math.round(min / 60) : min;
      const winst = meer >= 4 ? `<br><b translate="no">${meer}</b> <span>more items are ready. Placing them by hand takes about</span> <b translate="no">${tijd}</b> ${min >= 90 ? "<span>hours. Here it takes a few minutes.</span>" : "<span>minutes. Here it takes a few minutes.</span>"}` : "";
      kaart("It's live!", `Your advert is online on <b translate="no">${naam}</b>. <span>One click instead of about 5 minutes by hand.</span>${winst}`,
        `<button class="pt-groot" style="padding:10px 20px;font-size:13px" onclick="OBPoort.volgende()">Place the next one</button>
         <button class="btn btn-sm btn-outline" style="margin-left:8px" onclick="OBPoort.sluitNet();showView('items')">See your items</button>`);
    } else if (bezigSt) {
      kaart("Placing your advert…", `Going live on <b translate="no">${naam}</b> now. Takes about a minute. Keep this tab open.
        <div style="height:6px;background:#dfe5f1;border-radius:3px;overflow:hidden;margin-top:8px"><div style="height:100%;width:60%;background:#3d35c4;border-radius:3px;animation:pt-glij 1.6s ease-in-out infinite alternate"></div></div>`, "");
    } else if (st === "onzeker") {
      kaart("Waiting for Vinted to confirm", `Vinted is slow to confirm <b translate="no">${naam}</b>. It turns green here as soon as we see it online. Check your Vinted account if it takes long.`,
        `<button class="btn btn-sm btn-outline" onclick="OBPoort.sluitNet();showView('items')">See your items</button>`);
    } else {
      kaart("That did not go through", `We could not place it on <b translate="no">${naam}</b>. Nothing is lost.`,
        `<button class="pt-groot" style="padding:10px 20px;font-size:13px" onclick="OBPoort.volgende()">Try another item</button>`);
    }
    wisPijl();
    return true;
  }
  P.sluitNet = function () { P.net = null; P.tik(); };
  P.volgende = function () {
    P.net = null;
    // Vraagt het volgende artikel eerst de drie gegevens, laat dan de kaart met het formulier zien.
    const b = laatsteFeiten && P.besteArtikel(laatsteFeiten);
    if (b && b.nodigGegevens) { P.kaartAan = true; P.tik(); return; }
    P.plaatsEerste();
  };

  function tekenCoach(r) {
    const view = actieveView();
    if (r.fase === "items") {
      const opImport = view === "import";
      const bezig = !!g("importAllesBezig");
      // Hoe ver is het? Eén balk uit de voortgang van het kanaal dat het meeste doet.
      let balk = "";
      try {
        const stand = g("importAllesStand") || {};
        const regels = Object.entries(stand).filter(([p, x]) => p !== "_import" && x && x.total);
        if (bezig && regels.length) {
          const x = regels.sort((a, b) => b[1].total - a[1].total)[0][1];
          const pct = Math.max(3, Math.min(99, Math.round(100 * (x.current || 0) / x.total)));
          balk = `<div style="height:8px;background:#dfe5f1;border-radius:4px;overflow:hidden;margin:10px 0 4px"><div style="height:100%;width:${pct}%;background:#3d35c4;border-radius:4px;transition:width .4s"></div></div>`;
        }
      } catch (e) { /* een balk is versiering */ }
      coach(`<b class="pt-ct">${bezig ? "Reading your adverts now" : "Add your items"}</b>${balk}
        <p>${bezig ? "We are reading your adverts from the sites you picked. A big shop takes a few minutes. Keep this tab open; you do not have to click anything." : "Import the adverts you already have on Marktplaats, 2dehands or Vinted, or create one with <b>New item</b>. The next step opens as soon as there is one item."}</p>
        ${opImport ? "" : `<div class="pt-cb"><button class="pt-groot" style="padding:10px 20px;font-size:13px" onclick="showView('import')">Go to Import</button></div>`}`);
      // Tijdens het automatisch inlezen is er niets te kiezen: dan geen pijl.
      if (bezig) wisPijl();
      else pijl(opImport ? "#import-scan-grid" : ".nav-item[data-view='import']", opImport ? "Tick where you sell" : "Open Import", opImport ? ID("import-scan-grid", ">") + " :last-child" : null);
      return;
    }
    // plaatsen: één artikel klaar met één knop
    const b = P.besteArtikel(laatsteFeiten);
    if (b) {
      const namen = { marktplaats: "Marktplaats", "2dehands": "2dehands", vinted: "Vinted" };
      const foto = esc(b.item.photo_urls[0]);
      coach(`<b class="pt-ct">Place your first advert</b>
        <div style="display:flex;gap:12px;align-items:center;margin:10px 0 12px">
          <img src="${foto}" alt="" style="width:64px;height:64px;object-fit:cover;border-radius:6px;flex:none">
          <div style="font-size:13px;line-height:1.4"><b translate="no">${esc(b.item.title)}</b><br><span translate="no">&euro;${esc(b.item.price)}</span> <span>Goes live on</span> <b translate="no">${esc(namen[b.kanaal])}</b></div>
        </div>
        ${b.nodigGegevens ? `<p style="font-size:12px;margin:0 0 8px">One quick thing, once: the EU requires a responsible party on every ${esc(namen[b.kanaal])} advert. After this, every advert is one click.</p>
        <input id="pt-fab-n" placeholder="Your name or shop name" oninput="OBPoort.invulNoteer('n',this.value)" style="width:100%;margin-bottom:6px;padding:7px 9px;border:1px solid #cfd6e6;border-radius:6px;font-size:13px">
        <input id="pt-fab-a" placeholder="Street, number, postcode, city" oninput="OBPoort.invulNoteer('a',this.value)" style="width:100%;margin-bottom:6px;padding:7px 9px;border:1px solid #cfd6e6;border-radius:6px;font-size:13px">
        <input id="pt-fab-e" type="email" placeholder="Email address" oninput="OBPoort.invulNoteer('e',this.value)" style="width:100%;margin-bottom:6px;padding:7px 9px;border:1px solid #cfd6e6;border-radius:6px;font-size:13px">
        <div id="pt-fab-melding" style="font-size:12px;color:#b3261e;min-height:14px"></div>` : ""}
        <div class="pt-cb"><button id="pt-plaats-knop" class="pt-groot" style="padding:10px 20px;font-size:13px" onclick="${b.nodigGegevens ? "OBPoort.bewaarEnPlaats()" : "OBPoort.plaatsEerste()"}">${b.nodigGegevens ? "Save and place" : "Place it now"}</button>
        <button class="btn btn-sm btn-outline" style="margin-left:8px" onclick="showView('items')">Choose another item</button></div>`);
      if (b.nodigGegevens) {
        // Een herteken (bijvoorbeeld de hulpknop na tien minuten) mag wat er al getypt is niet wissen.
        let mail = invul.e;
        if (!mail) { try { const se = g("SESSIE"); mail = (se && se.lees("cl_email")) || ""; } catch (e) { mail = ""; } invul.e = mail; }
        [["pt-fab-n", invul.n], ["pt-fab-a", invul.a], ["pt-fab-e", invul.e]].forEach(([id, w]) => { const el = document.getElementById(id); if (el && !el.value) el.value = w; });
      }
      wisPijl();
      return;
    }
    const sel = view === "dashboard" ? ID("dashboard-items-body", ".btn-primary")
      : view === "items" ? ID("items-body", ".btn-primary") : ".nav-item[data-view='items']";
    coach(`<b class="pt-ct">Publish your first item</b>
      <p>Press <b>Publish</b> on an item, tick a marketplace and confirm. The icon turns orange while the extension works and <b>green once the advert is really online</b>.</p>`);
    pijl(sel, view === "dashboard" || view === "items" ? "Press Publish" : "Go to your items");
  }

  // ── Eén ronde ───────────────────────────────────────────────────────────────
  function lokaleFeiten() {
    const OBr = window.OB;
    if (!OBr || typeof OBr.feiten !== "function") return null;
    return OBr.feiten;
  }
  async function verzamel() {
    const feiten = lokaleFeiten();
    if (!feiten) return null;
    const vers = Date.now() - laatsteServer > 15000 && huidig.fase !== "vrij";
    const uit = await feiten(vers);
    if (vers) laatsteServer = Date.now();
    const ext = g("extState") || {};
    const gek = (() => { try { return JSON.parse(opslag.lees(KANALEN_SLEUTEL) || "[]"); } catch (e) { return []; } })();
    const kanalen = ext.kanalen || {};
    let telefoon = false, andere = false;
    try { const t = g("_opTelefoon"); telefoon = typeof t === "function" && !!t(); } catch (e) { /* onbekend */ }
    try { const a = g("_andereBrowser"); andere = typeof a === "function" && !!a(); } catch (e) { /* onbekend */ }
    return {
      bekend: !!uit.bekend, server: uit.server || {}, extStatus: ext.status,
      items: uit.lokaal ? uit.lokaal.items : 0, gekoppeld: uit.lokaal ? uit.lokaal.gekoppeld : [],
      nietIngelogd: Object.entries(kanalen).filter(([, v]) => v && v.ingelogd === false).map(([p]) => p),
      kanalen, gekozen: gek, kanalenOk: opslag.lees(OK_SLEUTEL) === "1", telefoon, andereBrowser: andere,
    };
  }

  P.tik = async function () {
    if (bezig || document.hidden) return;
    bezig = true;
    try {
      stijl();
      const f = await verzamel();
      if (!f) return;
      laatsteFeiten = f;
      const r = P.fase(f);
      huidig = r;
      const sl = r.fase + "|" + (r.sub || "");
      if (sl !== faseSleutel) { faseSleutel = sl; faseSinds = Date.now(); }
      const view = actieveView();
      // Mag hij hier nog zijn? Zo niet: naar waar het wel mag.
      if (view && !P.toegestaan(r.fase, view) && view !== P.terugval(r.fase)) { const sv = g("showView"); if (typeof sv === "function") sv(P.terugval(r.fase)); }
      let ov = document.getElementById("ob-poort");
      if (!ov) { ov = document.createElement("div"); ov.id = "ob-poort"; document.body.appendChild(ov); }
      const dicht = (r.fase === "extensie" || r.fase === "kanalen") && !P.toegestaan(r.fase, actieveView());
      if (dicht) {
        const h = overlayHtml(r, f);
        if (ov._h !== h) { ov._h = h; ov.innerHTML = h; }
        ov.style.display = "block";
        coach(null); wisPijl();
      } else {
        ov.style.display = "none";
        if (P.net && tekenNet()) { /* net geplaatst: die kaart gaat voor */ }
        else if (r.fase === "items" || r.fase === "plaatsen" || P.kaartAan) tekenCoach(r); else { coach(null); wisPijl(); }
      }
      if (r.fase === "items") P.autoImport(f);
      // Slotjes in het menu bij wat nog dicht is.
      document.querySelectorAll(".sidebar .nav-item[data-view]").forEach((n) =>
        n.classList.toggle("pt-slot", !P.toegestaan(r.fase, n.dataset.view) && r.fase !== "vrij"));
      // De extensie meet kanalen pas als we haar vragen: tijdens stap 2 vaker vragen.
      if (r.fase === "kanalen" && Date.now() - sindsKanalen > 5000) {
        sindsKanalen = Date.now();
        try { const p = g("_extPingEenmaal"); if (typeof p === "function") p(); } catch (e) { /* volgende ronde */ }
      }
    } catch (e) { /* een uitlegscherm mag het dashboard nooit breken */ }
    bezig = false;
  };

  // ── Handelingen uit het scherm ──────────────────────────────────────────────
  P.kies = function (p) {
    let l = []; try { l = JSON.parse(opslag.lees(KANALEN_SLEUTEL) || "[]"); } catch (e) { l = []; }
    l = l.includes(p) ? l.filter((x) => x !== p) : [...l, p];
    opslag.zet(KANALEN_SLEUTEL, JSON.stringify(l));
    P.tik();
  };
  P.bevestig = function () { opslag.zet(OK_SLEUTEL, "1"); P.tik(); };
  P.helpOpen = function () { const sv = g("showView"); if (typeof sv === "function") sv("help"); P.tik(); };
  P.kopieer = function () {
    try { navigator.clipboard.writeText("https://omnivaleur.com/app"); const t = g("showToast"); if (typeof t === "function") t("Link copied"); } catch (e) { /* geen klembord */ }
  };

  // Elke twee seconden: goedkoop, de server wordt hooguit elke 15 seconden gevraagd.
  setInterval(P.tik, 2000);
  setTimeout(P.tik, 800);
  addEventListener("focus", () => setTimeout(P.tik, 300));
  addEventListener("resize", () => { if (huidig.fase === "items" || huidig.fase === "plaatsen") P.tik(); });
})();
