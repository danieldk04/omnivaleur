"""
APScheduler setup — runs polling jobs on a configurable interval.
Started automatically when the FastAPI app boots.
"""
from __future__ import annotations
import asyncio
import logging
import functools
import threading
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from backend.config import settings

logger = logging.getLogger(__name__)
_scheduler: Optional[AsyncIOScheduler] = None


def _off_the_request_loop(coro_fn):
    """
    Draai een geplande taak in een eigen thread met een eigen event loop.

    De Supabase-client is synchroon: elke databaseaanroep blokkeert de loop
    waarop hij draait tot het antwoord binnen is. Deze taken deden dat op
    precies dezelfde loop die de website bedient, en doen tientallen tot
    honderden van die aanroepen achter elkaar. Zolang zo'n taak liep, stond
    de hele server stil en kreeg iedereen die op dat moment iets opsloeg een
    502 van de gateway — elke vijf minuten opnieuw, en dus schijnbaar
    willekeurig. In een eigen thread blokkeren ze alleen zichzelf.

    Bewust een eigen thread en niet asyncio.to_thread: die deelt zijn threads
    met de inlogcontrole die op élk verzoek draait. Een taak die minuten duurt
    hield zo'n plek al die tijd bezet, waardoor inloggen ging staan wachten en
    de gateway alsnog 502 gaf — dezelfde storing, alleen verplaatst.
    """
    @functools.wraps(coro_fn)
    async def runner():
        klaar = asyncio.get_running_loop().create_future()

        def werk():
            # Alles wat de planner draait is achtergrond: het krijgt bij
            # Marktplaats en 2dehands een rustig tempo en zwijgt na een 403,
            # zodat de rubriekopzoeking voor de wachtrij van klanten blijft
            # werken. Zie backend/services/marktplaats_rem.py (Egbert, 14-10-2026).
            from backend.services import marktplaats_rem
            marktplaats_rem.markeer_achtergrond()
            try:
                asyncio.run(coro_fn())
                klaar.get_loop().call_soon_threadsafe(klaar.set_result, None)
            except BaseException as e:  # noqa: BLE001 - doorgeven aan APScheduler
                klaar.get_loop().call_soon_threadsafe(klaar.set_exception, e)

        threading.Thread(target=werk, name=f"job-{coro_fn.__name__}", daemon=True).start()
        await klaar
    return runner


def start_scheduler():
    global _scheduler
    from backend.services.polling import poll_platform_statuses, plan_vinted_scans
    from backend.services.crosslist import (relist_expiring_marktplaats, relist_op_vast_moment,
                                            extend_expiring_2dehands)
    from backend.services.relist import herstel_vastgelopen_werk
    from backend.services.mp_enrich import vul_ontbrekende_teksten_aan
    from backend.services.shopify_orders import controleer_shopify_verkopen

    from backend.services.billing import expire_trials, send_trial_reminders, sync_proefperiode_sheet
    from backend.services.referral_rewards import verwerk_openstaande_beloningen
    from backend.services.creator_commissie import verwerk_commissie
    from backend.services.referral_vriendenkorting import verwerk_vriendenkorting
    from backend.services.extension_offline import waarschuw_offline_extensies
    from backend.services.verkoop_reconciliatie import reconcileer_verkochte_artikelen
    from backend.services.verkoop_herinnering import herinner_onbevestigde_verkopen
    from backend.services.verlopen_controle import controleer_verlopen_verkoopvragen
    from backend.services.foto_controle import controleer_fotos_op_advertenties
    from backend.services.publicatie_herstel import hervat_afgekapte_api_publicaties
    from backend.services.analytics_report import send_weekly_report
    from backend.services.week_meting import snapshot_vorige_week
    from backend.content.evaluator import run_evaluation_cycle_sync
    from backend.content.pipeline import translate_missing_pages

    _scheduler = AsyncIOScheduler()
    _scheduler.add_job(
        _off_the_request_loop(poll_platform_statuses),
        "interval",
        seconds=settings.polling_interval,
        id="poll_platforms",
        replace_existing=True,
    )
    # Verkopen op Shopify zelf nakijken. Bij een winkel die met een eigen sleutel
    # is gekoppeld komt er GEEN orders/paid-webhook binnen — die hoort bij onze
    # app, en die weg is dicht sinds Shopify geen marktplaats-apps meer toelaat.
    # Zonder deze ronde blijft iets dat in de eigen winkel verkocht is overal
    # anders gewoon te koop staan. Zie backend/services/shopify_orders.py.
    _scheduler.add_job(
        _off_the_request_loop(controleer_shopify_verkopen),
        "interval",
        minutes=5,
        id="shopify_verkopen",
        replace_existing=True,
    )
    # Mislukte Shopify-koppelingen: pas mailen als het na 20 minuten nog niet
    # gelukt is, en dan na een echte controle bij Shopify. Zie
    # backend/services/shopify_koppelalarm.py.
    from backend.services.shopify_koppelalarm import controleer_mislukte_koppelingen
    _scheduler.add_job(
        _off_the_request_loop(controleer_mislukte_koppelingen),
        "interval",
        minutes=5,
        id="shopify_koppelalarm",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Vinted heeft geen webhook en geen server-polling: de enige veilige manier
    # om een Vinted-verkoop te zien is de garderobe uitlezen vanuit de sessie van
    # de verkoper zelf. De wekker in de extensie deed dat vrijwel nooit (gemeten
    # 12-09-2026: drie scans in negen dagen bij een verkoper met 997 advertenties
    # op Vinted). Vanaf hier zet de server het werk klaar; de extensie pikt het op
    # zodra de browser aanstaat. Zie plan_vinted_scans.
    _scheduler.add_job(
        _off_the_request_loop(plan_vinted_scans),
        "interval",
        minutes=30,
        id="vinted_scan_planner",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    _scheduler.add_job(
        _off_the_request_loop(relist_expiring_marktplaats),
        "interval",
        hours=6,
        id="relist_marktplaats",
        replace_existing=True,
    )
    # Wie een vaste dag en een vast uur koos (Instellingen > Upkeep), krijgt zijn
    # herplaatsingen alleen binnen dat uur. Elk kwartier kijken, zodat een deploy
    # op het hele uur het moment niet laat overslaan; buiten iemands uur stopt de
    # ronde voordat er een advertentie gelezen wordt.
    _scheduler.add_job(
        _off_the_request_loop(relist_op_vast_moment),
        "interval",
        minutes=15,
        id="relist_marktplaats_vast_moment",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # 2dehands: bijna verlopen zoekertjes GRATIS verlengen (niet herplaatsen).
    # Zie extend_expiring_2dehands — er wordt niets weggehaald, alleen de
    # verlengknop op het eigen overzicht aangeklikt.
    _scheduler.add_job(
        _off_the_request_loop(extend_expiring_2dehands),
        "interval",
        hours=6,
        id="extend_2dehands",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Vangnet tegen dubbelverkoop: een artikel dat op één kanaal verkocht is maar
    # op een ander kanaal nog te koop staat, omdat de afmelding daar stil is
    # mislukt (verwijderopdracht op 'error', browser stond uit, geen product-id).
    # Elke 20 minuten opnieuw in gang zetten. Zie verkoop_reconciliatie.py.
    _scheduler.add_job(
        _off_the_request_loop(reconcileer_verkochte_artikelen),
        "interval",
        minutes=20,
        id="verkoop_reconciliatie",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # STAAT ER IETS VAN ONS ONLINE ZONDER FOTO? (13-09-2026, De Juiste Toon)
    #
    # Een advertentie zonder foto wordt niet aangeklikt, dus die verkoopt niets,
    # en niemand merkt het: het dashboard zegt gewoon "live". De oorzaak zit in
    # de extensie en is daar gerepareerd (1.0.323), maar een nieuwe versie moet
    # eerst weken door de Chrome Web Store, en zolang draait bij elke verkoper
    # nog de oude kopie. Tot die tijd kijkt de server het zelf na op de openbare
    # verkoperslijst en plant hij zo'n advertentie opnieuw in. Vier keer per dag
    # is ruim genoeg; de ronde heeft zelf een plafond en het dagquotum van de
    # verkoper eronder. Zie backend/services/foto_controle.py.
    # De eerste ronde niet pas over zes uur: op het moment van invoeren staan er
    # vier advertenties kaal online en die verkopen tot dan niets.
    from datetime import datetime as _dt, timedelta as _td
    _scheduler.add_job(
        _off_the_request_loop(controleer_fotos_op_advertenties),
        "interval",
        hours=6,
        id="foto_controle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt.now() + _td(minutes=10),
    )
    # Staat een nieuwe advertentie echt in de rubriek die we bedoelden? Op
    # Marktplaats is die achteraf niet te wijzigen. Elke tien minuten een klein
    # pakket, alleen meten en melden. Zie backend/services/rubriek_controle.py.
    from backend.services.rubriek_controle import controleer_rubrieken
    _scheduler.add_job(
        _off_the_request_loop(controleer_rubrieken),
        "interval",
        minutes=10,
        id="rubriek_controle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Gereserveerd op Marktplaats of 2dehands = de verkoopvraag (23-09-2026,
    # Toon). Elk uur, op de verkopers die de fotoronde hierboven al bewees.
    # Zie backend/services/gereserveerd.py.
    from backend.services.gereserveerd import controleer_gereserveerd
    _scheduler.add_job(
        _off_the_request_loop(controleer_gereserveerd),
        "interval",
        hours=1,
        id="gereserveerd_controle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # VERLOPEN IS GEEN VERKOOP (19-09-2026, Lynn van De Juiste Toon).
    # Een verlopen zoekertje staat er voor de verkoper gewoon nog, met VERLOPEN
    # erop, en kreeg tot nu toe "is dit verkocht?" mee. Deze ronde kijkt de
    # openstaande vragen na op de advertentiepagina zelf en trekt in wat
    # aantoonbaar alleen verlopen is. Vóór de herinneringsmail in de lijst, zodat
    # een ingetrokken vraag ook geen herinnering meer oplevert. Zie
    # backend/services/verlopen_controle.py.
    _scheduler.add_job(
        _off_the_request_loop(controleer_verlopen_verkoopvragen),
        "interval",
        minutes=30,
        id="verlopen_controle",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt.now() + _td(minutes=2),
    )
    # Herinneringsmail als een mogelijke verkoop op bevestiging blijft wachten.
    # Elk uur; de functie kijkt zelf of het overdag is en of er iets openstaat.
    _scheduler.add_job(
        _off_the_request_loop(herinner_onbevestigde_verkopen),
        "interval",
        hours=1,
        id="verkoop_herinnering",
        replace_existing=True,
    )
    # Eén herinnering voor wie liet scannen maar na 24 uur nog niets importeerde
    # (Matthijs, 29-09-2026: een proefweek lang nul artikelen). Elk uur; de functie
    # kijkt zelf of het overdag is en wie hem al kreeg.
    from backend.services.import_herinnering import herinner_niet_geimporteerd
    _scheduler.add_job(
        _off_the_request_loop(herinner_niet_geimporteerd),
        "interval",
        hours=1,
        id="import_herinnering",
        replace_existing=True,
    )
    # Eén mail voor wie zich een uur geleden aanmeldde en nog niets in beeld heeft
    # (quick win nieuwe klanten, 16-11-2026). Elk uur; de functie kijkt zelf wie.
    from backend.services.stil_na_aanmelding import mail_wie_stil_zit
    _scheduler.add_job(
        _off_the_request_loop(mail_wie_stil_zit),
        "interval",
        hours=1,
        id="stil_na_aanmelding",
        replace_existing=True,
    )
    # De link naar de computer op het moment dat de klant zelf koos (24-12-2026).
    from backend.services.computer_herinnering import verstuur as computer_link_versturen
    _scheduler.add_job(
        _off_the_request_loop(computer_link_versturen),
        "interval",
        minutes=10,
        id="computer_herinnering",
        replace_existing=True,
    )
    # Twee seintjes aan Daniel (23-12-2026): betalende klanten die 30 dagen niets doen,
    # en nieuwe chargebacks bij Stripe. De klant krijgt hier zelf niets van.
    from backend.services.betaalsignalen import meld_chargebacks, meld_stille_betalers
    _scheduler.add_job(
        _off_the_request_loop(meld_stille_betalers),
        "cron",
        hour=9,
        minute=20,
        timezone="Europe/Amsterdam",
        id="stille_betalers",
        replace_existing=True,
        max_instances=1,
    )
    _scheduler.add_job(
        _off_the_request_loop(meld_chargebacks),
        "interval",
        hours=1,
        id="chargebacks",
        replace_existing=True,
        max_instances=1,
    )
    # Het beheerscherm controleert zichzelf; klopt iets zes uur lang niet, dan een mail aan Daniel.
    from backend.services.beheer_controle import bewaak
    _scheduler.add_job(
        _off_the_request_loop(bewaak),
        "interval",
        hours=1,
        id="beheer_controle",
        replace_existing=True,
        max_instances=1,
    )
    # Werk dat halverwege bleef steken weer vlot trekken. Elke zes uur is vaak
    # genoeg: een advertentie die tussen verwijderen en terugplaatsen hangt is
    # weg bij het platform, dus dat mag geen dagen duren.
    _scheduler.add_job(
        _off_the_request_loop(herstel_vastgelopen_werk),
        "interval",
        hours=6,
        id="herstel_vastgelopen_werk",
        replace_existing=True,
    )
    # VERZENDKOSTEN OP 2DEHANDS BIJWERKEN VOOR WAT AL ONLINE STAAT (27-09-2026).
    # Een verkoper kiest bij Preferences of in zijn voorraad een andere
    # verzendkeuze; deze klok loopt zijn zoekertjes een voor een langs. Elke vijf
    # seconden hooguit één pagina bij Marktplaats of 2dehands, voor iedereen
    # samen. Zie backend/services/verzending_2dh_ronde.py.
    from backend.services.verzending_2dh_ronde import werk_verzendrondes_bij
    _scheduler.add_job(
        _off_the_request_loop(werk_verzendrondes_bij),
        "interval",
        seconds=5,
        id="verzendrondes_2dehands",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # PUBLICATIES DIE HALVERWEGE WERDEN AFGEKAPT (18-09-2026).
    #
    # Shopify en eBay worden rechtstreeks vanuit het verzoek gepubliceerd. Valt
    # dat verzoek weg — bij elke nieuwe versie krijgt de oude server een SIGKILL —
    # dan blijft de advertentierij op 'pending' staan en zegt het dashboard
    # eeuwig "Publishing…" voor werk dat nooit meer komt. Elke tien minuten
    # kijken we of zo'n rij blijft hangen en maken we het alsnog af.
    _scheduler.add_job(
        _off_the_request_loop(hervat_afgekapte_api_publicaties),
        "interval",
        minutes=10,
        id="hervat_afgekapte_publicaties",
        replace_existing=True,
    )
    # Teksten die bij het importeren niet meekwamen alsnog ophalen. De extensie
    # kapt het verrijken na vier minuten af (anders raakt een grote import alles
    # kwijt), dus wie veel advertenties heeft houdt items zonder omschrijving
    # over. Die stonden te wachten tot de verkoper zelf de knop "Fill from
    # Marktplaats" vond. Nu gebeurt het vanzelf: elk kwartier één verkoper, van
    # de server af, zonder dat er een browser open hoeft te staan.
    _scheduler.add_job(
        _off_the_request_loop(vul_ontbrekende_teksten_aan),
        "interval",
        minutes=15,
        id="mp_teksten_aanvullen",
        replace_existing=True,
    )
    _scheduler.add_job(
        _off_the_request_loop(expire_trials),
        "interval",
        hours=1,
        id="expire_trials",
        replace_existing=True,
    )
    # Herinneringsmail twee dagen voor het einde van de proefperiode — dagelijks
    # om 09:00 (NL-tijd), zodat de mail op een normaal moment binnenkomt en niet
    # midden in de nacht.
    _scheduler.add_job(
        _off_the_request_loop(send_trial_reminders),
        "cron",
        hour=9,
        minute=0,
        timezone="Europe/Amsterdam",
        id="trial_reminders",
        replace_existing=True,
    )
    # Overzicht van de proefperiode/respijt-status in de spreadsheet — 10
    # minuten na de herinneringsronde, zodat een net verstuurde herinnering
    # meteen zichtbaar is.
    _scheduler.add_job(
        _off_the_request_loop(sync_proefperiode_sheet),
        "cron",
        hour=9,
        minute=10,
        timezone="Europe/Amsterdam",
        id="proefperiode_sheet_sync",
        replace_existing=True,
    )
    # De gratis maand voor wie een klant aanbracht hangt aan een Stripe-webhook.
    # Komt die niet aan (uitrol, storing, gemiste poging), dan zou iemand zijn
    # beloofde maand nooit krijgen en zou niemand het merken. Deze ronde kijkt
    # elk uur zelf wie er betaalt en maakt het alsnog in orde. Hij stuurt ook de
    # mail "er is iemand via jouw link binnengekomen".
    _scheduler.add_job(
        _off_the_request_loop(verwerk_openstaande_beloningen),
        "interval",
        hours=1,
        id="verwijzingen_herstel",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Korting per betalende vriend (besluit Daniel 09-11-2026). Doet niets zolang de
    # vlag referral_korting_aan uit staat.
    _scheduler.add_job(
        _off_the_request_loop(verwerk_vriendenkorting),
        "interval",
        hours=1,
        id="vriendenkorting",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Commissie voor creators: legt elke betaalde factuur van aangebrachte
    # klanten vast in het kasboek (25% afspraak, 24-10-2026).
    _scheduler.add_job(
        _off_the_request_loop(verwerk_commissie),
        "interval",
        hours=1,
        id="creator_commissie",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Staat de computer van een klant uit terwijl er werk klaarstaat, dan weet
    # hij dat niet: hij kijkt niet op het dashboard. Elk uur overdag kijken we of
    # er iemand al uren stil is met een volle wachtrij, en mailen we dat één keer.
    _scheduler.add_job(
        _off_the_request_loop(waarschuw_offline_extensies),
        "interval",
        hours=1,
        id="offline_extensie_waarschuwing",
        replace_existing=True,
    )
    # Wekelijks marketingrapport — elke zondagochtend 08:00 (NL-tijd) per e-mail.
    _scheduler.add_job(
        _off_the_request_loop(send_weekly_report),
        "cron",
        day_of_week="sun",
        hour=8,
        minute=0,
        timezone="Europe/Amsterdam",
        id="weekly_marketing_report",
        replace_existing=True,
    )
    # Wekelijkse momentopname van de marketing- en bezorgcijfers — zondag 08:20,
    # ná het rapport. Legt de zojuist afgelopen week vast in week_metingen zodat
    # het dashboard open-, bounce- en aanmeldcijfers week op week kan vergelijken.
    _scheduler.add_job(
        _off_the_request_loop(snapshot_vorige_week),
        "cron",
        day_of_week="sun",
        hour=8,
        minute=20,
        timezone="Europe/Amsterdam",
        id="week_meting_snapshot",
        replace_existing=True,
        misfire_grace_time=6 * 3600,
    )
    # Blog-evaluator — elke maandagochtend 07:00 (NL-tijd): beoordeelt alle
    # gepubliceerde content_pages op Search Console-data en herschrijft de
    # slechtst presterende pagina op dezelfde URL. Bewust vóór het wekelijkse
    # rapport in de week, zodat een refresh nog een volle week kan meetellen.
    _scheduler.add_job(
        run_evaluation_cycle_sync,
        "cron",
        day_of_week="mon",
        hour=7,
        minute=0,
        timezone="Europe/Amsterdam",
        id="weekly_content_evaluation",
        replace_existing=True,
    )
    # NL-inhaalronde — dagelijks 11:00 (NL-tijd), ruim ná de publicatie van het
    # artikel van die dag. Elke Engelse pagina hoort een Nederlandse tweeling te
    # hebben; mislukte de vertaling bij het publiceren, dan bleef dat gat vroeger
    # voorgoed staan. Drie per ronde, zodat de Claude-kosten voorspelbaar blijven.
    # translate_missing_pages is synchroon (Supabase + Claude); _off_the_request_loop
    # verwacht een coroutine, vandaar dit dunne omhulsel.
    async def nl_backfill():
        translate_missing_pages(limit=3)

    _scheduler.add_job(
        _off_the_request_loop(nl_backfill),
        "cron",
        hour=11,
        minute=0,
        timezone="Europe/Amsterdam",
        id="daily_nl_backfill",
        replace_existing=True,
    )
    # Dezelfde foto twee keer in één artikel opruimen — dagelijks 04:30 (NL-tijd),
    # als er niemand aan het werk is. Nieuwe gevallen ontstaan niet meer (zie
    # photo_mirror.ontdubbel), maar de artikelen die er al stonden houden hun
    # dubbele regel: 71 stuks over vier accounts bij het inschakelen. Deze ronde
    # schrijft alleen als er echt iets dubbel staat en doet daarna niets meer.
    from backend.services.photo_mirror import ontdubbel_bestaande_fotolijsten

    _scheduler.add_job(
        _off_the_request_loop(ontdubbel_bestaande_fotolijsten),
        "cron",
        hour=4,
        minute=30,
        timezone="Europe/Amsterdam",
        id="daily_foto_ontdubbelen",
        replace_existing=True,
    )
    # Foto's die nog op images.marktplaats.com staan alsnog kopiëren — elke twee
    # uur, hooguit 25 advertentiepagina's per ronde. Zo'n adres gaat dood zodra
    # de advertentie vervangen wordt (25-10-2026: 883 artikelen bij 9 klanten).
    # Zie services/mp_fotos_inhalen.
    from backend.services.mp_fotos_inhalen import mp_fotos_inhalen

    _scheduler.add_job(
        _off_the_request_loop(mp_fotos_inhalen),
        "interval",
        hours=2,
        next_run_time=_dt.now() + _td(minutes=5),
        id="mp_fotos_inhalen",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    # Artikelen zonder rubriek alsnog indelen — dagelijks 05:00 (NL-tijd).
    # Zonder rubriek weigert het publicatiepad een artikel, en dat gebeurt stil:
    # 959 stuks over negen accounts bij het inschakelen. Zie
    # services/categorie_herstel voor de meting. Tweehonderd per ronde, één
    # modelvraag per artikel, en alleen lege velden worden gevuld.
    from backend.services.categorie_herstel import herstel_rubrieken

    _scheduler.add_job(
        _off_the_request_loop(herstel_rubrieken),
        "cron",
        hour=5,
        minute=0,
        timezone="Europe/Amsterdam",
        id="daily_rubriekherstel",
        replace_existing=True,
    )
    # EENMALIGE INHAALRONDE (09-10-2026, Janneke 31d28378). Na de woordenlijst
    # stonden er bij haar nog 758 zonder rubriek; met 200 per nacht is dat pas
    # na haar proef (11-10) rond. Daniel laadde het tegoed op 08-10 op. Eén keer
    # 1.000, kort na de start, en alleen tot en met 10-10: daarna nooit meer.
    # Nieuwste eerst, dus haar artikelen van 07/08-10 gaan voor. ~1 cent per stuk.
    async def rubriekherstel_inhaal():
        return await herstel_rubrieken(limiet=1000)

    if _dt.now().date() <= _dt(2026, 10, 10).date():
        _scheduler.add_job(
            _off_the_request_loop(rubriekherstel_inhaal),
            "date",
            run_date=_dt.now() + _td(minutes=8),
            id="eenmalig_rubriekherstel_inhaal",
            replace_existing=True,
        )
    # Eerst de gratis woordenlijst over ALLE lege rubrieken, kort na elke start
    # en daarna elke drie uur. Zie vul_rubrieken_uit_woordenlijst (Janneke,
    # 08-10-2026: 1.755 artikelen zonder rubriek, nachtronde doet er 200).
    from backend.services.categorie_herstel import vul_rubrieken_uit_woordenlijst
    from datetime import datetime as _dt2, timedelta as _td2
    _scheduler.add_job(
        _off_the_request_loop(vul_rubrieken_uit_woordenlijst),
        "interval",
        hours=3,
        id="rubrieken_woordenlijst",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=3),
    )
    # Lege rubrieken van NIEUWE artikelen, elke 5 minuten, twintig per vraag aan
    # Claude Haiku (17-11-2026: $0,0004 per artikel tegen $0,0095 per losse vraag).
    # Een nieuwe klant zag 267 van 294 artikelen zonder rubriek omdat de gratis
    # Google-limiet op was; zonder rubriek kan hij niets plaatsen. Zie
    # services/rubriek_groepen.
    from backend.services.rubriek_groepen import vul_rubrieken_in_groepen
    _scheduler.add_job(
        _off_the_request_loop(vul_rubrieken_in_groepen),
        "interval",
        minutes=5,
        id="rubrieken_in_groepen",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=4),
    )
    # Nieuwe Shopify-producten die buiten Omnivaleur om worden toegevoegd —
    # bulkimport, handmatig in het winkelbeheer — zelf herkennen. Zonder deze
    # ronde blijft de koppeling die net na het verbinden gebeurt (zie
    # backend/api/platforms.py, _koppel_bestaande_shopify_catalogus) een
    # eenmalige momentopname. Dagelijks 05:30 (NL-tijd), net na de rubriekherstel.
    from backend.services.shopify_reconcile import reconcile_alle_shopify_winkels

    _scheduler.add_job(
        _off_the_request_loop(reconcile_alle_shopify_winkels),
        "cron",
        hour=5,
        minute=30,
        timezone="Europe/Amsterdam",
        id="daily_shopify_reconciliatie",
        replace_existing=True,
    )
    # Nieuwe Shopify-producten vanzelf importeren, elk uur, bij verkopers voor
    # wie Shopify de bron is. Zie backend/services/shopify_auto_import.py.
    from backend.services.shopify_auto_import import importeer_alle_winkels

    _scheduler.add_job(
        _off_the_request_loop(importeer_alle_winkels),
        "interval",
        hours=1,
        id="shopify_auto_import",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=10),
    )
    # WooCommerce (09-10-2026): verkopen in de winkel elke 5 minuten nakijken,
    # nieuwe producten elk uur. Geen webhook: WooCommerce zet die stil uit na een
    # paar mislukte afleveringen. Zie backend/services/woocommerce_orders.py.
    from backend.services.woocommerce_orders import controleer_woocommerce_verkopen
    from backend.services.woocommerce_auto_import import importeer_alle_winkels as woo_auto_import

    _scheduler.add_job(
        _off_the_request_loop(controleer_woocommerce_verkopen),
        "interval",
        minutes=5,
        id="woocommerce_verkopen",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    _scheduler.add_job(
        _off_the_request_loop(woo_auto_import),
        "interval",
        hours=1,
        id="woocommerce_auto_import",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=12),
    )
    # Weggegooid of uitverkocht in de winkel: elders afmelden (08-12-2026).
    from backend.services.woocommerce_weg import controleer_alle_winkels as woo_weg

    _scheduler.add_job(
        _off_the_request_loop(woo_weg),
        "interval",
        hours=1,
        id="woocommerce_weg",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=6),
    )
    # Hetzelfde voor Shopify: verwijderd of gearchiveerd (08-12-2026).
    from backend.services.shopify_weg import controleer_alle_winkels as shopify_weg_ronde

    _scheduler.add_job(
        _off_the_request_loop(shopify_weg_ronde),
        "interval",
        hours=1,
        id="shopify_weg",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=8),
    )
    # JouwWeb als bron (04-12-2026): elk uur de winkel lezen bij verkopers die
    # hem koppelden. Alleen met de vlag JOUWWEB_KOPPELING_AAN; zonder doet de ronde niets.
    from backend.services.jouwweb_sync import ronde_alle_winkels as jouwweb_ronde

    _scheduler.add_job(
        _off_the_request_loop(jouwweb_ronde),
        "interval",
        hours=1,
        id="jouwweb_ronde",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        next_run_time=_dt2.now() + _td2(minutes=14),
    )
    # ── De koude-mailmachine ──────────────────────────────────────────────
    #
    # Draaide tot 20-08-2026 op Daniels eigen Mac, via een LaunchAgent. Dat werkt
    # alleen zolang die Mac aan staat en wakker is; klapt hij zijn laptop dicht,
    # dan ligt de opvolging stil en blijven antwoorden onbeantwoord. Hier draait
    # hij dag en nacht.
    #
    # HIJ MAG NOOIT OP TWEE PLEKKEN TEGELIJK DRAAIEN: dan krijgt dezelfde
    # ontvanger twee keer dezelfde mail. Daarom staat hij uit tenzij LEADGEN_TICK
    # expliciet aan staat, en hoort de LaunchAgent op de Mac uit te staan zodra
    # dat zo is.
    if str(getattr(settings, "leadgen_tick", "") or "").strip() in ("1", "true", "True"):
        async def leadgen_beurt():
            import os
            import subprocess
            import sys
            from pathlib import Path
            script = Path(__file__).resolve().parent.parent / "scripts" / "leadgen_mail.py"
            omgeving = {**os.environ}
            # Resend is op de server de enige weg naar buiten; het script kiest
            # daarop. Zonder deze regel zou hij SMTP proberen en dat blokkeert
            # Railway, waarna er stilletjes niets verstuurd wordt.
            if settings.resend_api_key:
                omgeving["RESEND_API_KEY"] = settings.resend_api_key
            if settings.anthropic_api_key:
                omgeving["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
            if settings.supabase_url:
                omgeving["SUPABASE_URL"] = settings.supabase_url
            if settings.supabase_key:
                omgeving["SUPABASE_KEY"] = settings.supabase_key
            try:
                r = subprocess.run([sys.executable, str(script), "tick"],
                                   capture_output=True, text=True, timeout=1500,
                                   env=omgeving)
            except subprocess.TimeoutExpired as e:
                # Een afgekapte beurt is geen onschuldige vertraging: het werk dat
                # al gedaan was (een concept neerleggen) staat er wel, maar de
                # administratie erover is niet meer weggeschreven. De volgende
                # beurt begint dan met het oude beeld. Dat is de reden dat er op
                # 29-08-2026 drie concepten naast elkaar lagen voor dezelfde
                # persoon. Het slot in leadgen_mail voorkomt de schade; deze regel
                # zorgt dat de oorzaak zichtbaar blijft in plaats van stil te zijn.
                logger.warning("leadgen tick AFGEKAPT na %s s — de ronde duurt te lang. "
                               "Laatste uitvoer:\n%s", e.timeout,
                               ((e.stdout or "") if isinstance(e.stdout, str)
                                else (e.stdout or b"").decode("utf-8", "replace"))[-2000:])
                return
            uit = (r.stdout or "").strip()
            if uit:
                logger.info("leadgen tick:\n%s", uit[-2000:])
            if r.returncode != 0:
                logger.warning("leadgen tick eindigde met %s: %s",
                               r.returncode, (r.stderr or "")[-500:])

        _scheduler.add_job(
            _off_the_request_loop(leadgen_beurt),
            "interval",
            minutes=10,
            id="leadgen_tick",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    _scheduler.start()
    return _scheduler


def stop_scheduler():
    if _scheduler:
        _scheduler.shutdown(wait=False)
