"""Ground-truth pedestrians walking door-to-door waypoint routes with discrete steps."""
import math
import numpy as np

from venue import Venue, clip_to_rect

ROLE_MIX = [("attendee", 0.60), ("vip", 0.15), ("staff", 0.18), ("security", 0.07)]


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Agent:
    def __init__(self, aid, role, pos, rng, venue: Venue, explorer=False):
        self.id = aid
        self.role = role
        self.pos = np.array(pos, dtype=float)
        self.rng = rng
        self.venue = venue
        self.allowed = venue.allowed_zones(role)
        self.explorer = explorer          # prefers blind zones + QR stations
        self.step_len = rng.uniform(0.6, 0.8)
        self.step_freq = rng.uniform(1.7, 1.9)
        self.phase = rng.uniform(0, 1)
        self.heading = rng.uniform(-math.pi, math.pi)
        self.waypoints = []               # list of (point, action) ; action in {None, "scan", "dwell"}
        self.dwell_left = rng.uniform(0, 5)
        self.pending_scan = None          # station id to emit as QR event
        self.walking = False

    def zone(self):
        return self.venue.zone_of(self.pos)

    def _pick_goal(self):
        v, rng = self.venue, self.rng
        cur = self.zone()
        blind = set(v.blind_zones())
        cands = [z for z in self.allowed if z != cur] or [cur]
        w = np.array([(4.0 if (self.explorer and z in blind) else 1.0) for z in cands])
        goal = cands[rng.choice(len(cands), p=w / w.sum())]
        path = v.zone_path(cur, goal, set(self.allowed))
        wps = []
        for a, b in zip(path[:-1], path[1:]):
            wps.append((np.array(v.door_between[(a, b)]), None))
        st = v.station_by_zone.get(goal)
        if st is not None and rng.random() < (0.9 if self.explorer else 0.35):
            wps.append((np.array(st["at"], dtype=float), "scan"))
        x0, y0, x1, y1 = v.rects[goal]
        tgt = clip_to_rect((rng.uniform(x0, x1), rng.uniform(y0, y1)), v.rects[goal], inset=0.6)
        wps.append((np.array(tgt), "dwell"))
        self.waypoints = wps

    def tick(self, dt):
        """Advance dt seconds. Returns a step dict if a step happened, else None."""
        if self.dwell_left > 0:
            self.dwell_left -= dt
            return None
        if not self.waypoints:
            self._pick_goal()
        self.phase += self.step_freq * dt
        if self.phase < 1.0:
            return None
        self.phase -= 1.0
        tgt, action = self.waypoints[0]
        d = tgt - self.pos
        dist = float(np.hypot(*d))
        L = self.step_len * self.rng.normal(1.0, 0.04)
        prev_heading = self.heading
        self.heading = math.atan2(d[1], d[0]) + self.rng.normal(0, 0.05)
        if dist <= L:
            L = dist
            self.pos = tgt.copy()
            self.waypoints.pop(0)
            if action == "scan":
                self.pending_scan = self.venue.zone_of(self.pos)
                self.dwell_left = self.rng.uniform(3, 8)
            elif action == "dwell":
                self.dwell_left = self.rng.uniform(5, 30)
        else:
            self.pos = self.pos + L * np.array([math.cos(self.heading), math.sin(self.heading)])
        if L < 1e-6:
            return None
        return {"len": L, "heading": self.heading, "dtheta": wrap(self.heading - prev_heading)}


def make_agents(n, rng, venue: Venue):
    roles, probs = zip(*ROLE_MIX)
    agents = []
    for i in range(n):
        role = roles[rng.choice(len(roles), p=np.array(probs))]
        allowed = venue.allowed_zones(role)
        z = allowed[rng.integers(len(allowed))]
        x0, y0, x1, y1 = venue.rects[z]
        pos = clip_to_rect((rng.uniform(x0, x1), rng.uniform(y0, y1)), venue.rects[z], inset=0.6)
        agents.append(Agent(f"P{i:03d}", role, pos, rng, venue, explorer=rng.random() < 0.35))
    return agents
