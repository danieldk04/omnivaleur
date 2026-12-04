-- Revaleur, 04-12-2026: alles wat Shopify na de betaling deed (verzonden, bezorgd, retour, terugbetaling) en blog in het NL.
-- Draai in de SQL-editor van HET REVALEUR-PROJECT (pwptworlzhgcombgearz). Mag vaker draaien.

ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS payment_intent TEXT;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS telefoon TEXT;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS vervoerder TEXT;              -- postnl, dhl, dpd, ups, anders
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS verzonden_op TIMESTAMPTZ;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS afgeleverd_op TIMESTAMPTZ;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS terugbetaald DECIMAL(10,2) DEFAULT 0;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS terugbetaald_op TIMESTAMPTZ;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS mail_verzonden_op TIMESTAMPTZ;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS mail_afgeleverd_op TIMESTAMPTZ;
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS mail_daniel_op TIMESTAMPTZ;   -- melding "nieuwe bestelling" aan info@
ALTER TABLE bestellingen ADD COLUMN IF NOT EXISTS notitie TEXT;
-- status: betaald, verzonden, afgeleverd, deels_terugbetaald, terugbetaald

CREATE TABLE IF NOT EXISTS retouren (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nummer BIGINT GENERATED ALWAYS AS IDENTITY,
    bestelling_id UUID NOT NULL REFERENCES bestellingen(id) ON DELETE CASCADE,
    product_ids TEXT[] NOT NULL,
    reden TEXT,
    status TEXT NOT NULL DEFAULT 'aangevraagd',   -- aangevraagd, ontvangen (= terugbetaald), afgewezen
    bedrag DECIMAL(10,2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    afgehandeld_op TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_retouren_bestelling ON retouren(bestelling_id);
ALTER TABLE retouren ENABLE ROW LEVEL SECURITY;   -- alleen de service-sleutel (API)

ALTER TABLE artikelen ADD COLUMN IF NOT EXISTS titel_nl TEXT;
ALTER TABLE artikelen ADD COLUMN IF NOT EXISTS html_nl TEXT;
ALTER TABLE artikelen ADD COLUMN IF NOT EXISTS beschrijving TEXT;
ALTER TABLE artikelen ADD COLUMN IF NOT EXISTS beschrijving_nl TEXT;
ALTER TABLE artikelen ADD COLUMN IF NOT EXISTS beeld TEXT;
