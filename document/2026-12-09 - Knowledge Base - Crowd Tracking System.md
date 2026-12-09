# Crowd Tracking System: Knowledge Base

**Date:** 9 December 2026
**Purpose:** everything currently understood about the project, collected in one place: the goal, the reasoning behind each decision, how each part works, what has been built, and what is still open.
**Sources:** *Proposal: Crowd-Aware Personnel Tracking System* (16 Nov 2026 draft), `document/search.md` (earlier research note), the design Q&A of 9 Dec 2026, and the files built that day.

---

## Contents
1. [The project in brief](#1-the-project-in-brief)
2. [Problem and objectives](#2-problem-and-objectives)
3. [Decision log](#3-decision-log)
4. [System architecture](#4-system-architecture)
5. [Vision pipeline](#5-vision-pipeline)
6. [Identity: enrollment and re-identification](#6-identity-enrollment-and-re-identification)
7. [Phone sensing (Flutter app)](#7-phone-sensing-flutter-app)
8. [ESP32 rotating-QR stations](#8-esp32-rotating-qr-stations)
9. [Fusion: EKF + HMM](#9-fusion-ekf--hmm)
10. [Rules and alerts](#10-rules-and-alerts)
11. [Operations panel](#11-operations-panel)
12. [Venue model (pilot)](#12-venue-model-pilot)
13. [Data contracts](#13-data-contracts)
14. [What has been built](#14-what-has-been-built)
15. [Models, papers and datasets](#15-models-papers-and-datasets)
16. [Related work and prior art](#16-related-work-and-prior-art)
17. [Development plan](#17-development-plan)
18. [Evaluation](#18-evaluation)
19. [Risks and limitations](#19-risks-and-limitations)
20. [Privacy, consent and security](#20-privacy-consent-and-security)
21. [Open decisions](#21-open-decisions)
22. [Glossary](#22-glossary)

---

## 1. The project in brief

A graduation project that becomes a deployable system for **crowd management at events and venues**. It merges several ways of locating people:

- **CCTV + deep learning:** detect people, track them in each camera, and re-identify them across cameras.
- **A 2D minimap:** each person's position is projected from camera pixels onto a floor plan, and the camera's floor pixels are warped onto the map so operators see the real scene from above.
- **QR identity:** every person scans a QR code at entry, which binds a known identity (and role) to their appearance.
- **Phone IMU:** the person's own smartphone streams step and heading data, so they can still be located where no camera sees them.
- **ESP32 + LCD stations:** they show a rotating, signed QR code in blind zones. Scanning one proves presence and resets the position.
- **Kalman filter + HMM:** an Extended Kalman Filter removes sensor drift, and a Hidden Markov Model over the venue's zones fills missed detections and blocks impossible moves.
- **Operations panel:** live map, camera tiles, trespass and density alerts, and setup tools for organizers.

Main uses: **crowd management** (occupancy, density, surges) and **trespass detection** (people in zones their role does not allow).

## 2. Problem and objectives

**Problem.** CCTV alone cannot locate people reliably:
- Re-identifying a person across different cameras fails under occlusion, lighting changes, pose and viewpoint changes.
- Cameras never cover everything. In blind spots there is no signal at all.

**Objectives** (from the proposal, extended on 9 Dec):

| ID | Objective |
|---|---|
| O1 | Detect and track people in real time across multiple CCTV feeds |
| O2 | Bind a scanned QR identity to a visual appearance embedding at enrollment |
| O3 | Re-identify that person across non-overlapping camera views |
| O4 | Estimate location from the person's phone sensors when outside camera coverage |
| O5 | Fuse camera sightings with phone estimates to correct drift |
| O6 | Give organizers live crowd insight, alerts and recalibration prompts in a web panel |
| O7 *(new)* | Detect trespass using role-based zone access rules |
| O8 *(new)* | Show positions on a 2D minimap with bird's-eye CCTV floor texture |

## 3. Decision log

| # | Decision | Chosen | Alternatives considered | Reason |
|---|---|---|---|---|
| 1 | Who is identified | **Everyone** scans at entry | Staff only (proposal); staff + opt-in attendees | Trespass and crowd control need every person. Raises privacy duties (§20) |
| 2 | Panel | **Web ops dashboard + setup mode** | Live view only; physical control panel | Organizers need the live view; calibration and zones need a UI |
| 3 | ESP32 + LCD role | **Rotating signed QR stations** | BLE beacons; status displays; gate scanner | Blocks replay; exact position reset in blind zones; cheap; simple firmware |
| 4 | Pilot scale | **Small indoor venue**: 2–6 cameras, < 500 people | Medium event; stadium; lab only | Fits one GPU; testable |
| 5 | Minimap | **Foot-point dots + warped CCTV floor texture** | Dots only; point cloud | Operators see positions and the real scene together |
| 6 | Fusion | **EKF PDR → HMM over zones** | Particle filter on map; HMM only | EKF gives a smooth metric path and estimates gyro bias; HMM enforces walls and adjacency and carries through misses |
| 7 | Alerts | **Restricted-zone entry + role-based access** (+ density, low confidence) | Unidentified person; flow anomalies | Organizer needs; everyone is identified, so "unidentified" is rare |
| 8 | Stack | **Python (FastAPI, Ultralytics, torchreid) + Redis/MQTT + React** | NVIDIA DeepStream | Easier to build and debug; enough for the pilot |
| 9 | QR → person binding | **Single-file gate lane** with its own camera | Phone-in-hand pose; IMU gait matching | Only one track in the lane at scan time, so binding is unambiguous |
| 10 | Phone app | **Native Flutter** | PWA (proposal); Android-only | iOS stops motion events in a background PWA; native keeps sensors running |
| 11 | Hardware | **1 NVIDIA GPU PC + RTSP IP cameras** | Jetson per camera; recorded video only | Simplest for the pilot |
| 12 | First outputs | **Design doc, dashboard prototype, fusion simulator** | Repo scaffold | Shows the idea and lets the fusion work start before hardware |

Earlier decision in the proposal: a custom ESP32 + IMU wearable was dropped in favour of personnel's own phones (no hardware cost, no batteries to manage).

## 4. System architecture

```
 RTSP cameras ──► Vision service (GPU)                       Flutter app (every attendee)
                  YOLO11 → BoT-SORT → OSNet embed              accel+gyro ~100 Hz → on-device
                  foot point × homography → floor (x,y)        step detection + heading → 5 Hz
                          │  sightings                                 │  WebSocket (TLS + session token)
                          ▼                                            ▼
                 ┌─────────────────────── Fusion service ───────────────────────┐
  ESP32 QR  ───► │ identity gallery (closed set: enrolled QR ↔ embedding)       │
  stations       │ cross-camera association (appearance + zone/time gating)     │
  (MQTT)         │ per-person EKF  [x, y, heading, gyro_bias, step_scale]       │
                 │ HMM over zone graph (forward online, Viterbi offline)        │
                 │ rules engine: access, density, confidence                    │
                 └───────────────┬──────────────────────────────────────────────┘
                                 │ fused positions ~2 Hz + alerts (Redis pub/sub → WebSocket)
                                 ▼
                     React operations panel:  Live  |  Setup
```

Transport choices:
- **RTSP** for camera streams into the edge server. GPU throughput is the bottleneck as cameras grow; down-sample frame rate if needed.
- **WebSocket over TLS** for phone → server: works everywhere and is secured with short-lived tokens. The app must handle reconnects and buffer during drops.
- **MQTT** for ESP32 stations (heartbeat, key rotation): lightweight, built for many small nodes, but needs a broker.
- **Redis pub/sub** inside the server to fan out positions and alerts to the panel.

## 5. Vision pipeline

1. **Detection: YOLO11** (s or m size), fine-tuned on CrowdHuman, then on frames from our own cameras. Dense crowds and occlusion still degrade it without crowd-specific tuning.
2. **Single-camera tracking: BoT-SORT.** It adds Re-ID and camera-motion compensation to ByteTrack. ByteTrack's idea is to keep low-confidence boxes (often occluded people) instead of discarding them. Motion-only tracking can swap IDs in dense, slow crowds; the Re-ID step costs more compute but helps.
3. **Appearance embedding: OSNet** (Omni-Scale Network). Small and fast, good accuracy for its size. Accuracy drops under lighting, pose and viewpoint shifts not seen in training, so fine-tune on our footage.
4. **Floor projection (homography).**
   - People touch the ground, so the **bottom-centre of the bounding box** (the feet) lies on the floor plane. This is the ground-plane assumption.
   - For a plane, a 3×3 homography **H** maps image pixels to floor coordinates: `[X, Y, W]ᵀ = H · [u, v, 1]ᵀ`, floor point = `(X/W, Y/W)`.
   - H is found from **≥ 4 point pairs** (pixel ↔ floor metre) marked in Setup mode, with OpenCV `findHomography` (RANSAC when more than 4 points).
   - Quality check: **reprojection error**, target < 0.5 m.
5. **Minimap texture:** each camera frame is warped with H to a bird's-eye view (`cv2.warpPerspective`), sent at ~1 fps as JPEG, and drawn under the dots. Only the floor is correct after warping; standing people look stretched, which is expected.
6. **Output per detection:** camera, time, track id, box, floor (x, y), embedding, matched person (if any), score.

Optional later: **CSRNet** density maps for very dense areas where individual detection breaks down.

## 6. Identity: enrollment and re-identification

**Enrollment flow**
1. The attendee opens the app (link on the ticket) and shows or scans the gate QR to start a session.
2. The **gate lane camera (C0)** watches a 2 m × 3 m single-file region.
3. When the scan event arrives, the **one** track inside the lane region is bound to that identity. Zero or two-plus tracks → binding rejected and the person asked to re-scan.
4. OSNet embeddings from the 5–10 best crops in the lane become that person's **reference gallery**. Role (attendee / VIP / staff / security) comes from the ticket.
5. The server issues a short-lived, event-scoped **session token** for the phone stream.

**Why matching is easier than classic Re-ID:** identity is already known, so matching is **closed-set**: compare a new tracklet only against enrolled people, not search an open world. Candidates are further limited by **spatio-temporal gating**: a person last seen in zone A at time t can only appear in zones reachable from A by walking in the elapsed time.

**Cross-camera association pipeline** (as in multi-camera tracking literature): detections → per-camera tracklets → embeddings → assign tracklet to the enrolled identity with the best combined appearance + spatio-temporal score (Hungarian assignment per time window).

**Hand-off errors** across non-overlapping cameras are where blind-spot bridging (phone + HMM) carries the load.

## 7. Phone sensing (Flutter app)

**Why native, not PWA:** iOS only gives motion data to web pages after a user gesture (`DeviceMotionEvent.requestPermission()`, HTTPS only) and stops it when the page is in the background. A native app keeps sensors running.

- **Android:** a foreground service with a visible notification keeps the accelerometer and gyroscope at ~100 Hz with the screen off.
- **iOS:** background access is limited. Use CoreMotion pedometer and activity data where continuous accelerometer access isn't allowed, and accept gaps. Camera sightings and station scans cover them.

**On-device processing (sends steps, not raw samples):**
- **Step detection:** peaks in acceleration magnitude |a|. Magnitude doesn't depend on phone orientation, which makes it robust whether the phone is in a pocket, hand or bag.
- **Step length:** Weinberg model `L = K · (a_max − a_min)^¼`, with K refined per person by the server (the EKF's step-scale state).
- **Heading:** gyroscope integration with gravity-based tilt compensation (pitch and roll from the accelerometer). Use the magnetometer only as a weak prior, since venues are magnetically noisy (steel, electronics). Heading is the weakest link.
- **Packets:** `{session, t, steps:[{t, len, heading}]}` at 5 Hz over WebSocket. Buffer offline and replay on reconnect.
- **In-app QR scanner** for station codes.

Phone behaviour varies by model and placement; there is no control over sampling rate across devices. The OxIOD dataset covers placement variance; RoNIN covers real-world walking.

## 8. ESP32 rotating-QR stations

**Role:** fixed stations in blind zones (pilot: S1 corridor, S2 VIP lounge, S3 backstage). Scanning gives an **exact, verified position** at that moment.

**Hardware:** ESP32 + 2.4–3.5" SPI TFT (ILI9341 or ST7796), mains power, Wi-Fi.

**Code scheme (TOTP-style):**
- `window = floor(unix_time / 10)`, a new code every 10 s
- `sig = truncate(HMAC-SHA256(station_key, station_id | window))`
- QR content: `station_id | window | sig`
- The station needs no contact with the server per scan. The server knows the key and checks the signature.

**Server checks:** signature valid; `window` within ±1 of now (clock skew); each `(person, station, window)` accepted once. A photographed code expires in ≤ 20 s and only proves presence near that station. This addresses the QR **spoofing / replay** risk from IoT attendance-system literature.

**Operations:** NTP time sync; key provisioned at setup and rotatable over MQTT; heartbeat every 30 s; the panel flags a station with no heartbeat for 90 s.

**Not chosen (possible future work):** BLE/Wi-Fi beacons from the same ESP32s, giving RSSI proximity as a passive, second correction source without a scan.

## 9. Fusion: EKF + HMM

### 9.1 Why both
- **Pure dead reckoning drifts:** small heading errors (gyro bias) and step-length errors accumulate without bound.
- **The EKF** fuses step events with every absolute fix (camera, QR). It also *learns* the gyro bias and step-length scale from those fixes, so drift slows down after each correction.
- **The HMM** works on discrete **zones**. It knows the venue's adjacency (doors), so it never lets a person "pass through a wall". When a camera misses a detection, it simply has no observation and keeps the current state. Zone-level accuracy is also easier to measure and defend than metre-level error.

### 9.2 EKF (one per person)
State: `s = [x, y, θ, b_g, k]` (position, heading, gyro bias, step-length scale).

| Event | Model |
|---|---|
| **Predict** on each step | `x += k·L·cos θ`, `y += k·L·sin θ`, `θ += (ω − b_g)·Δt`; `b_g` and `k` follow slow random walks (process noise Q) |
| **Update**: camera sighting | `z = (x, y)` from homography; `R ≈ (0.3 m)²`, larger far from the camera |
| **Update**: QR station scan | `z = station (x, y)`; `R ≈ (0.5 m)²` (near-hard reset) |
| **Heading from displacement** | two camera fixes some metres apart give a heading observation, which corrects θ and therefore b_g |

Gyro and step parameters become **observable** only through absolute fixes, so frequent camera re-entry matters. In the proposal's words, camera re-entry resets are "load-bearing for accuracy, not a nice-to-have".

### 9.3 HMM (one per person)
- **Hidden state:** current zone (Z1…Z7 in the pilot). Zones are best cut at **camera-coverage boundaries**, so a "zone" is often the gap between cameras.
- **Transitions:** only stay or move to an **adjacent zone through a door** (graph from `venue.json`). Probability of leaving rises when the EKF track is near a door.
- **Emissions:** likelihood that the EKF position (with its covariance) lies in each zone.
- **Hard resets:** a camera sighting or QR scan clamps the state to the observed zone (ground truth, not just another observation). This bounds drift.
- **Missed detections:** no observation, and the forward pass carries the state.
- **Inference:** forward filtering online (live panel); Viterbi offline (replay, evaluation).
- **Output:** HMM zone + EKF position **projected into that zone** when they disagree (map-constrained position). Confidence = HMM posterior × `exp(−time since fix / τ)` (the prototype uses τ = 90 s).

### 9.4 Alternatives
- **Particle filter on the floor map:** walls kill particles, giving continuous, map-constrained position directly. More accurate in complex layouts, but heavier per person. A candidate upgrade.
- **Learned models:** LSTM or a small transformer over the zone graph for long gaps (benchmark against the HMM); deep PDR as in RoNIN.

## 10. Rules and alerts

| Alert | Trigger | Severity | Notes |
|---|---|---|---|
| **Trespass** | person's zone not in the zone's allowed roles | High | Says whether the evidence is camera, QR or "IMU estimate, N% confidence" |
| **Over capacity** | occupancy ≥ 100% of zone capacity | High | |
| **Near capacity** | occupancy ≥ 85% | Medium | |
| **Low confidence** | > 60 s without a camera or QR fix | Low | Suggests the nearest station to scan (recalibration prompt) |
| **Station offline** | no heartbeat for 90 s | Medium | |

Role-based access means the same zone can be fine for staff and trespass for an attendee. In the pilot, the VIP Lounge is VIP + staff + security, Backstage is staff + security, and the Control Room is security only.

Possible additions: counter-flow or sudden-surge detection (crush risk), dwell-time anomalies, lost-child or lost-person search by ID.

## 11. Operations panel

**Live mode**
- KPI row: people inside, % fixed by camera or QR, number in blind spots (IMU), median confidence, trespass alerts, open alerts.
- **Minimap:** walls and doors, CCTV floor texture in each camera's coverage, hatched restricted zones (coral = single-role, amber = multi-role), QR station markers, gate lane.
  - Solid dot = camera-confirmed, colour by role.
  - Hollow ring + faint circle = phone-IMU estimate with its uncertainty radius.
  - Dot with outer ring = just reset by a QR scan.
  - Coral halo = trespass.
  - Click a dot → inspector (role, HMM zone, source, time since fix, confidence, ± uncertainty, access) + recent trail.
- Camera tiles with boxes and IDs, drawn through each camera's homography.
- Alert list with *Locate* and *Acknowledge*.
- Zone occupancy bars against capacity.

**Setup mode**
- Zones: capacity and allowed roles per zone. Changes apply to the live view at once.
- Camera calibration: point pairs, homography matrix, reprojection error.
- QR stations: live rotating code, 10 s countdown, health.

## 12. Venue model (pilot)

Defined in `venue.json` (metres, 40 × 25 m hall), shared by the simulator and the panel.

| Zone | Name | Area (x0,y0 → x1,y1) | Allowed roles | Capacity | Camera coverage |
|---|---|---|---|---|---|
| Z1 | Entrance Lobby | 0,0 → 10,10 | all | 60 | C1 (mostly), C0 gate lane |
| Z2 | Main Hall | 10,0 → 30,18 | all | 300 | C2 + C3 (overlap x 19–21), y > 17 blind strip |
| Z3 | West Corridor | 0,10 → 10,25 | all | 40 | **blind**; station S1 |
| Z4 | Food Court | 30,0 → 40,12 | all | 90 | C4 (y < 11) |
| Z5 | VIP Lounge | 30,12 → 40,25 | VIP, staff, security | 30 | **blind**; station S2 |
| Z6 | Backstage | 10,18 → 22,25 | staff, security | 25 | partial (C5 near door); station S3 |
| Z7 | Control Room | 22,18 → 30,25 | security | 8 | **blind** |

Doors (adjacency): Z1–Z2, Z1–Z3, Z2–Z4, Z4–Z5, Z2–Z5, Z2–Z6, Z3–Z6, Z6–Z7.
Gate lane: x 4–6, y 0–3, camera C0.
Roles in the simulation: ~80% attendee, 8% VIP, 9% staff, 3% security.

## 13. Data contracts

JSON messages over Redis / WebSocket:

```json
{"type":"sighting","cam":"C2","t":1765281000.12,"track":"C2-118","floor":[14.2,6.8],"person":"P-1047","score":0.91}
{"type":"steps","session":"…","t":1765281000.40,"steps":[{"t":1765281000.10,"len":0.71,"heading":1.57}]}
{"type":"qr_scan","person":"P-1047","station":"S1","window":176528100,"sig":"9f2c…","t":1765281003.0}
{"type":"position","person":"P-1047","t":1765281003.0,"xy":[5.0,18.0],"zone":"Z3","src":"qr","conf":1.0,"sigma":0.5}
{"type":"alert","kind":"trespass","person":"P-1047","zone":"Z6","sev":3,"t":1765281010.0}
```

Simulator replay format (read by the panel):
`[{"t":0,"people":[{"id","role","gt":[x,y],"est":[x,y],"zone_est","src":"camera|imu|qr"}]}]`

All times are Unix seconds from one synchronized clock (NTP on server, stations and phones). Clock sync across cameras, phones and server is a known challenge.

## 14. What has been built

| File | What it is | State |
|---|---|---|
| `venue.json` | Pilot venue: zones, doors, gate, cameras, stations, roles | Done |
| `dashboard/prototype/index.html` | Interactive panel prototype (Live + Setup), with an in-browser crowd simulation of 150 people, surge and intruder buttons, ground-truth toggle, replay loader. Also published as a private page "Crowd Ops Panel" | Done. Headless smoke test passed: 150 people, median estimate error 0.15 m, p90 0.46 m in the browser sim |
| `sim/` | Python fusion simulator: venue, ground-truth walkers, synthetic IMU / camera / QR sensors, EKF + HMM, metrics, replay export | Done. Outputs `sim/out/replay.json` (load it in the panel) and trajectory plots |
| `document/2026-12-09 - Design Decisions - Crowd Tracking System v2.md` | Decision document for the team | Done |
| This file | Knowledge base | Done |

The browser prototype's fusion is a simplified stand-in (heading-bias drift + zone clamping), not the real EKF. The Python simulator is where the actual EKF + HMM is developed and measured.

### 14.1 Simulator results (seed 1, 40 people, 10 min)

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

## 15. Models, papers and datasets

**Models and techniques**

| Task | Model / technique | Reference |
|---|---|---|
| Detection in dense crowds | YOLOv8 / YOLO11 fine-tuned on crowd data | Shao et al., CrowdHuman, 2018 (arXiv 1805.00123) |
| Single-camera tracking | ByteTrack | Zhang et al., 2021 (arXiv 2110.06864) |
| Tracking + Re-ID + camera-motion compensation | BoT-SORT | Aharon et al., 2022 (arXiv 2206.14651) |
| Re-ID backbone | OSNet | Zhou et al., 2019 (arXiv 1905.00953) |
| Multi-camera tracking pipeline | detection → tracklets → Re-ID → association | Ristani & Tomasi, CVPR 2018 (arXiv 1803.10859) |
| Re-ID survey | none | Zheng, Yang & Hauptmann, 2016 (arXiv 1610.02984) |
| Geometry-aware multi-camera association (future comparison) | Transformer dense correspondence | Kathein, Hernandez & Medeiros, 2024 (arXiv 2408.09295) |
| Crowd density (optional) | CSRNet | Li, Zhang & Chen, 2018 (arXiv 1802.10062) |
| Phone PDR | Pitch/roll + gyro heading, Kalman-filtered | Poulose et al., IEEE Access, 2019 |
| PDR + correction fusion (analog for camera-as-correction) | Deep PDR + Kalman | Antsfeld et al., 2020 (arXiv 2011.10799) |
| Real-world phone IMU | RoNIN | Yan, Herath & Furukawa, 2019 (arXiv 1905.12853) |
| Applied analog on real CCTV | YOLOv8 + DeepSORT group detection | Lee et al., IEEE Access, 2024 |

**Datasets**

| Purpose | Dataset | Size / notes |
|---|---|---|
| Detection, occlusion | CrowdHuman | 15K train / 4.4K val / 5K test images, ~22.6 people per image, head + visible + full boxes |
| Re-ID | Market-1501 | 1,501 identities, 32,668 images, 6 cameras |
| Multi-camera + Re-ID | DukeMTMC-reID | 1,812 identities, 36,411 images, 8 cameras |
| Cross-domain Re-ID | MSMT17 | 4,101 identities, 126K+ images, 15 cameras, varied light and weather |
| Dense-crowd tracking | MOT20 | crowded, low-visibility scenes |
| Density / counting | ShanghaiTech, UCF-CC-50, WorldExpo'10 | density-map benchmarks |
| Phone IMU / PDR | RoNIN | 42.7 h, 100 subjects, 3 Android device types |
| Phone placement variance | OxIOD | 14.7 h, 5 subjects, 4 placements (hand, bag, pocket, trolley), Vicon ground truth |

Also useful: the **AI City Challenge** multi-camera people tracking track (datasets and papers).

## 16. Related work and prior art

From the earlier research note (`search.md`). Its claims and links were not re-verified here.
- **"God's Eye View" (Bilawal Sidhu, open source):** a browser 3D globe combining public live data, including public CCTV feeds projected into 3D cities with a viewshed mode showing each camera's coverage and blind areas. Uses only public government/agency feeds. Good inspiration for the minimap and coverage visualisation. *Note: one link in the note points to an unrelated repository; check the source before citing.*
- **Palantir:** a data-integration platform, not a camera-to-map tool and not open source. Not relevant as a technical model.
- **Standard multi-camera tracking recipe:** detect + track per camera (YOLO + DeepSORT) → calibrate with homography to a top-down map (or semi-automatic Perspective-n-Point) → ground-plane assumption → cross-camera Re-ID.
- **SoFIT:** localizes cameras automatically, builds the floor map from people's movement, then tracks occupants. Relevant if manual calibration becomes a burden.
- The note also cautions that following specific individuals in public is a privacy and legal issue. Occupancy, flow and anonymized maps are the safer uses (see §20).

## 17. Development plan

**SRS phase:** 17–30 Nov 2026 (interviews, use cases, requirements, privacy requirements, architecture, risk register, sign-off, buffer).

**Gated sprints** (a failed gate shifts all later sprints):

| Sprint | Dates | Scope (updated 9 Dec) | Gate |
|---|---|---|---|
| 0 | 1–7 Dec 2026 | Environment, repo, CI, edge server | Pipeline runs end-to-end on sample video |
| 1 | 8–21 Dec | YOLO + BoT-SORT; **add homography for C1/C2** | Stable track IDs on pilot footage |
| 2 | 22 Dec – 4 Jan 2027 | OSNet Re-ID + **gate-lane QR binding** | Correct Re-ID across 2 cameras |
| 3 | 5–18 Jan | **Flutter app** (Android foreground service first) + **ESP32 station firmware** | Step/heading data reaches server reliably; station scans verify |
| 4 | 19 Jan – 1 Feb | EKF + HMM fusion with camera/QR resets (**tuned on the simulator during Sprints 1–3**) | Zone accuracy meets target on a pilot walk test |
| 5 | 2–15 Feb | React panel (layout and data contract fixed by the prototype) | Staff see live positions + alerts |
| 6 | 16 Feb – 1 Mar | Integration, load tests, hardening | Full pilot at a small real event (1 Mar 2027) |

Today (9 Dec) is day 2 of Sprint 1.

## 18. Evaluation

| Part | Metric |
|---|---|
| Detection | AP on CrowdHuman val + our footage |
| Single-camera tracking | MOTA, IDF1, HOTA, ID switches |
| Cross-camera Re-ID | Rank-1, mAP; closed-set accuracy on enrolled people |
| Gate binding | % scans bound to the correct track |
| Floor projection | homography reprojection error (m) |
| Blind-spot fusion | **% of time the predicted zone is correct** (main metric); position error (mean / median / p90, m); time until error > 3 m without resets; ablation without camera resets |
| Alerts | trespass precision / recall; time to alert |
| System | end-to-end latency (camera frame → panel), streams per GPU |

## 19. Risks and limitations

- **QR ↔ box binding** fails if more than one person is in the lane; the single-file lane mitigates this.
- **Re-ID degrades** under occlusion, lighting, pose and viewpoint changes. This is an open problem in the field, so fine-tune on our cameras.
- **Domain gap** between public benchmarks and our cameras.
- **Camera hand-off errors** across non-overlapping views; blind-spot fusion must carry the load.
- **IMU drift** without corrections; camera and station resets are essential.
- **Zone-level, not metre-level**, accuracy in blind spots; this is a deliberate trade for robustness.
- **Phone dependence:** app must be running; iOS background limits; battery use; different phones behave differently.
- **Compute:** many streams × detection + tracking + Re-ID on one GPU is not yet stress-tested.
- **Clock sync** across cameras, phones, stations and server.
- **QR replay**, mitigated by rotating signed codes.
- **Privacy and legal exposure** increases with everyone identified (§20).

## 20. Privacy, consent and security

- **Consent at entry** with a plain-language notice: what is collected, why, how long.
- A **no-tracking entry option** for people who decline; check legal requirements before the pilot.
- **No face recognition.** Appearance embeddings are full-body and event-scoped only.
- **Retention:** embeddings, tracks and IMU data deleted at event end + N days (N to be agreed). Aggregated counts may be kept.
- **Tokens:** short-lived, signed, scoped to one event.
- **Panel access by role;** operators cannot export raw tracks.
- **Legal review** against the data-protection law that applies at the venue before any real-event pilot.
- **Security audit** of the QR → session-token flow against replay and spoofing (future work in the proposal).

## 21. Open decisions

| Item | Options | Needed by |
|---|---|---|
| Decline-to-track entry path | separate lane / anonymous dot only | Before pilot |
| Data retention N | 0 / 7 / 30 days | Before pilot |
| iOS background coverage | accept gaps / require app in foreground in blind zones | Sprint 3 |
| Zone granularity | camera-boundary zones (current) / finer cells in the main hall | Sprint 4 |
| Team size vs. 7-sprint plan | from proposal, still open | Now |
| BLE beacons on the ESP32s | add as a second correction source later? | After pilot |

## 22. Glossary

| Term | Meaning |
|---|---|
| **Bird's-eye view (BEV)** | camera image warped to look straight down onto the floor |
| **BoT-SORT / ByteTrack** | tracking-by-detection algorithms that link boxes across frames |
| **Closed-set Re-ID** | matching only against a known list of enrolled people |
| **EKF** | Extended Kalman Filter: estimates a state (position, heading…) from noisy motion and measurements, for non-linear models |
| **Foot point** | bottom-centre of a person's bounding box, assumed on the floor |
| **Ground-plane assumption** | people stand on one flat floor, so a homography maps image to floor |
| **HMM** | Hidden Markov Model: a hidden discrete state (zone) evolves by transition probabilities and produces observations |
| **Homography (H)** | 3×3 matrix mapping points on one plane (image floor) to another (map) |
| **IMU** | inertial measurement unit: accelerometer + gyroscope (+ magnetometer) |
| **MCMT** | multi-camera multi-target tracking |
| **OSNet** | lightweight network producing appearance embeddings for Re-ID |
| **PDR** | pedestrian dead reckoning: position from counted steps and heading |
| **Re-ID** | re-identification: recognising the same person in another view or time |
| **Reprojection error** | distance between where a calibrated point should land and where H puts it |
| **TOTP-style code** | code derived from a secret key and the current time window; changes every N seconds |
| **Viterbi** | algorithm for the most likely sequence of hidden states in an HMM |
| **Zone** | a discrete area of the venue (room or region between cameras) used by the HMM and access rules |
