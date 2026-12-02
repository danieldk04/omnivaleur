"""Nederlandse klanten krijgen Nederlandse automatische mails (02-12-2026)."""
from backend.services import mail_nl


def test_taalkeuze():
    assert mail_nl.is_nl("info@karaoke-jo.nl") and mail_nl.is_nl("a@b.BE")
    assert not mail_nl.is_nl("a@gmail.com") and not mail_nl.is_nl(None)


def test_alle_nl_mails_zijn_nederlands_en_zonder_streepjes():
    c = "info@omnivaleur.com"
    mails = [mail_nl.trial_reminder_nl(2, 3, "https://x", c), mail_nl.final_warning_nl(1, "https://x", c),
             mail_nl.locked_nl("https://x", c), mail_nl.verkoop_nl(1, c), mail_nl.verkoop_nl(3, c),
             mail_nl.offline_nl(2, "5 uur", c), mail_nl.aanmelding_nl("a***@b.nl", "https://l", c),
             mail_nl.beloning_nl("wat", 1, c)]
    for onderwerp, tekst in mails:
        assert tekst.startswith("Hoi,") or "Hoi," in tekst[:10]
        assert "Best regards" not in tekst and "Hi," not in tekst
        assert "—" not in onderwerp + tekst and "–" not in onderwerp + tekst


def test_verkoopmail_noemt_dashboard():
    assert "dashboard" in mail_nl.verkoop_nl(1, "c")[1]
