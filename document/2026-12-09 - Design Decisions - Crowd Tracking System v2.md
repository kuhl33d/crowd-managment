# Crowd-Aware Tracking System: Design Decisions v2

**Date:** 9 December 2026 · **Supersedes parts of:** *Proposal: Crowd-Aware Personnel Tracking System* (draft, 16 Nov 2026) · **Status:** decisions agreed in design review, open items at the end

## In one paragraph

The system now identifies **every person who enters**, not only staff. Each person scans a QR code in a single-file entry lane; the lane camera binds that identity to their appearance. From then on, CCTV detection and re-identification place them on a live 2D floor map. In blind spots, their phone (a native Flutter app) streams step and heading data into a per-person **Extended Kalman Filter**, and a **Hidden Markov Model** over the zone graph keeps the estimate inside walls and fills missed detections. **ESP32 + LCD stations show a rotating, signed QR code** in blind zones. Scanning one proves the person was physically there and resets their position exactly. A web **operations panel** shows the map, camera tiles and role-based trespass alerts. It also has a setup mode for zones, access rules, camera calibration and stations.

Prototype panel: `dashboard/prototype/index.html` (also published as a private page, "Crowd Ops Panel").
Fusion simulator: `sim/` · Shared venue model: `venue.json`.

---

## 1. What changed since the 16 Nov proposal

| Topic | Proposal (16 Nov) | Decision now (9 Dec) | Why |
|---|---|---|---|
| Who is tracked | Staff / personnel only | **Everyone**, identified at entry | Trespass and crowd control need every person, not just staff |
| ESP32 + LCD role | Open: recalibration stations or BLE beacons | **Rotating signed QR stations** | Blocks screenshot replay; gives exact position resets in blind zones; cheap |
| Phone client | PWA | **Native Flutter app** | iOS stops motion events in a backgrounded PWA; native keeps the sensors running |
| Blind-spot fusion | HMM on step count + heading bucket | **EKF PDR → HMM over zones** | EKF gives a smooth metric path and estimates gyro bias; HMM enforces walls and adjacency |
| QR → bounding-box binding | Open problem (Challenge #1) | **Single-file gate lane** with dedicated camera | Only one track in the lane ROI at scan time, so binding is unambiguous |
| Alerts | Recalibration prompts | **Restricted-zone entry + role-based access**, density, low confidence | Organizer needs |
| Minimap | Not specified | **Foot-point dots + bird's-eye-warped CCTV floor texture** | Operators see positions and the real scene in one view |
| Pilot | Small real event | **Small indoor venue**: 2–6 cameras, < 500 people, 1 GPU PC + RTSP IP cameras | Fits one edge machine |
| Stack | Not fixed | Python (FastAPI, Ultralytics, torchreid) · Redis + MQTT · React · Flutter · ESP-IDF | Mature, team-friendly |

## 2. Architecture

```
 RTSP cameras ──► Vision service (GPU)                       Flutter app (every attendee)
                  YOLO11 → BoT-SORT → OSNet embed              accel+gyro 100 Hz → on-device step
                  foot point × homography → floor (x,y)        detection + heading → 5 Hz packets
                          │  sightings                                 │  WebSocket (TLS, session token)
                          ▼                                            ▼
                 ┌─────────────────────── Fusion service ───────────────────────┐
  ESP32 QR  ───► │ identity gallery (closed set: enrolled QR ↔ embedding)       │
  stations       │ cross-camera association (appearance + zone/time gating)     │
  (MQTT: key     │ per-person EKF  [x, y, heading, gyro_bias, step_scale]       │
   rotation,     │ HMM over zone graph (forward online, Viterbi for replay)     │
   heartbeat)    │ rules engine: access, density, confidence                    │
                 └───────────────┬──────────────────────────────────────────────┘
                                 │ fused positions 2 Hz, alerts (Redis pub/sub → WebSocket)
                                 ▼
                     React operations panel: Live  |  Setup
```

## 3. Components

### 3.1 Entry and identity binding
1. Attendee installs the app (link on ticket) and opens their ticket QR, or scans the **gate QR** to start a session.
2. The **gate lane camera (C0)** watches a 2 m × 3 m single-file ROI. When the scan event arrives, the one track inside the ROI is bound to the identity. The binding is rejected and the person asked to re-scan if there are zero or 2+ tracks.
3. The OSNet embedding from the 5–10 best crops in the lane becomes the **reference gallery** for that person. The role (attendee / VIP / staff / security) comes from the ticket.
4. Matching elsewhere is **closed-set**: compare each new tracklet against enrolled people who are plausible, i.e. last seen in an adjacent zone within a feasible walking time. This is much easier than open-set Re-ID.

### 3.2 Vision service
- Detection: YOLO11 (s or m) fine-tuned on CrowdHuman, then on frames from our own cameras.
- Single-camera tracking: BoT-SORT (Re-ID + camera-motion compensation).
- **Floor projection:** bottom-centre of each box (feet) × per-camera homography H (image px → floor metres). H comes from ≥ 4 marked floor points per camera in Setup mode; target reprojection error < 0.5 m.
- **Minimap texture:** each camera frame is warped with H to bird's-eye view (`cv2.warpPerspective`), sent at low rate (1 fps, JPEG), and drawn under the dots.
- Output per detection: `{cam, t, track_id, bbox, floor_xy, embedding, person_id?, score}`.

### 3.3 Flutter app
- Android: foreground service with a notification keeps the sensors at ~100 Hz while the screen is off.
- iOS: background sensor access is limited. Use CoreMotion pedometer and activity data where continuous accelerometer access isn't allowed, and accept gaps. Camera and station resets cover them.
- On-device: step detection (acceleration-magnitude peaks), step length (Weinberg model, per-user scale), heading (gyro integration + gravity tilt compensation; magnetometer only as a weak prior, since venues are magnetically noisy).
- Sends `{session, t, steps:[{t, len, heading}], gyro_bias_hint}` at 5 Hz over a WebSocket. It buffers offline and replays on reconnect.
- In-app QR scanner for station codes.

### 3.4 ESP32 rotating-QR stations
- Hardware: ESP32 + 2.4–3.5" SPI TFT (ILI9341 / ST7796), mains power; one per blind zone (S1 corridor, S2 VIP, S3 backstage in the pilot).
- Code content: `station_id | window | sig`, where `window = floor(unix_time / 10)` and `sig = truncated HMAC-SHA256(station_key, station_id|window)`. This is TOTP-style, so the server needs no per-scan contact with the station.
- Server accepts `window` within ±1 and each `(person, station, window)` only once. A photographed code expires in ≤ 20 s and only proves presence near that station.
- Time from NTP; station key provisioned at setup and rotatable over MQTT; heartbeat every 30 s so the panel shows dead stations.

### 3.5 Fusion: EKF + HMM

**EKF (per person)**, state `s = [x, y, θ, b_g, k]`. Here θ is heading, b_g is gyro bias and k is the step-length scale.

| Event | Model |
|---|---|
| Step (predict) | x += k·L·cos θ, y += k·L·sin θ, θ += (ω − b_g)·Δt; b_g, k random walk |
| Camera sighting (update) | z = (x, y) from homography, R ≈ (0.3 m)² × (1 + distance-from-camera factor) |
| QR station scan (update) | z = station (x, y), R ≈ (0.5 m)², also re-anchors θ uncertainty |
| Successive camera sightings | heading observed from displacement → corrects θ and therefore b_g |

**HMM (per person)**
- Hidden state: zone (Z1…Z7 in the pilot; zones cut at camera-coverage boundaries).
- Transitions: only self or adjacent zone through a door (from `venue.json` doors). Probability of leaving rises when the EKF track is near a door.
- Emission: likelihood of the EKF position (with its covariance) falling in each zone.
- Camera sighting or QR scan **clamps** the state (hard reset); a missed detection just means no observation, so the state carries through gaps.
- Output: the HMM zone, plus the EKF position **projected into that zone** when they disagree (map-constrained position). Confidence = HMM posterior × exp(−time since fix / τ).

### 3.6 Rules and alerts

| Alert | Trigger | Severity |
|---|---|---|
| Trespass | person's zone ∉ zone's allowed roles | High; marked "IMU estimate" if not camera/QR-confirmed |
| Over / near capacity | occupancy ≥ 100% / ≥ 85% of zone capacity | High / medium |
| Low confidence | > 60 s without a camera or QR fix | Low: panel suggests the nearest station to scan |
| Station offline | no heartbeat for 90 s | Medium |

### 3.7 Operations panel
- **Live:** KPI row (inside, % fixed by camera/QR, in blind spots, median confidence, alerts); minimap with warped CCTV texture, role-coloured dots, IMU rings with uncertainty, hatched restricted zones; camera tiles with boxes; alert list (locate, acknowledge); zone occupancy bars; person inspector.
- **Setup:** zones with capacity and allowed roles (live effect); camera calibration (point pairs, homography, reprojection error); QR stations (live code, countdown, health).

## 4. Interfaces (JSON over Redis / WebSocket)

```json
{"type":"sighting","cam":"C2","t":1765281000.12,"track":"C2-118","floor":[14.2,6.8],"person":"P-1047","score":0.91}
{"type":"steps","session":"…","t":1765281000.40,"steps":[{"t":1765281000.10,"len":0.71,"heading":1.57}]}
{"type":"qr_scan","person":"P-1047","station":"S1","window":176528100,"sig":"9f2c…","t":1765281003.0}
{"type":"position","person":"P-1047","t":1765281003.0,"xy":[5.0,18.0],"zone":"Z3","src":"qr","conf":1.0,"sigma":0.5}
{"type":"alert","kind":"trespass","person":"P-1047","zone":"Z6","sev":3,"t":1765281010.0}
```

## 5. Simulator results

Run: `python3 sim/run.py --agents 40 --minutes 10 --seed 1` (40.1% of samples in blind spots), plus the same with `--no-camera-reset`.

| Method | Mean err (m) | Median | P90 | Blind-spot mean | Zone acc. | Blind-zone acc. |
|---|---|---|---|---|---|---|
| Raw PDR (dead reckoning only) | 20.62 | 16.33 | 43.12 | 20.57 | 29.6% | 27.1% |
| EKF + camera/QR resets | 0.44 | 0.20 | 1.01 | 0.82 | 96.8% | 94.1% |
| EKF + resets + HMM projection | 0.44 | 0.20 | 1.01 | 0.81 | 96.8% | 94.9% |
| + offline Viterbi | | | | | 97.1% | 95.5% |
| *Ablation:* EKF + QR only (no camera resets) | 13.68 | 9.53 | 32.27 | 8.77 | 47.9% | 67.2% |

- Raw PDR drifts past 3 m after about 26 s. With fusion, only 0.3% of gaps between resets went past 3 m.
- **Camera re-entry resets do most of the work.** Without them, 91.5% of gaps drift past 3 m within about 24 s.
- **The HMM adds little in this sim:** +0.8 points of blind-zone accuracy online and +1.4 with Viterbi. It projects only when it is over 90% confident and the EKF spread is under 1.5 m; projecting always made results worse. Tuned values: `p_stay = 0.7`, `emis_floor = 0.15`.
- These numbers are an **optimistic upper bound**: rectangular zones, no phone-placement changes, no magnetic disturbance, no clock skew. Real walk tests in Sprint 4 decide the target.

## 6. Privacy and consent (required now that everyone is identified)
- **Consent at entry** with a plain-language notice (what's collected, why, how long). People who decline need a no-tracking entry option; check legal requirements before the pilot.
- **No face recognition.** Appearance embeddings are full-body and event-scoped only.
- Embeddings, tracks and IMU data are **deleted at event end + N days** (N agreed with the organizer). Aggregated counts may be kept.
- Session tokens are short-lived and scoped to one event. Role-based access in the panel (operators can't export raw tracks).
- Get a legal review against the data-protection law that applies at the venue before any real-event pilot.

## 7. Impact on the sprint plan
- **Sprint 1 (now, to 21 Dec):** unchanged (YOLO + BoT-SORT). Add the homography step for C1/C2 so detections land on the map.
- **Sprint 2:** Re-ID + **gate-lane binding**, which is simpler than the open-frame binding in the proposal.
- **Sprint 3:** **Flutter app** instead of the PWA (more work; start the Android foreground service first) + **ESP32 station firmware** (small; can run in parallel).
- **Sprint 4:** EKF + HMM. **Tune on the simulator during Sprints 1–3** so this sprint starts from working code.
- **Sprint 5:** React panel. The prototype fixes the layout and the data contract.

## 8. Open items

| Item | Options | Needed by |
|---|---|---|
| Decline-to-track entry path | separate lane / anonymous dot only | Before pilot |
| Data retention N | 0 / 7 / 30 days | Before pilot |
| iOS background coverage | accept gaps vs. require app in foreground in blind zones | Sprint 3 |
| Zone granularity | camera-boundary zones (current) vs. finer cells inside the main hall | Sprint 4 |
