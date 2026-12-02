"""deliver3d.py <week> [--mail]: kleine versies, .txt per video, kopie naar ~/Downloads/omnivaleur-week-<week>/ en optioneel mail naar Daniel (twee mails, kleine versies)."""
import json, os, shutil, subprocess, sys, smtplib, email.message
sys.path.insert(0, os.path.expanduser('~/Projects/omnivaleur/scripts'))
week = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.expanduser('~/shorts-3d/out/r')
S = json.load(open(f'{HERE}/scripts.json'))
META = {
 'double': ('He sold the same hoodie twice in one afternoon. One buyer got a one-star review out of it. This is what happens when you list by hand on five sites. List once, and when it sells anywhere, it comes down everywhere else. Free for 7 days: omnivaleur.com',
            '#reselling #vinted #marktplaats #ebay #resellertips #sidehustle #thrifting', 'He Sold The Same Hoodie Twice'),
 'price': ('Selling a jacket in four minutes feels great. It means you priced it too low. Look at what sold, not what people ask, then work backwards from your costs. Follow for one reseller tip every week.',
           '#reselling #resellertips #vinted #pricing #thrifting #sidehustle #ebay', 'The 5 Euro Pricing Mistake Resellers Make'),
 'time': ('20 items, 5 sites, 4 minutes each is nearly seven hours of typing the same thing. There is a better way. Send this to a reseller who still copies and pastes.',
          '#reselling #resellertips #vinted #marktplaats #timesaving #sidehustle #ebay', 'Resellers Lose 7 Hours To Copy And Paste'),
 'shelf': ('Do you know how much stock is sitting on your shelf? Know what you have, sell what you know. Omnivaleur. List once. Sell everywhere.',
           '#reselling #resellertips #vinted #stock #thrifting #sidehustle #marktplaats', 'The Shelf That Ate 900 Euros'),
}
WHEN = 'Geen data over plaatstijd: test 18:00 tot 20:00 lokale tijd op Instagram en TikTok, YouTube Shorts rond 17:00. Noteer het moment in het CSV.'
out = os.path.expanduser(f'~/Downloads/omnivaleur-week-{week}'); os.makedirs(out, exist_ok=True)
small = {}
for i, (n, v) in enumerate(S.items(), 1):
    base = f'omnivaleur-week{week}-{i}-{n}'
    shutil.copy(f'{R}/{n}-final.mp4', f'{out}/{base}.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{R}/{n}-final.mp4', '-vf', 'scale=540:-2', '-c:v', 'libx264', '-crf', '28', '-preset', 'slow', '-c:a', 'aac', '-b:a', '96k', f'{R}/{n}-small.mp4'], check=True)
    small[n] = f'{R}/{n}-small.mp4'
    cap, tags, yt = META[n]
    open(f'{out}/{base}.txt', 'w').write(f"""Titel ({v['title']}), YouTube: {yt}

Bijschrift:
{cap}

Hashtags: {tags}

Pijnpunt: {v['pain']} | Vorm: {v['form']} | Hook: {v['hook']} | CTA: {v['cta']}
Plaatsmoment: {WHEN}
Hypothese: zie docs/social-video-leerlog.md (02-12-2026 avond). Vul na plaatsen docs/social-video-metingen.csv (video_id w49-3d-{n}).
Muziek: {v['track']['title']} ({v['track']['source']}).
Taal: Engels, ondertitels ingebakken. Stem: synthetisch (ElevenLabs): zet het label voor gegenereerde stem aan als het platform erom vraagt.
""")
print('map', out, os.listdir(out))
if '--mail' in sys.argv:
    from zoho_mail_mcp import instellingen
    c = instellingen()
    def send(subj, body, files):
        m = email.message.EmailMessage(); m['From'] = c['van']; m['To'] = 'danieldekoning66@gmail.com'; m['Subject'] = subj; m.set_content(body)
        for f in files: m.add_attachment(open(f, 'rb').read(), maintype='video', subtype='mp4', filename=os.path.basename(f))
        with smtplib.SMTP_SSL(c['smtp_host'], 465, timeout=60) as s: s.login(c['gebruiker'], c['wachtwoord']); s.send_message(m)
    names = list(S)
    send('3D-video\'s 1/2: double en price (kleine versies)', 'Twee van de vier video\'s, nu met sneller tempo en echte muziek (Mixkit, vrije licentie). Kleine versies voor je telefoon; de volle versies staan in ~/Downloads/omnivaleur-week-' + week + '/.\n1. The Hoodie That Sold Twice (dubbel verkocht, mini-drama, CTA proef)\n2. The Five Euro Mistake (prijs, feit of mythe, CTA volgen)\nGeluid niet beluisterd door mij.', [small[n] for n in names[:2]])
    send('3D-video\'s 2/2: time en shelf (kleine versies)', '3. Seven Hours of Copy and Paste (uren kwijt, dag uit het leven, CTA delen)\n4. The Shelf That Ate Nine Hundred Euros (overzicht, reeks, CTA merk)', [small[n] for n in names[2:]])
    print('verstuurd')
