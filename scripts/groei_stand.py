"""Stand van de A/B-tests en de open groeistappen, voor de maandagronde die ze uitvoert.
Gebruik (met SUPABASE_URL en SUPABASE_KEY in de omgeving): python3 scripts/groei_stand.py
Toont alleen aantallen, geen adressen."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.services import mail_antwoorden, test_rondes, week_dashboard as wd  # noqa: E402


def main() -> None:
    lead: dict[str, dict] = {}
    for naam in ("mp_leads", "2dh_leads", "leads", "extra_leads"):
        for x in wd._leadgen(naam) or []:
            e = str(x.get("email") or "").lower()
            if e:
                lead.setdefault(e, x)
    reacties = [r for r in mail_antwoorden.herzien(wd._leadgen("mail_reacties")) if isinstance(r, dict)]
    reageerde = {str(r.get("adres", "")).lower() for r in reacties}
    warm = {str(r.get("adres", "")).lower() for r in reacties if r.get("soort") == "warm"}
    stand = wd.mail_tests(wd._leadgen("mail_state") or {}, lead, reageerde, warm, set(),
                          test_rondes.ronde_sinds(wd._leadgen("test_besluiten")))
    stappen = [s for s in wd.log_lijst(wd.log_laden()) if s.get("status") == "actief"][:3]
    print(json.dumps({"mailtests": stand, "groeistappen": stappen}, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
