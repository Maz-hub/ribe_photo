from flask import Flask, render_template, request, Response, abort
from cloudinary.utils import cloudinary_url
import cloudinary
import cloudinary.api  # required: `import cloudinary` alone does not load submodules
import html as html_lib  # used to escape user input in send_email to prevent XSS
import json
import os
from pathlib import Path
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from dotenv import load_dotenv

# Flask instance
app = Flask(__name__)


# Load environment variables
if os.getenv("FLASK_ENV") != "production":
    load_dotenv()


# Cloudinary configuration
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)

SPORTS_EVENTS = [
    {
        "slug": "3-jours-daigle-2026",
        "title": "3 Jours d'Aigle",
        "sport": "Track cycling",
        "classification": "UCI Class 1",
        "start_date": "2026-09-24",
        "end_date": "2026-09-26",
        "date_display": "24–26 September 2026",
        "venue": "UCI World Cycling Centre",
        "city": "Aigle",
        "country": "Switzerland",
        "cloudinary_id": "_R5A0220_aodh3h",
        "alt_text": "3 Jours d'Aigle 2026 — track cycling at UCI World Cycling Centre, Aigle",
        "published": True,
    },
    {
        "slug": "4-jours-de-geneve-2026",
        "title": "4 Jours de Genève",
        "sport": "Track cycling",
        "classification": "Opening Evening",
        "start_date": "2026-11-26",
        "end_date": "2026-11-26",
        "date_display": "26 November 2026",
        "venue": "Vélodrome de Genève",
        "city": "Geneva",
        "country": "Switzerland",
        "cloudinary_id": "_R5A2258_zgqu06",
        "alt_text": "4 Jours de Genève 2026 — track cycling at the Vélodrome de Genève, Geneva",
        "published": True,
    },
]


def _render_event(event):
    return {**event, "feature_url": cloudinary_url(event["cloudinary_id"])[0]}


# ---------------------------------------------------------------------------
# Gallery helpers — each route calls cloudinary.api.resources_by_ids()
# ---------------------------------------------------------------------------

_FULL_WIDTHS  = [800, 1200, 1600, 1920]
_TWO_WIDTHS   = [600, 900, 1200]
_THREE_WIDTHS = [400, 600, 800]

_SIZES_FULL  = "(min-width: 1400px) 1320px, (min-width: 1200px) calc(100vw - 8rem), calc(100vw - 3rem)"
_SIZES_TWO   = "(min-width: 1200px) calc(50vw - 5rem), (min-width: 768px) 50vw, calc(100vw - 3rem)"
_SIZES_THREE = "(min-width: 768px) 33vw, calc(100vw - 3rem)"


def _gallery_image(public_id, images_by_id, widths, sizes):
    """Build an image dict with srcset URLs. Local URL generation only — no API call."""
    meta  = images_by_id.get(public_id, {})
    ctx   = meta.get("context", {})
    alt   = ctx.get("alt") or ctx.get("caption") or (
        f"{ctx['event']} — {ctx['sport']}" if ctx.get("event") else "Sports photography — Ribe Photo"
    )
    srcset = ", ".join(
        f"{cloudinary_url(public_id, width=w, crop='scale')[0]} {w}w"
        for w in widths
    )
    return {
        "public_id":    public_id,
        "src":          cloudinary_url(public_id, width=max(widths), crop="scale")[0],
        "lightbox_src": cloudinary_url(public_id)[0],
        "srcset":       srcset,
        "sizes":        sizes,
        "alt":          alt,
        "caption":      ctx.get("caption", ""),
        "width":        meta.get("width", 0),
        "height":       meta.get("height", 0),
    }


def _build_gallery_blocks(manifest):
    """Convert manifest editorial_order into rendered block dicts. No API calls."""
    by_id = {img["public_id"]: img for img in manifest.get("images", [])}
    texts = manifest.get("texts", {})
    gi    = _gallery_image  # shorthand

    blocks = []
    for blk in manifest.get("editorial_order", []):
        btype = blk.get("type")
        out   = {"type": btype}

        if btype == "full":
            out["image"] = gi(blk["id"], by_id, _FULL_WIDTHS, _SIZES_FULL)

        elif btype == "two":
            out["images"] = [gi(pid, by_id, _TWO_WIDTHS, _SIZES_TWO) for pid in blk["ids"]]

        elif btype == "three-portrait":
            out["images"] = [gi(pid, by_id, _THREE_WIDTHS, _SIZES_THREE) for pid in blk["ids"]]

        elif btype == "mixed-two":
            ids = blk["ids"]
            ar0 = by_id.get(ids[0], {}).get("aspect_ratio") or 1.0
            ar1 = by_id.get(ids[1], {}).get("aspect_ratio") or 1.0
            total = ar0 + ar1
            pct0  = round(ar0 / total * 100)
            pct1  = 100 - pct0
            out["grid_columns"] = f"{ar0:.3f}fr {ar1:.3f}fr"
            out["images"] = [
                gi(ids[0], by_id, _TWO_WIDTHS, f"(min-width: 768px) {pct0}vw, calc(100vw - 3rem)"),
                gi(ids[1], by_id, _TWO_WIDTHS, f"(min-width: 768px) {pct1}vw, calc(100vw - 3rem)"),
            ]

        elif btype == "text-photo":
            out["text"]  = texts.get(blk["text_key"], [])
            out["image"] = gi(blk["id"], by_id, _TWO_WIDTHS, _SIZES_TWO)

        elif btype == "photo-text":
            out["image"] = gi(blk["id"], by_id, _TWO_WIDTHS, _SIZES_TWO)
            out["text"]  = texts.get(blk["text_key"], [])

        elif btype == "text":
            out["text"] = texts.get(blk["text_key"], [])

        blocks.append(out)
    return blocks


def _load_event_gallery(slug):
    """Return rendered gallery blocks from the event manifest, or None if no manifest."""
    path = Path(__file__).parent / "data" / "events" / slug / "manifest.json"
    if not path.exists():
        return None
    with open(path) as fh:
        manifest = json.load(fh)
    blocks = _build_gallery_blocks(manifest)
    return blocks if blocks else None


@app.route("/sports")
def sports():
    published = sorted(
        [e for e in SPORTS_EVENTS if e["published"]],
        key=lambda e: e["start_date"],
        reverse=True,
    )
    latest = _render_event(published[0]) if published else None
    previous = [_render_event(e) for e in published[1:]]
    return render_template("sports.html", latest_event=latest, previous_events=previous)


@app.route("/sports/<slug>")
def sports_event(slug):
    published = {e["slug"]: e for e in SPORTS_EVENTS if e["published"]}
    event = published.get(slug)
    if event is None:
        abort(404)
    return render_template(
        "sports_event.html",
        event=_render_event(event),
        gallery_blocks=_load_event_gallery(slug),
    )


@app.route('/')
def index():
    hero_image_id = "R5A1359_ucg252"
    hero_image_url = cloudinary_url(hero_image_id)[0]

    sports_data = [
        ("R5A1412_dxb948",  "Perspective"),
        ("_R5A1964_urgx3x", "Focus"),
        ("R5A1453_upmkkp",  "Precision"),
    ]
    sports_images = [
        {"url": cloudinary_url(sid)[0], "caption": cap}
        for sid, cap in sports_data
    ]

    nature_image_url = cloudinary_url("Leman_Ribe_Photo_2_rdyged")[0]
    about_image_url = cloudinary_url("Andrea_Ribero_qoxohn")[0]

    return render_template(
        "index.html",
        hero_image_url=hero_image_url,
        sports_images=sports_images,
        nature_image_url=nature_image_url,
        about_image_url=about_image_url,
    )

@app.route("/galleries")
def galleries():
    # Cover photographs for each collection, in index order:
    # [0] plitvice  [1] dubrovnik  [2] lake_leman  [3] mountains_autumn
    # [4] sahara    [5] mushrooms  [6] mountains_summer
    # [7] mountains_winter  [8] greece
    project_ids = [
        "Title_dbotoo",
        "Title_tpdmtb",
        "Title_2_oza264",
        "Title_le3xqj",
        "title_rmcb2a",
        "Title_cxofnz",
        "Summer_Ribe_Photo_Title_mdd0ql",
        "Winter_Ribe_Photo_Title_l0qjuy",
        "Ribe_Photo_Grece_Title_xsquzx",
    ]
    project_urls = [cloudinary_url(pid)[0] for pid in project_ids]
    return render_template("galleries.html", project_urls=project_urls)

@app.route("/lake_leman")
def lake_leman():
    # Public ID for the banner photo
    banner_id = "Title_2_oza264"

    # Public IDs for the images in the Lake Léman project
    lake_leman_ids = [
        "Leman_Ribe_Photo_7_dizy6f",
        "Leman_Ribe_Photo_14_kcu4ua",
        "Leman_Ribe_Photo_13_tcedfr",
        "Leman_Ribe_Photo_15_xygour",
        "Leman_Ribe_Photo_5_lrlbxn",
        "Leman_Ribe_Photo_12_fydbps",
        "Leman_Ribe_Photo_11_swtdus",
        "Leman_Ribe_Photo_9_i3ozk1",
        "Leman_Ribe_Photo_10_znewj3",
        "Leman_Ribe_Photo_3_ols2wh",
        "Leman_Ribe_Photo_4_noe41u",
        "Leman_Ribe_Photo_8_ug0yhi",
        "Leman_Ribe_Photo_6_bw9mwm",
        "Leman_Ribe_Photo_1_zb9tbz",
        "Leman_Ribe_Photo_2_rdyged",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(lake_leman_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in lake_leman_ids
    ]

    return render_template("lake_leman.html", banner_url=banner_url, project_images=project_images)


#plitvice_national_park_croatia

@app.route("/plitvice_national_park_croatia")
def plitvice_national_park_croatia():
    # Public ID for the banner photo
    banner_id = "Title_2_swksfw"

    # Public IDs for the images in the Lake Léman project
    plitvice_national_park_croatia_ids = [
        "Plitvice_Ribe_Photo_4_j0abpa",
        "Plitvice_Ribe_Photo_21_horvk7",
        "Plitvice_Ribe_Photo_32_cqicg6",
        "Plitvice_Ribe_Photo_36_ca7jdg",
        "Plitvice_Ribe_Photo_31_pfffpr",
        "Plitvice_Ribe_Photo_37_iry8rq",
        "Plitvice_Ribe_Photo_40_empdnd",
        "Plitvice_Ribe_Photo_30_tjilw6",
        "Plitvice_Ribe_Photo_14_fh0va0",
        "Plitvice_Ribe_Photo_39_ghuhwi",
        "Plitvice_Ribe_Photo_13_j3eby0",
        "Plitvice_Ribe_Photo_35_wwzyte",
        "Plitvice_Ribe_Photo_38_gu15z6",
        "Plitvice_Ribe_Photo_26_bvo9jo",
        "Plitvice_Ribe_Photo_22_gvcbie",
        "Plitvice_Ribe_Photo_23_kueffb",
        "Plitvice_Ribe_Photo_19_rrfsby",
        "Plitvice_Ribe_Photo_20_fanw9x",
        "Plitvice_Ribe_Photo_33_tcddfm",
        "Plitvice_Ribe_Photo_10_nroywl",
        "Plitvice_Ribe_Photo_27_kafihk",
        "Plitvice_Ribe_Photo_12_niaq4f",
        "Plitvice_Ribe_Photo_1_lldipa",
        "Plitvice_Ribe_Photo_16_emnhqi",
        "Plitvice_Ribe_Photo_29_p2ixan",
        "Plitvice_Ribe_Photo_8_zkwhxb",
        "Plitvice_Ribe_Photo_9_rab9le",
        "Plitvice_Ribe_Photo_17_lnywdw",
        "Plitvice_Ribe_Photo_28_jlh6ft",
        "Plitvice_Ribe_Photo_34_oqlpcd",
        "Plitvice_Ribe_Photo_25_uokiki",
        "Plitvice_Ribe_Photo_24_pgrtcr",
        "Plitvice_Ribe_Photo_7_csevjh",
        "Plitvice_Ribe_Photo_11_vpn400",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(plitvice_national_park_croatia_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in plitvice_national_park_croatia_ids
    ]

    return render_template("plitvice_national_park_croatia.html", banner_url=banner_url, project_images=project_images)

#dubrovnik_croatia

@app.route("/dubrovnik_croatia")
def dubrovnik_croatia():
    # Public ID for the banner photo
    banner_id = "Title_tpdmtb"

    # Public IDs for the images in the Lake Léman project
    dubrovnik_croatia_ids = [
        "Dubrovnik_Ribe_Photo_30_mhljnj",
        "Dubrovnik_Ribe_Photo_29_thunur",
        "Dubrovnik_Ribe_Photo_25_poveta",
        "Dubrovnik_Ribe_Photo_34_kt9zcr",
        "Dubrovnik_Ribe_Photo_35_gybydv",
        "Dubrovnik_Ribe_Photo_37_lodc5m",
        "Dubrovnik_Ribe_Photo_23_yslhze",
        "Dubrovnik_Ribe_Photo_32_forgbx",
        "Dubrovnik_Ribe_Photo_39_wznlqk",
        "Dubrovnik_Ribe_Photo_36_zfut1f",
        "Dubrovnik_Ribe_Photo_20_lpv7vx",
        "Dubrovnik_Ribe_Photo_9_stegic",
        "Dubrovnik_Ribe_Photo_40_brznpw",
        "Dubrovnik_Ribe_Photo_24_cfmhv2",
        "Dubrovnik_Ribe_Photo_10_g5m1eq",
        "Dubrovnik_Ribe_Photo_15_yfkf2z",
        "Dubrovnik_Ribe_Photo_28_qpskjv",
        "Dubrovnik_Ribe_Photo_4_mspapj",
        "Dubrovnik_Ribe_Photo_41_ymmaij",
        "Dubrovnik_Ribe_Photo_1_skhd2i",
        "Dubrovnik_Ribe_Photo_31_rfnrzo",
        "Dubrovnik_Ribe_Photo_21_f36prs",
        "Dubrovnik_Ribe_Photo_22_zu5khy",
        "Dubrovnik_Ribe_Photo_13_rgiscs",
        "Dubrovnik_Ribe_Photo_2_swxhh6",
        "Dubrovnik_Ribe_Photo_18_vcid89",
        "Dubrovnik_Ribe_Photo_19_kz4fbh",
        "Dubrovnik_Ribe_Photo_17_pkzq3q",
        "Dubrovnik_Ribe_Photo_5_h8slmo",
        "Dubrovnik_Ribe_Photo_7_dmxqdk",
        "Dubrovnik_Ribe_Photo_11_yqnaiu",
        "Dubrovnik_Ribe_Photo_6_icvydy",
        "Dubrovnik_Ribe_Photo_12_nrtyni",
        "Dubrovnik_Ribe_Photo_14_olao4q",
        "Dubrovnik_Ribe_Photo_26_qgkl9r",
        "Dubrovnik_Ribe_Photo_8_mz22ij",
        "Dubrovnik_Ribe_Photo_16_lfroz2",
        "Dubrovnik_Ribe_Photo_3_zw4rbt",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(dubrovnik_croatia_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in dubrovnik_croatia_ids
    ]

    return render_template("dubrovnik_croatia.html", banner_url=banner_url, project_images=project_images)  


#mountains_autumn

@app.route("/mountains_autumn")
def mountains_autumn():
    # Public ID for the banner photo
    banner_id = "Title_le3xqj"

    # Public IDs for the images in the Lake Léman project
    mountains_autumn_ids = [
        "Autumn_Ribe_Photo_21_raqyvv",
        "Autumn_Ribe_Photo_20_kqpzpb",
        "Autumn_Ribe_Photo_18_ry3vjv",
        "Autumn_Ribe_Photo_17_hju0rp",
        "Autumn_Ribe_Photo_14_hjf7d5",
        "Autumn_Ribe_Photo_19_a0q9wb",
        "Autumn_Ribe_Photo_15_xhnw0p",
        "Autumn_Ribe_Photo_16_qo3wav",
        "Autumn_Ribe_Photo_12_b7evhv",
        "Autumn_Ribe_Photo_6_cdaz01",
        "Autumn_Ribe_Photo_5_gxppmo",
        "Autumn_Ribe_Photo_4_mtait5",
        "Autumn_Ribe_Photo_3_jt9xpz",
        "Autumn_Ribe_Photo_1_qte4o9",
        "Autumn_Ribe_Photo_2_uh4yy6",
        "Autumn_Ribe_Photo_13_onuza3",
        "Autumn_Ribe_Photo_11_qnnbsn",
        "Autumn_Ribe_Photo_9_vz79xn",
        "Autumn_Ribe_Photo_10_dpdivw",
        "Autumn_Ribe_Photo_8_mqxfh2",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(mountains_autumn_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in mountains_autumn_ids
    ]

    return render_template("mountains_autumn.html", banner_url=banner_url, project_images=project_images)   


#sahara_sands

@app.route("/sahara_sands")
def sahara_sands():
    # Public ID for the banner photo
    banner_id = "title_rmcb2a"

    # Public IDs for the images in the Lake Léman project
    sahara_sands_ids = [
        "Sahara_Ribe_Photo_5_i6yznr",
        "Sahara_Ribe_Photo_10_nrzxfw",
        "Sahara_Ribe_Photo_9_babtwv",
        "Sahara_Ribe_Photo_7_p8zvit",
        "Sahara_Ribe_Photo_6_jwh3xx",
        "Sahara_Ribe_Photo_3_nvzpeu",
        "Sahara_Ribe_Photo_1_vfv4it",
        "Sahara_Ribe_Photo_4_qltywk",
        "Sahara_Ribe_Photo_2_wmtyzr",
        "Sahara_Ribe_Photo_8_i3i4pm",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(sahara_sands_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in sahara_sands_ids
    ]

    return render_template("sahara_sands.html", banner_url=banner_url, project_images=project_images)   


#mushrooms

@app.route("/mushrooms")
def mushrooms():
    # Public ID for the banner photo
    banner_id = "Title_cxofnz"

    # Public IDs for the images in the Lake Léman project
    mushrooms_ids = [
        "Mushroom_ribe_photo_13_jslkcf",
        "Mushroom_ribe_photo_8_ochcgi",
        "Mushroom_ribe_photo_11_lqbq7y",
        "Mushroom_ribe_photo_9_jofhb3",
        "Mushroom_ribe_photo_6_k1bloq",
        "Mushroom_ribe_photo_4_diobz3",
        "Mushroom_ribe_photo_3_xrfsdr",
        "Mushroom_ribe_photo_5_c9cp26",
        "Mushroom_ribe_photo_10_i0z0xd",
        "Mushroom_ribe_photo_12_waoqzd",
        "Mushroom_ribe_photo_7_zbett1",
        "Mushroom_ribe_photo_2_fpeu46",
        "Mushroom_ribe_photo_1_cfmg9t",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(mushrooms_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in mushrooms_ids
    ]

    return render_template("mushrooms.html", banner_url=banner_url, project_images=project_images)         




#mountains_summer

@app.route("/mountains_summer")
def mountains_summer():
    # Public ID for the banner photo
    banner_id = "Summer_Ribe_Photo_Title_mdd0ql"

    # Public IDs for the images in the Mountains Summer project (numerically ordered)
    mountains_summer_ids = [
        "Summer_Ribe_Photo_1_r4kvqf",
        "Summer_Ribe_Photo_2_lmqh0h",
        "Summer_Ribe_Photo_3_x3xk62",
        "Summer_Ribe_Photo_4_atbjxo",
        "Summer_Ribe_Photo_5_ursueo",
        "Summer_Ribe_Photo_6_ynsvrl",
        "Summer_Ribe_Photo_7_c199pf",
        "Summer_Ribe_Photo_8_kuwudb",
        "Summer_Ribe_Photo_9_mpxiyt",
        "Summer_Ribe_Photo_10_kix5iy",
        "Summer_Ribe_Photo_11_ugwx8v",
        "Summer_Ribe_Photo_12_ly7p46",
        "Summer_Ribe_Photo_13_odzzac",
        "Summer_Ribe_Photo_14_ev0pyk",
        "Summer_Ribe_Photo_15_jrcijs",
        "Summer_Ribe_Photo_16_o9wdrh",
        "Summer_Ribe_Photo_17_ufoxnr",
        "Summer_Ribe_Photo_18_uk9pw3",
        "Summer_Ribe_Photo_19_k84ngt",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(mountains_summer_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in mountains_summer_ids
    ]

    return render_template("mountains_summer.html", banner_url=banner_url, project_images=project_images)


#mountains_winter

@app.route("/mountains_winter")
def mountains_winter():
    # Public ID for the banner photo
    banner_id = "Winter_Ribe_Photo_Title_l0qjuy"

    # Public IDs for the images in the Mountains Winter project (numerically ordered)
    mountains_winter_ids = [
        "Winter_Ribe_Photo_1_a1vywj",
        "Winter_Ribe_Photo_2_h55wyl",
        "Winter_Ribe_Photo_3_zldpuv",
        "Winter_Ribe_Photo_4_ex7hw9",
        "Winter_Ribe_Photo_5_fkcfgr",
        "Winter_Ribe_Photo_6_tmiak2",
        "Winter_Ribe_Photo_7_wl1la3",
        "Winter_Ribe_Photo_9_bykq8q",
        "Winter_Ribe_Photo_10_ffwqvx",
        "Winter_Ribe_Photo_11_rrxa0m",
        "Winter_Ribe_Photo_12_xeiugb",
        "Winter_Ribe_Photo_13_bexz4x",
        "Winter_Ribe_Photo_14_y0wvym",
        "Winter_Ribe_Photo_15_z0li1h",
        "Winter_Ribe_Photo_16_tiaadz",
        "Winter_Ribe_Photo_17_fh7o4x",
        "Winter_Ribe_Photo_18_t1e63j",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(mountains_winter_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in mountains_winter_ids
    ]

    return render_template("mountains_winter.html", banner_url=banner_url, project_images=project_images)


#greece

@app.route("/greece")
def greece():
    # Public ID for the banner photo
    banner_id = "Ribe_Photo_Grece_Title_xsquzx"

    # Public IDs for the images in the Greece project (grouped by location)
    greece_ids = [
        "Ribe_Photo_Grece_Athens_1_n6dlzn",
        "Ribe_Photo_Grece_Athens_2_ekcse1",
        "Ribe_Photo_Grece_Athens_3_ublmlh",
        "Ribe_Photo_Grece_Athens_4_apntr4",
        "Ribe_Photo_Grece_Athens_5_lufg0j",
        "Ribe_Photo_Grece_Athens_6_o4hcrg",
        "Ribe_Photo_Grece_Athens_7_bu87ky",
        "Ribe_Photo_Grece_Athens_8_fjlnp4",
        "Ribe_Photo_Grece_Athens_9_jmpa9m",
        "Ribe_Photo_Grece_Athens_10_mmrpyj",
        "Ribe_Photo_Grece_Athens_11_eulu8u",
        "Ribe_Photo_Grece_Kalamata_1_ybuhge",
        "Ribe_Photo_Grece_Kalamata_2_u1ioab",
        "Ribe_Photo_Grece_Kalamata_3_gqclaj",
        "Ribe_Photo_Grece_Kalamata_4_e9ofwa",
        "Ribe_Photo_Grece_Kalamata_5_k3mj3z",
        "Ribe_Photo_Grece_Kalamata_6_oyyw2o",
        "Ribe_Photo_Grece_Monastere_1_pyd8w7",
        "Ribe_Photo_Grece_Monastere_2_jrzuvt",
        "Ribe_Photo_Grece_Olympia_1_elm8t6",
        "Ribe_Photo_Grece_Olympia_2_jjqqvm",
        "Ribe_Photo_Grece_Olympia_3_srxkuo",
        "Ribe_Photo_Grece_Olympia_4_x6iwt2",
        "Ribe_Photo_Grece_Olympia_5_bfohh3",
        "Ribe_Photo_Grece_Olympia_6_bafcad",
        "Ribe_Photo_Grece_Olympia_7_pdwwrl",
    ]

    # Generate banner URL locally — no API call
    banner_url = cloudinary_url(banner_id)[0]

    # Single API call to fetch metadata (e.g. captions) for all images at once
    result = cloudinary.api.resources_by_ids(greece_ids, context=True)

    # Index results by public_id — the API returns them in arbitrary order
    by_id = {r["public_id"]: r for r in result["resources"]}

    # Rebuild the list in the original curated order, pairing each URL with its caption
    project_images = [
        {
            "url":    cloudinary_url(image_id)[0],
            "title":  by_id.get(image_id, {}).get("context", {}).get("custom", {}).get("caption", "No Title"),
            "width":  by_id.get(image_id, {}).get("width"),
            "height": by_id.get(image_id, {}).get("height"),
        }
        for image_id in greece_ids
    ]

    return render_template("greece.html", banner_url=banner_url, project_images=project_images)


@app.route("/about")
def about():
    # B&W biographical photograph — spread photo 2
    banner_id = "Andrea_Ribero_bio_photo_qltpgn"
    banner_url = cloudinary_url(banner_id)[0]

    # Opening portrait — existing photograph from homepage About section
    about_portrait_url = cloudinary_url("Andrea_Ribero_qoxohn")[0]

    # Andrea photographing the lake — previously used as Nature & Travel banner
    spread_photo_url = cloudinary_url("ribe_About_wnx8bn")[0]

    return render_template(
        "about.html",
        banner_url=banner_url,
        about_portrait_url=about_portrait_url,
        spread_photo_url=spread_photo_url,
    )


@app.route("/contact")
def contact():
    banner_id = "Leman_Ribe_Photo_10_znewj3"
    banner_url = cloudinary_url(banner_id)[0]
    
    return render_template("contact.html", banner_url=banner_url)

@app.route("/privacy_terms")
def privacy_terms():
    banner_id = "Mushroom_ribe_photo_3_xrfsdr"
    banner_url = cloudinary_url(banner_id)[0]
    
    return render_template("privacy_terms.html", banner_url=banner_url)



@app.route('/send_email', methods=['POST'])
def send_email():
    try:
        import certifi

        # Set SSL Certificate
        os.environ['SSL_CERT_FILE'] = certifi.where()

        # Get form data
        user_name = request.form.get('name', '').strip()
        user_email = request.form.get('email', '').strip()
        user_message = request.form.get('message', '').strip()

        # Ensure all fields are populated
        if not user_name or not user_email or not user_message:
            return "All form fields are required", 400

        # Escape HTML special chars to prevent XSS if an email client renders injected tags.
        # Replace newlines in the message with <br> so line breaks survive HTML rendering.
        safe_name = html_lib.escape(user_name)
        safe_email = html_lib.escape(user_email)
        safe_message = html_lib.escape(user_message).replace('\n', '<br>')

        # Compose the email
        message = Mail(
            from_email='ribephoto@gmail.com',  # The sender email (must be verified in SendGrid)
            to_emails='ribephoto@gmail.com',  # The recipient email
            subject=f"New Contact Form Submission from {safe_name}",
            html_content=f"""
                <p>You have a new contact form submission:</p>
                <p><strong>Name:</strong> {safe_name}</p>
                <p><strong>Email:</strong> {safe_email}</p>
                <p><strong>Message:</strong></p>
                <p>{safe_message}</p>
            """
        )

        # Send email using SendGrid
        sg = SendGridAPIClient(os.getenv('SENDGRID_API_KEY'))
        response = sg.send(message)

        return "Email sent successfully!", 200
    except Exception as e:
        return "Failed to send email. Please try again later.", 500



# 404 Error Handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

# 500 Internal Server Errors
@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500


# ── SEO helpers ────────────────────────────────────────────────────────────────

@app.route("/robots.txt")
def robots_txt():
    """Tell crawlers all pages are allowed and point to the sitemap."""
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Sitemap: https://ribe.photo/sitemap.xml\n"
    )
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    """XML sitemap listing every public gallery and static page."""
    base = "https://ribe.photo"
    pages = [
        "/",
        "/sports",
        "/galleries",
        "/mountains_summer",
        "/mountains_autumn",
        "/mountains_winter",
        "/lake_leman",
        "/sahara_sands",
        "/mushrooms",
        "/greece",
        "/dubrovnik_croatia",
        "/plitvice_national_park_croatia",
        "/about",
        "/contact",
    ] + [f"/sports/{e['slug']}" for e in SPORTS_EVENTS if e["published"]]
    urls = "\n".join(
        f"  <url><loc>{base}{page}</loc></url>" for page in pages
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n"
        "</urlset>"
    )
    return Response(xml, mimetype="application/xml")


