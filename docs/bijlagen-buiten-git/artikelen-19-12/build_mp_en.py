# "Marktplaats in English" (19-12-2026). Gebruik: build_mp_en.py [apply]
import datetime, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from build import CSS, REPO, cards, steps, table, src, woorden, MPK, MPB

SLUG = "how-to-use-marktplaats-in-english"
tool = """<div class="ov ov-dark"><p class="ov-kicker">Marktplaats in English</p><h3>Open it translated, or search in English</h3>
<p><a href="https://translate.google.com/translate?sl=nl&amp;tl=en&amp;u=https://www.marktplaats.nl/" rel="noopener nofollow" target="_blank" style="display:inline-block;background:#86EFBA;color:#0A1B3A;font-weight:800;border-radius:10px;padding:12px 18px;text-decoration:none">Open Marktplaats in English</a></p>
<label for="ov-q">What are you looking for? Type it in English</label><input id="ov-q" type="search" placeholder="e.g. bike, sofa, washing machine" autocomplete="off">
<div class="ov-out" id="ov-u" aria-live="polite">Listings are written in Dutch. We search with the Dutch word.</div></div>
<script>(function(){var W={bike:'fiets',bicycle:'fiets','electric bike':'elektrische fiets',sofa:'bank',couch:'bank',chair:'stoel',table:'tafel',desk:'bureau',bed:'bed',mattress:'matras',wardrobe:'kledingkast',cabinet:'kast',lamp:'lamp',fridge:'koelkast',freezer:'vriezer','washing machine':'wasmachine',dryer:'droger',dishwasher:'vaatwasser',oven:'oven',microwave:'magnetron',phone:'telefoon',laptop:'laptop',television:'televisie',tv:'tv',car:'auto',scooter:'scooter',stroller:'kinderwagen',pram:'kinderwagen',jacket:'jas',coat:'jas',shoes:'schoenen',boots:'laarzen',dress:'jurk',bag:'tas',books:'boeken',toys:'speelgoed',free:'gratis af te halen',plants:'planten',curtains:'gordijnen',rug:'vloerkleed',mirror:'spiegel',tools:'gereedschap',garden:'tuin',piano:'piano',guitar:'gitaar'};
var q=document.getElementById('ov-q'),u=document.getElementById('ov-u'),leeg=u.textContent;
function run(){var t=q.value.trim().toLowerCase();u.textContent='';if(!t){u.textContent=leeg;return}var nl=W[t]||W[t.replace(/s$/,'')]||t;
var a=document.createElement('a');a.target='_blank';a.rel='noopener nofollow';a.href='https://translate.google.com/translate?sl=nl&tl=en&u='+encodeURIComponent('https://www.marktplaats.nl/q/'+encodeURIComponent(nl.replace(/ /g,'+')).replace(/%2B/g,'+')+'/');
a.textContent=(nl===t?'Search Marktplaats for \\u201c'+t+'\\u201d':'Search \\u201c'+nl+'\\u201d (Dutch for '+t+')')+' in English \\u2192';a.style.color='#0A1B3A';u.appendChild(a)}
q.addEventListener('input',run)})();</script>"""

body = (tool
 + "<h2>Is there a Marktplaats English version?</h2><p>No. Marktplaats has no language setting on the website or in the app. You use it in English by letting your browser or Google Translate translate it, which takes one tap with the button above.</p>"
 + "<h2>Marktplaats in English on your computer or phone</h2>"
 + cards([("","Chrome","Open marktplaats.nl, right-click the page and choose <strong>Translate to English</strong>. Tick “Always translate Dutch”."),("","Safari","Tap the icon next to the address bar and choose translate. Works on iPhone, iPad and Mac."),("","Android phone","Open marktplaats.nl in Chrome, open the menu and choose Translate."),("","In the app","The app is Dutch only. Use your phone's screen translation, or the website instead.")])
 + "<h2>Dutch words you will see on every listing</h2>"
 + table(["Dutch","English","What it means for you"],[["Bieden","Make an offer","The price is open to bids"],["Vanaf","From","Lower bids are usually ignored"],["N.o.t.k.","To be agreed","No set price, suggest one"],["T.e.a.b.","To the highest bidder","Send your best offer"],["Ophalen","Pick up","You collect it yourself"],["Verzenden","Shipping","The seller can post it"],["Gratis af te halen","Free to collect","Nothing to pay, you pick it up"],["Zo goed als nieuw","As good as new","Barely used"],["Gebruikt","Used","Shows wear"],["Kopersbescherming","Buyer protection","A fee the buyer pays"]])
 + "<h2>Messages you can copy</h2><p>Most people reply fine in English. A Dutch first line often gets a quicker answer.</p>"
 + table(["Say this in Dutch","It means"],[["Hoi, is dit nog beschikbaar?","Hi, is this still available?"],["Wil je €… accepteren?","Would you accept €…?"],["Kan ik het vandaag ophalen?","Can I pick it up today?"],["Wil je het verzenden?","Would you ship it?"],["Werkt alles goed?","Does everything work?"]])
 + "<h2>Paying and shipping</h2>"
 + f'<p>When you use Verzending via Marktplaats (DHL, PostNL, Budbee or Brenger), <a href="{MPB}">buyer protection</a> is added: a percentage of the price, at least €0.59 and at most €20, plus €0.40 per payment request. The buyer pays it.</p>'
 + "<h2>Stay safe</h2>" + steps([("Stay inside Marktplaats","Keep chatting in Marktplaats, not on WhatsApp with a stranger."),("Check the link","Never pay through a link to another website."),("Never send a code","Do not share verification codes or bank logins with anyone."),("Look first","For expensive items, see them before you pay.")])
 + f'<h2>Selling on Marktplaats as an expat</h2><p>Many categories are free to list, others cost money per ad. See <a href="/reseller-tools/marktplaats-fees-explained">Marktplaats fees explained</a> (<a href="{MPK}" rel="noopener">official page</a>). Selling on more sites too? Omnivaleur can <a href="/crosslisting/marktplaats-to-vinted-crosslisting">copy your Marktplaats ads to Vinted</a>.</p>')

LINKS = [("Marktplaats: cost of listing", MPK), ("Marktplaats: buyer protection costs", MPB)]
TITLE = "Marktplaats in English: Open It Translated (2026)"
H1 = "Marktplaats in English: open it translated in one tap"
META = "Open Marktplaats in English with one tap, search with English words, and get the Dutch listing words and messages you need to buy or sell safely."
QUICK = "Marktplaats has no official English version. Open it through Google Translate with the button below, or use Translate in Chrome or Safari. Listings are in Dutch, so search with Dutch words, such as fiets for bike or bank for sofa."
TAKE = ["No language setting exists, on the website or in the app.", "Browser translation turns every page into English.", "Search with Dutch words to see far more listings.", "Buyer protection is paid by the buyer: €0.59 to €20 plus €0.40."]
FAQ = [("Is there an English version of Marktplaats?", "No. Use your browser's translate option or open the site through Google Translate."),
       ("Is there a Marktplaats English app?", "No, the official app is in Dutch. The website in Chrome or Safari can be translated."),
       ("Can I message sellers in English?", "Yes, many people in the Netherlands read English. A short Dutch first line helps."),
       ("Is Marktplaats free to use?", "Buying has no listing cost. Sellers list free in many categories and pay per ad in others."),
       ("Is Marktplaats the Dutch eBay?", "It is the Dutch classifieds site for new and second-hand items, with bids, pick-up and shipping.")]

def velden(rij):
    b = CSS + body + src(LINKS)
    nu = datetime.datetime.now(datetime.timezone.utc).isoformat()
    art = dict(rij.get("article_json_ld") or {})
    art.update({"headline": H1, "description": META, "dateModified": nu, "wordCount": woorden(b)})
    return dict(title=TITLE, h1=H1, meta_description=META, quick_answer=QUICK, takeaways=TAKE, body_html=b,
                faq=[{"question": q, "answer": a} for q, a in FAQ], article_json_ld=art, updated_at=nu)

if __name__ == "__main__":
    sys.path.insert(0, str(REPO))
    from dotenv import load_dotenv
    load_dotenv(REPO / ".env")
    from backend.database import get_db
    db = get_db()
    rij = db.table("content_pages").select("*").eq("language", "en").eq("slug", SLUG).execute().data[0]
    oud = Path(__file__).parent / (SLUG + ".json")
    if not oud.exists():
        oud.write_text(json.dumps(rij, ensure_ascii=False, indent=1, default=str))
    v = velden(rij)
    print(len(TITLE), len(META), woorden(v["body_html"]))
    if sys.argv[1:] == ["apply"]:
        db.table("content_pages").update(v).eq("id", rij["id"]).execute()
        print("OK", SLUG)
