"""NL-blokreeks week 53 (27-12 t/m 02-01, routine omnivaleur-social-videos-nl, run 24-12-2026). Drie nieuwe verhalen, geen 'één regel'-sjabloon."""
from videos2 import C
from videos7 import JIJ, ZIJ, PA, MA, P, J, Z, Pa, b
from videos8 import OOM, O, Ma

def maak(stem, beats):
    return dict(lang='nl', eentake=stem, stability=0.5, tempo=1.2, maxpauze=0.22, muziek=False, tail=2.0, blok=True, caps={'tweedehands.': '2dehands.'}, end='Omnivaleur. 7 dagen gratis.',
                chars={'jij': (JIJ, 'jij'), 'zij': (ZIJ, 'zij'), 'pa': (PA, 'pa'), 'ma': (MA, 'ma'), 'oom': (OOM, 'oom')}, beats=beats)

KLOK = P('klok', -0.6, 2.35, 0.2, scale=1.3)
BERG = [P('berg', 0.0, z=0.4, scale=1.1)]
HANDEL = [P('berg', -1.1, z=0.8), P('doos', 1.15, z=0.8), P('lamp', 1.6, z=0.0), P('doos', -0.9, z=-0.3)]
BANK = [P('bank', 0.0, z=-0.2)]

# 27-12: de kerstboom die niet weg wil
kerstboom = [
  b("[excited] De dag na kerst. Je zet de kerstboom online.", cast=[J(0, e='happy', hold='phone')], cam='med', fx=['tick']),
  b("Twee meter. Kunststof. Tweehonderd takken.", cast=[J(0, e='smug', pose='hold_out')], cam='close'),
  b("Binnen een minuut een bericht. [curious] Kan ik hem vanavond halen?", cast=[O(0, e='happy', hold='phone')], cam='close', fx=['ding']),
  b("Je zegt ja. Hij zegt: ik ben er over tien minuten.", cast=[J(0, e='happy', pose='wave')], cam='med'),
  b("Vijftig minuten later staat hij voor de deur.", cast=[O(0, e='worry', pose='wave')], cam='med', fx=['doorbell']),
  b("Hij heeft geen auto. Hij heeft een step.", set='street', cast=[O(0, e='happy', pose='point')], props=[P('fiets', 0.9, z=0.3)], cam='wide', fx=['boing']),
  b("[deadpan] Een step. Voor een boom van twee meter.", cast=[J(0, e='deadpan', pose='arms_cross')], cam='close', fx=['rimshot']),
  b("Hij bindt hem vast. Boom, step, man. Dat is één bocht.", set='street', cast=[O(-0.6, e='shock', pose='both_up', a='hop')], cam='wide', fx=['whoosh', 'crash'], shake=True),
  b("Vanaf de hoek belt hij. [nervously] Ik ben hem kwijt.", cast=[O(0, e='worry', hold='phone')], cam='close', fx=['sting']),
  b("De boom ligt op het dak van de buurman.", set='street', cast=[Pa(0, e='woest', pose='point', z=0.4)], props=[P('berg', 0.0, 1.4, 0.2, scale=0.7)], cam='wide', fx=['thud']),
  b("De buurman zegt: [shouting] DIT IS NU MIJN BOOM!", cast=[Pa(0, e='woest', pose='both_up', z=0.3)], cam='close', fx=['pop'], shake=True),
  b("Je zegt: [nervously] dat kan niet, hij is verkocht.", cast=[J(0, e='worry', pose='shrug')], cam='med'),
  b("Hij zet hem zelf online. Voor veertig euro.", cast=[Pa(0, e='smug', hold='phone')], cam='close', fx=['tick']),
  b("[sighs] Binnen drie minuten is hij weg.", cast=[Pa(0, e='happy', pose='both_up')], cam='med', fx=['cash', ('cash', 0.6)]),
  b("Jouw boom. Jouw foto. Jouw tekst. Zijn veertig euro.", cast=[J(0, e='ziek')], cam='close', fx=['rimshot']),
  b("Dan weet je het. Je opent Omnivaleur. Één foto, alles staat overal.", cast=[J(0, e='shock', hold='phone')], phone='nieuw:🎄|Kerstboom, twee meter|Kunststof. Heeft één bocht meegemaakt. Lamp erbij.', fx=['pop', ('pop', 1.1), ('ding', 2.4)]),
  b("Veertig euro? Dan koop je hem terug.", cast=[J(0, e='smug', pose='point')], cam='med'),
  b("Bij de step. [deadpan] Hij heeft hem weer doorverkocht.", cast=[O(0, e='smug', pose='arms_cross')], cam='close', fx=['rimshot']),
]

# 29-12: de koper die een video wil
video = [
  b("[excited] Je verkoopt een föhn. Twintig euro.", cast=[J(0, e='happy', pose='both_up')], props=[P('lamp', 1.2, z=0.3, scale=0.8)], cam='med', fx=['cash']),
  b("Een koper stuurt: [curious] Kan je een video sturen?", cast=[Z(0, e='happy', hold='phone')], cam='close', fx=['ding']),
  b("Prima. Je filmt hem. Tien seconden. Hij werkt.", cast=[J(0, e='neutral', hold='phone')], cam='med', fx=['tick']),
  b("Ze zegt: [curious] Kan het ook met de muur erachter?", cast=[Z(0, e='happy', hold='phone')], cam='close'),
  b("Je filmt de muur. De föhn werkt nog steeds.", cast=[J(0, e='worry', hold='phone')], cam='med', fx=['tick', ('tick', 0.6)]),
  b("Ze zegt: Kan hij een tomaat droogblazen?", cast=[Z(0, e='deadpan', hold='phone')], cam='close', fx=['sting']),
  b("Je zegt: [nervously] waarom?", cast=[J(0, e='worry', pose='shrug')], cam='close'),
  b("Ze zegt: Ik wil weten of hij krachtig is.", cast=[Z(0, e='smug', pose='arms_cross')], cam='close'),
  b("Je haalt een tomaat. Je zet de föhn op drie.", cast=[J(0, e='woest', pose='fists')], props=[P('lamp', 1.2, z=0.3, scale=0.8)], cam='med', fx=['buzz']),
  b("De tomaat vliegt door de kamer.", cast=[J(0, e='shock', pose='both_up')], cam='wide', fx=['whoosh', 'splash'], shake=True),
  b("Hij landt op je moeder. Ze zat op de bank.", cast=[Ma(0, e='woest', pose='both_up', z=0.4)], props=BANK, cam='med', fx=['splash', 'sting']),
  b("[shouting] WIE FILMT ER EEN TOMAAT?!", cast=[Ma(0, e='woest', pose='point', z=0.3)], cam='close', fx=['pop'], shake=True),
  b("Je stuurt de video toch. Je bent een professional.", cast=[J(0, e='smug', hold='phone')], cam='close', fx=['tick']),
  b("Ze schrijft: [excited] Heel goed. Ik neem hem.", cast=[Z(0, e='happy', pose='both_up', a='hop')], cam='med', fx=['tada']),
  b("Omnivaleur zet hem meteen overal weg. Eén verkocht, de rest is weg.", cast=[J(0, e='happy', hold='phone')], phone='meld:Verkocht € 20~Föhn, krachtig, tomaat getest|Verwijderd~van Marktplaats en 2dehands', fx=['cash', ('ding', 0.8), ('ding', 1.6)]),
  b("Vijf sterren. Ze schrijft: [deadpan] Leuke video's. Föhn heb ik niet nodig.", cast=[Z(0, e='deadpan', hold='phone')], cam='close', fx=['rimshot']),
  b("Ze wilde alleen de tomaat zien.", cast=[J(0, e='ziek')], cam='close', fx=['sting']),
]

# 31-12: alles weg voor middernacht
oudnieuw = [
  b("[excited] Oud en nieuw. Tien uur. Eén voornemen.", cast=[J(0, e='happy', pose='both_up')], props=[KLOK], cam='wide'),
  b("Het nieuwe jaar begint zonder rommel.", cast=[J(0, e='smug', pose='hands_hips')], props=HANDEL, cam='wide', fx=['whoosh']),
  b("Je hebt twee uur. Je hebt negenendertig dingen.", cast=[J(0, e='worry', pose='shrug')], props=HANDEL, cam='med', fx=['tick', ('tick', 0.6)]),
  b("Dus één foto per ding. Omnivaleur schrijft de tekst.", cast=[J(0, e='neutral', hold='phone')], phone='nieuw:🛋️|Bank, drie zits|Bijna nieuw. Heeft veel gezien. Zit lekker.', fx=['pop', ('pop', 1.0), ('ding', 2.2)]),
  b("[excited] Ping. Ping! PING! Alles gaat.", cast=[J(0, e='happy', hold='phone')], phone='meld:Verkocht € 25~Lamp|Verkocht € 40~Bank, drie zits|Verkocht € 8~Zes borden|Bod € 3~De doos zelf', fx=['cash', ('cash', 0.4), ('cash', 0.8), ('cash', 1.2)]),
  b("Half elf gaat de bel. Een koper. Met oliebollen.", cast=[O(0, e='happy', pose='hold_out')], cam='med', fx=['doorbell']),
  b("Elf uur. Zes kopers in je gang. Jouw vriendin weet van niks.", cast=[O(-0.7, e='happy'), Pa(0, e='happy'), Ma(0.7, e='happy')], props=HANDEL, cam='wide', fx=['doorbell', ('doorbell', 0.7)]),
  b("Het feest is gewoon een ophaalmoment met vuurwerk.", cast=[Z(0, e='angry', pose='hands_hips', z=0.2)], cam='med', fx=['sting']),
  b("[suspicious] Waarom loopt er een man weg met mijn eettafel?", cast=[Z(0, e='woest', pose='point')], cam='close', fx=['pop']),
  b("Je zegt: [nervously] dat is een oud en nieuw-ding.", cast=[J(0, e='worry', pose='shrug')], cam='med', fx=['rimshot']),
  b("Kwart voor twaalf. De kamer is leeg. Echt leeg.", cast=[J(0, e='happy', pose='both_up')], cam='wide', fx=['whoosh']),
  b("Je zit op de grond. Je tuurt naar de lege muur.", cast=[J(0, e='neutral', lift=-0.7, pose='hold_low')], cam='med'),
  b("[excited] Tien. Negen. Acht. Het voornemen is gelukt.", cast=[J(0, e='happy', pose='both_up', a='hop')], props=[KLOK], cam='med', fx=['tick', ('tick', 0.5), ('tick', 1.0)]),
  b("Nul. Gelukkig nieuwjaar. Je vriendin kijkt je aan.", cast=[Z(0, e='smug', pose='arms_cross')], cam='close', fx=['tada']),
  b("[suspicious] Waar is de tv?", cast=[Z(0, e='woest', pose='point')], cam='close', fx=['sting']),
  b("Je zegt: [quietly] nieuw jaar, nieuwe tv.", cast=[J(0, e='worry', pose='shrug')], cam='close'),
  b("Dan gaat je telefoon. Een bod.", cast=[J(0, e='shock', hold='phone')], phone='meld:Nieuw bod € 2~Jij, ongebruikt|Van~je vriendin', fx=['ding', 'sting']),
  b("[deadpan] Op jou. Twee euro.", cast=[Z(0, e='deadpan', hold='phone')], cam='close', fx=['rimshot']),
]

VIDEOS = {'nl-kerstboom': maak('callum', kerstboom), 'nl-video': maak('dex', video), 'nl-oudnieuw': maak('callum', oudnieuw)}
