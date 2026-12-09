"""Synthetic sensors: phone IMU step events, CCTV sightings, QR-station scans."""
import math
import numpy as np


class Phone:
    """Pedestrian-dead-reckoning front-end of one phone.

    Emits per detected step: measured step length (biased by a per-user scale error)
    and the gyro-integrated heading change since the previous step, which includes
    a slowly drifting gyro bias (random walk) plus white noise.
    """

    def __init__(self, rng, miss_prob=0.02):
        self.rng = rng
        self.bias = rng.normal(0, 0.015)          # rad/s
        self.bias_rw = 0.0005                     # rad/s/sqrt(s)
        self.len_scale = rng.normal(1.0, 0.10)    # true_len = scale * measured_len
        self.miss_prob = miss_prob
        self.acc_dtheta = 0.0                     # gyro integral since last reported step
        self.last_step_t = None

    def tick(self, dt):
        self.bias += self.rng.normal(0, self.bias_rw * math.sqrt(dt))
        self.acc_dtheta += self.bias * dt + self.rng.normal(0, 0.002 * math.sqrt(dt))

    def on_step(self, step, t):
        """True step -> measured step event (or None if the step detector missed it)."""
        self.acc_dtheta += step["dtheta"] + self.rng.normal(0, 0.04)
        if self.rng.random() < self.miss_prob:
            return None                            # missed step: heading still integrates
        dt = 0.55 if self.last_step_t is None else t - self.last_step_t
        self.last_step_t = t
        ev = {"t": t, "len": step["len"] / self.len_scale + self.rng.normal(0, 0.04),
              "dtheta": self.acc_dtheta, "dt": dt}
        self.acc_dtheta = 0.0
        return ev


def camera_sightings(agents, venue, rng, noise=0.3, miss_prob=0.15, swap_prob=0.01):
    """One camera frame batch: {agent_index: (x, y)} for agents inside any coverage."""
    visible = [i for i, a in enumerate(agents) if venue.covered(a.pos)]
    out = {}
    for i in visible:
        if rng.random() < miss_prob:
            continue
        src = i
        if rng.random() < swap_prob:               # Re-ID / tracker ID switch with a neighbour
            near = [j for j in visible if j != i and np.hypot(*(agents[j].pos - agents[i].pos)) < 2.0]
            if near:
                src = near[rng.integers(len(near))]
        out[i] = tuple(agents[src].pos + rng.normal(0, noise, 2))
    return out


def qr_scans(agents, venue):
    """Agents that just scanned a rotating QR station: {agent_index: (station_xy, zone)}."""
    out = {}
    for i, a in enumerate(agents):
        if a.pending_scan is not None:
            st = venue.station_by_zone[a.pending_scan]
            out[i] = (tuple(st["at"]), a.pending_scan)
            a.pending_scan = None
    return out
