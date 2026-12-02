"""python deliver_c.py <weekmap>: kopieert out/<naam>.mp4 naar ~/Downloads/omnivaleur-nl-week49/ en schrijft per video een .txt (voice-over, bijschrift, hashtags, titel, vastgepinde reactie, plaatstijd, hypothese, AI-label)."""
import json, os, shutil
S = json.load(open('week49c-scripts.json'))
M = {
 'bruiloft': dict(nr=1, stijl='Pixar-achtig 3D', haak='Ja ik wil... allebei.', cap='Hij verkocht nog even een jas tijdens zijn eigen bruiloft. Eén keer plaatsen, overal live: verkocht op de ene, weg op de andere. 7 dagen gratis, link in bio.', titel='Verkocht tijdens zijn bruiloft: dubbel verkocht voorkomen (Vinted & Marktplaats)', pin='Wie heeft ooit iets dubbel verkocht? Vertel je ergste verhaal.', tijd='do 3 dec 18:30 (Instagram, TikTok), YouTube Shorts 12:00', hyp='Dubbel verkocht is de grootste pijn van meerdere-kanalen-verkopers; het absurde bruiloftsmoment geeft deelbaarheid ("stuur dit naar die ene reseller").'),
 'huisarts': dict(nr=2, stijl='vlak 2D vector', haak='Mijn duim, dokter. Van kopiëren en plakken.', cap='Duimkramp van kopiëren en plakken? Vijftig advertenties, vier apps, elke week. Eén keer plaatsen, overal live. 7 dagen gratis, link in bio.', titel='Duimkramp van advertenties plakken? Verkopen op meerdere platforms', pin='Hoeveel advertenties plak jij per week? Eerlijk zijn.', tijd='vr 4 dec 12:00 (alle drie)', hyp='Concreet getal (50 x 4 = 200 keer plakken) plus herkenbare pijn; kort en snel (20 s) voor kijktijd.'),
 'hond': dict(nr=3, stijl='klei (Aardman)', haak='Dag drie. Hij heeft me nog steeds niet uitgelaten.', cap='Bobbie wacht al twee uur op zijn wandeling terwijl baas advertenties plakt. Eén keer plaatsen, overal live. Zeven dagen gratis, link in bio.', titel='Bobbie wacht op zijn wandeling (reseller humor)', pin='Tag een reseller die zijn hond vergeet uit te laten.', tijd='za 5 dec 10:00 (alle drie)', hyp='Dier als verteller is zacht en deelbaar (tag-reacties); test of een lichter, niet-zakelijk format meer reacties geeft dan de pijn-haken.'),
 'oma': dict(nr=4, stijl='anime / Ghibli', haak='Oma, wat doe je op je telefoon? Ik verkoop de zolder.', cap='Oma verkoopt de hele zolder, op drie platforms tegelijk. Eén keer plaatsen en het staat overal. 7 dagen gratis, link in bio.', titel='Oma verkoopt de zolder op Marktplaats, Vinted en eBay', pin='Wat is het gekste wat jij ooit van zolder hebt verkocht?', tijd='zo 6 dec 18:30 (Instagram, TikTok), YouTube Shorts 12:00', hyp='Oma-humor valt buiten de reseller-bubbel (breder bereik); de oplossing blijft zichtbaar in de kaart "Eén keer plaatsen". Test van bereik versus aanmeldingen.')}
tags = '#vinted #marktplaats #2dehands #reselling #vintedtips #bijverdienen #omnivaleur'
out = os.path.expanduser('~/Downloads/omnivaleur-nl-week49'); os.makedirs(out, exist_ok=True)
for n, m in M.items():
    src = f'out/{n}.mp4'
    if not os.path.exists(src): print('mist', n); continue
    base = f"omnivaleur-nl-week49-{m['nr']}-{n}"; shutil.copy(src, f'{out}/{base}.mp4')
    vo = '\n'.join(f"{l['v'].upper()}: {l['t']}" for l in S[n]['lines'])
    chars = sum(len(l['t']) for l in S[n]['lines'])
    open(f'{out}/{base}.txt', 'w').write(f"""{n.upper()} ({m['stijl']})
Haak: {m['haak']}

VOICE-OVER (dialoog, ElevenLabs eleven_v3, {chars} tekens, tempo 1,2)
{vo}

BIJSCHRIFT (Instagram en TikTok)
{m['cap']}
{tags}

TITEL YOUTUBE SHORTS
{m['titel']}

VASTGEPINDE REACTIE (zelf plaatsen)
{m['pin']}

PLAATSTIJD (aanname, daarna uit eigen cijfers)
{m['tijd']}

HYPOTHESE
{m['hyp']}

AI-LABEL: zet het label "AI-gegenereerd" aan op TikTok en YouTube (synthetische stem en beelden).
""")
    print('ok', base)
