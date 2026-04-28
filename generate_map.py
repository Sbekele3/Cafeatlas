#!/usr/bin/env python3
"""Generate an interactive HTML coffee map for the Atlanta area."""

from __future__ import annotations

import argparse
import json
import pathlib
import html

from coffee_data import ATLANTA_CENTER, DEFAULT_RADIUS_METERS, load_shops

OUTPUT_FILE = "atlanta_coffee_map.html"


def popup_html(shop: dict) -> str:
    lines = [f"<strong>{html.escape(shop['name'])}</strong>"]
    if shop.get("address"):
        lines.append(html.escape(shop["address"]))
    if shop.get("neighborhood"):
        lines.append(f"<em>{html.escape(shop['neighborhood'])}</em>")
    if shop.get("website"):
        safe_url = html.escape(shop["website"], quote=True)
        lines.append(f'<a href="{safe_url}" target="_blank" rel="noreferrer">Website</a>')
    if shop.get("source") == "fallback":
        lines.append("<em>Starter data</em>")
    return "<br>".join(lines)


def render_html(
    shops: list[dict],
    center_lat: float,
    center_lon: float,
    radius_meters: int,
    data_source_note: str,
) -> str:
    marker_data = [
        {
            "name": shop["name"],
            "lat": shop["lat"],
            "lon": shop["lon"],
            "popupHtml": popup_html(shop),
        }
        for shop in shops
    ]
    markers_json = json.dumps(marker_data)
    source_note = html.escape(data_source_note)

    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Atlanta Coffee Map</title>
    <link
      rel="stylesheet"
      href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
      crossorigin=""
    />
    <style>
      :root {{
        color-scheme: light;
        --bg: #f5efe6;
        --panel: rgba(255, 250, 242, 0.94);
        --ink: #2f241f;
        --accent: #8c4f2b;
        --accent-soft: #d8b496;
      }}

      body {{
        margin: 0;
        font-family: Georgia, "Times New Roman", serif;
        color: var(--ink);
        background:
          radial-gradient(circle at top left, rgba(216, 180, 150, 0.55), transparent 28%),
          linear-gradient(135deg, #f7f2ea, #eadfce 55%, #e1d2bd);
      }}

      .layout {{
        min-height: 100vh;
        display: grid;
        grid-template-columns: minmax(280px, 360px) 1fr;
      }}

      .sidebar {{
        box-sizing: border-box;
        padding: 28px 24px;
        background: var(--panel);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(140, 79, 43, 0.15);
      }}

      .eyebrow {{
        text-transform: uppercase;
        letter-spacing: 0.16em;
        font-size: 0.76rem;
        color: var(--accent);
        margin-bottom: 10px;
      }}

      h1 {{
        margin: 0 0 12px;
        font-size: clamp(2rem, 4vw, 3rem);
        line-height: 0.95;
      }}

      p {{
        line-height: 1.5;
      }}

      .meta {{
        margin-top: 20px;
        padding: 16px;
        border-radius: 16px;
        background: rgba(140, 79, 43, 0.08);
      }}

      .shop-list {{
        margin-top: 22px;
        padding-left: 18px;
        max-height: 44vh;
        overflow: auto;
      }}

      .shop-list li {{
        margin-bottom: 8px;
      }}

      #map {{
        width: 100%;
        height: 100vh;
      }}

      @media (max-width: 860px) {{
        .layout {{
          grid-template-columns: 1fr;
          grid-template-rows: auto minmax(60vh, 1fr);
        }}

        #map {{
          height: 70vh;
        }}
      }}
    </style>
  </head>
  <body>
    <div class="layout">
      <aside class="sidebar">
        <div class="eyebrow">Python Generated</div>
        <h1>Atlanta Coffee Map</h1>
        <p>
          A quick visual guide to coffee spots in and around Atlanta. Click a marker
          for details, and use the search built into your browser to jump to a shop name.
        </p>
        <div class="meta">
          <strong>{len(shops)} shops</strong><br />
          Search radius: about {radius_meters // 1000} km from downtown Atlanta<br />
          Data source: {source_note}
        </div>
        <ol class="shop-list">
          {''.join(f"<li>{html.escape(shop['name'])}</li>" for shop in shops)}
        </ol>
      </aside>
      <main id="map" aria-label="Map of coffee shops"></main>
    </div>

    <script
      src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
      integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
      crossorigin=""
    ></script>
    <script>
      const map = L.map("map").setView([{center_lat}, {center_lon}], 11);
      L.tileLayer("https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png", {{
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap contributors"
      }}).addTo(map);

      const markers = {markers_json};
      markers.forEach((shop) => {{
        L.marker([shop.lat, shop.lon]).addTo(map).bindPopup(shop.popupHtml);
      }});

      L.circle([{center_lat}, {center_lon}], {{
        radius: {radius_meters},
        color: "#8c4f2b",
        weight: 1,
        fillColor: "#d8b496",
        fillOpacity: 0.08,
      }}).addTo(map);
    </script>
  </body>
</html>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=OUTPUT_FILE,
        help=f"Output HTML file path. Defaults to {OUTPUT_FILE}.",
    )
    parser.add_argument(
        "--radius",
        type=int,
        default=DEFAULT_RADIUS_METERS,
        help=f"Search radius in meters. Defaults to {DEFAULT_RADIUS_METERS}.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = pathlib.Path(args.output).expanduser().resolve()

    shops, data_source_note = load_shops(radius_meters=args.radius)

    html_output = render_html(
        shops=shops,
        center_lat=ATLANTA_CENTER["lat"],
        center_lon=ATLANTA_CENTER["lon"],
        radius_meters=args.radius,
        data_source_note=data_source_note,
    )
    output_path.write_text(html_output, encoding="utf-8")
    print(f"Wrote {len(shops)} coffee shops to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
