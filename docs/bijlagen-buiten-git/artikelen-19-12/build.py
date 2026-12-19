# Bouwt de vier herschreven artikelen (19-12-2026). Gebruik: build.py preview|apply
import json, re, sys, datetime
from pathlib import Path

REPO = Path("/Users/danieldekoning/Projects/omnivaleur")
HIER = Path(__file__).parent

CSS = """<style>
.ov{margin:28px 0;font-size:15px;line-height:1.5}
.ov *{box-sizing:border-box}
.ov-box{border:1px solid #dfe6f5;border-radius:18px;padding:20px;background:#fff}
.ov-dark{background:#0A1B3A;color:#FAFBFD;border-radius:18px;padding:22px}
.ov-dark h3,.ov-dark p,.ov-dark label,.ov-dark strong{color:#FAFBFD;margin-top:0}
.ov-soft{background:#E8EEFB;border-radius:18px;padding:20px}
.ov-kicker{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#064BC7;margin:0 0 8px}
.ov-dark .ov-kicker{color:#86EFBA}
.ov-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:12px}
.ov-card{background:#fff;border:1px solid #dfe6f5;border-radius:14px;padding:16px;color:#0A1B3A}
.ov-card b.n{display:block;font-size:26px;line-height:1.15;color:#064BC7;margin-bottom:6px}
.ov-card strong{display:block;margin-bottom:4px}
.ov-steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:12px;counter-reset:s;padding:0;list-style:none}
.ov ul,.ov ol{padding-left:0}.ov-steps li::marker{content:''}.ov-steps li{list-style:none;counter-increment:s;background:#fff;border:1px solid #dfe6f5;border-radius:14px;padding:16px;margin:0;color:#0A1B3A}
.ov-steps li:before{content:counter(s);display:flex;width:30px;height:30px;border-radius:50%;background:#064BC7;color:#fff;font-weight:700;align-items:center;justify-content:center;margin-bottom:10px}
.ov-scroll{overflow-x:auto}
.ov table{width:100%;border-collapse:collapse;margin:0;font-size:14px}
.ov th,.ov td{padding:9px 10px;text-align:left;border-bottom:1px solid #e6ebf5;vertical-align:top}
.ov .heat{font-size:12px}.ov .heat th,.ov .heat td{text-align:center;padding:7px 2px;border:2px solid #fff}
.ov .heat th:first-child,.ov .heat td:first-child{text-align:left;white-space:nowrap}
.h3{background:#064BC7;color:#fff;font-weight:700}.h2{background:#9DB9F0;color:#0A1B3A}.h1{background:#E8EEFB;color:#0A1B3A}.h0{background:#f6f7fa;color:#8a93a8}
.ov select,.ov input{font:inherit;padding:10px 12px;border-radius:10px;border:1px solid #c5d0e8;background:#fff;color:#0A1B3A;width:100%}
.ov label{display:block;font-weight:700;font-size:13px;margin-bottom:6px}
.ov-out{margin-top:14px;background:#86EFBA;color:#0A1B3A;border-radius:12px;padding:14px 16px;font-size:17px;font-weight:700}
.ov-bar{display:grid;grid-template-columns:minmax(90px,150px) 1fr auto;gap:10px;align-items:center;margin:8px 0;color:#0A1B3A}
.ov-bar i{display:block;height:14px;border-radius:7px;background:#064BC7}
.ov-note{font-size:13px;color:#5B6B8C;margin:10px 0 0}
.ov-phone{max-width:290px;margin:0 auto;border:8px solid #0A1B3A;border-radius:34px;padding:16px;background:#fff;color:#0A1B3A}
.ov-phone .row{display:flex;justify-content:space-between;gap:8px;border:1px solid #e6ebf5;border-radius:12px;padding:10px 12px;margin:8px 0}
.ov-phone .btn2{display:block;text-align:center;background:#064BC7;color:#fff;border-radius:10px;padding:10px;font-weight:700;margin-top:8px}
@media(max-width:600px){.ov.ov-box{padding:10px}.ov th,.ov td{padding:7px 5px;font-size:12.5px;overflow-wrap:break-word;hyphens:auto}}
.ov figcaption{font-size:13px;color:#5B6B8C;text-align:center;margin-top:10px}
</style>"""


def cards(items):
    return '<div class="ov ov-grid">' + "".join(
        f'<div class="ov-card">{f"<b class=n>{n}</b>" if n else ""}<strong>{t}</strong>{d}</div>' for n, t, d in items) + "</div>"


def steps(items):
    return '<ol class="ov ov-steps">' + "".join(f"<li><strong>{t}</strong><br>{d}</li>" for t, d in items) + "</ol>"


def table(head, rows, cls=""):
    return (f'<div class="ov ov-box ov-scroll"><table class="{cls}"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
            + "</tbody></table></div>")


def src(links):
    return '<p class="ov-note">Sources, checked 19 December 2026: ' + " · ".join(
        f'<a href="{u}" rel="noopener">{t}</a>' for t, u in links) + "</p>"


PAGES = {}

# ------------------------------------------------------------ 1. best time
V409 = "https://www.vinted.com/help/409"
VFR = "https://company.vinted.com/fr/newsroom/10-ans-en-france"
VXMAS = "https://company.vinted.com/newsroom/festive-season-2026"

_blok = ["6–9", "9–12", "12–2", "2–6", "6–10", "Night"]
_score = {"Monday": [1, 1, 2, 1, 3, 0], "Tuesday": [1, 1, 2, 1, 3, 0], "Wednesday": [1, 1, 2, 1, 3, 0],
          "Thursday": [1, 1, 2, 1, 3, 0], "Friday": [1, 1, 2, 2, 1, 0], "Saturday": [1, 3, 2, 1, 1, 0],
          "Sunday": [1, 2, 2, 2, 3, 0]}
_lab = ["Skip", "OK", "Good", "Best"]
heat = ('<figure class="ov ov-box"><p class="ov-kicker">Posting heatmap · 6 AM to night, your buyer\'s local time</p><div class="ov-scroll"><table class="heat"><thead><tr><th>Day</th>'
        + "".join(f"<th>{b}</th>" for b in _blok) + "</tr></thead><tbody>"
        + "".join(f"<tr><td>{d[:3]}</td>" + "".join(f'<td class="h{s}">{_lab[s]}</td>' for s in sc) + "</tr>" for d, sc in _score.items())
        + "</tbody></table></div><figcaption>A starting plan based on when people are usually free, not on published Vinted sales data.</figcaption></figure>")

timer = """<div class="ov ov-dark" id="ov-timer"><p class="ov-kicker">Today's posting time</p><h3>When should you hit publish today?</h3>
<label for="ov-land">Where are most of your buyers?</label>
<select id="ov-land"><option value="Europe/London">United Kingdom or Ireland</option><option value="Europe/Amsterdam">Netherlands or Belgium</option><option value="Europe/Paris">France</option><option value="Europe/Berlin">Germany</option><option value="Europe/Madrid">Spain</option><option value="Europe/Rome">Italy</option><option value="Europe/Warsaw">Poland</option><option value="America/New_York">United States (East)</option><option value="America/Los_Angeles">United States (West)</option></select>
<div class="ov-out" id="ov-uit" aria-live="polite">Weekdays 7:00–9:00 PM, Sunday 7:00–9:30 PM.</div></div>
<script>(function(){var W={0:[19,21.5],1:[19,21],2:[19,21],3:[19,21],4:[19,21],5:[12,14],6:[10,12]};var sel=document.getElementById('ov-land'),out=document.getElementById('ov-uit');
function off(z,d){var p={};new Intl.DateTimeFormat('en-US',{timeZone:z,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}).formatToParts(d).forEach(function(x){p[x.type]=+x.value});return{p:p,ms:Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)-Math.floor(d.getTime()/60000)*60000}}
function show(){var now=new Date(),z=sel.value,n=off(z,now);for(var i=0;i<8;i++){var day=new Date(Date.UTC(n.p.year,n.p.month-1,n.p.day+i)),w=W[day.getUTCDay()];var a=new Date(day.getTime()+w[0]*36e5-n.ms),b=new Date(day.getTime()+w[1]*36e5-n.ms);if(b>now){var f=function(d){return d.toLocaleTimeString([], {hour:'numeric',minute:'2-digit'})};var wd=a.toLocaleDateString('en-GB',{weekday:'long'});out.textContent=(a<=now?'Now is a good time: post before '+f(b)+'.':(a.toDateString()===now.toDateString()?'Today':wd)+', '+f(a)+' to '+f(b)+' on your clock.');return}}}
try{var tz=Intl.DateTimeFormat().resolvedOptions().timeZone;for(var i=0;i<sel.options.length;i++)if(sel.options[i].value===tz)sel.selectedIndex=i}catch(e){}sel.onchange=show;show()})();</script>"""

PAGES["best-time-to-post-on-vinted"] = dict(
    title="Best Time to Post on Vinted in 2026: Days & Hours",
    h1="Best Time to Post on Vinted in 2026",
    meta="Post on Vinted on Sunday or weekday evenings, 7 to 9 PM. Day-by-day times, a heatmap, a tool for today and what Vinted has really published.",
    quick="The best time to post on Vinted in 2026 is Sunday evening from 7:00 to 9:30 PM, followed by Monday to Thursday from 7:00 to 9:00 PM, in your buyer's local time. On Saturday, try 10 AM to noon.",
    takeaways=["Sunday evening first, then Monday to Thursday evenings.",
               "Vinted has published one activity figure: in France (2023) members were most active from 6 PM and Sunday was the favourite day to buy.",
               "Vinted gives new listings extra visibility, so post when buyers are awake.",
               "Spread uploads over several evenings instead of adding everything at once."],
    body=cards([("7–9:30 PM", "Sunday", "The slot to use for your best items."),
                ("7–9 PM", "Monday to Thursday", "Steady evening browsing."),
                ("10–12", "Saturday", "Late morning, before people head out."),
                ("12–2 PM", "Friday", "Lunch break; Friday night is weaker.")])
    + timer +
    """<h2>Best time to post on Vinted by day</h2>
<p>Use the table as your first test. Times are in the buyer's time zone, not yours.</p>""" + heat +
    table(["Day", "Post between", "What to list"], [
        ["Monday", "7–9 PM", "Everyday clothing, kids' items"], ["Tuesday", "7–9 PM", "Basics and second tries"],
        ["Wednesday", "7–9 PM", "New batch of mid-price items"], ["Thursday", "7–9 PM", "Going-out and weekend outfits"],
        ["Friday", "12–2 PM", "Low-priced items"], ["Saturday", "10 AM–12", "Shoes, sportswear"],
        ["<strong>Sunday</strong>", "<strong>7–9:30 PM</strong>", "<strong>Your best and most expensive items</strong>"]])
    + f"""<h2>What Vinted itself says about timing</h2>
<p>Vinted does not publish a best time to post. It does publish how its recommendations work, and that explains why timing can matter.</p>"""
    + cards([("", "New listings get a push", f'Vinted says it promotes new listings and paid Bumps, and counts the <a href="{V409}">time since upload</a>.'),
             ("", "Early interest counts", "Views, favourites and clicks show how likely an item is to sell. Posting when buyers are online gives it a chance to collect them."),
             ("", "Big batches are spread out", "“Listing frequency” is a factor: when you upload many items at once, Vinted shows them to buyers proportionately."),
             ("", "The one activity figure", f'For France in 2023, Vinted reported members most active <a href="{VFR}">from 6 PM</a>, with Sunday the favourite day to buy.')])
    + """<p>Recency is only one factor. Filters, price, condition, photos and the description also decide who sees your item, so fix those first. Our guide on <a href="/reseller-tools/how-to-get-more-views-on-vinted">getting more views on Vinted</a> covers that.</p>
<h2>Best time to post on Vinted in the UK and Europe</h2>
<p>Selling across borders? 8 PM in Amsterdam, Paris or Berlin is 7 PM in London. UK sellers who want both audiences can post around 7 PM UK time.</p>"""
    + table(["Your buyers", "Sunday window, local", "Same moment in the UK"], [
        ["UK, Ireland", "7:00–9:30 PM", "7:00–9:30 PM"], ["NL, BE, FR, DE, ES, IT, PL", "7:00–9:30 PM", "6:00–8:30 PM"]])
    + """<h2>Times to avoid</h2>
<ul><li><strong>Midnight to 6 AM:</strong> your item uses up its first hours while buyers sleep.</li>
<li><strong>Friday night:</strong> many people are out.</li>
<li><strong>Any moment you cannot reply:</strong> a fast answer to a question or offer often matters more than the exact hour.</li></ul>
<h2>Season beats the clock</h2>
<p>A winter coat posted on a perfect Sunday in June still waits. List a few weeks before people need the item.</p>"""
    + table(["List it in", "What"], [["January–February", "Sportswear, spring jackets"], ["April–May", "Summer dresses, swimwear, festival outfits"],
            ["July–August", "School clothes, backpacks"], ["September–October", "Coats, boots, knitwear"], ["November", "Party wear, gifts"]])
    + f"""<p>Just after Christmas is busy: Vinted reports that relisted gifts in the week after Christmas 2025 were <a href="{VXMAS}">up 283%</a> on the week before. More listings also means more competition, so use your best photos that week.</p>
<h2>Best time to post by type of item</h2>
<p>Different buyers browse at different moments. Treat these as ideas to test, not as facts about Vinted.</p>"""
    + table(["Item", "Try", "Reason"], [["Kids' clothing", "Weekdays 8–10 PM", "Parents browse when the children are asleep"],
            ["Women's fashion", "Sunday evening", "Time to scroll and compare"], ["Sneakers and sportswear", "Saturday late morning", "Weekend plans and sport"],
            ["Designer and vintage", "Sunday evening, after payday", "Buyers think longer about higher prices"], ["Workwear", "Sunday or Monday evening", "The week is on people's minds"]])
    + """<h2>Payday: the timing most sellers forget</h2>
<p>Many people are paid around the end of the month. Keep your expensive items for the last weekend of the month and the first days of the new one, and use the middle of the month for cheaper basics.</p>
<h2>Find your own best time in two weeks</h2>"""
    + steps([("Prepare", "Photograph and describe items during the day, save them as drafts."),
             ("Split", "Post similar items in two slots, for example Sunday 7 PM and Tuesday 12 PM."),
             ("Count", "After 48 hours, note views, favourites and offers per item."),
             ("Keep the winner", "After two weeks, move most uploads to the slot that did better.")])
    + """<p>Selling the same items on other marketplaces too? Cross-listing with <a href="/crosslisting/vinted-to-ebay">Vinted to eBay</a> or Marktplaats reaches buyers who are not on Vinted at all, whatever the hour.</p>""",
    links=[("Vinted: recommended content", V409), ("Vinted press release, France 2023", VFR), ("Vinted festive research 2026", VXMAS)],
    faq=[("What is the best time to post on Vinted?", "Sunday between 7:00 and 9:30 PM in your buyer's time zone, then Monday to Thursday between 7:00 and 9:00 PM."),
         ("What is the best time to post on Vinted today?", "On Monday to Thursday post between 7 and 9 PM, on Friday around lunch, on Saturday late morning and on Sunday evening."),
         ("Is Sunday the best day to post on Vinted?", "It is the best day to start with. Vinted reported Sunday as the favourite buying day in France in 2023; it has not published the same figure for other countries."),
         ("What is the best time on Saturday to post on Vinted?", "Late morning, between 10 AM and noon."),
         ("Does the time you post on Vinted really matter?", "A little. Vinted promotes new listings and looks at time since upload, but photos, price, category and description matter more."),
         ("Should I upload everything at once?", "No. Vinted says listing frequency affects how a large batch is shown. A few items each evening is safer."),
         ("Can you schedule posts on Vinted?", "Vinted offers no scheduling button for private sellers. Save drafts during the day and publish them in the evening."),
         ("Does deleting and re-uploading an item help?", "Vinted promises nothing about this, and listing the same item twice is against its rules. Improve the photos or price first.")],
    hero=dict(goed=[(0, 3), (1, 3), (2, 3), (3, 3), (4, 2), (5, 1), (6, 1), (6, 3)]))

# ------------------------------------------------------------ 2. fees
MPK = "https://help.marktplaats.nl/s/article/wat-kost-het-plaatsen-van-een-advertentie"
MPL = "https://help.marktplaats.nl/file-asset/Tarievenoverzicht_particuliere_verkoper"
MPO = "https://help.marktplaats.nl/s/article/omhoogbellen-omhoogplaatsen-en-dagtopper"
MPB = "https://help.marktplaats.nl/s/article/kosten-kopersbescherming"
VFEE = "https://www.vinted.co.uk/help/342-buyer-protection"

checker = """<div class="ov ov-dark" id="ov-mp"><p class="ov-kicker">Fee checker · 1,883 categories</p><h3>Is your Marktplaats category free?</h3>
<label for="ov-q">Type what you sell (English or Dutch)</label><input id="ov-q" type="search" placeholder="e.g. iphone, jacket, bicycle, sofa" autocomplete="off">
<div id="ov-r" aria-live="polite" style="margin-top:12px"></div></div>
<script>(function(){var q=document.getElementById('ov-q'),r=document.getElementById('ov-r'),data=null,
EN={bike:'fiets',bicycle:'fiets',sofa:'bankstel',couch:'bankstel',chair:'stoel',table:'tafel',wardrobe:'kast',jacket:'jassen',coat:'jassen',shoes:'schoenen',dress:'jurken',jeans:'spijkerbroeken',shirt:'shirts',clothes:'kleding',clothing:'kleding',book:'boeken',books:'boeken',phone:'telefoons',laptop:'laptops',washing:'wasmachines',fridge:'koelkasten',watch:'horloges',bag:'tassen',toys:'speelgoed',camera:'camera',records:'vinyl',garden:'tuin',car:'auto'};
function load(){if(data)return Promise.resolve();return fetch('/assets/data/marktplaats-tarieven.json').then(function(x){return x.json()}).then(function(j){data=j})}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function run(){var t=q.value.trim().toLowerCase();if(t.length<2){r.innerHTML='';return}load().then(function(){var words=t.split(/\\s+/).map(function(w){return EN[w]||w});
var hit=data.filter(function(d){var s=(d[0]+' '+d[1]).toLowerCase();return words.every(function(w){return s.indexOf(w)>-1})}).slice(0,8);
r.innerHTML=hit.length?hit.map(function(d){var p=d[2]?'\\u20ac'+d[2].toFixed(2)+' per ad, 4 weeks'+(d[3]?' (price list: '+d[3]+' free)':''):'Free';return '<div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;background:#fff;color:#0A1B3A;border-radius:10px;padding:10px 12px;margin-top:6px"><span>'+esc(d[0]+' > '+d[1])+'</span><strong style="color:'+(d[2]?'#0A1B3A':'#0f7a46')+'">'+p+'</strong></div>'}).join(''):'No match. Try the Dutch word, or check the price list below.'})}
q.addEventListener('input',run);q.addEventListener('focus',load)})();</script>"""


def bars(rows):
    top = max(v for _, v in rows)
    return '<figure class="ov ov-box"><p class="ov-kicker">Share of subcategories that are free for private sellers</p>' + "".join(
        f'<div class="ov-bar"><span>{n}</span><span><i style="width:{max(v, 1) / top * 100:.0f}%"></i></span><strong>{v}%</strong></div>' for n, v in rows) \
        + "<figcaption>Counted by us from Marktplaats' price list for private sellers.</figcaption></figure>"


def _aandeel():
    d = json.loads((REPO / "frontend/assets/data/marktplaats-tarieven.json").read_text())
    def pct(namen):
        s = [r for r in d if r[0] in namen]
        return round(100 * sum(1 for r in s if not r[2]) / len(s))
    return [("Clothing", pct({"Kleding | Dames", "Kleding | Heren"})), ("Books", pct({"Boeken"})), ("Games", pct({"Spelcomputers en Games"})),
            ("Home", pct({"Huis en Inrichting"})), ("Electronics", pct({"Audio, Tv en Foto", "Computers en Software", "Telecommunicatie"})),
            ("Bikes & mopeds", pct({"Fietsen en Brommers"})), ("DIY", pct({"Doe-het-zelf en Verbouw"})), ("Appliances", pct({"Witgoed en Apparatuur"}))]


PAGES["marktplaats-fees-explained"] = dict(
    title="Marktplaats Fees 2026: What's Free and What You Pay",
    h1="Marktplaats Fees Explained (2026): What's Free and What You Pay",
    meta="Most Marktplaats ads are free. Search 1,883 categories, see real listing prices, promotion costs and buyer protection fees for 2026.",
    quick="For private sellers, placing an ad on Marktplaats is free in 1,314 of the 1,883 subcategories on its price list, including all clothing and books. In the other 569 you pay per ad for 4 weeks, sometimes after one or two free ads. Buyer protection is paid by the buyer.",
    takeaways=["Clothing, books, games and records are free to list.",
               "Paid categories cost from €0.60 per ad for 4 weeks; phones, laptops and bikes are often free only for the first one or two.",
               "Promotion (Omhoogplaatsen, Dagtopper) is optional; the price depends on category and duration.",
               "The buyer pays buyer protection (€0.59 to €20) plus a €0.40 service fee."],
    body=cards([("€0", "Ad in a free category", "Most of Marktplaats, including clothing."), ("€0.60+", "Ad in a paid category", "Per ad, for 4 weeks, VAT included."),
                ("€1.90", "Omhoogbellen", "Bump by phone call, Netherlands only."), ("€0.59–20", "Buyer protection", "Paid by the buyer, not by you.")])
    + checker + f"""<h2>Which categories are free on Marktplaats?</h2>
<p>Marktplaats writes that you can place ads for free in many categories, that some categories are paid per ad, and that free categories can have a <a href="{MPK}">limit on active ads</a>. If a category is paid, the listing form says “Dit is een betaalde categorie” (this is a paid category) at the top. No message means no listing fee.</p>"""
    + bars(_aandeel())
    + "<h2>What does a paid Marktplaats ad cost?</h2><p>These prices come from the official price list for private sellers. Each is per ad, for four weeks.</p>"
    + table(["What you sell", "Price per ad", "Free ads first"], [
        ["iPhone", "€3.10", "2"], ["MacBook", "€6.30", "2"], ["Windows laptop", "€2.10", "2"], ["iPad", "€1.90", "2"],
        ["Racing bicycle", "€5.50", "1"], ["Washing machine", "€2.70", "1"], ["Coffee machine", "€0.80", "1"], ["Acoustic guitar", "€1.30", "1"]])
    + f"""<p class="ov-note">Full list: <a href="{MPL}" rel="noopener">tariff overview for private sellers</a> (spreadsheet, Dutch). Businesses have their own price list.</p>
<h2>What do promotions cost?</h2>
<p>New ads sit at the top of their category and sink as others arrive. You can pay to move up again. Nothing here is required.</p>"""
    + table(["Option", "What happens", "Price"], [
        ["Omhoogplaatsen", "Your ad goes back to the top, then sinks again", "Depends on period and category; shown before you pay"],
        ["Omhoogbellen", "Same effect, paid by calling 0900-4111111 (NL only)", "€1.90 per call"],
        ["Dagtopper", "Stays above normal ads for 1, 3 or 7 days", "Depends on period and category"]])
    + f"""<p>Marktplaats itself notes that the effect of a bump is <a href="{MPO}">temporary</a>. Spend it on items with enough margin, after you have fixed the title, photos and price.</p>
<h2>What does the buyer pay?</h2>
<p>With Verzending via Marktplaats (DHL, PostNL, Budbee, Brenger), <a href="{MPB}">buyer protection</a> is added by default. The buyer pays a percentage of the price, at least €0.59 and at most €20, plus a service fee of €0.40 per payment request. Read <a href="/reseller-tools/how-does-marktplaats-buyer-protection-work">how buyer protection works</a>.</p>
<h2>What you really keep: an example</h2>"""
    + table(["Selling a used laptop for €150", "Amount"], [["Sale price", "€150.00"], ["Listing fee (your 3rd Windows laptop)", "− €2.10"],
            ["Packaging", "− €2.00"], ["Purchase price", "− €90.00"], ["<strong>Your profit</strong>", "<strong>€55.90</strong>"]])
    + """<p>Run your own numbers in the <a href="/tools/profit-margin-calculator">profit margin calculator</a>.</p>
<h2>Marktplaats compared with Vinted</h2>"""
    + table(["", "Marktplaats", "Vinted"], [["Listing", "Free in most categories", "Free"], ["Selling fee for private sellers", "Listing fee in paid categories", "None"],
            ["Buyer pays", "Buyer protection + €0.40", "Vinted fee on each order"], ["Paid visibility", "Omhoogplaatsen, Dagtopper", "Bumps, Showcase"]])
    + """<p>For clothing both are free to list, so many sellers use both. See <a href="/crosslisting/marktplaats-to-vinted">Marktplaats to Vinted cross-listing</a>, and remove items quickly once sold to <a href="/reseller-tools/how-to-avoid-selling-the-same-item-twice">avoid selling them twice</a>.</p>
<h2>Five ways to pay less on Marktplaats</h2>"""
    + steps([("Check the category first", "A logical free category can exist next to a paid one. Only use a category that really fits your item."),
             ("Use your free ads well", "In limited categories, put your highest-margin item in the free slot."),
             ("Fix before you promote", "Better photos and a clear title cost nothing."),
             ("Price for offers", "Buyers often negotiate, so leave some room."),
             ("Remove sold items", "Do not pay to promote something that is already gone.")])
    + """<h2>Tax and reporting</h2>
<p>A platform has to report sellers who reach 30 sales or go over €2,000 a year (DAC7). That is reporting, not a tax. Selling your own used things is different from buying to resell; see the <a href="/reseller-tools/belastingdienst-second-hand-selling-rules-netherlands">Dutch rules for second-hand sellers</a>.</p>""",
    links=[("Marktplaats: cost of placing an ad", MPK), ("Price list", MPL), ("Promotions", MPO), ("Buyer protection costs", MPB)],
    faq=[("Is Marktplaats free for sellers?", "Placing an ad is free in most categories. In 569 of 1,883 subcategories private sellers pay per ad for 4 weeks, sometimes after one or two free ads."),
         ("Does Marktplaats take commission?", "Private sellers pay a listing fee only in paid categories, plus optional promotion. Buyer protection is paid by the buyer."),
         ("Is it free to sell clothes on Marktplaats?", "Yes. Every women's and men's clothing subcategory on the private price list is free."),
         ("What does Omhoogplaatsen cost?", "It depends on the category and period; you see the price before you pay. Bumping by phone (Omhoogbellen) costs €1.90 per call in the Netherlands."),
         ("Who pays buyer protection on Marktplaats?", "The buyer: a percentage of the price between €0.59 and €20, plus €0.40 per payment request."),
         ("How do I know a category is paid?", "While placing the ad you see the message “Dit is een betaalde categorie” at the top of the page.")],
    hero=dict(rijen=[("Clothing and books", True, "Free to list"), ("Phones and laptops", False, "Often first 2 ads free"), ("Buyer protection", False, "Paid by the buyer")]))

# ------------------------------------------------------------ 3. bundles
VB = "https://www.vinted.co.uk/help/260-buying-a-bundle"
VD = "https://www.vinted.co.uk/help/422-set-up-a-discount-for-your-closet"
VS = "https://www.vinted.co.uk/help/257-selling-multiple-items-as-a-set"

phone = ('<figure class="ov"><div class="ov-phone"><strong>Your bundle · 3 items</strong>'
         '<div class="row"><span>Denim jacket</span><b>£25.00</b></div><div class="row"><span>Graphic T-shirt</span><b>£12.00</b></div>'
         '<div class="row"><span>Chinos</span><b>£18.00</b></div><div class="row"><span>10% bundle discount</span><b>− £5.50</b></div>'
         '<div class="row"><span><strong>Bundle price</strong></span><b>£49.50</b></div><span class="btn2">Buy now</span></div>'
         '<figcaption>Illustration of a bundle before the Vinted fee and postage.</figcaption></figure>')

calc = """<div class="ov ov-dark"><p class="ov-kicker">Bundle calculator</p><h3>What do you get, and what does the buyer pay?</h3>
<div class="ov-grid"><div><label for="ov-p">Item prices (£), separated by spaces</label><input id="ov-p" value="25 12 18" inputmode="decimal"></div>
<div><label for="ov-d">Your bundle discount (%)</label><input id="ov-d" type="number" min="0" max="90" value="10"></div></div>
<div class="ov-out" id="ov-bu" aria-live="polite">You get £49.50.</div></div>
<script>(function(){var p=document.getElementById('ov-p'),d=document.getElementById('ov-d'),o=document.getElementById('ov-bu');
function m(x){return '\\u00a3'+x.toFixed(2)}
function run(){var a=p.value.replace(/,/g,'.').split(/[^0-9.]+/).map(Number).filter(function(x){return x>0});if(!a.length){o.textContent='Enter at least one price.';return}
var s=a.reduce(function(x,y){return x+y},0),k=Math.min(Math.max(+d.value||0,0),90),b=a.length>1?s*(1-k/100):s;
o.textContent='You get '+m(b)+'. Buyer pays about '+m(b*1.03+.3)+' to '+m(b*1.08+.8)+' plus postage.'}
p.oninput=run;d.oninput=run;run()})();</script>"""

PAGES["how-to-create-bundles-on-vinted"] = dict(
    title="How to Make a Bundle on Vinted (Buyers & Sellers, 2026)",
    h1="How to Create a Bundle on Vinted (2026): Buyer and Seller Steps",
    meta="Make a Vinted bundle in 3 taps, set a bundle discount as a seller, and check the limits, parcel size and refunds. With a bundle calculator.",
    quick="To create a bundle on Vinted, open an item or the seller's profile, press Create bundle, add the items, press Review bundle and choose Buy now, Ask seller or Make an offer. Sellers set the discount under Settings > Bundle discounts.",
    takeaways=["The buyer builds the bundle; the seller only sets the discount.",
               "Up to 100 items in one bundle order, all from one seller.",
               "Parcel size is selected automatically from the number and type of items.",
               "If one item is significantly not as described, the buyer returns just that item."],
    body=phone + """<h2>How to create a bundle on Vinted as a buyer</h2>"""
    + steps([("Open the seller", "Start on one of their items or on their profile."), ("Create bundle", "Press Create bundle next to Shop bundles."),
             ("Add items", "The price updates at the bottom. Your favourites from this seller show first."),
             ("Review and choose", "Press Review bundle, then Buy now, Ask seller or Make an offer.")])
    + f"""<p>The Vinted fee and postage are added on top of the bundle price. After payment every item is marked as sold automatically. Source: <a href="{VB}">Vinted, buying a bundle</a>.</p>
<h2>How to set a bundle discount as a seller</h2>"""
    + steps([("Profile", "Tap your profile icon."), ("Settings", "Open Settings."), ("Bundle discounts", "Choose it from the list and switch it on."),
             ("Pick the discount", "Set what you offer. Choose “—” for a number of items you do not want to discount.")])
    + f"""<p>Only standard sellers can offer a discount; Vinted Pro sellers can sell bundles without one. See <a href="{VD}">Vinted's discount instructions</a>.</p>
<h2>How much discount should you give?</h2>
<p>This is our suggestion, not a Vinted rule. Start small and raise it if buyers rarely bundle.</p>"""
    + table(["Items", "Starting point", "Why"], [["2", "5–10%", "Enough to make a second item tempting"], ["3", "10–15%", "Saves you two parcels"],
            ["5 or more", "15–20%", "Clears slow stock in one go"]]) + calc
    + """<p>The calculator uses the UK Vinted fee, usually 3% to 8% of the price plus £0.30 to £0.80, shown exactly at checkout.</p>
<h2>Why one bundle is cheaper for the buyer</h2>"""
    + table(["Three items", "Bought separately", "As a bundle"], [["Parcels and postage", "3×", "1×"], ["Fixed part of the Vinted fee", "3×", "1×"],
            ["Bundle discount", "None", "If the seller offers it"], ["Parcels you pack", "3", "1"]])
    + f"""<h2>What happens after the order?</h2>
<p>The parcel size is chosen automatically based on the type and number of items. If it has to change, the buyer sends a request and you pick a suitable size so they can complete the purchase. After payment you get the shipping label. Pack everything in one sturdy parcel and take a photo of the contents before you close it.</p>
<h2>Bundle offers: how to negotiate</h2>
<p>A buyer can press Make an offer on the whole bundle. You can accept, decline or propose another price. Before you answer, work out your lowest total with the <a href="/reseller-tools/how-to-price-second-hand-items">pricing guide</a>, not item by item.</p>
<h2>Limits and refunds</h2>"""
    + cards([("100", "Items per bundle", "All from the same seller."), ("1", "At a time", "Heavy or bulky items and items bought with verification cannot be bundled."),
             ("£120", "From the US", "International bundles: £120 from the US, £110 from Australia."), ("↩", "Refunds", "Return only the items that are significantly not as described.")])
    + f"""<h2>How to get more bundle orders</h2>"""
    + cards([("", "Say it in your description", "“Buying more than one item? Make a bundle and save.”"),
             ("", "List items that go together", "Same size, same style, same child's age."),
             ("", "Keep your wardrobe current", "Sold or hidden items make a bundle harder to build."),
             ("", "Answer offers quickly", "A buyer who is building a bundle is ready to pay now.")])
    + """<h2>Packing checklist for a bundle</h2>
<ul><li>Count the items against the order before you close the parcel.</li><li>Fold each item and wrap shoes separately.</li><li>Use one waterproof bag or a box that fits the chosen parcel size.</li><li>Photograph the contents and the label.</li></ul>
<h2>Selling a set instead of a bundle</h2>
<p>Want to decide the combination yourself? List up to <a href="{VS}">5 items as one set</a>. The first photo shows everything in one picture (no collage), the other photos show each item, and you cannot list those items separately at the same time.</p>
<h2>Selling on more platforms? Watch bundles closely</h2>
<p>A bundle can sell three items at once. If they are also on Marktplaats or eBay, remove all three there straight away so nobody else buys them. Here is how to <a href="/reseller-tools/how-to-avoid-selling-the-same-item-twice">avoid selling the same item twice</a>.</p>""",
    links=[("Buying a bundle", VB), ("Bundle discounts", VD), ("Sets", VS)],
    faq=[("Why can't I create a bundle on Vinted?", "You can only bundle items from one seller. Heavy or bulky items and items bought with verification have to be bought one at a time."),
         ("Can a seller create a bundle for a buyer?", "No, the buyer builds the bundle. As a seller you can list up to 5 items together as one set."),
         ("Do bundles save on Vinted postage?", "Yes. You pay postage for one order instead of one per item."),
         ("How many items can be in a Vinted bundle?", "Up to 100 items in one bundle order."),
         ("Can I make an offer on a bundle?", "Yes. After Review bundle, choose Make an offer. The seller can accept, decline or propose another price."),
         ("Can I return one item from a bundle?", "If an item is significantly not as described, you return that item and keep the rest. Partial refunds while keeping the item are not possible.")],
    hero=dict(stappen=["Open the seller's profile", "Press Create bundle", "Add the items", "Review and buy"]))

# ------------------------------------------------------------ 4. Belgium
BEV = "https://fin.belgium.be/nl/particulieren/belastingaangifte/inkomsten/verkoop"
BED = "https://fin.belgium.be/nl/particulieren/belastingaangifte/inkomsten/dac7"
BEW = "https://www.pwc.be/en/news-publications/news/2026/belgian-personal-income-tax-reform-adopted.html"
BEK = "https://finance.belgium.be/en/enterprises/vat/vat-obligation/vat-exemption-scheme-small-businesses"

quiz = """<div class="ov ov-dark" id="ov-be"><p class="ov-kicker">30-second check</p><h3>Do you need to declare your sales?</h3>
<div class="ov-grid"><div><label for="ov-a">What are you selling?</label><select id="ov-a"><option value="0">My own or my children's things</option><option value="1">Things I bought to resell</option></select></div>
<div><label for="ov-b">How do you do it?</label><select id="ov-b"><option value="0">Now and then, no setup</option><option value="1">Often, large amounts or organised</option></select></div></div>
<div class="ov-out" id="ov-c" aria-live="polite">Own things: in most cases you declare nothing.</div></div>
<script>(function(){var a=document.getElementById('ov-a'),b=document.getElementById('ov-b'),c=document.getElementById('ov-c');
function run(){c.textContent=a.value==='0'?(b.value==='0'?'Own things: in most cases you declare nothing.':'Own things are normally private. With this volume, check that it is still normal management of your own belongings.'):(b.value==='0'?'Declare it as miscellaneous income (diverse inkomsten), in principle taxed at 33% after costs. Check VAT too.':'This is likely professional income: register as self-employed, declare it at the normal progressive rates and deal with VAT.')}
a.onchange=run;b.onchange=run;run()})();</script>"""

vat = """<div class="ov ov-dark"><p class="ov-kicker">Margin scheme calculator</p><h3>VAT on one second-hand item</h3>
<div class="ov-grid"><div><label for="ov-in">You bought it for (€)</label><input id="ov-in" type="number" value="40" min="0"></div><div><label for="ov-vk">You sell it for (€)</label><input id="ov-vk" type="number" value="90" min="0"></div></div>
<div class="ov-out" id="ov-btw" aria-live="polite">VAT due: €8.68</div></div>
<script>(function(){var i=document.getElementById('ov-in'),v=document.getElementById('ov-vk'),o=document.getElementById('ov-btw');
function run(){var m=Math.max((+v.value||0)-(+i.value||0),0),t=m-m/1.21;o.textContent='Margin €'+m.toFixed(2)+', VAT due €'+t.toFixed(2)+' (on the full price it would be €'+((+v.value||0)-(+v.value||0)/1.21).toFixed(2)+').'}
i.oninput=run;v.oninput=run;run()})();</script>"""

PAGES["second-hand-sales-tax-belgium"] = dict(
    title="Selling Second-Hand in Belgium: Do You Owe Tax? (2026)",
    h1="Second-Hand Sales Tax in Belgium (2026): Do You Owe Tax?",
    meta="Selling your own things in Belgium is usually tax-free. Buying to resell is not. Check the 33% rule, the €2,000 limit, DAC7 and VAT in 30 seconds.",
    quick="In Belgium you normally pay no tax when you sell your own used things. If you buy things to resell them, you must declare the income: occasional profit is in principle taxed at 33%, regular organised selling is professional income. The platform report at 30 sales or €2,000 is not a tax.",
    takeaways=["Your own clothes, furniture or children's things: normally nothing to declare.",
               "Bought to resell: declare it, even below the DAC7 limits.",
               "DAC7: platforms report you above €2,000 and/or from 30 sales per year and per platform.",
               "VAT: small businesses up to €25,000 turnover can use the exemption scheme."],
    body=cards([("€0", "Own things", "Normal management of your private property."), ("33%", "Occasional reselling", "Miscellaneous income, after costs."),
                ("30 / €2,000", "Platform report", "Information to the tax office, not a tax."), ("€25,000", "VAT exemption", "Turnover limit for small businesses.")])
    + quiz + f"""<h2>Do private sellers in Belgium pay tax on second-hand sales?</h2>
<p>No, in most cases. The FPS Finance says that if you sell personal things, such as your own or your children's clothes, you do <a href="{BEV}">not have to declare the income</a>. It falls under normal management of your private property.</p>
<h2>Three examples</h2>"""
    + cards([("", "Clearing out the attic", "Els sells 45 of her own things for €900. Private sale. Vinted may report her because it is 30 sales or more, but that alone creates no tax."),
             ("", "A flea market flip", "Sam buys a chair for €40 to sell it for €90. That profit must be declared, however small."),
             ("", "A weekly side business", "Noor sources clothes every week and keeps stock. This looks like professional income: register first.")])
    + """<h2>When is reselling taxable?</h2>
<p>The line is why you bought the item. Buying at flea markets to sell online at a higher price must be declared.</p>"""
    + table(["Your situation", "Type of income", "Tax", "Where in the return"], [
        ["Own belongings", "Normal private management", "None", "Not declared"],
        ["Bought to resell, occasional, no organisation", "Miscellaneous income", "In principle 33% after costs", "Part 2, box XV, code 1200/2200"],
        ["Repeated, frequent, large amounts, organised", "Professional income", "Progressive rates after costs", "Part 2, box XVII, code 1600/2600"]])
    + f"""<h2>What about the €2,000 rule from 2026?</h2>
<p>The personal income tax reform adopted in July 2026 adds a fixed presumption: private transactions that yield no more than €2,000 are always treated as normal management of private assets (<a href="{BEW}">PwC summary</a>). Two cautions. The FPS Finance pages we checked still explain the rule by why you bought the item, and the reform's exact start year for this rule is described differently by different firms. Buying stock to resell and counting on this limit is risky: ask an accountant first.</p>
<h2>DAC7: when do Vinted and 2dehands report you?</h2>
<p>A platform must send your details to the FPS Finance if, per year and per platform, you have <a href="{BED}">more than €2,000 in sales and/or 30 sales or more</a>. It sends your identity data, bank account, number of sales, income and fees.</p>"""
    + cards([("", "Below the limits", "You may still have to declare, for example if you resell for profit."),
             ("", "Above the limits", "You do not automatically owe tax. Selling your own things stays private."),
             ("", "Where you see it", "MyMinfin > Mijn documenten.")])
    + """<p>More detail in <a href="/reseller-tools/belgian-tax-rules-for-selling-on-vinted">Belgian tax rules for selling on Vinted</a>.</p>
<h2>Registering as a reseller</h2>"""
    + steps([("Business number", "Register at an enterprise counter (ondernemingsloket) for an ondernemingsnummer."),
             ("Social insurance", "Join a social insurance fund, also as a side activity."),
             ("VAT", "Choose the small business exemption or normal VAT with the margin scheme."),
             ("Records", "Log every purchase and sale from day one.")])
    + f"""<h2>VAT: the small business exemption</h2>
<p>With turnover up to €25,000 a year (excluding VAT) you can use the <a href="{BEK}">exemption scheme</a>: you charge no VAT and you deduct none. It counts turnover, not profit. Going over by more than 10% ends the exemption from the sale that crosses the line.</p>
<h2>VAT: the margin scheme for used goods</h2>
<p>Do you charge VAT and buy from private people? Then article 58 §4 of the VAT code lets you pay VAT on your margin instead of the full price.</p>""" + vat
    + """<p>State on the invoice “Bijzondere regeling – Gebruikte goederen” (or the French equivalent) and show no separate VAT amount. The scheme does not apply to goods you bought with deductible VAT.</p>
<h2>Which records to keep</h2>"""
    + table(["Record", "What goes in it"], [["Purchase register", "Date, seller, description, price of each purchase"],
            ["Purchase note", "For a private seller without invoice, signed"], ["Sales records", "Platform, date, price, fees"],
            ["How long", "VAT records are generally kept for 10 years"]])
    + """<p>Selling on several platforms makes these records harder to keep straight. Keep one stock list, whether it is a spreadsheet (<a href="/reseller-tools/how-to-avoid-selling-the-same-item-twice">how to avoid double sales</a>) or one dashboard.</p>
<p class="ov-note">This page is general information, not tax advice for your situation.</p>""",
    links=[("FPS Finance: selling goods", BEV), ("FPS Finance: DAC7", BED), ("PwC: tax reform adopted", BEW), ("FPS Finance: VAT exemption", BEK)],
    faq=[("Do I pay tax on Vinted sales in Belgium?", "Not normally if you sell your own things. If you buy items to resell them, you must declare the income."),
         ("What is the €2,000 limit in Belgium?", "Two things: platforms report you above €2,000 of sales (DAC7), and the 2026 tax reform presumes private transactions up to €2,000 are normal private management."),
         ("Do I have to declare if I stay under 30 sales?", "Possibly. The limits only decide when the platform reports you, not whether income is taxable."),
         ("How much tax on occasional reselling?", "Occasional profit is in principle taxed separately at 33%, after deducting costs."),
         ("When do I need to register as self-employed?", "When you resell repeatedly, often or in an organised way, the income is professional."),
         ("Do I need to charge VAT?", "Check as soon as you trade. Small businesses up to €25,000 turnover can use the exemption; otherwise the margin scheme often applies to used goods.")],
    hero=None)


def bouw(slug):
    p = PAGES[slug]
    return CSS + p["body"] + src(p["links"])


def woorden(html):
    return len(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script).*?</\1>", " ", html)).split())


def velden(slug, rij):
    p = PAGES[slug]
    body = bouw(slug)
    nu = datetime.datetime.now(datetime.timezone.utc).isoformat()
    art = dict(rij.get("article_json_ld") or {})
    art.update({"headline": p["h1"], "description": p["meta"], "dateModified": nu, "wordCount": woorden(body)})
    w = dict(title=p["title"], h1=p["h1"], meta_description=p["meta"], quick_answer=p["quick"], takeaways=p["takeaways"],
             body_html=body, faq=[{"question": q, "answer": a} for q, a in p["faq"]], article_json_ld=art, updated_at=nu)
    if slug != "second-hand-sales-tax-belgium":
        w["featured_image_url"] = f"https://omnivaleur.com/assets/blog/scene/{slug}.jpg?v=2"
        art["image"] = w["featured_image_url"]
    return w


if __name__ == "__main__":
    for s, p in PAGES.items():
        print(s, len(p["title"]), len(p["meta"]), woorden(bouw(s)), "woorden")
    if sys.argv[1:] == ["apply"]:
        sys.path.insert(0, str(REPO))
        from dotenv import load_dotenv
        load_dotenv(REPO / ".env")
        from backend.database import get_db
        db = get_db()
        for s in PAGES:
            rij = db.table("content_pages").select("*").eq("language", "en").eq("slug", s).execute().data[0]
            db.table("content_pages").update(velden(s, rij)).eq("id", rij["id"]).execute()
            print("OK", s)
