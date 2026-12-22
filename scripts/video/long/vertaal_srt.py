"""vertaal_srt.py <bron.srt> <vertaling.tsv> <uitvoer-zonder-extensie>: zet vertaalde zinnen op de tijden van de Engelse ondertitels.
tsv per regel: nummers van de Engelse regels (3 of 5-6), daarna een kolom per taal: nl, de, fr. Stopt als er een regel ontbreekt of dubbel is."""
import re
import sys
import textwrap

bron, tsv, uit = sys.argv[1:4]
cues = {int(b.split("\n")[0]): b.split("\n")[1] for b in re.split(r"\n\n+", open(bron, encoding="utf8").read().strip())}
rijen, gezien = [], []
for r in open(tsv, encoding="utf8"):
    nrs, *talen = r.rstrip("\n").split("\t")
    a, b = (nrs.split("-") + [nrs])[:2]
    gezien += range(int(a), int(b) + 1)
    rijen.append((cues[int(a)].split(" --> ")[0], cues[int(b)].split(" --> ")[1], talen))
    assert len(talen) == 3 and all(talen), f"kolom ontbreekt bij {nrs}"
assert gezien == sorted(cues), "regels ontbreken of staan dubbel"
sec = lambda t: sum(float(x) * y for x, y in zip(t.replace(",", ".").split(":"), (3600, 60, 1)))
for k, taal in enumerate(("nl", "de", "fr")):
    snel = [(a, len(t[k]) / (sec(b) - sec(a))) for a, b, t in rijen]
    with open(f"{uit}.{taal}.srt", "w", encoding="utf8") as f:
        for i, (a, b, t) in enumerate(rijen, 1):
            f.write(f"{i}\n{a} --> {b}\n{textwrap.fill(t[k], 52)}\n\n")
    print(taal, len(rijen), "regels; sneller dan 24 tekens per seconde:", [(a, round(s)) for a, s in snel if s > 24])
