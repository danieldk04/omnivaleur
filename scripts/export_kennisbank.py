#!/usr/bin/env python3
"""Bundelt de losse geheugenbestanden tot docs/kennisbank.md.

De geheugenmap hangt aan één Claude-account. Een tweede ontwikkelaar ziet die
niet. Dit script maakt er één bestand van dat wél in de repo staat.
"""
import os, re, glob, datetime, pathlib

# De mapnaam volgt uit het pad van de repo. Een vast pad brak op de nieuwe Mac: 0 lessen
# gevonden en de hele kennisbank leeg overschreven (25-11 tot 07-12-2026).
REPO = pathlib.Path(__file__).resolve().parent.parent
MEM = pathlib.Path.home() / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(REPO)) / "memory"
OUT = pathlib.Path(__file__).resolve().parent.parent / "docs/kennisbank.md"

HEADER = """# Kennisbank — wat eerdere sessies hebben geleerd

Dit bestand staat in de repo en reist dus mee naar elk account en elke machine.
De losse geheugenbestanden onder `~/.claude/projects/.../memory/` zijn **per
account** en voor een tweede ontwikkelaar onzichtbaar; dit is de overdraagbare
kopie daarvan.

Lees dit samen met [team-notes.md](team-notes.md): team-notes is het dagboek
(wat er wanneer gebeurde), deze kennisbank is de les (wat je voortaan moet weten
om dezelfde fout niet nog eens te maken).

Nieuwste bovenaan. De datum is wanneer de les is vastgelegd of bijgewerkt.
Verwijzingen tussen lessen staan als "zie: naam-van-de-les" — zoek op die naam
in dit bestand.

Bijwerken: `python3 scripts/export_kennisbank.py` en het resultaat committen.

---
"""

# Geheugen van Daniels andere mappen (o.a. Downloads: daar schrijft de nachtelijke
# Dreaming-taak naartoe). Dezelfde regel: wat alleen op één account staat, bestaat voor
# de ander niet. Eigen bestand, zodat de omnivaleur-kennisbank leesbaar blijft.
OUT2 = pathlib.Path(__file__).resolve().parent.parent / "docs/kennisbank-overig.md"
PROJ = pathlib.Path.home() / ".claude/projects"
SECRET = re.compile(r"sk-[A-Za-z0-9]{10,}|sk_[a-f0-9]{20,}|\d{8,10}:AA[\w-]{30,}|sb_secret_\w{6,}|eyJ[A-Za-z0-9]{20,}|AIza[\w-]{20,}|whsec_|rk_live|sk_live")

KOP = re.compile(r"^## ([^\n]+)\n\n\*(\d{2})-(\d{2})-(\d{4})", re.M)

def samenvoegen(bestand: pathlib.Path, kop: str, nieuw: list[str]) -> int:
    """Voeg toe aan wat er al staat; een les die hier niet lokaal bestaat blijft staan.
    Bij dezelfde naam wint de nieuwste datum. Geeft het totaal aantal lessen."""
    oud = bestand.read_text() if bestand.exists() else ""
    starts = [m.start() for m in KOP.finditer(oud)]
    bestaand = [oud[a:b].strip() + "\n" for a, b in zip(starts, starts[1:] + [len(oud)])]
    lessen: dict[str, tuple[str, str]] = {}
    for blok in bestaand + nieuw:
        naam, dag, maand, jaar = KOP.match(blok).groups()
        datum = jaar + maand + dag
        if naam not in lessen or datum >= lessen[naam][0]:
            lessen[naam] = (datum, blok.strip() + "\n")
    blokken = [b for _, b in sorted(lessen.values(), key=lambda x: x[0], reverse=True)]
    bestand.write_text("\n".join([kop] + blokken))
    return len(blokken)

def overig() -> None:
    parts = ["# Kennisbank overig: geheugen uit Daniels andere mappen\n\nAutomatisch gemaakt door `scripts/export_kennisbank.py`. Per kopje staat de map waaruit de les komt. Bevat Downloads (hier schrijft de nachtelijke Dreaming-taak), Documents, crosslist-eu en de andere projecten.\n\n---\n"]
    for d in sorted(PROJ.glob("*/memory")):
        proj = d.parent.name
        if proj.endswith("-omnivaleur") or "scratch" in proj or "worktrees" in proj:
            continue
        fs = [f for f in glob.glob(str(d / "*.md")) if not f.endswith("MEMORY.md")]
        fs.sort(key=os.path.getmtime, reverse=True)
        for f in fs:
            txt = open(f).read()
            if SECRET.search(txt):
                continue
            date = datetime.date.fromtimestamp(os.path.getmtime(f)).strftime("%d-%m-%Y")
            parts.append(f"## {proj} / {os.path.basename(f)[:-3]}\n\n*{date}*\n\n{re.sub(r'^---\n.*?\n---\n', '', txt, count=1, flags=re.S).strip()}\n\n---\n")
    n = samenvoegen(OUT2, parts[0], parts[1:])
    print(f"{len(parts) - 1} lokale overige lessen, {n} totaal in {OUT2}")

def main() -> None:
    files = [f for f in glob.glob(str(MEM / "*.md")) if not f.endswith("MEMORY.md")]
    files.sort(key=os.path.getmtime, reverse=True)
    parts = [HEADER]
    for f in files:
        txt = open(f).read()
        if SECRET.search(txt):
            continue
        body, desc = txt, ""
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", txt, re.S)
        if m:
            body = m.group(2)
            d = re.search(r"^description:\s*(.*)$", m.group(1), re.M)
            if d:
                desc = d.group(1).strip()
        body = re.sub(r"\[\[([^\]]+)\]\]", r'"\1"', body)
        name = os.path.basename(f)[:-3]
        date = datetime.date.fromtimestamp(os.path.getmtime(f)).strftime("%d-%m-%Y")
        parts.append(f"## {name}\n\n*{date} — {desc}*\n\n{body.strip()}\n\n---\n")
    n = samenvoegen(OUT, HEADER, parts[1:])
    print(f"{len(parts) - 1} lokale lessen, {n} totaal in {OUT}")
    overig()

if __name__ == "__main__":
    main()
