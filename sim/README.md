# Fusion simulator: phone PDR (EKF) + zone HMM + camera/QR resets

Synthetic testbed for the blind-spot fusion. You can develop and tune the EKF and HMM here before any real cameras or phones are in place. It uses the shared venue model in [`../venue.json`](../venue.json): 7 zones, 8 doors, 6 cameras and 3 rotating-QR stations. Zones Z3, Z5, Z6 and Z7 are blind.

## Run

```bash
pip install --user numpy matplotlib
cd sim
python3 run.py --agents 40 --minutes 10 --seed 1 --plot                    # full fusion
python3 run.py --agents 40 --minutes 10 --seed 1 --no-camera-reset --plot  # ablation: QR stations only
```

Outputs: metrics on stdout, `out/trajectories.png` (or `out/trajectories_ablation.png`), and `out/replay.json`. The replay has per-second frames for the first 120 s and 30 people, in the form `{t, people:[{id, role, gt, est, zone_est, src}]}`, and the dashboard can play it.

## Modules

| File | What it does |
|---|---|
| `venue.py` | Loads `venue.json`. Provides zone lookup, the door adjacency graph, BFS routes, point-in-polygon camera coverage, and blind-zone detection. |
| `world.py` | Ground-truth people (attendee / vip / staff / security). They walk door-to-door routes that respect role access, at 1.7–1.9 Hz with 0.6–0.8 m steps, and dwell at goals. About 35% are "explorers" who favour blind zones and scan the QR stations. |
| `sensors.py` | Phone: step events with a per-user step-length scale error, and gyro-integrated heading change with a random-walk bias (σ₀ = 0.015 rad/s) plus noise. 2% of steps are missed. CCTV: 2 Hz sightings inside coverage, with 0.3 m noise, 15% miss rate and a 1% ID swap with a neighbour. QR: exact station position when scanned. |
| `fusion.py` | `PDREKF` has state `[x, y, θ, gyro_bias, step_scale]`. It predicts per step, updates on camera with a χ² gate (rejects ID swaps and re-acquires after 4 rejections), and hard-resets on QR. `ZoneHMM`: transitions only along doors, weighted by distance to the door; emissions are a Gaussian on distance to each zone rectangle, scaled by EKF covariance; camera/QR clamp the state. It also includes offline `viterbi`. `Tracker` combines them and adds the map-constrained projection: a soft EKF update toward the HMM zone, applied only when the HMM is >90% confident and EKF σ < 1.5 m. |
| `run.py` | CLI, metrics and plot. |

## Results (seed 1, 40 people, 10 min, 40.1% of samples in blind spots)

**Full fusion**

| Method | Mean err (m) | Median | P90 | Blind-spot mean | Zone acc | Blind-zone acc |
|---|---|---|---|---|---|---|
| Raw PDR (dead reckoning) | 20.62 | 16.33 | 43.12 | 20.57 | 29.6% | 27.1% |
| EKF + camera/QR resets | 0.44 | 0.20 | 1.01 | 0.82 | 96.8% | 94.1% |
| EKF + resets + HMM projection (online) | 0.44 | 0.20 | 1.01 | 0.81 | 96.8% | 94.9% |
| + offline Viterbi zones | | | | | 97.1% | 95.5% |

- Raw PDR drifts more than 3 m after 26.4 s on average (all 40 people drifted).
- Fused: only 43 of 14,303 reset-free gaps (0.3%) ever exceeded 3 m. When they did, it took 30.2 s on average.

**Ablation: no camera resets (QR stations only)**

| Method | Mean err (m) | Median | P90 | Blind-spot mean | Zone acc | Blind-zone acc |
|---|---|---|---|---|---|---|
| EKF + QR resets | 13.68 | 9.53 | 32.27 | 8.77 | 47.9% | 67.2% |
| EKF + QR + HMM projection | 13.82 | 9.62 | 32.80 | 8.91 | 47.1% | 65.5% |

What the results show:
1. **Camera re-entry resets do most of the work.** Without them, 91.5% of gaps drift past 3 m (in about 24 s), so blind spots should stay short or have a QR station.
2. **The online HMM adds a modest gain** in blind zones (+0.8 points). Offline Viterbi adds +1.4 points, which is useful for after-event reports. When the EKF is already lost, the HMM can't recover it. The confidence gate exists so that a stale HMM never makes things worse.
3. Tuning (sweep over `p_stay` ∈ {0.7, 0.8, 0.9} × `emis_floor` ∈ {0.15, 0.3, 0.6}) picked `p_stay = 0.7`, `emis_floor = 0.15`.

The simulator is idealised: zones are rectangles, and it does not model phone placement changes, magnetic disturbances or clock skew. Treat these numbers as an upper bound before real walk-tests (Gate 4).
