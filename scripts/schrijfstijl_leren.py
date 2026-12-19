#!/usr/bin/env python3
"""Leert Daniels schrijfstijl uit wat hij echt verstuurt.

Drie opdrachten:
  concept   bewaart een concept dat Claude schreef (tekst via stdin)
  ophalen   leest nieuwe, door Daniel zelf verstuurde mails uit Zoho en zet ze
            naast het bijbehorende concept, in data/schrijfstijl/nieuw.json
  klaar     markeert alles uit nieuw.json als verwerkt

Eigen mails herkennen we aan de kop X-Mailer: Zoho Mail. De koude mails van de
machine hebben die kop niet. Alles staat in data/schrijfstijl/, buiten git,
want er staan klantgegevens in. Alleen docs/schrijfstijl-daniel.md gaat mee.
"""
import argparse
import email
import html
import imaplib
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from email import policy
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "schrijfstijl"
CONCEPTEN = DATA / "concepten"
GEZIEN = DATA / "gezien.json"
NIEUW = DATA / "nieuw.json"
MAX_TEKST = 3000
CONCEPT_VENSTER = timedelta(days=4)

# Ook Outlook: "-----Oorspronkelijk bericht-----" en "Op 18-12-2026, 10:21 heeft X geschreven:".
CITAAT_START = re.compile(
    r"^\s*(-{2,}\s*)?(Op|On)\s(?=.*\d).+(schreef|wrote|geschreven:).*$|"
    r"^\s*-{2,}\s*(Oorspronkelijk bericht|Original Message)\s*-{2,}", re.I)
# "Van:" is pas een citaatkop als er een tweede kopregel op volgt: een klant schrijft het ook zelf.
CITAAT_VAN = re.compile(r"^\s*\*?(Van|From):\*?\s.+$", re.I)
CITAAT_VERVOLG = re.compile(r"^\s*\*?(Verzonden|Sent|Datum|Date|Aan|To|Onderwerp|Subject):", re.I)


def _env() -> None:
    for regel in (ROOT / ".env").read_text().splitlines():
        regel = regel.strip()
        if "=" in regel and not regel.startswith("#"):
            k, v = regel.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _html_naar_regels(bron: str) -> str:
    """Outlook stuurt soms alles op een regel: de regels volgen uit de blok-tags, niet uit de bron."""
    bron = re.sub(r"(?is)<(head|style|script)\b.*?</\1>|<!--.*?-->", "", bron)
    bron = re.sub(r"\s+", " ", bron)
    bron = re.sub(r"(?i)<(br|hr)\b[^>]*>|</?(div|p|tr|li|ul|ol|table|blockquote|h\d)\b[^>]*>", "\n", bron)
    return html.unescape(re.sub(r"<[^>]+>", "", bron)).replace("\xa0", " ")


def _eigen_tekst(msg: email.message.EmailMessage, max_tekst: int | None = MAX_TEKST) -> str:
    """Wat de afzender zelf schreef, zonder het geciteerde bericht eronder."""
    deel = msg.get_body(("plain",))
    if deel is not None:
        tekst = deel.get_content()
    else:
        deel = msg.get_body(("html",))
        tekst = _html_naar_regels(deel.get_content()) if deel else ""
    alle = tekst.splitlines()
    gevuld = [r.strip() for r in alle if r.strip()]
    regels, n = [], 0
    for regel in alle:
        if regel.strip():
            n += 1
        volgende = gevuld[n:n + 3]
        # Een lange "Op ... geschreven:" loopt door op de volgende regel.
        datumregel = re.match(r"(?i)\s*(Op|On)\s.*\d{1,2}:\d{2}", regel)
        samen = f"{regel} {volgende[0]}" if datumregel and volgende else regel
        if (regel.lstrip().startswith(">") or CITAAT_START.match(samen)
                or (CITAAT_VAN.match(regel) and any(CITAAT_VERVOLG.match(v) for v in volgende))):
            break
        regels.append(regel.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(regels)).strip()[:max_tekst]


def _gezien() -> set[str]:
    return set(json.loads(GEZIEN.read_text())) if GEZIEN.exists() else set()


def cmd_concept(a) -> None:
    CONCEPTEN.mkdir(parents=True, exist_ok=True)
    tekst = sys.stdin.read().strip()
    if not tekst:
        sys.exit("Geen conceptttekst via stdin ontvangen.")
    nu = datetime.now(timezone.utc)
    # Twee concepten in dezelfde seconde overschreven elkaar (21-10-2026: het
    # onboardingconcept van de ene klant verdween onder dat van de volgende).
    pad = CONCEPTEN / f"{nu:%Y%m%d-%H%M%S}.json"
    volgnr = 2
    while pad.exists():
        pad = CONCEPTEN / f"{nu:%Y%m%d-%H%M%S}-{volgnr}.json"
        volgnr += 1
    pad.write_text(json.dumps({
        "aan": a.aan.strip().lower(), "onderwerp": a.onderwerp or "",
        "gemaakt": nu.isoformat(), "tekst": tekst}, ensure_ascii=False, indent=1))
    print(f"Concept bewaard: {pad.name}")


def _concepten() -> list[dict]:
    uit = []
    for pad in sorted(CONCEPTEN.glob("*.json")) if CONCEPTEN.exists() else []:
        c = json.loads(pad.read_text())
        c["gemaakt_dt"] = datetime.fromisoformat(c["gemaakt"])
        uit.append(c)
    return uit


def cmd_ophalen(a) -> None:
    _env()
    DATA.mkdir(parents=True, exist_ok=True)
    gezien, concepten = _gezien(), _concepten()
    eigen = os.environ["MAIL_USER"].lower()
    sinds = (date.today() - timedelta(days=a.dagen)).strftime("%d-%b-%Y")
    nieuw: list[dict] = []
    totaal = eigen_n = al_gezien = 0
    with imaplib.IMAP4_SSL(os.environ["IMAP_HOST"], 993) as imap:
        imap.login(os.environ["MAIL_USER"], os.environ["MAIL_PASS"])
        if imap.select('"Verzonden"', readonly=True)[0] != "OK":
            sys.exit("Map Verzonden niet gevonden: dit is een storing, geen lege lijst.")
        nummers = (imap.search(None, f"(SINCE {sinds})")[1][0] or b"").split()
        for n in nummers:
            kop = email.message_from_bytes(imap.fetch(
                n, "(BODY.PEEK[HEADER.FIELDS (X-MAILER MESSAGE-ID)])")[1][0][1])
            mid = str(kop.get("Message-ID") or "").strip()
            totaal += 1
            # Eigen mails herkennen aan de kop; de machine zet die niet.
            if not mid or "zoho mail" not in str(kop.get("X-Mailer") or "").lower():
                continue
            eigen_n += 1
            if mid in gezien:
                al_gezien += 1
                continue
            ruw = imap.fetch(n, "(BODY.PEEK[])")[1][0][1]
            msg = email.message_from_bytes(ruw, policy=policy.default)
            aan = parseaddr(str(msg.get("To") or ""))[1].lower()
            if not aan or aan == eigen:
                continue
            try:
                wanneer = parsedate_to_datetime(str(msg.get("Date")))
            except Exception:  # noqa: BLE001
                wanneer = datetime.now(timezone.utc)
            passend = [c for c in concepten if c["aan"] == aan
                       and timedelta(0) <= wanneer - c["gemaakt_dt"] <= CONCEPT_VENSTER]
            concept = max(passend, key=lambda c: c["gemaakt_dt"]) if passend else None
            nieuw.append({
                "message_id": mid, "wanneer": wanneer.isoformat(), "aan": aan,
                "onderwerp": str(msg.get("Subject") or ""),
                "antwoord": bool(msg.get("In-Reply-To")),
                "verstuurd": _eigen_tekst(msg),
                "concept": concept["tekst"] if concept else None})
    nieuw.sort(key=lambda m: m["wanneer"])
    NIEUW.write_text(json.dumps(nieuw, ensure_ascii=False, indent=1))
    mt = sum(1 for m in nieuw if m["concept"])
    # Zonder deze cijfers lijkt "0 nieuw" op een kapotte koppeling.
    print(f"Gekeken: {totaal} mails in Verzonden (laatste {a.dagen} dagen), "
          f"{eigen_n} van Daniel, {al_gezien} daarvan al verwerkt.")
    print(f"{len(nieuw)} nieuwe eigen mails, waarvan {mt} met concept ernaast -> {NIEUW}")


def cmd_klaar(_a) -> None:
    ids = {m["message_id"] for m in json.loads(NIEUW.read_text())}
    GEZIEN.write_text(json.dumps(sorted(_gezien() | ids)))
    print(f"{len(ids)} mails als verwerkt gemarkeerd.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("concept")
    c.add_argument("--aan", required=True)
    c.add_argument("--onderwerp", default="")
    c.set_defaults(f=cmd_concept)
    o = sub.add_parser("ophalen")
    o.add_argument("--dagen", type=int, default=3)
    o.set_defaults(f=cmd_ophalen)
    sub.add_parser("klaar").set_defaults(f=cmd_klaar)
    args = p.parse_args()
    args.f(args)
