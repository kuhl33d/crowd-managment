"""Run the fusion simulation and print metrics.

python3 run.py --agents 40 --minutes 10 --seed 1 [--no-camera-reset] [--plot]
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from venue import Venue
from world import make_agents
from sensors import Phone, camera_sightings, qr_scans
from fusion import PDREKF, Tracker

OUT = Path(__file__).resolve().parent / "out"
DT = 0.1           # world tick (s)
CAM_EVERY = 5      # camera batch every 0.5 s (2 Hz after down-sampling)
TICK_EVERY = 10    # fusion / metrics tick every 1 s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agents", type=int, default=40)
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--no-camera-reset", action="store_true", help="ablation: ignore camera sightings in fusion")
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--venue", default=None)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    venue = Venue(args.venue) if args.venue else Venue()
    agents = make_agents(args.agents, rng, venue)
    phones = [Phone(rng) for _ in agents]
    init_h = [a.heading + rng.normal(0, 0.3) for a in agents]
    raw = [PDREKF(a.pos, h) for a, h in zip(agents, init_h)]
    cam = [Tracker(venue, a.pos, h, use_hmm=False) for a, h in zip(agents, init_h)]
    fus = [Tracker(venue, a.pos, h, use_hmm=True) for a, h in zip(agents, init_h)]

    n_ticks = int(args.minutes * 60 / DT)
    err = {"raw": [], "cam": [], "fus": []}
    err_blind = {"raw": [], "cam": [], "fus": []}
    zacc = {"raw": [], "cam": [], "fus": []}
    zacc_blind = {"raw": [], "cam": [], "fus": []}
    gt_zones = [[] for _ in agents]
    blind_mask = [[] for _ in agents]
    raw_drift_t = [None] * len(agents)
    gap_start = [0.0] * len(agents)
    gap_drifted = [False] * len(agents)
    drift_times, n_gaps = [], 0
    replay, n_rep = [], min(30, len(agents))
    traj = {i: {"gt": [], "raw": [], "fus": []} for i in range(min(3, len(agents)))}

    for k in range(1, n_ticks + 1):
        t = k * DT
        for i, a in enumerate(agents):
            phones[i].tick(DT)
            st = a.tick(DT)
            if st is not None:
                ev = phones[i].on_step(st, t)
                if ev is not None:
                    raw[i].predict(ev["len"], ev["dtheta"], ev["dt"])
                    cam[i].on_step(ev)
                    fus[i].on_step(ev)
        for i, (z, zone) in qr_scans(agents, venue).items():
            cam[i].on_qr(z, zone)
            fus[i].on_qr(z, zone)
        if k % CAM_EVERY == 0:
            sights = camera_sightings(agents, venue, rng)
            if not args.no_camera_reset:
                for i, z in sights.items():
                    cam[i].on_camera(z)
                    fus[i].on_camera(z)
        if k % TICK_EVERY:
            continue
        snap = []
        for i, a in enumerate(agents):
            gt = a.pos.copy()
            gz = venue.zone_of(gt)
            blind = not venue.covered(gt)
            gt_zones[i].append(gz)
            blind_mask[i].append(blind)
            cam_pos, _, _ = cam[i].on_tick()
            fus_pos, fus_zone, src = fus[i].on_tick()
            est = {"raw": (raw[i].pos, venue.zone_of(raw[i].pos)),
                   "cam": (cam_pos, venue.zone_of(cam_pos)),
                   "fus": (fus_pos, fus_zone)}
            for m, (p, zz) in est.items():
                e = float(np.hypot(*(p - gt)))
                err[m].append(e); zacc[m].append(zz == gz)
                if blind:
                    err_blind[m].append(e); zacc_blind[m].append(zz == gz)
            e_raw = float(np.hypot(*(raw[i].pos - gt)))
            if raw_drift_t[i] is None and e_raw > 3.0:
                raw_drift_t[i] = t
            e_f = float(np.hypot(*(fus_pos - gt)))
            if src != "imu":
                if t - gap_start[i] >= 1.0 or gap_drifted[i]:
                    n_gaps += 1
                gap_start[i], gap_drifted[i] = t, False
            elif not gap_drifted[i] and e_f > 3.0:
                drift_times.append(t - gap_start[i]); gap_drifted[i] = True
            if i in traj:
                traj[i]["gt"].append(gt); traj[i]["raw"].append(raw[i].pos.copy()); traj[i]["fus"].append(fus_pos)
            if i < n_rep and t <= 120:
                snap.append({"id": a.id, "role": a.role, "gt": [round(float(gt[0]), 2), round(float(gt[1]), 2)],
                             "est": [round(float(fus_pos[0]), 2), round(float(fus_pos[1]), 2)],
                             "zone_est": fus_zone, "src": src})
        if snap:
            replay.append({"t": round(t, 1), "people": snap})

    n_gaps += sum(1 for i in range(len(agents)) if n_ticks * DT - gap_start[i] >= 1.0 or gap_drifted[i])
    # offline Viterbi zone accuracy (fused tracker)
    vit_ok, vit_ok_blind = [], []
    for i in range(len(agents)):
        vz = fus[i].viterbi_zones()
        for vzz, gz, b in zip(vz, gt_zones[i], blind_mask[i]):
            vit_ok.append(vzz == gz)
            if b:
                vit_ok_blind.append(vzz == gz)

    def stats(x):
        x = np.asarray(x)
        return (x.mean(), np.median(x), np.percentile(x, 90)) if len(x) else (float("nan"),) * 3

    pct = lambda x: 100.0 * np.mean(x) if len(x) else float("nan")
    names = {"raw": "Raw PDR (dead reckoning)", "cam": "EKF + camera/QR resets", "fus": "EKF + resets + HMM projection"}
    mode = "ABLATION: no camera resets (QR stations only)" if args.no_camera_reset else "full fusion"
    print(f"agents={args.agents} minutes={args.minutes} seed={args.seed} mode={mode}")
    print(f"blind share of samples: {pct([b for bm in blind_mask for b in bm]):.1f}%")
    print(f"{'method':32s} {'mean':>6s} {'median':>6s} {'p90':>6s} | {'blind mean':>10s} | {'zone acc':>8s} {'blind zone':>10s}")
    for m in ("raw", "cam", "fus"):
        mu, md, p9 = stats(err[m])
        bm = stats(err_blind[m])[0]
        print(f"{names[m]:32s} {mu:6.2f} {md:6.2f} {p9:6.2f} | {bm:10.2f} | {pct(zacc[m]):7.1f}% {pct(zacc_blind[m]):9.1f}%")
    print(f"{'  + offline Viterbi zones':32s} {'':6s} {'':6s} {'':6s} | {'':10s} | {pct(vit_ok):7.1f}% {pct(vit_ok_blind):9.1f}%")
    rd = [x if x is not None else args.minutes * 60 for x in raw_drift_t]
    print(f"Raw PDR: mean time to drift > 3 m from start: {np.mean(rd):.1f} s "
          f"({sum(x is not None for x in raw_drift_t)}/{len(agents)} agents drifted)")
    print(f"Fused: reset-free gaps >= 1 s: {n_gaps}, drifted > 3 m in {len(drift_times)} "
          f"({100 * len(drift_times) / max(n_gaps, 1):.1f}%), mean time to drift when it happened: "
          f"{(np.mean(drift_times) if drift_times else float('nan')):.1f} s")

    OUT.mkdir(exist_ok=True)
    if not args.no_camera_reset:
        (OUT / "replay.json").write_text(json.dumps({"venue": "../venue.json", "dt": 1.0, "frames": replay}))
        print(f"wrote {OUT / 'replay.json'} ({len(replay)} frames, {n_rep} people)")
    if args.plot:
        plot(venue, traj, OUT / ("trajectories_ablation.png" if args.no_camera_reset else "trajectories.png"))


def plot(venue, traj, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    fig, ax = plt.subplots(figsize=(12, 7.5))
    for zid, (x0, y0, x1, y1) in venue.rects.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, lw=1.2, ec="#444"))
        ax.text(x0 + 0.3, y1 - 0.8, f"{zid} {venue.zones[zid]['name']}", fontsize=8, color="#444")
    for c in venue.cameras:
        ax.add_patch(Polygon(c["coverage"], alpha=0.10, fc="#2a7fff", ec="none"))
    for s in venue.stations.values():
        ax.plot(*s["at"], "s", color="#d9a400", ms=8)
    colors = ["#1b9e77", "#d95f02", "#7570b3"]
    for (i, tr), col in zip(traj.items(), colors):
        g, r, f = (np.array(tr[k]) for k in ("gt", "raw", "fus"))
        ax.plot(g[:, 0], g[:, 1], "-", color=col, lw=2, label=f"P{i:03d} ground truth")
        ax.plot(r[:, 0], r[:, 1], ":", color=col, lw=1, label=f"P{i:03d} raw PDR")
        ax.plot(f[:, 0], f[:, 1], "--", color=col, lw=1.2, label=f"P{i:03d} fused")
    ax.set_xlim(-2, venue.w + 2); ax.set_ylim(-2, venue.h + 2); ax.set_aspect("equal")
    ax.set_title("Ground truth vs raw PDR vs EKF+HMM fusion (blue = camera coverage, squares = QR stations)")
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout(); fig.savefig(path, dpi=110)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
