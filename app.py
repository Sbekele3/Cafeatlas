#!/usr/bin/env python3
"""Flask app for exploring Atlanta coffee shops with filters."""

from __future__ import annotations

from flask import Flask, render_template, request

from coffee_data import (
    ATLANTA_CENTER,
    DEFAULT_RADIUS_METERS,
    available_neighborhoods,
    filter_shops,
    load_shops,
)


app = Flask(__name__)


@app.get("/")
def index():
    radius = request.args.get("radius", default=DEFAULT_RADIUS_METERS, type=int)
    search = request.args.get("search", default="", type=str)
    neighborhood = request.args.get("neighborhood", default="", type=str)
    roaster_only = request.args.get("roaster_only", default="") == "1"
    has_website = request.args.get("has_website", default="") == "1"

    shops, source_note = load_shops(radius_meters=radius)
    filtered_shops = filter_shops(
        shops,
        search=search,
        neighborhood=neighborhood,
        roaster_only=roaster_only,
        has_website=has_website,
    )

    return render_template(
        "index.html",
        shops=filtered_shops,
        total_shops=len(shops),
        center=ATLANTA_CENTER,
        radius=radius,
        source_note=source_note,
        neighborhoods=available_neighborhoods(shops),
        filters={
            "search": search,
            "neighborhood": neighborhood,
            "roaster_only": roaster_only,
            "has_website": has_website,
        },
    )


if __name__ == "__main__":
    app.run(debug=True)
