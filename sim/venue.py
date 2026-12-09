"""Venue model: zones, doors, camera coverage, QR stations (loaded from venue.json)."""
import json
import math
from collections import deque
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "venue.json"


def point_in_polygon(p, poly):
    """Ray-casting point-in-polygon test. poly = [[x, y], ...]."""
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xin = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xin:
                inside = not inside
    return inside


def dist_to_rect(p, rect):
    x0, y0, x1, y1 = rect
    dx = max(x0 - p[0], 0.0, p[0] - x1)
    dy = max(y0 - p[1], 0.0, p[1] - y1)
    return math.hypot(dx, dy)


def clip_to_rect(p, rect, inset=0.2):
    x0, y0, x1, y1 = rect
    return (min(max(p[0], x0 + inset), x1 - inset), min(max(p[1], y0 + inset), y1 - inset))


class Venue:
    def __init__(self, path=DEFAULT_PATH):
        data = json.loads(Path(path).read_text())
        self.data = data
        self.w, self.h = data["size"]["w"], data["size"]["h"]
        self.zones = {z["id"]: z for z in data["zones"]}
        self.zone_ids = [z["id"] for z in data["zones"]]
        self.zone_index = {z: i for i, z in enumerate(self.zone_ids)}
        self.rects = {zid: tuple(z["rect"]) for zid, z in self.zones.items()}
        self.doors = data["doors"]
        self.cameras = data["cameras"]
        self.stations = {s["id"]: s for s in data["qr_stations"]}
        self.station_by_zone = {s["zone"]: s for s in data["qr_stations"]}
        self.adj = {z: set() for z in self.zone_ids}
        self.door_between = {}
        for d in self.doors:
            a, b = d["zones"]
            self.adj[a].add(b)
            self.adj[b].add(a)
            self.door_between[(a, b)] = tuple(d["at"])
            self.door_between[(b, a)] = tuple(d["at"])

    # --- geometry -------------------------------------------------------
    def zone_of(self, p):
        """Zone containing point p (first match); nearest zone if outside all."""
        for zid in self.zone_ids:
            x0, y0, x1, y1 = self.rects[zid]
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
                return zid
        return min(self.zone_ids, key=lambda z: dist_to_rect(p, self.rects[z]))

    def cameras_covering(self, p):
        return [c["id"] for c in self.cameras if point_in_polygon(p, c["coverage"])]

    def covered(self, p):
        return any(point_in_polygon(p, c["coverage"]) for c in self.cameras)

    def blind_zones(self):
        """Zones whose centre is not covered by any camera."""
        out = []
        for zid, (x0, y0, x1, y1) in self.rects.items():
            if not self.covered(((x0 + x1) / 2, (y0 + y1) / 2)):
                out.append(zid)
        return out

    # --- graph ----------------------------------------------------------
    def zone_path(self, a, b, allowed=None):
        """BFS shortest zone sequence from a to b (inclusive), optionally only through allowed zones."""
        prev = {a: None}
        q = deque([a])
        while q:
            z = q.popleft()
            if z == b:
                break
            for n in sorted(self.adj[z]):
                if n not in prev and (allowed is None or n in allowed):
                    prev[n] = z
                    q.append(n)
        path, z = [], b
        while z is not None:
            path.append(z)
            z = prev[z]
        return path[::-1]

    def allowed_zones(self, role):
        return [z for z in self.zone_ids if role in self.zones[z]["allowed"]]
