"""Per-person EKF (PDR) + zone HMM with camera / QR resets and map-constrained projection."""
import math
import numpy as np

from venue import Venue, dist_to_rect, clip_to_rect

CHI2_GATE_2DOF = 13.8   # 99.9 %


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class PDREKF:
    """State s = [x, y, heading, gyro_bias, step_len_scale]."""

    def __init__(self, pos, heading, heading_sd=0.3):
        self.x = np.array([pos[0], pos[1], heading, 0.0, 1.0])
        self.P = np.diag([0.1**2, 0.1**2, heading_sd**2, 0.02**2, 0.12**2])
        self.rejects = 0

    @property
    def pos(self):
        return self.x[:2]

    def predict(self, L, dtheta, dt):
        x, y, th, b, s = self.x
        th2 = wrap(th + dtheta - b * dt)
        c, si = math.cos(th2), math.sin(th2)
        self.x = np.array([x + s * L * c, y + s * L * si, th2, b, s])
        F = np.eye(5)
        F[0, 2] = -s * L * si; F[0, 3] = s * L * si * dt; F[0, 4] = L * c
        F[1, 2] = s * L * c;   F[1, 3] = -s * L * c * dt; F[1, 4] = L * si
        F[2, 3] = -dt
        sig_len = 0.05 * s
        Gp = np.array([[c, -s * L * si], [si, s * L * c]])       # d(pos)/d(len, heading-noise)
        Q = np.zeros((5, 5))
        Q[:2, :2] = Gp @ np.diag([sig_len**2, 0.0]) @ Gp.T + np.eye(2) * 0.03**2
        Q[2, 2] = 0.045**2 + (0.002**2) * dt
        Q[:2, 2] = Q[2, :2] = 0.0
        Q[3, 3] = (0.0005**2) * dt
        Q[4, 4] = 0.002**2
        self.P = F @ self.P @ F.T + Q

    def update_pos(self, z, sd, gate=True):
        H = np.zeros((2, 5)); H[0, 0] = H[1, 1] = 1.0
        R = np.eye(2) * sd**2
        nu = np.asarray(z) - self.x[:2]
        S = H @ self.P @ H.T + R
        d2 = float(nu @ np.linalg.solve(S, nu))
        if gate and d2 > CHI2_GATE_2DOF:
            self.rejects += 1
            if self.rejects < 4:          # outlier (ID swap) -> reject; persistent -> re-acquire
                return False
            self.P[:2, :2] += np.eye(2) * 4.0
            S = H @ self.P @ H.T + R
        self.rejects = 0
        K = self.P @ H.T @ np.linalg.inv(S)
        self.x = self.x + K @ nu
        self.x[2] = wrap(self.x[2])
        self.x[4] = min(max(self.x[4], 0.6), 1.4)
        I_KH = np.eye(5) - K @ H
        self.P = I_KH @ self.P @ I_KH.T + K @ R @ K.T   # Joseph form
        return True

    def pos_sd(self):
        return math.sqrt(max(np.trace(self.P[:2, :2]) / 2, 1e-6))


class ZoneHMM:
    """Discrete zone HMM. Transitions only along the door graph, weighted by distance to the door;
    emissions = Gaussian likelihood of the EKF position w.r.t. each zone rectangle."""

    def __init__(self, venue: Venue, init_zone, p_stay=0.7, emis_floor=0.15):
        self.v = venue
        self.Z = venue.zone_ids
        self.n = len(self.Z)
        self.p_stay = p_stay
        self.emis_floor = emis_floor
        self.alpha = self.onehot(init_zone)

    def onehot(self, zone):
        a = np.full(self.n, 1e-9)
        a[self.v.zone_index[zone]] = 1.0
        return a / a.sum()

    def transition(self, pos, sd):
        A = np.zeros((self.n, self.n))
        var = sd**2 + 2.0**2
        for i, zi in enumerate(self.Z):
            A[i, i] = self.p_stay
            for zj in self.v.adj[zi]:
                d = np.hypot(*(np.asarray(self.v.door_between[(zi, zj)]) - pos))
                A[i, self.v.zone_index[zj]] = (1 - self.p_stay) * math.exp(-d**2 / (2 * var))
            A[i] /= A[i].sum()
        return A

    def emission(self, pos, sd):
        var = sd**2 + self.emis_floor**2
        return np.array([math.exp(-dist_to_rect(pos, self.v.rects[z])**2 / (2 * var)) for z in self.Z]) + 1e-12

    def step(self, pos, sd, clamp_zone=None):
        """One online forward step. Returns (A, e) used, for offline Viterbi."""
        A = self.transition(pos, sd)
        if clamp_zone:                      # camera / QR = ground truth: hard reset
            e = self.onehot(clamp_zone)
            self.alpha = e.copy()
            return A, e
        e = self.emission(pos, sd)
        a = (self.alpha @ A) * e
        self.alpha = a / a.sum()
        return A, e

    def map_zone(self):
        return self.Z[int(np.argmax(self.alpha))]


def viterbi(init_alpha, As, es):
    """Offline MAP zone sequence from recorded transition matrices and emissions (log-space)."""
    logd = np.log(init_alpha + 1e-300)
    back = []
    for A, e in zip(As, es):
        sc = logd[:, None] + np.log(A + 1e-300)
        back.append(np.argmax(sc, axis=0))
        logd = sc.max(axis=0) + np.log(e + 1e-300)
    path = [int(np.argmax(logd))]
    for bp in reversed(back[1:]):
        path.append(int(bp[path[-1]]))
    return path[::-1]


class Tracker:
    """Full fusion for one person: EKF + zone HMM + map-constrained projection feedback."""

    def __init__(self, venue, pos, heading, use_hmm=True):
        self.v = venue
        self.ekf = PDREKF(pos, heading)
        self.hmm = ZoneHMM(venue, venue.zone_of(pos))
        self.use_hmm = use_hmm
        self.clamp = None
        self.last_src = "camera"
        self.As, self.es = [], []
        self.init_alpha = self.hmm.alpha.copy()

    def on_step(self, ev):
        self.ekf.predict(ev["len"], ev["dtheta"], ev["dt"])

    def on_camera(self, z):
        if self.ekf.update_pos(z, 0.3):
            self.clamp = self.v.zone_of(z)
            self.last_src = "camera"

    def on_qr(self, z, zone):
        self.ekf.update_pos(z, 0.05, gate=False)
        self.ekf.P[2, 2] = max(self.ekf.P[2, 2], 0.0)
        self.clamp = zone
        self.last_src = "qr"

    def on_tick(self):
        """Called at 1 Hz: HMM forward step and map projection. Returns (est_pos, zone_est, src)."""
        pos, sd = self.ekf.pos.copy(), self.ekf.pos_sd()
        A, e = self.hmm.step(pos, sd, self.clamp)
        self.As.append(A); self.es.append(e)
        src = self.last_src if self.clamp else "imu"
        self.clamp = None
        self.last_src = "imu"
        zone = self.hmm.map_zone()
        conf = float(self.hmm.alpha.max())
        # Map constraint only when the HMM is confident and the EKF is not already lost;
        # otherwise a stale HMM state would drag a drifting EKF into the wrong room.
        if self.use_hmm and self.v.zone_of(pos) != zone and conf > 0.9 and sd < 1.5:
            proj = clip_to_rect(pos, self.v.rects[zone], inset=0.3)
            self.ekf.update_pos(proj, 0.7, gate=False)   # soft constraint, not a hard snap
        return self.ekf.pos.copy(), zone, src

    def viterbi_zones(self):
        return [self.hmm.Z[i] for i in viterbi(self.init_alpha, self.As, self.es)]
