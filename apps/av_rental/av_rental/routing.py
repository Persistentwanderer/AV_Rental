"""Pure-Python distance calculations, Google Maps deep links, 2-opt multi-stop pickup
route optimization, and crew/courier feasibility checks for sub-rented equipment.

Zero Frappe imports.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, quote_plus

EARTH_RADIUS_KM = 6371.0
METRO_ROAD_FACTOR = 1.28
AVG_VAN_SPEED_KMH = 34.0
MIN_DRIVE_MINUTES = 8
DEFAULT_LOAD_MINUTES = 20
DEFAULT_INTAKE_MINUTES = 45


def _round1(val: float) -> float:
    return round(float(val), 1)


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def road_distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Estimate metro road driving distance in km (Haversine * 1.28 detour ratio)."""
    if (not lat1 and not lng1) or (not lat2 and not lng2):
        return 0.0
    if abs(lat1 - lat2) < 1e-6 and abs(lng1 - lng2) < 1e-6:
        return 0.0
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return _round1(EARTH_RADIUS_KM * c * METRO_ROAD_FACTOR)


def estimate_drive_minutes(dist_km: float) -> int:
    if dist_km <= 0:
        return 0
    return max(MIN_DRIVE_MINUTES, round((dist_km / AVG_VAN_SPEED_KMH) * 60.0))


def _fmt_point_query(pt: dict) -> str:
    lat = float(pt.get("lat") or pt.get("latitude") or 0)
    lng = float(pt.get("lng") or pt.get("longitude") or 0)
    if lat or lng:
        return f"{lat:.5f},{lng:.5f}"
    return (pt.get("address") or "").strip()


def google_maps_place_url(address: str = "", lat: float = 0.0, lng: float = 0.0) -> str:
    q = (address or "").strip()
    if not q and (lat or lng):
        q = f"{lat:.5f},{lng:.5f}"
    if not q:
        return ""
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(q)}"


def google_maps_route_url(origin: dict, stops: list[dict], return_to_origin: bool = True) -> str:
    if not stops:
        return google_maps_place_url(
            origin.get("address", ""),
            float(origin.get("lat") or origin.get("latitude") or 0),
            float(origin.get("lng") or origin.get("longitude") or 0),
        )
    params = {
        "api": "1",
        "travelmode": "driving",
        "origin": _fmt_point_query(origin),
    }
    if return_to_origin:
        params["destination"] = _fmt_point_query(origin)
        waypoints = [_fmt_point_query(s) for s in stops]
    else:
        params["destination"] = _fmt_point_query(stops[-1])
        waypoints = [_fmt_point_query(s) for s in stops[:-1]]
    if waypoints:
        params["waypoints"] = "|".join(waypoints)
    return "https://www.google.com/maps/dir/?" + urlencode(params)


def _loop_distance(origin: dict, order: list[dict]) -> float:
    if not order:
        return 0.0
    olat = float(origin.get("lat") or origin.get("latitude") or 0)
    olng = float(origin.get("lng") or origin.get("longitude") or 0)
    prev_lat, prev_lng = olat, olng
    tot = 0.0
    for s in order:
        slat = float(s.get("lat") or s.get("latitude") or 0)
        slng = float(s.get("lng") or s.get("longitude") or 0)
        tot += road_distance_km(prev_lat, prev_lng, slat, slng)
        prev_lat, prev_lng = slat, slng
    tot += road_distance_km(prev_lat, prev_lng, olat, olng)
    return tot


def optimize_route(origin: dict, stops: list[dict], departure: datetime | None = None) -> dict:
    """Order pickup stops via nearest-neighbor + 2-opt loop improvement."""
    dep = _utc(departure or datetime.now(timezone.utc))
    seen: set[str] = set()
    unique: list[dict] = []
    for s in stops:
        key = s.get("id") or (s.get("name", "") + s.get("address", ""))
        if key in seen:
            continue
        seen.add(key)
        cp = dict(s)
        cp["lat"] = float(cp.get("lat") or cp.get("latitude") or 0)
        cp["lng"] = float(cp.get("lng") or cp.get("longitude") or 0)
        cp["dock_load_minutes"] = int(cp.get("dock_load_minutes") or DEFAULT_LOAD_MINUTES)
        unique.append(cp)

    olat = float(origin.get("lat") or origin.get("latitude") or 0)
    olng = float(origin.get("lng") or origin.get("longitude") or 0)
    orig = {
        "id": origin.get("id", "DEPOT"),
        "name": origin.get("name", "Main Warehouse"),
        "address": origin.get("address", ""),
        "lat": olat,
        "lng": olng,
    }

    if not unique:
        return {
            "origin": orig,
            "departure_time": dep.isoformat(),
            "return_to_depot_at": dep.isoformat(),
            "return_leg_km": 0.0,
            "return_leg_minutes": 0,
            "stops": [],
            "total_distance_km": 0.0,
            "average_stop_distance_km": 0.0,
            "total_drive_minutes": 0,
            "total_load_minutes": 0,
            "total_trip_minutes": 0,
            "google_maps_route_url": google_maps_place_url(orig["address"], olat, olng),
        }

    remaining = list(unique)
    ordered: list[dict] = []
    cur_lat, cur_lng = olat, olng
    while remaining:
        best_i = min(
            range(len(remaining)),
            key=lambda i: road_distance_km(cur_lat, cur_lng, remaining[i]["lat"], remaining[i]["lng"]),
        )
        nxt = remaining.pop(best_i)
        ordered.append(nxt)
        cur_lat, cur_lng = nxt["lat"], nxt["lng"]

    if 3 <= len(ordered) <= 25:
        best_dist = _loop_distance(orig, ordered)
        improved = True
        while improved:
            improved = False
            for i in range(len(ordered) - 1):
                for j in range(i + 1, len(ordered)):
                    cand = ordered[:i] + list(reversed(ordered[i : j + 1])) + ordered[j + 1 :]
                    d = _loop_distance(orig, cand)
                    if d + 0.05 < best_dist:
                        ordered = cand
                        best_dist = d
                        improved = True

    legs: list[dict] = []
    clock = dep
    prev_lat, prev_lng = olat, olng
    tot_dist = 0.0
    tot_drive = 0
    tot_load = 0
    for idx, s in enumerate(ordered, start=1):
        dist = road_distance_km(prev_lat, prev_lng, s["lat"], s["lng"])
        drive = estimate_drive_minutes(dist)
        eta = clock + timedelta(minutes=drive)
        depart = eta + timedelta(minutes=s["dock_load_minutes"])
        legs.append(
            {
                "order": idx,
                "point_id": s.get("id", ""),
                "name": s.get("name", ""),
                "address": s.get("address", ""),
                "lat": s["lat"],
                "lng": s["lng"],
                "distance_km": dist,
                "drive_minutes": drive,
                "dock_load_minutes": s["dock_load_minutes"],
                "eta": eta.isoformat(),
                "depart_at": depart.isoformat(),
                "maps_url": google_maps_place_url(s.get("address", ""), s["lat"], s["lng"]),
            }
        )
        tot_dist += dist
        tot_drive += drive
        tot_load += s["dock_load_minutes"]
        clock = depart
        prev_lat, prev_lng = s["lat"], s["lng"]

    ret_dist = road_distance_km(prev_lat, prev_lng, olat, olng)
    ret_drive = estimate_drive_minutes(ret_dist)
    tot_dist += ret_dist
    tot_drive += ret_drive
    back_at = clock + timedelta(minutes=ret_drive)

    return {
        "origin": orig,
        "departure_time": dep.isoformat(),
        "return_to_depot_at": back_at.isoformat(),
        "return_leg_km": ret_dist,
        "return_leg_minutes": ret_drive,
        "stops": legs,
        "total_distance_km": _round1(tot_dist),
        "average_stop_distance_km": _round1(tot_dist / len(legs)),
        "total_drive_minutes": tot_drive,
        "total_load_minutes": tot_load,
        "total_trip_minutes": tot_drive + tot_load,
        "google_maps_route_url": google_maps_route_url(orig, ordered, True),
    }


def _has_conflict(crew: str, busy: list[dict], start: datetime, end: datetime) -> tuple[bool, str]:
    for b in busy:
        if b.get("crew_ref") != crew:
            continue
        bs, be = _utc(b["start"]), _utc(b["end"])
        if start < be and bs < end:
            lbl = b.get("label") or "scheduled shift"
            return True, f"{crew} busy ({lbl} {bs.strftime('%Y-%m-%d %H:%M')}–{be.strftime('%H:%M')})"
    return False, ""


def find_crew_pickup_slot(
    candidates: list[str],
    busy: list[dict],
    trip_minutes: int,
    target_ready_by: datetime,
    hard_deadline: datetime | None = None,
    preferred_start: datetime | None = None,
) -> dict:
    """Check if any candidate crew member has a free round-trip slot before target_ready_by."""
    if not candidates:
        return {"available": False, "delayed": False, "conflict_note": "No shop crew available for pickup"}
    dur = timedelta(minutes=max(15, int(trip_minutes or 45)))
    target = _utc(target_ready_by)
    deadline = _utc(hard_deadline) if hard_deadline else target + timedelta(hours=24)
    if deadline < target:
        deadline = target + timedelta(hours=24)

    if preferred_start is not None:
        ps = _utc(preferred_start)
        pe = ps + dur
        first_note = ""
        for crew in candidates:
            bad, note = _has_conflict(crew, busy, ps, pe)
            if not bad:
                delayed = pe > target
                cn = f"Pickup finishes at {pe.strftime('%Y-%m-%d %H:%M')} (after requested {target.strftime('%H:%M')})" if delayed else ""
                return {
                    "available": True,
                    "delayed": delayed,
                    "assigned_crew": crew,
                    "pickup_start": ps,
                    "back_at_shop": pe,
                    "conflict_note": cn,
                }
            if not first_note:
                first_note = note
        return {"available": False, "delayed": False, "conflict_note": first_note}

    latest = target - dur
    earliest = latest - timedelta(hours=12)
    for crew in candidates:
        s = latest
        while s >= earliest:
            e = s + dur
            bad, _ = _has_conflict(crew, busy, s, e)
            if not bad:
                return {
                    "available": True,
                    "delayed": False,
                    "assigned_crew": crew,
                    "pickup_start": s,
                    "back_at_shop": e,
                    "conflict_note": "",
                }
            s -= timedelta(minutes=30)

    best = None
    for crew in candidates:
        s = latest + timedelta(minutes=30)
        while s + dur <= deadline:
            e = s + dur
            bad, _ = _has_conflict(crew, busy, s, e)
            if not bad:
                if best is None or e < best["back_at_shop"]:
                    best = {
                        "available": True,
                        "delayed": True,
                        "assigned_crew": crew,
                        "pickup_start": s,
                        "back_at_shop": e,
                        "conflict_note": f"No crew free before {target.strftime('%H:%M')}; earliest pickup arrives {e.strftime('%Y-%m-%d %H:%M')}",
                    }
                break
            s += timedelta(minutes=30)
    if best is not None:
        return best

    notes = sorted({_has_conflict(c, busy, latest, target)[1] for c in candidates if _has_conflict(c, busy, latest, target)[0]})
    return {
        "available": False,
        "delayed": False,
        "conflict_note": "; ".join(notes) if notes else "All candidate crew members are booked across the pickup window",
    }


def compute_courier_ready_at(
    order_at: datetime,
    transit_hours: int = 18,
    cutoff_hour: int = 15,
    intake_minutes: int = DEFAULT_INTAKE_MINUTES,
    explicit_eta: datetime | None = None,
) -> datetime:
    intake = timedelta(minutes=intake_minutes if intake_minutes > 0 else DEFAULT_INTAKE_MINUTES)
    if explicit_eta is not None:
        return _utc(explicit_eta) + intake
    th = transit_hours if transit_hours > 0 else 18
    ch = cutoff_hour if 1 <= cutoff_hour <= 23 else 15
    t = _utc(order_at)
    if t.hour >= ch:
        t = datetime(t.year, t.month, t.day, 9, 0, tzinfo=timezone.utc) + timedelta(days=1)
    return t + timedelta(hours=th) + intake
