"""De Light-naar-Pro upgrade factureert het verschil meteen (05-12-2026)."""
import inspect

from backend.api import billing


def test_upgrade_factureert_verschil_meteen():
    bron = inspect.getsource(billing.upgrade_to_pro)
    assert 'proration_behavior="always_invoice"' in bron
    assert "create_prorations" not in bron
    assert '"plan": PLAN_PRO' in bron
