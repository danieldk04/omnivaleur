"""Een account met status `complimentary` mag in het dashboard geen slotscherm krijgen.

Janina (creator, 06-12-2026) zag "Your free trial has ended" terwijl de server
haar gewoon toeliet: renderBilling kende de status niet.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent / "frontend" / "app.html"

STUB = """
const els = {};
const el = id => els[id] || (els[id] = {style: {}, textContent: '', className: '', innerHTML: ''});
const document = {getElementById: el};
const SESSIE = {lees: () => 'a@b.nl'};
let lastPromo = null;
const fillPromoBox = () => {}, vulPaywallVerwijzing = () => {}, renderPromo = () => {},
      loadInvoices = () => {}, openPortal = () => {}, startCheckout = () => {};
"""


@pytest.mark.skipif(not shutil.which("node"), reason="node ontbreekt")
def test_gratis_toegang_krijgt_geen_slotscherm():
    html = APP.read_text(encoding="utf-8")
    start = html.index("function renderBilling(data) {")
    functie = html[start:html.index("async function sendTestReminderMail", start)]
    proef = """
    renderBilling({status: 'complimentary', plan: 'pro', access_allowed: true,
                   grace_days_left: null, trial_ends_at: '2026-11-20T00:00:00Z'});
    if (el('paywall-overlay').style.display !== 'none') throw new Error('slotscherm staat open');
    if (el('billing-upgrade-card').style.display !== 'none') throw new Error('koopkaart staat open');
    if (el('billing-beheer').style.display !== 'none') throw new Error('beheerknop zonder Stripe');
    renderBilling({status: 'trial_expired', access_allowed: false, grace_days_left: 0});
    if (el('paywall-overlay').style.display !== 'flex') throw new Error('verlopen proef niet op slot');
    """
    uit = subprocess.run(["node", "-e", STUB + functie + proef], capture_output=True, text=True)
    assert uit.returncode == 0, uit.stderr[-600:]
