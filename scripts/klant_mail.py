#!/usr/bin/env python3
"""Klantmail voor de klantronde (docs/routines/klantronde.md): wat staat open, lezen, antwoorden.

    python3.13 scripts/klant_mail.py overzicht [--dagen 4]
    python3.13 scripts/klant_mail.py lees <uid> [--map INBOX]
    python3.13 scripts/klant_mail.py antwoord <uid> [--map INBOX] [--echt] < tekst

Versturen kan alleen als antwoord aan een mens die mailde en nog niets terug kreeg: klant of niet
(Daniel, 17-12-2026). Niet vanzelf: geld, opzeggen en juridisch (dat beslist Daniel), wie geen mail
meer wil, en automatische afzenders. Zonder --echt wordt er niets verstuurd.
"""
from __future__ import annotations

import argparse
import email.utils
import re
import smtplib
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import zoho_mail_mcp as Z  # noqa: E402
from schrijfstijl_leren import _eigen_tekst  # noqa: E402

INKOMEND = ("INBOX", "Spam", "Klanten", "Beantwoord")
EIGEN = ("@omnivaleur.nl", "@omnivaleur.com", "@revaleur.com")
# Wie dit schrijft krijgt geen antwoordmail meer, en automatische afzenders nooit.
GEEN_MAIL_MEER = re.compile(
    r"\bstop\b|uitschrijv|unsubscribe|van (de|je|jullie) (mailing)?lijst|geen (mail|mails|bericht|berichten) meer|"
    r"geen (interesse|behoefte)|niet ge[iï]nteresseerd|not interested|remove me", re.I)
AUTOMAAT = re.compile(r"(no-?reply|do-?not-?reply|dmarc|postmaster|mailer-daemon|notification)", re.I)
# Onderwerpen die Daniel zelf beslist: dan nooit vanzelf versturen.
VOOR_DANIEL = re.compile(
    r"opzeg|terugbetal|geld terug|refund|korting|factuur|incasso|klacht|cancel|chargeback|jurid", re.I)
VERBODEN_IN_ANTWOORD = re.compile(r"\bsorry\b|ligt aan ons|onze fout|[—–]", re.I)


def _adres(kop: str) -> str:
    return email.utils.parseaddr(kop)[1].strip().lower()


def _tijd(kop: str) -> datetime:
    try:
        t = email.utils.parsedate_to_datetime(kop)
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return datetime.min.replace(tzinfo=timezone.utc)


def redenen_tegen(adres: str, klanten: set[str], binnen_op: datetime, verzonden: list[tuple[str, datetime]],
                  klanttekst: str, antwoord: str) -> list[str]:
    """Elke reden om dit antwoord niet vanzelf te versturen. Leeg = mag."""
    fouten = []
    if adres.endswith(EIGEN):
        fouten.append("eigen adres")
    if AUTOMAAT.search(adres):
        fouten.append("automatische afzender")
    weg = GEEN_MAIL_MEER.search(klanttekst)
    if weg:
        fouten.append(f"wil geen mail ('{weg.group(0)}'): niet antwoorden")
    if any(a == adres and t > binnen_op for a, t in verzonden):
        fouten.append("dit bericht is al beantwoord (in Verzonden staat iets van daarna)")
    treffer = VOOR_DANIEL.search(klanttekst)
    if treffer:
        fouten.append(f"gaat over '{treffer.group(0)}': dat beslist Daniel")
    if not antwoord.strip():
        fouten.append("leeg antwoord")
    elif VERBODEN_IN_ANTWOORD.search(antwoord):
        fouten.append(f"verboden in klantmail: '{VERBODEN_IN_ANTWOORD.search(antwoord).group(0)}'")
    return fouten


def klant_adressen() -> set[str]:
    from backend.database import get_admin_db
    uit, pagina = set(), 1
    while True:
        us = get_admin_db().auth.admin.list_users(page=pagina, per_page=200)
        uit |= {(u.email or "").strip().lower() for u in us if u.email}
        if len(us) < 200:
            break
        pagina += 1
    if not uit:
        sys.exit("Geen enkel account gelezen: dat is een storing, geen lege klantenlijst.")
    return uit


def _kopjes(imap, mapnaam: str, sinds: date) -> list[dict]:
    Z.kies(imap, mapnaam)
    typ, d = imap.uid("SEARCH", "CHARSET", "UTF-8", Z.zoekcriteria(sinds=sinds.isoformat()))
    if typ != "OK":
        sys.exit(f"Zoeken in {mapnaam} mislukte: dat is een storing, geen lege map.")
    uids = d[0].decode().split() if d and d[0] else []
    uit = []
    for i in range(0, len(uids), 100):
        uit += Z.haal_kopjes(imap, uids[i:i + 100])
    return uit


def _verzonden(imap, sinds: date) -> list[tuple[str, datetime]]:
    naam = Z.speciale_map(imap, "\\Sent", "Sent")
    return [(a.strip().lower(), _tijd(k["datum"])) for k in _kopjes(imap, naam, sinds)
            for _, a in email.utils.getaddresses([k["aan"]]) if a]


def overzicht(dagen: int) -> None:
    klanten = klant_adressen()
    vandaag = date.today()
    with Z.imap_sessie() as imap:
        bestaand = {n for n, _ in Z.mappen_lijst(imap)}
        verzonden = _verzonden(imap, vandaag - timedelta(days=dagen + 7))
        laatste: dict[str, dict] = {}
        for mapnaam in (m for m in INKOMEND if m in bestaand):
            kopjes = _kopjes(imap, mapnaam, vandaag - timedelta(days=dagen))
            print(f"{mapnaam}: {len(kopjes)} berichten sinds {dagen} dagen")
            for k in kopjes:
                a = _adres(k["van"])
                if a and not a.endswith(EIGEN) and (a not in laatste or _tijd(k["datum"]) > laatste[a]["t"]):
                    laatste[a] = {**k, "map": mapnaam, "t": _tijd(k["datum"])}
    print(f"Verzonden: {len(verzonden)} geadresseerden sinds {dagen + 7} dagen\n")
    for a, k in sorted(laatste.items(), key=lambda x: (x[0] not in klanten, x[1]["t"])):
        stand = "BEANTWOORD" if any(v == a and t > k["t"] for v, t in verzonden) else "OPEN"
        soort = "KLANT" if a in klanten else "overig"
        print(f"{stand:10} {soort:6} {k['map']} uid={k['uid']} {k['t']:%d-%m %H:%M} {a} | {k['onderwerp']}")


def lees(uid: str, mapnaam: str) -> None:
    with Z.imap_sessie() as imap:
        Z.kies(imap, mapnaam)
        msg = Z.haal_bericht(imap, Z.uid_lijst(uid)[0])
    for kop in ("From", "To", "Date", "Subject"):
        print(f"{kop}: {Z.kop_tekst(msg, kop)}")
    print("\n" + Z.mail_tekst(msg))


def antwoord(uid: str, mapnaam: str, tekst: str, echt: bool) -> int:
    klanten = klant_adressen()
    c = Z.instellingen()
    with Z.imap_sessie() as imap:
        Z.kies(imap, mapnaam)
        orig = Z.haal_bericht(imap, Z.uid_lijst(uid)[0])
        aan = _adres(Z.kop_tekst(orig, "From"))
        fouten = redenen_tegen(aan, klanten, _tijd(Z.kop_tekst(orig, "Date")),
                               _verzonden(imap, date.today() - timedelta(days=30)),
                               Z.kop_tekst(orig, "Subject") + "\n" + _eigen_tekst(orig, None), tekst)
        if fouten:
            print("NIET VERSTUURD:\n- " + "\n- ".join(fouten))
            return 2
        msg = Z.bouw_bericht(c["van"], aan, Z.antwoord_onderwerp(Z.kop_tekst(orig, "Subject"), ""),
                             tekst, antwoord_op=orig)
        if not echt:
            print(f"PROEF, niets verstuurd. Aan: {aan} | {msg['Subject']}\n\n{tekst}")
            return 0
        with smtplib.SMTP_SSL(c["smtp_host"], 465, timeout=30) as smtp:
            smtp.login(c["gebruiker"], c["wachtwoord"])
            smtp.send_message(msg)
        # Niet zelf in Verzonden zetten: Zoho bewaart een SMTP-verzending al (anders staat hij er twee keer).
    print(f"Verstuurd aan {aan}: {msg['Subject']}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="wat", required=True)
    s.add_parser("overzicht").add_argument("--dagen", type=int, default=4)
    for naam in ("lees", "antwoord"):
        sp = s.add_parser(naam)
        sp.add_argument("uid")
        sp.add_argument("--map", default="INBOX")
        if naam == "antwoord":
            sp.add_argument("--echt", action="store_true")
    a = p.parse_args()
    if a.wat == "overzicht":
        overzicht(a.dagen)
    elif a.wat == "lees":
        lees(a.uid, a.map)
    else:
        return antwoord(a.uid, a.map, sys.stdin.read().strip(), a.echt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
