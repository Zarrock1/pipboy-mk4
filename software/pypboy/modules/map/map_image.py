"""Fetch static map images without logging credentials."""
import io
import os

import requests

STATIC_MAP_URL = "https://maps.googleapis.com/maps/api/staticmap"


def get_map_image(position, zoom, width, height, **options):
    key = os.environ.get("PYPBOY_MAPS_API_KEY", "").strip()
    if not key:
        print("Map unavailable: set PYPBOY_MAPS_API_KEY to enable online maps.")
        return None

    longitude, latitude = position
    params = {
        "center": f"{latitude},{longitude}",
        "zoom": zoom,
        "size": f"{width // 2}x{height // 2}",
        "scale": 2,
        "key": key,
        **options,
    }
    try:
        response = requests.get(STATIC_MAP_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        print("Map request failed.")
        return None
    if not response.headers.get("Content-Type", "").lower().startswith("image/"):
        print("Map service did not return an image.")
        return None
    return io.BytesIO(response.content)
