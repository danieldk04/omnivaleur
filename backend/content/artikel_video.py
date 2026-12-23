"""Uitlegvideo's van ons YouTube-kanaal bij de artikelen waar ze over gaan (Daniel, 22-12-2026).

Per artikel de video's op volgorde van voorkeur; getoond wordt de eerste die al openbaar is.
Zo verschijnt een ingeplande video vanzelf en ziet niemand "video niet beschikbaar".
Nieuwe video: zet hem in VIDEOS en koppel hem hieronder aan de artikelen die hetzelfde uitleggen.
`kort` is de link in de YouTube-beschrijving: omnivaleur.com/v/<kort>. Die telt de klik (backend/main.py)
en stuurt door met de meet-tags van `campagne`. `naar` is de logische volgende stap na die video, per taal: een gratis hulpmiddel
of een vergelijking (Daniel, 23-12-2026). Zonder `naar` wordt het de homepage.
`openbaar: None` betekent: wacht op akkoord van Daniel. De korte link werkt dan al, maar geen enkel artikel toont de video.
`geluid_nl`: het Nederlandse geluidsspoor staat gepubliceerd in Studio.
"""
from datetime import datetime, timezone

SITE_URL = "https://omnivaleur.com"

VIDEOS = {
    "algoritme": {
        "id": "Ve_EFmNLO7Y",
        "kort": "algorithm",
        "campagne": "yt-vinted-algorithm",
        # De video laat uitrekenen of een bump loont; de rekenhulp doet precies dat.
        "naar": {"en": "/tools/profit-margin-calculator", "nl": "/nl/tools/winstmarge-berekenen"},
        "titel": "How the Vinted Algorithm Works (From Vinted's Own Help Page)",
        "beschrijving": "Vinted's help centre names fifteen parameters that decide which listings buyers see. "
                        "This video goes through the ones that matter most, with one real jacket as the example.",
        "beeld": "/assets/blog/video/vinted-algorithm-v2.jpg",
        "openbaar": datetime(2026, 12, 22, 18, 40, tzinfo=timezone.utc),
        "geluid_nl": True,
        "duur": "PT7M8S",
        "minuten": 7,
    },
    "weergaven": {
        "id": "xrKj73uzkYM",
        "kort": "views",
        "campagne": "yt-vinted-views",
        "naar": {"en": "/tools/listing-description-generator", "nl": "/nl/tools/advertentietekst-generator"},
        "titel": "How to Get More Views on Vinted: 6 Checks for Every Listing",
        "beschrijving": "Six checks for any Vinted listing that hardly gets seen: the five fields, title and "
                        "description, measurements, photos, hidden listings and price.",
        "beeld": "/assets/blog/video/how-to-get-more-views-on-vinted-v2.jpg",
        # Ingepland in YouTube Studio op zo 27-12-2026 18:00 (Nederlandse tijd).
        "openbaar": datetime(2026, 12, 27, 17, 0, tzinfo=timezone.utc),
        "geluid_nl": True,
        "duur": "PT7M8S",
        "minuten": 7,
    },
    # Nog niet aan de twee artikelen over verzendopties gekoppeld: die spreken de video tegen tot de nieuwe tekst live staat (docs/overdracht.md).
    "verzenden": {
        "id": "KiwKmzV9ri4",
        "kort": "shipping",
        "campagne": "yt-vinted-shipping",
        "naar": {"en": "/tools/profit-margin-calculator", "nl": "/nl/tools/winstmarge-berekenen"},
        "titel": "Vinted Shipping: 5 Mistakes That Cancel Your Sale",
        "beschrijving": "How Vinted shipping works and the five mistakes that can cancel a sale: parcel size, carriers, "
                        "the label, packing and the deadline. Based on Vinted's own help pages.",
        "beeld": "/assets/blog/video/vinted-shipping-mistakes.jpg",
        # Ingepland in YouTube Studio op di 29-12-2026 18:00 (Nederlandse tijd), akkoord Daniel 23-12.
        "openbaar": datetime(2026, 12, 29, 17, 0, tzinfo=timezone.utc),
        "duur": "PT5M18S",
        "minuten": 5,
    },
}

# (taal, slug zoals in het adres) -> video's op volgorde van voorkeur
ARTIKELEN = {
    ("en", "how-to-get-more-views-on-vinted"): ("weergaven", "algoritme"),
    ("nl", "hoe-krijg-je-meer-weergaven-op-vinted"): ("weergaven", "algoritme"),
    ("en", "how-to-photograph-clothes-for-vinted"): ("weergaven", "algoritme"),
    ("nl", "kleding-fotograferen-voor-vinted"): ("weergaven", "algoritme"),
    ("en", "best-time-to-post-on-vinted"): ("algoritme",),
    ("nl", "beste-tijd-om-te-plaatsen-op-vinted"): ("algoritme",),
    ("en", "relisting-vs-bumping-second-hand"): ("algoritme",),
    ("nl", "opnieuw-plaatsen-of-omhoogbellen"): ("algoritme",),
}


def video_link(kort: str, taal: str = "en") -> tuple[str, str] | None:
    """(campagne, doel met meet-tags) van een korte videolink, of None als hij niet bestaat."""
    for v in VIDEOS.values():
        if v["kort"] == kort:
            naar = v.get("naar") or {}
            pad = naar.get(taal) or naar.get("en") or "/"
            return v["campagne"], f"{pad}?utm_source=youtube&utm_medium=video&utm_campaign={v['campagne']}"
    return None


def artikel_video(language: str, slug: str, nu: datetime | None = None) -> dict | None:
    nu = nu or datetime.now(timezone.utc)
    for sleutel in ARTIKELEN.get((language, slug), ()):
        video = VIDEOS[sleutel]
        if video["openbaar"] and video["openbaar"] <= nu:
            return {
                **video,
                "json_ld": {
                    "@context": "https://schema.org",
                    "@type": "VideoObject",
                    "name": video["titel"],
                    "description": video["beschrijving"],
                    "thumbnailUrl": f"{SITE_URL}{video['beeld']}",
                    "uploadDate": video["openbaar"].isoformat(),
                    "duration": video["duur"],
                    "embedUrl": f"https://www.youtube.com/embed/{video['id']}",
                    "inLanguage": "en",
                },
            }
    return None
