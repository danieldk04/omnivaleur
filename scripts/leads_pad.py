"""Waar de leadbestanden staan (29-11-2026).

`scripts/output/leads` is in git een symlink naar een map in de home van één account
(/Users/Danie/...), onleesbaar op elk ander account. Volgorde: omgevingsvariabele
OMNIVALEUR_LEADS_DIR, dan het oude pad als dat leesbaar is, anders de lokale map
~/Library/Application Support/omnivaleur/leads.
"""
import os
from pathlib import Path


def leads_map(scripts_dir: Path) -> Path:
    env = os.environ.get("OMNIVALEUR_LEADS_DIR")
    if env:
        return Path(env).expanduser()
    oud = scripts_dir / "output" / "leads"
    try:
        if oud.exists() and os.access(oud, os.R_OK | os.X_OK):
            return oud
    except OSError:
        pass
    lokaal = Path.home() / "Library" / "Application Support" / "omnivaleur" / "leads"
    return lokaal if lokaal.exists() else oud
