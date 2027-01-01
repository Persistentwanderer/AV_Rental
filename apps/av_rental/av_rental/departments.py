"""Top-level AV department groupings unifying all 20 granular catalog categories.

Pure Python, zero Frappe imports.
"""

from __future__ import annotations

DEPARTMENTS = (
    {
        "id": "camera",
        "label": "Camera",
        "categories": (
            "Camera Bodies",
            "Cinema Lenses",
            "Camera Rigging & Cages",
            "Viewfinders & Eyepieces",
            "Camera Support & Movement",
            "Camera Control & FIZ",
            "Matte Boxes & Filtration",
            "Camera Media & Power",
        ),
    },
    {"id": "lighting", "label": "Lighting", "categories": ("Lighting", "Lighting Control & Modifiers")},
    {"id": "grip", "label": "Grip", "categories": ("Grip & Support",)},
    {"id": "sound", "label": "Sound", "categories": ("Audio",)},
    {"id": "video", "label": "Video & DIT", "categories": ("Video & Monitoring", "DIT, Timecode & Comms")},
    {"id": "power", "label": "Power", "categories": ("Power & Distribution",)},
    {"id": "drones", "label": "Drones", "categories": ("Drones & Aerial Systems",)},
    {"id": "fx", "label": "FX", "categories": ("Atmospherics & FX",)},
    {"id": "catering", "label": "Catering", "categories": ("Catering & Craft Services",)},
    {"id": "location", "label": "Location & Consumables", "categories": ("Location & Production Support", "Consumables")},
)

_CAT_TO_DEPT = {
    cat.lower(): dept
    for dept in DEPARTMENTS
    for cat in dept["categories"]
}


def department_for_category(category: str | None) -> dict:
    if not category:
        return DEPARTMENTS[-1]
    return _CAT_TO_DEPT.get(category.strip().lower(), DEPARTMENTS[-1])


def group_by_department(items: list, key_fn=lambda x: x.get("category")) -> list[dict]:
    buckets: dict[str, list] = {}
    for it in items:
        dept = department_for_category(key_fn(it))
        buckets.setdefault(dept["id"], []).append(it)
    return [
        {"id": d["id"], "label": d["label"], "items": buckets[d["id"]]}
        for d in DEPARTMENTS
        if d["id"] in buckets
    ]
