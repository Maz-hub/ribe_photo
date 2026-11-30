#!/usr/bin/env python3
"""
Cloudinary gallery import script — Ribe Photo.

Fetches all images from a Cloudinary asset_folder (dynamic folder mode),
writes a JSON manifest to data/events/<slug>/manifest.json, and generates
a numbered HTML contact sheet at data/events/<slug>/contact_sheet.html.

Read-only: no Cloudinary assets are uploaded, renamed, moved or modified.

Usage:
    python scripts/import_cloudinary_gallery.py \\
        --folder "3Jour Aigle" \\
        --slug   "3-jours-daigle-2026"

Options:
    --folder    Cloudinary asset_folder name (dynamic folder mode)
    --slug      Event slug — used as the output directory name under data/events/
    --dotenv    Path to .env file (default: .env in the project root)
    --dry-run   Fetch and print without writing files
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import cloudinary
    import cloudinary.api
    from cloudinary.utils import cloudinary_url
    from dotenv import load_dotenv
except ImportError as exc:
    sys.exit(f"Missing dependency: {exc}. Run: pip install cloudinary python-dotenv")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _orientation(width: int, height: int) -> str:
    if width > height:
        return "landscape"
    if height > width:
        return "portrait"
    return "square"


def _build_image_record(res: dict) -> dict:
    width = res.get("width", 0)
    height = res.get("height", 0)
    aspect_ratio = round(width / height, 6) if height else None
    return {
        "public_id":    res.get("public_id"),
        "display_name": res.get("display_name"),
        "format":       res.get("format"),
        "width":        width,
        "height":       height,
        "aspect_ratio": aspect_ratio,
        "orientation":  _orientation(width, height),
        "bytes":        res.get("bytes"),
        "created_at":   res.get("created_at"),
        "tags":         res.get("tags", []),
        "context":      res.get("context", {}).get("custom", {}) if res.get("context") else {},
        "metadata":     res.get("metadata", {}),
    }


def fetch_folder(asset_folder: str) -> list[dict]:
    """Paginate through all resources in a Cloudinary asset_folder.
    Returns a list of raw resource dicts, never modifying any asset."""
    results = []
    kwargs = dict(
        max_results=100,
        tags=True,
        context=True,
        metadata=True,
    )
    while True:
        page = cloudinary.api.resources_by_asset_folder(asset_folder, **kwargs)
        results.extend(page.get("resources", []))
        cursor = page.get("next_cursor")
        if not cursor:
            break
        kwargs["next_cursor"] = cursor
    return results


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------

def build_manifest(
    slug: str,
    cloudinary_folder: str,
    images: list[dict],
    existing_manifest: dict | None,
) -> dict:
    """Build the manifest dict, preserving editorial_order if one exists."""
    existing_order = []
    if existing_manifest:
        existing_order = existing_manifest.get("editorial_order", [])

    return {
        "event_slug":       slug,
        "cloudinary_folder": cloudinary_folder,
        "imported_at":      datetime.now(timezone.utc).isoformat(),
        "total_images":     len(images),
        # Manually set this list to define gallery display order.
        # List public_ids in the desired sequence.
        # Left empty until editorial composition is approved.
        # This field is preserved on refresh and never overwritten automatically.
        "editorial_order":  existing_order,
        "images":           images,
    }


# ---------------------------------------------------------------------------
# Contact sheet
# ---------------------------------------------------------------------------

CONTACT_SHEET_CSS = """
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  background: #1a1a1a;
  color: #e0e0e0;
  margin: 0;
  padding: 2rem 1.5rem;
}
h1 { font-size: 1.25rem; font-weight: 600; margin: 0 0 0.5rem; color: #fff; }
.meta { font-size: 0.8rem; color: #888; margin: 0 0 2rem; }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 1.5rem;
}
.cell {
  background: #262626;
  border: 1px solid #333;
  border-radius: 4px;
  overflow: hidden;
}
.cell__num {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  font-weight: 700;
  color: #9CC9CB;
  padding: 0.5rem 0 0;
  line-height: 1;
}
.cell__img {
  width: 100%;
  height: auto;
  display: block;
  margin: 0.5rem 0 0;
}
.cell__id {
  font-size: 0.65rem;
  color: #666;
  padding: 0.4rem 0.6rem 0.2rem;
  word-break: break-all;
  font-family: monospace;
}
.cell__name {
  font-size: 0.65rem;
  color: #888;
  padding: 0 0.6rem 0.5rem;
  word-break: break-all;
}
.index {
  margin-top: 3rem;
  border-top: 1px solid #333;
  padding-top: 1.5rem;
}
.index h2 { font-size: 1rem; margin: 0 0 1rem; }
table { border-collapse: collapse; width: 100%; font-size: 0.75rem; }
th { text-align: left; padding: 0.3rem 0.75rem; color: #9CC9CB; border-bottom: 1px solid #333; }
td { padding: 0.3rem 0.75rem; border-bottom: 1px solid #2a2a2a; }
td:first-child { color: #9CC9CB; font-weight: 600; width: 3rem; }
td code { font-family: monospace; color: #bbb; }
"""


def build_contact_sheet(
    slug: str,
    cloudinary_folder: str,
    images: list[dict],
    cloud_name: str,
) -> str:
    """Generate a numbered contact sheet as a self-contained HTML string."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Build grid cells
    cells = []
    for i, img in enumerate(images, start=1):
        pid = img["public_id"]
        fmt = img.get("format", "jpg")
        # Thumbnail: 420px wide, preserve aspect ratio via c_scale
        thumb_url, _ = cloudinary_url(
            pid,
            width=420,
            crop="scale",
            format=fmt,
            secure=True,
        )
        display = img.get("display_name") or pid
        orient_badge = {
            "landscape": f"{img['width']}×{img['height']}",
            "portrait":  f"{img['width']}×{img['height']} ↕",
            "square":    f"{img['width']}×{img['height']} □",
        }.get(img.get("orientation", "landscape"), "")
        cells.append(f"""
  <div class="cell">
    <div class="cell__num">{i}</div>
    <img class="cell__img"
         src="{thumb_url}"
         alt="#{i} — {pid}"
         loading="lazy"
         width="{img['width']}"
         height="{img['height']}" />
    <div class="cell__id">{pid}</div>
    <div class="cell__name">{display}<br/><span style="color:#555">{orient_badge}</span></div>
  </div>""")

    # Build index table
    rows = []
    for i, img in enumerate(images, start=1):
        pid = img["public_id"]
        display = img.get("display_name") or "—"
        ar = img.get("aspect_ratio") or "—"
        rows.append(
            f"  <tr><td>{i}</td>"
            f"<td><code>{pid}</code></td>"
            f"<td>{display}</td>"
            f"<td>{img.get('orientation','')}</td>"
            f"<td>{ar}</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Contact sheet — {slug}</title>
<style>{CONTACT_SHEET_CSS}</style>
</head>
<body>
<h1>Contact sheet — {slug}</h1>
<p class="meta">Cloudinary folder: <code>{cloudinary_folder}</code> &nbsp;·&nbsp; {len(images)} photographs &nbsp;·&nbsp; Generated {now}</p>

<div class="grid">
{"".join(cells)}
</div>

<div class="index">
<h2>Index — Number → Public ID</h2>
<table>
  <thead>
    <tr><th>#</th><th>Public ID</th><th>Display name</th><th>Orientation</th><th>Aspect ratio</th></tr>
  </thead>
  <tbody>
{"".join(rows)}
  </tbody>
</table>
</div>

</body>
</html>
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import a Cloudinary asset_folder to a JSON manifest + HTML contact sheet."
    )
    parser.add_argument("--folder", required=True, help="Cloudinary asset_folder name")
    parser.add_argument("--slug",   required=True, help="Event slug (used as output directory)")
    parser.add_argument(
        "--dotenv",
        default=str(Path(__file__).parent.parent / ".env"),
        help="Path to .env file",
    )
    parser.add_argument("--dry-run", action="store_true", help="Fetch and print without writing files")
    args = parser.parse_args()

    # Load environment
    load_dotenv(args.dotenv)
    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    if not cloud_name:
        sys.exit("CLOUDINARY_CLOUD_NAME not set. Check your .env file.")

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True,
    )

    print(f"Fetching folder '{args.folder}' …")
    raw = fetch_folder(args.folder)
    if not raw:
        sys.exit(f"No resources found in folder '{args.folder}'. Check the folder name.")

    images = [_build_image_record(r) for r in raw]
    print(f"Retrieved {len(images)} image(s).")

    # Output paths
    out_dir = Path(__file__).parent.parent / "data" / "events" / args.slug
    manifest_path = out_dir / "manifest.json"
    contact_path  = out_dir / "contact_sheet.html"

    # Preserve existing editorial_order
    existing = None
    if manifest_path.exists():
        with open(manifest_path) as f:
            existing = json.load(f)
        order_len = len(existing.get("editorial_order", []))
        print(f"Existing manifest found — preserving editorial_order ({order_len} entries).")

    manifest = build_manifest(args.slug, args.folder, images, existing)
    contact_html = build_contact_sheet(args.slug, args.folder, images, cloud_name)

    if args.dry_run:
        print("\n[dry-run] Would write:")
        print(f"  manifest:      {manifest_path}")
        print(f"  contact sheet: {contact_path}")
        print(f"\nSample images:")
        for img in images[:3]:
            print(f"  {img['public_id']} | {img['width']}x{img['height']} | {img['orientation']} | ar={img['aspect_ratio']}")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Manifest written: {manifest_path}")

    with open(contact_path, "w") as f:
        f.write(contact_html)
    print(f"Contact sheet written: {contact_path}")

    # Summary
    print(f"\n{'—'*60}")
    print(f"Folder:         {args.folder}")
    print(f"Slug:           {args.slug}")
    print(f"Total images:   {len(images)}")
    print(f"\nOrientations:")
    from collections import Counter
    for orient, count in Counter(img["orientation"] for img in images).items():
        print(f"  {orient}: {count}")
    print(f"\nFormats:")
    for fmt, count in Counter(img["format"] for img in images).items():
        print(f"  {fmt}: {count}")
    print(f"{'—'*60}")


if __name__ == "__main__":
    main()
