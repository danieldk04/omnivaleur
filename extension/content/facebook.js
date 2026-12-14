// Content script for Facebook Marketplace — facebook.com/marketplace/*
//
// ⚠️ BETA / HAPPY-PATH. Facebook does not expose stable selectors (class names are
// obfuscated and rotate) and actively detects automation. This script therefore
// leans on aria-labels, roles and visible label text, and is best-effort only.
// It can break whenever Facebook reworks the Marketplace form, and using it
// carries a real risk of the seller's account being flagged. The dashboard warns
// the user about this before they select Facebook as a target.
(async () => {
  const PLATFORM = "facebook";
  // Facebook Marketplace "Staat"/"Condition" options. Verified live against the
  // real form (2026-07, NL account): "Nieuw" / "Gebruikt - zo goed als nieuw" /
  // "Gebruikt - in goede staat" / "Gebruikt - in redelijke staat". FB localises
  // the whole form, so each dashboard condition maps to a list of candidate option
  // texts (Dutch first, English fallback) — selectCombo tries them in order.
  const CONDITION_MAP = {
    new_with_tags: ["Nieuw", "New"],
    new: ["Nieuw", "New"],
    good: ["Gebruikt - in goede staat", "Used - good", "Used – good"],
    fair: ["Gebruikt - in redelijke staat", "Used - fair", "Used – fair"],
    poor: ["Gebruikt - in redelijke staat", "Used - fair", "Used – fair"],
  };
  const { qs, sleep, waitForEl, uploadPhotos, smartTrunc, platteTekst } = window.CL;

  // Proof that a photo actually reached Facebook. VERIFIED live 2026-07-29 on the
  // real create form: the page carries ZERO <img> elements until a file is picked,
  // and the moment one is, Facebook uploads it to its own CDN and renders
  // scontent-*.fbcdn.net images with alt="Advertentiefoto"/"Productfoto".
  // There is NO blob: preview — the earlier note claiming one no longer holds.
  // Because the baseline is zero, matching fbcdn here is safe even though
  // Facebook's own chrome uses the same host: uploadPhotos compares before/after,
  // so only a genuine increase counts.
  const FB_PHOTO_THUMBS = [
    'img[alt="Advertentiefoto"]', 'img[alt="Productfoto"]',
    'img[alt="Listing photo"]', 'img[alt="Product photo"]',
    'img[src*="fbcdn.net"]', 'img[src^="blob:"]',
  ].join(", ");

  // Staat BOVEN `await getJob()`: lager bestond hij nog niet als fillForm draaide,
  // en viel elke plaatsing met foto's om (20-09 tot 04-11-2026).
  //
  // FACEBOOK NEEMT ER MAXIMAAL TIEN.
  //
  // GEMETEN 20-09-2026 op het echte formulier (account van Daniel, NL): bied je
  // er meer aan, dan weigert Facebook de hele selectie. Het formulier zegt
  // "Foto's · 19 / 10 — je kunt maximaal 10 foto's toevoegen", zet er een
  // waarschuwing bij ("Je kunt maximaal 10 foto's selecteren"), en de knop
  // Volgende blijft daarna UITGESCHAKELD. Er is dan geen weg meer vooruit: die
  // advertentie kán niet gepubliceerd worden, hoe lang je ook wacht.
  //
  // Wij boden er tot twintig aan. Van de 25 mislukte plaatsingen bij Blackbird
  // Guitars hadden er 19 meer dan tien foto's (11 tot en met 20).
  const FB_MAX_FOTOS = 10;

  const job = await getJob();
  if (!job) return;
  const { id: jobId, serverUrl, payload: item } = job;

  // Facebook redirects the create form to a one-time DMA/GDPR consent gate
  // (/privacy/consent?flow=fb_dma_marketplace) and to security checkpoints. Our
  // content script can't fill those, so without this guard the job tab would sit
  // there and the publish job would silently hang. Fail loudly with a fixable
  // instruction instead — the user grants the consent once, by hand, then retries.
  if (/\/privacy\/consent|\/checkpoint/.test(location.href)) {
    send("JOB_ERROR", null,
      "Facebook wants a one-time Marketplace consent (or a security check) before " +
      "it lets anything list. Open Facebook Marketplace once, click ‘Aan de slag’ / " +
      "complete the check, then publish this item again.");
    return;
  }

  // Facebook redirects here when the logged-in account is a Page, not a personal
  // profile — Pages can never use Marketplace, no retry or form-fill will help.
  // Without this guard the job just sat on this dead-end page until it timed out,
  // with no indication of why. This is an account-type restriction, not something
  // this extension can work around — the user must switch to their personal
  // profile (or a personal account) in Chrome before publishing to Facebook.
  if (/\/marketplace\/ineligible/.test(location.href)) {
    send("JOB_ERROR", null,
      "This Facebook account is logged in as a Page, and Pages can't use Marketplace " +
      "— that's a Facebook restriction, not something we can fix automatically. " +
      "Log out and back in with your personal profile (or switch profiles in the " +
      "top-right Facebook menu), then publish this item again.");
    return;
  }

  // Moet BOVEN de `try` staan: dit bestand is één async functie, dus alles wat
  // eronder staat bestaat nog niet zolang de opdracht loopt — een functie die het
  // dan gebruikt valt hard om. Zo ging de kleur op Vinted ook mis.
  const normApos = (s) => s.replace(/[‘’ʼ]/g, "'");

  try {
    if (job.action === "delete") {
      await deleteListingFb(item);
      send("JOB_DONE", {});
    } else {
      await fillForm(item);
      const { id, url, bevestigd } = await publishAndCapture(item);
      send("JOB_DONE", { platform_listing_id: id, platform_listing_url: url, bevestigd });
    }
  } catch (e) {
    send("JOB_ERROR", null, String(e)); // tab stays open for manual recovery
  }

  // ── Field helpers (aria-label / label-text based, FB has no stable testids) ──

  // Find a text input / textarea by its accessible label. FB labels the field via
  // aria-label on the control itself, or via a <label> whose text precedes it.
  function findField(labelRe) {
    const controls = [...document.querySelectorAll(
      'input[type="text"], input:not([type]), textarea, [contenteditable="true"], [role="textbox"]'
    )];
    return controls.find((el) => {
      if (!isVisible(el)) return false;
      return fieldNameCandidates(el).some((n) => n && labelRe.test(n.trim()));
    });
  }

  // Gather every plausible accessible-name source for a form control. FB has
  // changed which of these actually carries the label between releases (verified
  // live at one point: no aria-label/placeholder, name came only from a wrapping
  // <label>) — relying on just one source made this whole script silently fill
  // nothing the next time FB tweaked the markup, with no error to explain why.
  function fieldNameCandidates(el) {
    const names = [
      el.getAttribute("aria-label"),
      el.getAttribute("placeholder"),
      el.closest("label")?.textContent,
    ];
    const labelledby = el.getAttribute("aria-labelledby");
    if (labelledby) names.push(document.getElementById(labelledby)?.textContent);
    // Fallback for layouts where the label is a sibling/ancestor text node
    // instead of a wrapping <label>, e.g. <div><span>Titel</span><input/></div>.
    // Walk up a few containers and keep any short text node found — "short" and
    // an exact/anchored regex test afterwards keep this from matching a whole
    // multi-field section by accident.
    let node = el.parentElement;
    for (let i = 0; i < 4 && node; i++, node = node.parentElement) {
      const text = node.textContent?.trim();
      if (text && text.length < 40 && text !== String(el.value || "")) names.push(text);
    }
    return names;
  }

  function isVisible(el) {
    return !!el && (el.offsetParent !== null || el.getClientRects().length > 0);
  }

  // Type into a React-controlled input the way FB expects (native setter + input
  // event), so React registers the value rather than discarding it on re-render.
  async function typeInto(el, value) {
    if (!el || value == null) return false;
    el.focus();
    const proto = el.tagName === "TEXTAREA"
      ? window.HTMLTextAreaElement.prototype
      : window.HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
    if (setter && el.value !== undefined) {
      setter.call(el, "");
      el.dispatchEvent(new Event("input", { bubbles: true }));
      setter.call(el, String(value));
    } else {
      // contenteditable / role=textbox path
      el.textContent = String(value);
    }
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    await sleep(250);
    return true;
  }

  // Open a FB combobox (Categorie/Staat) identified by its aria-label, then pick
  // the option matching one of `candidates` (tried in order). FB is a role=combobox
  // that opens a role=listbox of role=option rows; the category picker also exposes
  // a search box we can type into to filter a long taxonomy.
  // Normalize curly quotes/apostrophes to straight ones. VERIFIED live 2026-07:
  // Facebook's English UI renders "Men's clothing & shoes" with a STRAIGHT
  // apostrophe (U+0027), but the candidate list here was written with a curly
  // one (U+2019) — an exact-match AND the substring fallback both silently
  // failed on that one character, so Men's/Women's clothing could never be
  // selected on an English-language account. Normalizing both sides makes the
  // match immune to whichever variant Facebook (or this file) happens to use.

  let comboDiag = "no matching field found";
  async function selectCombo(labelRe, candidates) {
    comboDiag = "no matching field found";
    const wants = (Array.isArray(candidates) ? candidates : [candidates])
      .filter(Boolean).map((c) => normApos(String(c).toLowerCase().trim()));
    if (!wants.length) return false;

    // VERIFIED live: the Categorie/Staat comboboxes also have NO aria-label —
    // their name comes from the wrapping <label>. Match aria-label OR the closest
    // <label> text, then fall back to the element's own text.
    const combos = [...document.querySelectorAll('[role="combobox"], [aria-haspopup="listbox"], [role="button"]')]
      .filter(isVisible);
    const trigger = combos.find((el) => fieldNameCandidates(el).some((n) => n && labelRe.test(n.trim())))
      || combos.find((el) => labelRe.test((el.textContent || "").slice(0, 60)));
    if (!trigger) return false;
    trigger.click();
    await sleep(800);

    // Options render two ways (both VERIFIED live): "Staat" opens role=option rows,
    // but "Categorie" opens a tree of plain clickable <div>s (role=null) — so we
    // can't rely on role=option. Match any visible node whose EXACT text is one of
    // the candidates, preferring the innermost node (fewest children), then click.
    const sel = '[role="option"], [role="menuitem"], [role="menuitemradio"], li, div, span, a';
    const deadline = Date.now() + 4000;
    let opt = null;
    while (Date.now() < deadline && !opt) {
      const nodes = [...document.querySelectorAll(sel)]
        .filter((el) => isVisible(el) && el.childElementCount <= 3)
        .map((el) => ({ el, t: normApos((el.textContent || "").trim().toLowerCase()) }))
        .filter((x) => x.t && x.t.length < 60);
      const innermost = (list) => list.sort((a, b) => a.el.childElementCount - b.el.childElementCount)[0]?.el;
      for (const w of wants) {
        opt = innermost(nodes.filter((x) => x.t === w))          // exact match wins
           || innermost(nodes.filter((x) => x.t.includes(w)));   // then substring
        if (opt) break;
      }
      if (!opt) await sleep(250);
    }
    if (!opt) {
      // Bij een mislukking meesturen wat er wél stond (14-12-2026): zonder
      // eigen Facebook-account met Marketplace is dit het enige bewijs.
      const gezien = [...document.querySelectorAll('[role="option"], [role="menuitem"], [role="menuitemradio"], [role="radio"]')]
        .filter(isVisible).map((el) => (el.textContent || "").trim().slice(0, 30)).filter(Boolean);
      comboDiag = `trigger "${(trigger.textContent || "").trim().slice(0, 30)}", options: ${[...new Set(gezien)].slice(0, 15).join(" | ") || "none"}`;
      return false;
    }
    // The matched text node is not the click target, and matching text alone is
    // not proof we found an OPTION. Facebook's Categorie dropdown interleaves
    // section HEADERS ("Kleding en accessoires", "Elektronica", "Amusement") with
    // real leaves; headers are inert text while every leaf sits inside a
    // role="button" (VERIFIED live 2026-07). Clicking a header did nothing yet
    // this function returned true, so the form silently continued without a
    // category. Require a real control and click THAT.
    const target = opt.closest('[role="button"], [role="option"], [role="menuitem"], [role="menuitemradio"], [role="radio"]');
    if (!target) {
      console.warn("[Omnivaleur] FB: matched", JSON.stringify(opt.textContent?.trim()),
        "but it is not a selectable option (section header?) — not clicking it.");
      return false;
    }
    target.click();
    await sleep(500);
    return true;
  }

  // Format a price for FB's price input. VERIFIED live: FB Marketplace's price
  // field is INTEGER-ONLY — it rounds whatever you type (29,50 → €30, 19,95 → €20)
  // and, worse, reads a "." as a thousands separator ("29.99" → 2999). So we skip
  // separators entirely and type the rounded whole-euro amount, which is exactly
  // what FB would store anyway. `field` is unused but kept for signature stability.
  function formatPrice(price, field) {
    const num = Number(price);
    if (!Number.isFinite(num)) return String(price || "");
    return String(Math.round(num));
  }

  // Map the item to one of Facebook's SELECTABLE category leaves.
  //
  // VERIFIED live (NL account, 2026-07) by reading the opened dropdown: the list
  // interleaves section HEADERS with leaves, and only leaves are clickable.
  // Headers: "Kleding en accessoires", "Elektronica", "Amusement", "Familie",
  // "Hobby's", "Advertenties". Leaves: "Dameskleding en -schoenen",
  // "Herenkleding en -schoenen", "Sieraden en accessoires", "Tassen, koffers en
  // bagage", "Videogames", "Elektronica en computers", "Mobiele telefoons",
  // "Baby's en kinderen", "Speelgoed en spellen", "Sport en buitenleven",
  // "Gezondheid en beauty", "Overig".
  //
  // "Kleding en accessoires" — a HEADER — used to be the fallback for every item
  // that isn't clearly men's or women's. So every unisex item, every kids item and
  // every accessory (a watch listed under "unisex accessoires", say) died here:
  // the photos uploaded, the category could not be set, and the job stopped with
  // nothing else filled in. That is the "it only fills the photos" report.
  function fbCategoryCandidates(item) {
    const g = (item.gender || "").toLowerCase();
    const cat = (item.category || "").toLowerCase();
    const text = `${cat} ${item.title || ""}`.toLowerCase();

    // Non-clothing items carry a category prefix ("games ..." / "electronics ...",
    // mirroring the backend _NON_CLOTHING_PREFIXES and the frontend groups). They
    // have no gender, so map them before the clothing/gender logic.
    if (cat.startsWith("games")) return ["Videogames", "Video games"];
    if (cat.startsWith("electronics")) {
      if (/telefoon|phone|iphone|samsung|huawei|nokia|motorola/.test(cat))
        return ["Mobiele telefoons", "Mobile phones", "Elektronica en computers", "Electronics & computers"];
      return ["Elektronica en computers", "Electronics & computers"];
    }

    // MUZIEKINSTRUMENTEN IS EEN ECHTE RUBRIEK OP FACEBOOK.
    //
    // GEMETEN 20-09-2026 in het geopende keuzevenster van het echte formulier:
    // "Muziekinstrumenten" staat in de lijst en zit in een `div[role=button]`,
    // dus hij is aanklikbaar, en de keuzelogica hieronder vindt en klikt hem
    // ook echt (live geprobeerd: het veld stond daarna op "Muziekinstrumenten").
    // Zonder deze regel viel elke gitaar, versterker en effectpedaal van
    // Blackbird Guitars door naar "Overig" — de laatste regel van deze functie.
    // "Overig" blijft als terugval in de lijst staan voor het geval Facebook de
    // rubriek voor een account niet toont.
    if (cat.startsWith("muziek")) return ["Muziekinstrumenten", "Musical instruments", "Overig", "Other"];

    // Jewellery / watches / bags — their own item type, so the leaf is exact and
    // no title guessing is needed. Bags and suitcases have a separate Facebook
    // leaf from jewellery, which is the only split that matters here.
    if (cat.startsWith("sieraden")) {
      if (/\b(damestassen|schoudertassen|rugtassen|reistassen|sporttassen|koffers)\b/.test(cat))
        return ["Tassen, koffers en bagage", "Bags, luggage & suitcases", "Sieraden en accessoires"];
      return ["Sieraden en accessoires", "Jewelry & accessories", "Jewellery & accessories"];
    }

    // Takken buiten kleding (24-09-2026): boeken, speelgoed, fietsen, witgoed,
    // klussen, computers, sportartikelen, plus audio/tv/foto die hier tot nu toe
    // naar de kledinglogica doorviel en op "Overig" eindigde. De Nederlandse en
    // Engelse naam van Marketplace, en "Overig" als laatste terugval voor een
    // account waar Facebook de rubriek niet toont. Deze namen zijn nog niet in
    // het echte formulier nagelopen; de keuzelogica pakt de eerste die bestaat.
    const FB_TAK = {
      boeken:         ["Boeken, films en muziek", "Books, films & music", "Books, movies & music"],
      speelgoed:      ["Speelgoed en spellen", "Toys & games"],
      fietsen:        ["Fietsen", "Bicycles", "Bikes"],
      witgoed:        ["Huishoudelijke apparaten", "Appliances"],
      klussen:        ["Gereedschap", "Tools"],
      computers:      ["Elektronica en computers", "Electronics & computers"],
      sportartikelen: ["Sport en buitenactiviteiten", "Sporting goods", "Sports & outdoors"],
      audio:          ["Elektronica en computers", "Electronics & computers"],
    };
    const takNaam = cat.split(" ")[0];
    if (FB_TAK[takNaam]) return [...FB_TAK[takNaam], "Overig", "Other"];

    // Accessories are NOT clothing on Facebook. A watch, belt, scarf or piece of
    // jewellery belongs under "Sieraden en accessoires"; bags have their own leaf.
    // The dashboard only offers one flat "Accessories" option per gender, so the
    // item's own title is what separates a bag from a watch.
    if (/accessoire|accessor/.test(cat)) {
      if (/\b(tas|tassen|handtas|schoudertas|koffer|rugzak|bag|bags|backpack|luggage|suitcase)\b/.test(text))
        return ["Tassen, koffers en bagage", "Bags, luggage & suitcases", "Sieraden en accessoires"];
      return ["Sieraden en accessoires", "Jewelry & accessories", "Jewellery & accessories"];
    }

    if (/kinder|kids|baby|peuter|jongens|meisjes|tieners/.test(`${g} ${cat}`))
      return ["Baby's en kinderen", "Baby & kids", "Baby & children"];

    const isMen = /heren|\bmen\b|man/.test(g) || /heren|\bmen\b/.test(cat);
    const isWomen = /dames|women|vrouw/.test(g) || /dames|women/.test(cat);
    if (isMen) return ["Herenkleding en -schoenen", "Men’s clothing & shoes", "Men's clothing & shoes"];
    if (isWomen) return ["Dameskleding en -schoenen", "Women’s clothing & shoes", "Women's clothing & shoes"];

    // Unisex / unknown gender. Facebook has no unisex clothing leaf, so there is
    // nothing more precise to pick — "Overig" is a real, selectable catch-all. A
    // broad category beats a job that dies right after uploading the photos.
    return ["Overig", "Other"];
  }

  async function fillForm(item) {
    // Photos first — FB's create form opens straight on the photo step.
    await waitForEl('input[type="file"]', 20000);
    if (item.photo_urls?.length) {
      // uploadPhotos already waits for — and throws on the absence of — a real
      // thumbnail, but it defaults to the Marktplaats/Vinted selectors, which match
      // nothing on Facebook. Hand it Facebook's own proof instead.
      await uploadPhotos(item.photo_urls.slice(0, FB_MAX_FOTOS), { thumbSelector: FB_PHOTO_THUMBS });
      // Klaagt Facebook alsnog over het aantal foto's, dan heeft doorgaan geen
      // zin: de knop gaat niet meer aan. Meteen stoppen met de reden die
      // Facebook zelf geeft, in plaats van dertig seconden wachten op een knop
      // die nooit komt.
      const fotoKlacht = klachtenFb();
      if (/maximaal \d+ foto|maximum of \d+ photo|up to \d+ photo/i.test(fotoKlacht)) {
        throw new Error("Facebook refuses this photo set" + fotoKlacht
          + ". Nothing was published — remove photos from this item until 10 are left, then publish again.");
      }
      // uploadPhotos silently drops any photo whose fetch failed (e.g. a host
      // blocking cross-origin fetches) and only reports "at least one made it".
      // Log the real count so a partial upload is diagnosable instead of only
      // being noticed as a missing photo after publishing.
      // Tellen tegen wat we AANBODEN, niet tegen wat het artikel heeft: sinds de
      // grens van tien zou een artikel met 19 foto's anders elke keer "9 foto's
      // mislukt" melden terwijl er niets mis is.
      const aangeboden = Math.min(item.photo_urls.length, FB_MAX_FOTOS);
      const uploaded = document.querySelectorAll(FB_PHOTO_THUMBS).length;
      if (uploaded < aangeboden) {
        console.warn(`[Omnivaleur] Only ${uploaded}/${aangeboden} photos made it into the Facebook form — see the fetch warning(s) above for which one(s) failed.`);
      }
    }
    await sleep(800);

    // FB localises the whole form (verified NL: "Titel"/"Prijs"/"Categorie"/
    // "Staat"), so every label match accepts both the Dutch and English term.
    // Every one of these is REQUIRED by Facebook's own form (the Volgende/Next
    // button stays disabled until all four are set) — if any can't be found or
    // filled, publishAndCapture would click a disabled button, find no Publish
    // button next, and throw a vague "layout changed?" error with no indication
    // of WHICH field actually failed. Fail here instead, immediately and
    // specifically, so the user knows exactly what to fix.
    //
    // Title/Price used a single one-shot findField() (no retry) while Category/
    // Condition/Description already polled via waitForField/selectCombo. Live
    // reports showed photos uploading fine and nothing after — with a REAL,
    // larger photo set (network-fetched, not the single test image this was
    // verified against) React very plausibly re-renders the form once photo
    // processing finishes, briefly detaching/reattaching Title/Price. A
    // one-shot lookup right after a flat 800ms sleep can lose that race even
    // though the field reappears milliseconds later. Poll like the others do.
    const titleField = await waitForField(/^(titel|title)$/i, 5000);
    if (!titleField) throw new Error(
      "Could not find the Title field on Facebook's form (layout may have changed). Nothing was published.");
    await typeInto(titleField, smartTrunc(item.title || "", 100));

    // Price is locale-sensitive. On the Dutch form the number input reads "." as a
    // THOUSANDS separator, so typing "29.99" is stored as 2999. Detect the field's
    // language from its own label and type the matching decimal separator ("29,99"
    // on NL, "29.99" on EN). Whole amounts are typed without decimals.
    const priceField = await waitForField(/^(prijs|price)$/i, 5000);
    if (!priceField) throw new Error(
      "Could not find the Price field on Facebook's form (layout may have changed). Nothing was published.");
    await typeInto(priceField, formatPrice(item.price, priceField));

    // Category is required. FB uses its own flat taxonomy (no free-text search),
    // so we map the item to a verified selectable leaf rather than typing.
    if (!(await selectCombo(/categorie|category/i, fbCategoryCandidates(item)))) throw new Error(
      "Could not set the Category field on Facebook's form (layout may have changed, or none of the " +
      `expected category options were found). Nothing was published. [${comboDiag}]`);
    if (!(await selectCombo(/staat|conditie|condition/i, CONDITION_MAP[item.condition] || CONDITION_MAP.good))) throw new Error(
      `Could not set the Condition field on Facebook's form (layout may have changed). Nothing was published. [${comboDiag}]`);

    // Description ("Beschrijving") is a <textarea> that only mounts AFTER a category
    // is picked (it's a clothing-specific field), so it can render a beat late.
    // Poll for it instead of a single lookup — that late mount is why the field
    // stayed empty before while title/price/category/condition all filled.
    const desc = await waitForField(/^(beschrijving|description)$/i, 5000);
    if (desc) await typeInto(desc, platteTekst(item.description || ""));
    await sleep(400);
  }

  // Poll findField until the control mounts (or timeout). Used for fields FB adds
  // asynchronously after another choice (e.g. Beschrijving appears post-category).
  async function waitForField(labelRe, timeout) {
    const deadline = Date.now() + (timeout || 4000);
    while (Date.now() < deadline) {
      const el = findField(labelRe);
      if (el) return el;
      await sleep(250);
    }
    return null;
  }

  // Click through FB's "Next" → "Publish" and capture the resulting item URL.
  async function publishAndCapture(item) {
    // VERIFIED live 2026-07: FB's Volgende/Next button has BOTH matching textContent
    // AND an identical aria-label ("Volgende" + aria-label="Volgende"). The old
    // version concatenated the two sources into one string before testing
    // ("Volgende" + " " + "Volgende" = "Volgende Volgende"), which the anchored
    // regex /^(volgende|next)$/i never matches — so this silently found nothing,
    // fillForm's work was thrown away, and the whole publish attempt died here
    // with a misleading "layout changed?" error (or hung, on the version that
    // didn't throw). Test each source independently instead.
    const knopMet = (re) => [...document.querySelectorAll('[role="button"], button, [aria-label]')]
      .find((b) => {
        if (!isVisible(b)) return false;
        const text = (b.textContent || "").trim();
        const aria = (b.getAttribute("aria-label") || "").trim();
        return re.test(text) || re.test(aria);
      });
    const clickByText = (re) => {
      const btn = knopMet(re);
      if (btn) { btn.click(); return true; }
      return false;
    };

    // EERST WACHTEN, DAN PAS OPGEVEN (20-09-2026, Blackbird Guitars). Hier werd
    // één keer gekeken of Volgende/Publiceren aanklikbaar was, en zo niet: fout.
    // Facebook houdt die knoppen óók uitgeschakeld zolang het de zojuist
    // geüploade foto's nog verwerkt, en de uploadstap wacht maar op het EERSTE
    // miniatuur. Bij 7 tot 19 foto's — de normale maat bij deze verkoper — is
    // dat seconden later. Gemeten: 25 pogingen op rij "de knop bleef
    // uitgeschakeld", nul geplaatste advertenties, en geen enkele klacht van
    // Facebook zelf om het aan op te hangen.
    const uit = (b) => !b || b.getAttribute("aria-disabled") === "true" || b.disabled;
    const wachtOpKnop = async (re, ms) => {
      const eind = Date.now() + ms;
      let knop = knopMet(re);
      while (Date.now() < eind && uit(knop)) {
        await sleep(500);
        knop = knopMet(re);
      }
      return knop;
    };

    // FB Marketplace has a "Next"/"Volgende" step before "Publish"/"Publiceren".
    const volgende = await wachtOpKnop(/^(volgende|next)$/i, 30000);
    if (volgende && !uit(volgende)) { volgende.click(); await sleep(1800); }
    const publiceer = await wachtOpKnop(/^(publiceren|publish)$/i, 30000);
    if (!publiceer) {
      // Blijft Volgende uitgeschakeld, dan is DAT het antwoord, en niet "de
      // knop Publiceren bestaat niet". Gemeten: zolang Facebook iets weigert
      // (te veel foto's, een leeg verplicht veld) komt de tweede stap — en
      // daarmee de knop Publiceren — er domweg nooit.
      const volgendeNu = knopMet(/^(volgende|next)$/i);
      if (volgendeNu && uit(volgendeNu)) throw new Error(
        "Facebook kept its Volgende/Next button disabled for 30 seconds, so the publish step never "
        + "opened" + klachtenFb() + formulierstand() + ". Nothing was published.");
      throw new Error(
        "Publish/Volgende button not found (Facebook layout changed?)" + formulierstand());
    }
    // EEN UITGESCHAKELDE KNOP IS GEEN PUBLICATIE (17-09-2026, Johan Kist). Facebook
    // houdt Publiceren uitgeschakeld zolang er een verplicht veld leeg is. Klikken
    // doet dan niets, en hieronder werd dat na 15 seconden toch "klaar".
    if (uit(publiceer)) {
      throw new Error("Facebook did not publish this listing: its Publish button stayed disabled for "
        + "30 seconds" + klachtenFb() + formulierstand() + ". Nothing was published.");
    }
    publiceer.click();

    // VERIFIED live (NL, 2026-07): after publishing FB does NOT land on the new
    // item page — it redirects to "Your listings" (/marketplace/you/selling), and
    // the fresh listing sits in an "in review" state with no public item URL yet.
    //
    // ALLEEN WEG VAN HET FORMULIER TELT ALS GEPUBLICEERD (17-09-2026, Johan Kist).
    // Hier stond: wacht 15 seconden, en is er niets gebeurd, meld dan toch "klaar"
    // zonder nummer. Een geslaagde en een mislukte publicatie zagen er daardoor
    // precies hetzelfde uit: Johan kreeg acht keer "klaar" en niemand kon zeggen
    // of er iets op Facebook stond. Nu meldt dit alleen "klaar" als Facebook echt
    // van het formulier wegging, met `bevestigd` erbij; blijft het formulier
    // staan, dan is het een fout met wat Facebook er zelf over zegt.
    const deadline = Date.now() + 45000;
    while (Date.now() < deadline) {
      const m = location.href.match(/\/marketplace\/item\/(\d+)/);
      if (m) return { id: m[1], url: `https://www.facebook.com/marketplace/item/${m[1]}`, bevestigd: "advertentiepagina" };
      if (/\/marketplace\/you\/selling/.test(location.href)) {
        const gevonden = await idOpEigenAdvertenties(item && item.title);
        return gevonden
          ? { id: gevonden, url: `https://www.facebook.com/marketplace/item/${gevonden}`, bevestigd: "jouw-advertenties" }
          : { id: null, url: "https://www.facebook.com/marketplace/you/selling", bevestigd: "jouw-advertenties" };
      }
      if (/\/checkpoint|\/privacy\/consent/.test(location.href)) {
        throw new Error("Facebook asked for a security check or consent right after Publish, so this "
          + "listing was not confirmed. Complete that check in Facebook, then look at Marketplace > "
          + "Your listings before publishing again.");
      }
      await sleep(500);
    }
    throw new Error("Facebook did not confirm this listing: 45 seconds after clicking Publish the "
      + "form was still open" + klachtenFb() + ". It is probably not on Marketplace. Check Marketplace > "
      + "Your listings before publishing again, so it doesn't end up there twice.");
  }

  // Wat Facebook zelf zichtbaar over het formulier zegt (rode regels, meldingen).
  function klachtenFb() {
    const regels = [...document.querySelectorAll('[role="alert"], [aria-invalid="true"]')]
      .filter(isVisible)
      .map((e) => (e.getAttribute("aria-label") || e.textContent || "").trim())
      .filter((t) => t && t.length < 160);
    const uniek = [...new Set(regels)].slice(0, 4);
    return uniek.length ? ` (Facebook says: ${uniek.join(" | ")})` : "";
  }

  // WAT STOND ER DAN OP HET FORMULIER TOEN HET VASTLIEP?
  //
  // 20-09-2026. "Er is nog een verplicht veld leeg" was een gok, geen meting:
  // 25 mislukte pogingen op rij zeiden allemaal exact hetzelfde en Facebook zelf
  // klaagde nergens ([role="alert"] leverde niets op). Daarmee viel niet vast te
  // stellen wélk veld, of dat het ergens anders aan lag — de foto's, een
  // beperking op het account, een gewijzigd formulier. Dit legt de stand van het
  // formulier vast op het moment van vastlopen, en die reist mee met de fout
  // naar het dashboard. Mag nooit zelf stukgaan: hij draait in een foutpad.
  function formulierstand() {
    try {
      const kort = (s) => String(s == null ? "" : s).replace(/\s+/g, " ").trim().slice(0, 40);
      const tekstveld = (naam, re) => {
        const el = findField(re);
        if (!el) return `${naam}=veld niet gevonden`;
        const waarde = kort(el.value ? el.value : el.textContent);
        return `${naam}=${waarde ? `"${waarde}"` : "LEEG"}`;
      };
      const keuzeveld = (naam, re) => {
        const combos = [...document.querySelectorAll('[role="combobox"], [aria-haspopup="listbox"], [role="button"]')]
          .filter(isVisible);
        const trigger = combos.find((el) => fieldNameCandidates(el).some((n) => n && re.test(String(n).trim())));
        if (!trigger) return `${naam}=veld niet gevonden`;
        return `${naam}="${kort(trigger.textContent) || "LEEG"}"`;
      };
      const fotos = document.querySelectorAll(FB_PHOTO_THUMBS).length;
      const velden = [
        tekstveld("titel", /^(titel|title)$/i),
        tekstveld("prijs", /^(prijs|price)$/i),
        keuzeveld("categorie", /categorie|category/i),
        keuzeveld("staat", /staat|conditie|condition/i),
        tekstveld("beschrijving", /^(beschrijving|description)$/i),
      ];
      return ` [formulier: ${velden.join(", ")}, foto's op het formulier: ${fotos}, pagina: ${String(location.href).slice(0, 90)}]`;
    } catch (e) {
      return ` [formulierstand niet af te lezen: ${String(e).slice(0, 80)}]`;
    }
  }

  // Het nummer van de net geplaatste advertentie, als "Jouw advertenties" er een
  // link naar toont. Alleen een kaart waarin de titel staat telt; geen titel of
  // geen link betekent geen nummer, nooit een gok.
  async function idOpEigenAdvertenties(titel) {
    const kern = normApos(String(titel || "")).trim().toLowerCase().slice(0, 40);
    if (!kern) return null;
    const tot = Date.now() + 8000;
    while (Date.now() < tot) {
      for (const a of document.querySelectorAll('a[href*="/marketplace/item/"]')) {
        const m = (a.getAttribute("href") || "").match(/\/marketplace\/item\/(\d+)/);
        if (!m) continue;
        let kaart = a;
        for (let i = 0; i < 6 && kaart; i++, kaart = kaart.parentElement) {
          // Omvat dit blok al een tweede advertentie, dan is het de lijst en niet
          // meer de kaart: dan hoort de titel die we erin zien misschien bij een
          // ander. Stoppen, anders koppelen we het verkeerde nummer.
          const nummers = new Set([...kaart.querySelectorAll('a[href*="/marketplace/item/"]')]
            .map((x) => ((x.getAttribute("href") || "").match(/\/marketplace\/item\/(\d+)/) || [])[1])
            .filter(Boolean));
          if (nummers.size > 1) break;
          if (normApos(kaart.textContent || "").toLowerCase().includes(kern)) return m[1];
        }
      }
      await sleep(500);
    }
    return null;
  }

  // Best-effort delete. VERIFIED live (NL, 2026-07): because publish rarely yields
  // a platform_listing_id, the delete job almost always opens the seller's listings
  // page (/marketplace/you/selling) — a LIST of cards, not a single item page. So we
  // MUST scope to the right card by title before touching any menu, or we could wipe
  // the wrong listing. FB's delete is also a THREE-click flow, not two:
  //   1) the card's "..." menu → "Advertentie verwijderen"
  //   2) "Weet je zeker …?" → "Verwijderen"
  //   3) "Heb je dit artikel verkocht?" survey → pick an option → "Volgende"
  // (The old code matched /^verwijder/ which never hit "Advertentie verwijderen",
  // used the FIRST menu on the page, and skipped the survey step — so it silently
  // failed to delete.)
  async function deleteListingFb(item) {
    await sleep(2500);
    const title = (item.title || "").trim();

    const onSellingList = /\/marketplace\/you\/selling/.test(location.href);
    let scope = document;
    if (onSellingList) {
      if (!title) throw new Error("Facebook delete: no title to identify which listing to remove — aborting to avoid deleting the wrong item.");
      // Find the card whose text contains the title, then climb to the smallest
      // ancestor that also holds action controls (the listing card).
      const titleEl = [...document.querySelectorAll("span, div, a")]
        .find((el) => isVisible(el) && (el.textContent || "").trim() === title)
        || [...document.querySelectorAll("span, div, a")]
          .find((el) => isVisible(el) && (el.textContent || "").includes(title) && (el.textContent || "").length < title.length + 40);
      if (!titleEl) throw new Error(`Facebook delete: listing "${title}" not found on your listings page — it may already be gone.`);
      let node = titleEl;
      for (let i = 0; i < 8 && node.parentElement; i++) {
        node = node.parentElement;
        if (node.querySelector('[role="button"], [aria-label]')) { scope = node; break; }
      }
    }

    // Open the "..." / more menu (scoped to the card on the list page).
    const openMenu = [...scope.querySelectorAll('[aria-label], [role="button"]')]
      .filter(isVisible)
      .find((el) => /more|options|menu|acties|meer|…|\.\.\./i.test(
        (el.getAttribute("aria-label") || "") + " " + (el.textContent || "").trim()
      ))
      || [...scope.querySelectorAll('[role="button"]')].filter(isVisible).pop();
    if (openMenu) { openMenu.click(); await sleep(900); }

    // Menu item — VERIFIED text "Advertentie verwijderen". Match "verwijder"/"delete"
    // ANYWHERE (the label leads with "Advertentie", so an anchored /^verwijder/ misses).
    const del = [...document.querySelectorAll('[role="menuitem"], [role="menuitemradio"], [role="button"], div, span')]
      .filter(isVisible)
      .find((el) => {
        const t = (el.textContent || "").trim();
        return t.length < 40 && /verwijder|delete listing|remove listing/i.test(t);
      });
    if (!del) throw new Error("Delete control not found on Facebook listing (beta)");
    del.click();
    await sleep(1200);

    // Step 2: "Weet je zeker …?" → the confirm button is exactly "Verwijderen"/"Delete"
    // (never "Annuleren"/"Cancel").
    const confirm = [...document.querySelectorAll('[role="button"], button')]
      .filter(isVisible)
      .find((el) => /^(verwijderen|delete|confirm|ok)$/i.test((el.textContent || "").trim()));
    if (confirm) { confirm.click(); await sleep(1500); }

    // Step 3: "Heb je dit artikel verkocht?" survey. Pick a neutral option ("Nee, niet
    // verkocht" preferred, else "Ik geef liever geen antwoord") then click Volgende. If
    // no survey appears, this is a no-op.
    const surveyOpt = [...document.querySelectorAll('[role="radio"], [role="menuitemradio"], label, div, span')]
      .filter(isVisible)
      .find((el) => /nee,?\s*niet verkocht|not sold|geef liever geen antwoord|prefer not/i.test((el.textContent || "").trim()));
    if (surveyOpt) {
      surveyOpt.click();
      await sleep(500);
      const next = [...document.querySelectorAll('[role="button"], button')]
        .filter(isVisible)
        .find((el) => /^(volgende|next|verwijderen|delete|klaar|done)$/i.test((el.textContent || "").trim()));
      if (next) { next.click(); await sleep(1500); }
    }
  }

  // ── Job plumbing (identical pattern to the other platform scripts) ──────────
  function getJob() {
    return new Promise((resolve) => {
      let tries = 0;
      const ask = () => {
        chrome.runtime.sendMessage({ type: "GET_JOB" }, (resp) => {
          if (chrome.runtime.lastError) { /* background not ready yet */ }
          if (resp && resp.job) return resolve(resp.job);
          if (++tries < 20) return setTimeout(ask, 150);
          resolve(null);
        });
      };
      ask();
    });
  }
  function send(type, result, errorMsg) {
    chrome.runtime.sendMessage({ type, platform: PLATFORM, jobId, serverUrl, result, error: errorMsg });
  }
})();
