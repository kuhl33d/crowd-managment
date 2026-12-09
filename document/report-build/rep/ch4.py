from lib import *
FIG = '/workspaces/crowd-managment/document/report-build/fig'
C = []
A = C.append
def fig(name, cap, width=8788):
    A(IMG(FIG + '/' + name, name, width)); A(CAP('F', cap[0], cap[1]))

A(H(2, '4.1  Introduction'))
A(P('Chapter 3 specified what the Crowd-Aware Tracking System must do. This chapter explains how it is built to do it. The system is designed as a set of **event-driven services** that run side by side on one GPU laptop at the venue and exchange messages through Redis publish/subscribe and an MQTT broker. Section 4.2 justifies this style and records the key architectural decisions. Sections 4.3 to 4.5 present the high-level architecture, the components and their interfaces, and the deployment on physical devices. Section 4.6 gives the detailed design: class, sequence and state models and the design patterns used. Section 4.7 describes the data architecture and database, Section 4.8 the API, and Section 4.9 the architecture of the AI components. Sections 4.10 and 4.11 cover security and the user interface, and Section 4.12 maps every non-functional requirement to the architectural tactic that satisfies it.'))

A(H(2, '4.2  Architectural Style and Design Rationale'))
A(P('Three forces shape the architecture. First, the work is naturally divided into stages with very different resource needs: video analysis is GPU-bound and runs continuously, sensor fusion is light but must react within milliseconds, and the API must stay responsive to hundreds of phones and a few operators. Second, the system must keep working when one part fails; for example, if a camera stream stalls, phone-based tracking and alerts must continue. Third, the five-person team develops these parts in parallel, in different languages and frameworks.'))
A(P('An **event-driven service architecture** fits these forces. Each stage is a separate process in its own Docker container; producers publish events such as sightings, step packets, positions and alerts to Redis channels, and consumers subscribe to the channels they need. Services do not call each other directly on the real-time path, so a slow or restarting service does not block the others. Because all services run on one machine, the network cost of the message bus is negligible, and the deployment stays as simple as a single Docker Compose file. Table 4.1 compares the candidate styles, and Table 4.2 records the main decisions.'))
A(CAP('T', 'Table 4.1', 'Evaluation of candidate architectural styles'))
A(TABLE([2000, 2600, 2600, 1588], ['Candidate Style', 'Advantages', 'Disadvantages', 'Decision'], [
    ['Modular monolith (one Python application)', 'Simplest to build and deploy; no messaging layer', 'A crash or GPU stall stops everything; vision load blocks the API; one language for all parts', 'Rejected'],
    ['Event-driven services on one host (Docker Compose + Redis/MQTT)', 'Independent restart and development; non-blocking real-time path; low latency on one machine; matches team split', 'More moving parts; message contracts must be versioned', '**Selected**'],
    ['Distributed microservices over several machines', 'Scales to many cameras; hardware isolation', 'Network and orchestration overhead far beyond a 2–6 camera pilot; more hardware', 'Rejected (future work)'],
    ['Cloud-hosted processing', 'Elastic GPU capacity; managed services', 'Video and personal data leave the venue; latency and bandwidth for multiple streams; recurring cost', 'Rejected'],
], ['left', 'left', 'left', 'center']))
A(SPACER)
A(CAP('T', 'Table 4.2', 'Key architectural decisions'))
A(TABLE([800, 2300, 1700, 2600, 1388], ['ID', 'Decision', 'Alternatives Considered', 'Rationale', 'Related Req.'], [
    ['AD-01', 'Event-driven services communicating through Redis publish/subscribe', 'Monolith; direct REST calls between services', 'Decoupling, independent restarts, sub-millisecond local messaging', 'NFR-01, NFR-09, NFR-12'],
    ['AD-02', 'All processing on one on-site GPU laptop', 'Cloud GPU; desktop server', 'Privacy (no video leaves the venue); low latency; portable for temporary events', 'NFR-08, constraint 3.2.5'],
    ['AD-03', 'PostgreSQL for persistent data, Redis for live state', 'MongoDB; keeping live state in PostgreSQL', 'Relational configuration with integrity; in-memory speed for 2 Hz state updates', 'FR-27, FR-31, NFR-01'],
    ['AD-04', 'WebSocket for the phone step stream and for pushing live data to the panel', 'HTTP polling; MQTT for phones', 'Bidirectional, low overhead, supported natively by browsers and Flutter', 'FR-11, FR-22, NFR-01'],
    ['AD-05', 'MQTT for checkpoint stations', 'HTTP from the ESP32', 'Lightweight client; "last will" message detects offline stations', 'FR-14, FR-21'],
    ['AD-06', 'Time-based HMAC codes verified on the server', 'Static QR codes; per-scan online challenge', 'Replay protection without the station being online at scan time [@totp]', 'FR-12, FR-13, NFR-07'],
    ['AD-07', 'Closed-set Re-ID restricted by walking time and zone adjacency', 'Open-set clustering of tracklets', 'Higher accuracy and lower compute because every person is enrolled', 'FR-09'],
    ['AD-08', 'Per-person EKF followed by a zone HMM', 'Particle filter on the floor map; HMM only', 'Accurate and cheap; validated on the project simulator', 'FR-15, FR-16, NFR-05'],
    ['AD-09', 'Step detection on the phone; only steps are sent', 'Streaming raw 100 Hz IMU data', 'About 100× less data, lower battery use, less personal data', 'FR-10, FR-11, NFR-11'],
    ['AD-10', 'TensorRT FP16 engines for the detector and Re-ID model', 'PyTorch eager inference', 'Higher frame rate and lower VRAM use on a laptop GPU', 'NFR-03'],
    ['AD-11', 'Docker Compose deployment with restart policies', 'Bare-metal install; Kubernetes', 'Reproducible single-host setup; automatic recovery', 'NFR-09, NFR-12'],
], ['center', 'left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.3  High-Level System Architecture'))
A(P('Figure 4.1 shows the system at container level. The clients are the attendee\'s phone, the operator\'s browser, the checkpoint stations and the IP cameras. Everything else runs in Docker containers on the GPU laptop. **Nginx** terminates TLS, serves the panel\'s static files and routes /api and /ws requests to the **API service**. The **MQTT broker** connects the stations. **Vision workers** read the camera streams and publish sightings to **Redis**; the **fusion service** subscribes to sightings, step events and station fixes, maintains every person\'s state, evaluates the rules and publishes positions and alerts back to Redis, from where the API pushes them to the panel. **PostgreSQL** stores the configuration, identities and logs. Table 4.3 lists the layers and their responsibilities.'))
fig('fig4_1.png', ('Figure 4.1', 'High-level system architecture'))
A(CAP('T', 'Table 4.3', 'Architectural layers and their responsibilities'))
A(TABLE([1500, 2700, 2500, 2088], ['Layer / Tier', 'Main Components', 'Responsibility', 'Technology'], [
    ['Presentation', 'Operations panel, mobile app, station LCD firmware', 'User interaction, display of live data, consent, QR scanning and display', 'React + Canvas; Flutter; ESP-IDF'],
    ['API / Application', 'Nginx, API service (REST + WebSocket), auth middleware, MQTT bridge', 'Expose endpoints, authenticate, route and push messages', 'Nginx; FastAPI + Uvicorn; Mosquitto'],
    ['Business logic', 'Enrollment, checkpoint verifier, fusion engine, rules and alert engine', 'Identity binding, scan verification, position and zone estimation, alerts', 'Python, NumPy'],
    ['AI / ML services', 'Vision workers: detector, tracker, Re-ID embedder, floor projector', 'Detect, track and embed people; convert to floor coordinates', 'Ultralytics YOLO, BoT-SORT, torchreid OSNet, TensorRT, OpenCV'],
    ['Data access', 'Repositories, Redis client', 'Read and write persistent and live data', 'SQLAlchemy, redis-py'],
    ['Data storage', 'Relational database, in-memory store, model files', 'Configuration, identities, logs; live state; model weights', 'PostgreSQL 15+, Redis 7, local disk'],
    ['External', 'IP cameras, ticketing export, time server', 'Video, ticket identities and roles, clock synchronization', 'RTSP; CSV/JSON import; NTP'],
], ['left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.4  Component Design'))
A(P('Figure 4.2 breaks the services into components with their provided interfaces (lollipops) and required interfaces (dashed arrows). Every interface between services is a message contract on a Redis channel or an HTTP/WebSocket endpoint, documented in Section 4.8. Table 4.4 lists the components.'))
fig('fig4_2.png', ('Figure 4.2', 'Component diagram'))
A(CAP('T', 'Table 4.4', 'System components'))
A(TABLE([1800, 2900, 2700, 1388], ['Component', 'Responsibility', 'Provided / Required Interfaces', 'Related FRs'], [
    ['Enrollment Service', 'Start sessions, record consent, bind gate-lane track to identity, build gallery', 'Provides: ISession / Requires: ISightings, IRepository', 'FR-01 – FR-05'],
    ['Motion Gateway', 'Receive step packets over WebSocket, validate token, publish step events', 'Provides: IMotionStream / Requires: IMotionEvents', 'FR-11'],
    ['Checkpoint Verifier', 'Verify scanned codes; receive heartbeats; rotate keys', 'Provides: IScan, IStation / Requires: IScanEvents, IRepository', 'FR-12 – FR-14, FR-29'],
    ['Vision Pipeline', 'Decode streams, detect, track, embed, project to floor', 'Provides: ISightings / Requires: camera RTSP, model files', 'FR-06 – FR-09'],
    ['Fusion Engine', 'Associate sightings to people; run EKF and zone HMM; compute confidence', 'Provides: IMotionEvents, IScanEvents, IPersonState / Requires: ISightings', 'FR-09, FR-15 – FR-17'],
    ['Rules & Alerts', 'Check access, capacity, confidence and station health; raise and resolve alerts', 'Provides: IAlerts / Requires: IPersonState, IRepository', 'FR-18 – FR-21'],
    ['Panel API & Live Push', 'Serve configuration, snapshots and reports; push live updates; accept acknowledgements', 'Provides: ILive, IConfig / Requires: IAlerts, IRepository', 'FR-22 – FR-30, FR-32'],
    ['Persistence', 'Repositories for all tables; retention job', 'Provides: IRepository', 'FR-31'],
    ['Mobile App', 'Consent, session, step detection, streaming, station scanning', 'Requires: ISession, IMotionStream, IScan', 'FR-01, FR-02, FR-10, FR-11, FR-33'],
    ['Station Firmware', 'Display rotating signed code; send heartbeats', 'Requires: IStation', 'FR-12, FR-14'],
    ['Operations Panel', 'Live map, camera views, alerts, setup screens', 'Requires: ILive, IConfig', 'FR-22 – FR-30'],
], ['left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.5  Deployment Architecture'))
A(P('The pilot runs on a single **gaming laptop with an NVIDIA RTX laptop GPU** with at least 8 GB of video memory (Figure 4.3). A laptop was chosen because it is portable for temporary events, has a built-in battery that rides through short power interruptions, and is the hardware available to the team. Its two limitations are addressed in the design: laptop GPUs throttle when hot, so the laptop runs on AC power in its performance mode on a cooling stand and the vision workers monitor GPU temperature and lower their frame rate before throttling; and the video memory is shared by all models, so the detector and Re-ID network run as FP16 TensorRT engines, which together need well under the available 8 GB. Cameras connect through a PoE switch on a separate camera VLAN; phones, stations and operator devices connect through a Wi-Fi access point on the venue network. Table 4.5 lists the nodes.'))
fig('fig4_3.png', ('Figure 4.3', 'Deployment diagram'))
A(CAP('T', 'Table 4.5', 'Deployment nodes'))
A(TABLE([1700, 2700, 2300, 2088], ['Node', 'Specification', 'Software / Runtime', 'Hosted Components'], [
    ['GPU laptop (edge server)', 'NVIDIA RTX laptop GPU ≥ 8 GB VRAM, 8-core CPU, 32 GB RAM, 1 TB NVMe, Gigabit Ethernet; AC power, cooling stand', 'Ubuntu 22.04, NVIDIA driver + CUDA, Docker + NVIDIA Container Toolkit', 'nginx, api, fusion, vision-worker, mosquitto, redis, postgres, retention-job containers'],
    ['IP cameras (×2–6)', '720p/1080p, H.264, PoE, fixed mount', 'Camera firmware (RTSP server)', 'Video source'],
    ['PoE switch', 'Gigabit, ≥ 8 PoE ports', 'VLAN configuration', 'Camera network'],
    ['Wi-Fi access point', 'Wi-Fi 5/6, WPA2/WPA3', '–', 'Venue network for phones, stations, operators'],
    ['Checkpoint stations (×3)', 'ESP32, 2.4–3.5" SPI TFT, mains power', 'ESP-IDF firmware, mbedTLS', 'Code generator, MQTT client'],
    ['Attendee smartphones', 'Android 9+ / iOS 15+, accelerometer, gyroscope, camera', 'Flutter app', 'Sensing, streaming, scanner'],
    ['Operator devices', 'Laptop or tablet, current browser', 'Chrome / Edge / Firefox', 'Operations panel (single-page app)'],
], ['left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.6  Detailed Design'))
A(H(3, '4.6.1  Class Diagram'))
A(P('Figure 4.4 shows the main domain classes. An **Event** owns its zones, cameras and enrolled people. A **Person** has one or more app **Sessions**, a gallery of 5–10 appearance **Embeddings**, and exactly one **PersonState**, the extended Kalman filter whose state vector holds position, heading, gyroscope bias and step-length scale together with its covariance matrix [@kalman]. Each PersonState owns a **ZoneHMM** that keeps a probability for every zone and can be clamped to a zone when a camera or station gives a certain fix [@rabiner]. **Tracks** produced by a camera are matched to at most one person. **Alerts** are raised for a person or a zone and acknowledged by a panel **User**.'))
fig('fig4_4.png', ('Figure 4.4', 'Class diagram'))
A(H(3, '4.6.2  Sequence Diagrams'))
A(P('Figure 4.5 shows enrollment at the entrance gate (UC-02). The fusion service asks the gate-lane vision worker for the tracks inside the lane at the moment of the scan; only if exactly one person is in the lane is the identity bound and the gallery stored. Figure 4.6 shows the main real-time scenario: a person walks into a restricted zone that no camera covers. Their phone\'s step packets reach the fusion service through the API and Redis, the EKF and HMM move the estimate into Backstage, and the rules engine raises a trespass alert that is pushed to the panel. If the person then scans a checkpoint station, the alert\'s evidence is upgraded from a phone estimate to a verified station fix.'))
fig('fig4_5.png', ('Figure 4.5', 'Sequence diagram – Enrollment at the entrance gate'))
fig('fig4_6.png', ('Figure 4.6', 'Sequence diagram – Blind-spot tracking and trespass alert'))
A(H(3, '4.6.3  State Diagram'))
A(P('Figure 4.7 shows the tracking state of a person. After enrollment a person is *Visible* while cameras see them. When no camera has matched them for 1.5 seconds they become *Blind* and are tracked from phone data; after 60 seconds without a fix they become *Low confidence*, which raises a recalibration prompt. A camera re-match or a station scan returns them to *Visible* from either state. The session ends when the attendee ends it or the event closes.'))
fig('fig4_7.png', ('Figure 4.7', 'State diagram of a tracked person'))
A(H(3, '4.6.4  Design Patterns'))
A(CAP('T', 'Table 4.6', 'Design patterns used'))
A(TABLE([2100, 3000, 3688], ['Pattern', 'Where Used', 'Purpose / Benefit'], [
    ['Publish–subscribe', 'Redis channels between vision, API and fusion; MQTT for stations', 'Decouples producers from consumers; services restart independently'],
    ['Pipes and filters', 'Vision worker stages: decode → detect → track → embed → project', 'Each stage is replaceable and can be timed separately'],
    ['Repository', 'Persistence component', 'Isolates business logic from SQL and the database engine'],
    ['Strategy', 'Inference backend (TensorRT or PyTorch); state estimator (EKF, or a particle filter later)', 'Swap algorithms without changing callers; easy comparison experiments'],
    ['State', 'Person tracking state (Figure 4.7)', 'Explicit transitions and rules per state'],
    ['Observer', 'Panel WebSocket subscriptions to live updates', 'Panels receive changes without polling'],
    ['Dependency injection', 'FastAPI dependencies for database sessions, auth and configuration', 'Testability and loose coupling'],
    ['Adapter', 'Ticketing import (CSV or JSON)', 'Supports different ticketing systems without changing the core'],
], ['left', 'left', 'left']))
A(SPACER)

A(H(2, '4.7  Data Architecture and Database Design'))
A(P('Figure 4.8 shows the level-1 data flow diagram. Eight processes transform the data from attendees, cameras, stations and the ticketing system; four data stores hold identities and sessions (D1), the venue model (D2), the live state (D3) and the event log (D4). Live state lives only in Redis and is rebuilt from new observations after a restart; everything that must outlast a restart or be audited is written to PostgreSQL.'))
fig('fig4_8.png', ('Figure 4.8', 'Data flow diagram (Level 1)'))
A(P('Figure 4.9 shows the entity relationship diagram in crow\'s-foot notation, and Figure 4.10 the physical schema with data types and keys. The schema is in third normal form: every non-key attribute depends only on its table\'s key, roles allowed in a zone are stored in the separate ZONE_ROLE table instead of a list column, and doors reference the two zones they connect. Indexes are created on every foreign key and on (person_id, t) in POSITION_LOG and (event_id, raised_at) in ALERT, which serve the most frequent queries. Appearance embeddings are stored as 512 32-bit floats in a BYTEA column and loaded into the fusion service\'s memory at start-up; with at most 500 people and 10 embeddings each, the whole gallery needs about 10 MB, so no vector database is needed. Video frames are never stored. Station keys are stored encrypted with a server master key.'))
fig('fig4_9.png', ('Figure 4.9', 'Entity relationship diagram (ERD)'))
fig('fig4_10.png', ('Figure 4.10', 'Relational database schema'))
A(P('Tables 4.7 to 4.10 give the data dictionary for the four main tables. The remaining tables follow Figure 4.10.'))
DD = [
    ('Table 4.7', 'Data dictionary – person', [
        ['id', 'UUID', '–', 'PK', 'Unique identifier of the enrolled person'],
        ['event_id', 'UUID', '–', 'FK → event(id), NOT NULL', 'Event the person attends'],
        ['ticket_id', 'VARCHAR', '40', 'UNIQUE, NOT NULL', 'Ticket identifier from the ticketing system'],
        ['role', 'ENUM', '–', 'NOT NULL', 'ATTENDEE, VIP, STAFF or SECURITY'],
        ['consent_at', 'TIMESTAMPTZ', '–', 'NOT NULL', 'When the attendee accepted the consent notice'],
        ['enrolled_at', 'TIMESTAMPTZ', '–', 'NULL', 'When gate-lane binding succeeded'],
    ]),
    ('Table 4.8', 'Data dictionary – zone', [
        ['id', 'VARCHAR', '8', 'PK', 'Zone code, e.g. Z6'],
        ['event_id', 'UUID', '–', 'FK → event(id), NOT NULL', 'Event the zone belongs to'],
        ['name', 'VARCHAR', '60', 'NOT NULL', 'Display name, e.g. Backstage'],
        ['polygon', 'JSONB', '–', 'NOT NULL', 'Zone outline in floor metres'],
        ['capacity', 'INT', '–', 'NOT NULL, > 0', 'Maximum number of people'],
    ]),
    ('Table 4.9', 'Data dictionary – position_log', [
        ['id', 'BIGSERIAL', '–', 'PK', 'Row identifier'],
        ['person_id', 'UUID', '–', 'FK → person(id), NOT NULL', 'Person the position belongs to'],
        ['zone_id', 'VARCHAR', '8', 'FK → zone(id)', 'Most likely zone (HMM)'],
        ['t', 'TIMESTAMPTZ', '–', 'NOT NULL, indexed with person_id', 'Time of the estimate'],
        ['x, y', 'REAL', '–', 'NOT NULL', 'Floor position in metres'],
        ['source', 'ENUM', '–', 'NOT NULL', 'CAMERA, STATION or PHONE'],
        ['confidence', 'REAL', '–', '0 – 1', 'Confidence of the zone estimate'],
    ]),
    ('Table 4.10', 'Data dictionary – alert', [
        ['id', 'BIGSERIAL', '–', 'PK', 'Alert identifier'],
        ['event_id', 'UUID', '–', 'FK → event(id), NOT NULL', 'Event the alert belongs to'],
        ['person_id', 'UUID', '–', 'FK → person(id), NULL', 'Person concerned (trespass, low confidence)'],
        ['zone_id', 'VARCHAR', '8', 'FK → zone(id), NULL', 'Zone concerned (trespass, capacity)'],
        ['kind', 'ENUM', '–', 'NOT NULL', 'TRESPASS, NEAR_CAPACITY, OVER_CAPACITY, LOW_CONFIDENCE, STATION_OFFLINE'],
        ['severity', 'SMALLINT', '–', '1 – 3', 'Low, medium or high'],
        ['evidence', 'JSONB', '–', 'NOT NULL', 'Source of the fix, camera or station, confidence'],
        ['raised_at', 'TIMESTAMPTZ', '–', 'NOT NULL, indexed', 'When the alert was raised'],
        ['ack_by', 'INT', '–', 'FK → app_user(id), NULL', 'Operator who acknowledged it'],
        ['ack_at, resolved_at', 'TIMESTAMPTZ', '–', 'NULL', 'Acknowledgement and resolution times'],
    ]),
]
for lab, cap, rows in DD:
    A(CAP('T', lab, cap))
    A(TABLE([1500, 1300, 700, 2400, 2888], ['Field Name', 'Data Type', 'Size', 'Constraint', 'Description'], rows, ['left', 'left', 'center', 'left', 'left']))
    A(SPACER)

A(H(2, '4.8  API Design'))
A(P('The API service exposes REST endpoints for request–response operations and two WebSocket endpoints for streams (Table 4.11). All bodies are JSON validated against Pydantic schemas. Panel endpoints require a JWT access token for a panel user with the role shown in the Auth column (Any user, Operator or Organizer); app endpoints require the event-scoped session token issued at session start. Stations do not call the HTTP API: they publish heartbeats on the MQTT topic stations/{id}/heartbeat and receive new keys on stations/{id}/key.'))
A(CAP('T', 'Table 4.11', 'Main API endpoints'))
A(TABLE([1050, 2000, 1700, 1450, 1338, 1250], ['Method', 'Endpoint', 'Description', 'Request', 'Response', 'Auth'], [
    ['POST', '/api/auth/login', 'Authenticate a panel user', '{username, password}', '{access_token, refresh_token, role}', 'None'],
    ['POST', '/api/sessions', 'Start an attendee session', '{ticket_code, consent, device_os}', '{session_token, person_id}', 'Ticket code'],
    ['POST', '/api/enroll', 'Bind identity at the gate lane', '{gate_code, t}', '{status: enrolled | retry}', 'Session'],
    ['WS', '/ws/motion', 'Stream step packets', '{t, steps: [{t, len, heading}]}', 'acks, server time', 'Session'],
    ['POST', '/api/scans', 'Submit a station code', '{code}', '{accepted, station, zone}', 'Session'],
    ['DELETE', '/api/sessions/me', 'End own session', '–', '204 No Content', 'Session'],
    ['GET', '/api/live/snapshot', 'Current people, occupancy and alerts', '–', '{people[], zones[], alerts[]}', 'Any user'],
    ['WS', '/ws/live', 'Live positions (2 Hz) and alerts', 'subscribe', 'position and alert messages', 'Any user'],
    ['GET', '/api/people/{id}', 'State of one person', '–', '{role, zone, source, confidence, trail}', 'Any user'],
    ['POST', '/api/alerts/{id}/ack', 'Acknowledge an alert', '{note}', 'updated alert', 'Operator'],
    ['GET / PUT', '/api/zones[/{id}]', 'List or update zones and rules', 'zone JSON', 'zone JSON', 'Organizer'],
    ['POST', '/api/cameras/{id}/calibration', 'Compute a camera homography', '{points: [[u, v, x, y], …]}', '{H, reproj_error_m}', 'Organizer'],
    ['POST', '/api/stations/{id}/rotate-key', 'Rotate a station key', '–', '{key_version}', 'Organizer'],
    ['GET', '/api/reports/occupancy', 'Anonymized occupancy over time', 'from, to, step', 'time series per zone', 'Organizer'],
], ['center', 'left', 'left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.9  AI System Architecture'))
A(P('The system contains two learned models, the person detector and the Re-ID network, and one probabilistic estimator, the EKF and HMM fusion. Figure 4.11 shows their life cycle. Offline, between events, public datasets and labelled frames from the venue cameras are used to fine-tune the detector (YOLO11 [@ultralytics]) and the Re-ID network (OSNet [@osnet]); both are evaluated on held-out venue data and stored with their metrics in a versioned model registry. The fusion parameters (process noise, measurement noise, HMM stay probability and emission spread) are tuned on the project simulator before every pilot. Online, approved models are exported to TensorRT FP16 engines and run inside the vision workers; tracking uses BoT-SORT [@botsort], and monitoring data such as frame rate, latency, GPU temperature and the distribution of Re-ID match scores feed back into the next training round. Table 4.12 details each stage.'))
fig('fig4_11.png', ('Figure 4.11', 'End-to-end AI pipeline architecture'))
A(CAP('T', 'Table 4.12', 'AI pipeline stages'))
A(TABLE([1700, 3000, 2200, 1888], ['Stage', 'Description', 'Tools / Libraries', 'Output Artifact'], [
    ['Data ingestion', 'Download CrowdHuman, Market-1501 and MSMT17; record consented footage from the venue cameras', 'Python scripts, FFmpeg', 'Raw datasets and video clips'],
    ['Labelling & cleaning', 'Draw person boxes on sampled venue frames; pair crops of the same person across cameras from gate-lane identities', 'CVAT, pandas', '≥ 1,000 labelled frames; Re-ID pairs'],
    ['Preprocessing & features', 'Resize to 640 px with mosaic and colour augmentation; Re-ID crops 256 × 128 with random erasing', 'Ultralytics, torchreid, OpenCV', 'Training and validation splits'],
    ['Training', 'Fine-tune YOLO11 (small) and OSNet; grid search of fusion parameters on the simulator', 'PyTorch, Ultralytics, torchreid, NumPy', 'Model weights; fusion parameter file'],
    ['Evaluation & validation', 'mAP on venue frames; IDF1 and HOTA on venue tracks; Rank-1 and mAP for Re-ID; zone accuracy on simulator and walk tests', 'Ultralytics val, TrackEval, torchreid', 'Evaluation report'],
    ['Model registry & versioning', 'Store each version with its metrics and data hash', 'DVC + Git', 'Versioned models'],
    ['Serving / inference', 'Export to ONNX and build TensorRT FP16 engines; run in-process in vision workers', 'ONNX, TensorRT', 'Engines per GPU'],
    ['Monitoring & retraining', 'Track FPS, latency, GPU temperature, low-confidence rate and match scores; collect hard cases', 'Prometheus metrics, logs', 'Dashboards; new labelled frames'],
], ['left', 'left', 'left', 'left']))
A(SPACER)
A(P('Figure 4.12 shows how one camera frame travels through the system, with the latency budgeted for each step on a laptop GPU with four cameras. The budget leaves a wide margin against the 2-second end-to-end target of NFR-01; most of the delay comes from batching panel updates at 2 Hz, not from the models. The measured values replace these budgets in Chapter 5. Table 4.13 gives the serving configuration.'))
fig('fig4_12.png', ('Figure 4.12', 'Inference request flow'))
A(CAP('T', 'Table 4.13', 'Model serving configuration'))
A(TABLE([2400, 6388], ['Item', 'Value'], [
    ['Model format', 'TensorRT FP16 engines built from ONNX exports; PyTorch weights kept as fallback'],
    ['Serving framework', 'In-process inference inside the vision-worker container (no separate HTTP inference service, avoiding an extra network hop)'],
    ['Hardware', 'NVIDIA RTX laptop GPU, ≥ 8 GB VRAM, shared by detector and Re-ID'],
    ['Input / output contract', 'Detector: batch of N frames 640 × 640 RGB → boxes, scores. Re-ID: batch of crops 256 × 128 → 512-d L2-normalized embeddings'],
    ['Batching & concurrency', 'One detector batch per tick across all cameras at 10 frames/s per camera; Re-ID only for new or uncertain tracks, at most once per second per track'],
    ['Target latency', '≤ 50 ms per batch of four frames; end-to-end ≤ 2 s (NFR-01)'],
    ['Thermal and memory guard', 'If GPU temperature exceeds the set limit or a tick takes longer than 100 ms, frame rate per camera is lowered step by step (10 → 7 → 5 fps)'],
    ['Model versioning & rollback', 'Engines stored per version with metrics in DVC; previous version kept and selectable in configuration'],
    ['Fallback behaviour', 'If a vision worker stops, fusion continues with phone data and station scans, and the panel shows a "camera offline" banner for the affected zones'],
]))
A(SPACER)

A(H(2, '4.10  Security Architecture'))
A(P('Because the system processes identity and location data, security and privacy are built into every layer (Table 4.14). The design follows the principle of least privilege: attendees can only act on their own session, operators can view and acknowledge but not configure, and only organizers can change zones, cameras and stations.'))
A(CAP('T', 'Table 4.14', 'Security mechanisms'))
A(TABLE([1600, 2000, 3800, 1388], ['Concern', 'Mechanism', 'Implementation Details', 'Related NFR'], [
    ['Authentication', 'JWT for panel users; signed session tokens for the app', 'Access tokens expire after 15 minutes with refresh tokens; app tokens are scoped to one event and expire at event end', 'NFR-06'],
    ['Authorization', 'Role-based access control', 'Roles: operator, organizer, technician; checked on every endpoint', 'NFR-06'],
    ['Data in transit', 'TLS 1.2+', 'Nginx terminates HTTPS and WSS; MQTT over TLS; cameras isolated on their own VLAN', 'NFR-06'],
    ['Data at rest', 'Hashing and encryption', 'Passwords hashed with bcrypt; station keys encrypted with a master key; laptop disk encrypted', 'NFR-06, NFR-08'],
    ['Replay protection', 'Time-windowed HMAC codes', '10 s windows, ±1 window accepted, unique (person, station, window) constraint [@totp]', 'NFR-07'],
    ['Input validation', 'Server-side schemas and rate limits', 'Pydantic validation, maximum message sizes, rate limits on scans and logins', 'NFR-06'],
    ['Privacy', 'Consent, minimization, retention', 'No face images or templates; no video stored; retention job deletes personal data after the configured period [@egypt]', 'NFR-08'],
    ['Secrets & logging', 'Environment secrets and audit log', 'Secrets in Docker secrets outside the repository; audit log of logins, acknowledgements and configuration changes', 'NFR-06'],
], ['left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.11  User Interface Design'))
A(P('The **operations panel** is designed for a control room: a dark green header carries the key figures, the floor map takes most of the screen, and alerts sit on the right where they are always visible. Colour encodes role (green attendee, purple VIP, blue staff, gold security) and coral is reserved for problems, but every colour is paired with a shape or text, so the panel remains readable for colour-blind operators. Phone-based estimates are drawn as rings with an uncertainty circle, so operators can see at a glance how much to trust each position. The typeface is Inter for its legibility at small sizes, and the layout is responsive down to tablet width.'))
A(P('The **mobile app** follows the platform conventions of Android and iOS, supports Arabic (right-to-left) and English, and keeps the number of screens to a minimum so attendees can enroll in under a minute. Figure 4.13 shows the navigation between screens, and Table 4.15 lists the main screens.'))
fig('fig4_13.png', ('Figure 4.13', 'Navigation map / site map'))
A(CAP('T', 'Table 4.15', 'Main screens'))
A(TABLE([1700, 2300, 2700, 1100, 988], ['Screen', 'Purpose', 'Main UI Elements', 'Users', 'Related FR'], [
    ['Login', 'Authenticate panel users', 'Username, password, error message', 'Operators, organizers', 'FR-30'],
    ['Live operations', 'Monitor the venue in real time', 'Key figures, floor minimap with CCTV texture, alert list, occupancy bars, camera tiles', 'Operators', 'FR-22 – FR-26'],
    ['Person detail', 'Inspect one person', 'Role, zone, source, confidence, uncertainty, recent trail', 'Operators', 'FR-22, FR-25'],
    ['Alert detail', 'Handle an alert', 'Evidence, time, Locate and Acknowledge buttons', 'Operators', 'FR-18 – FR-21, FR-25'],
    ['Setup – Zones & rules', 'Configure zones', 'Zone list, capacity fields, role checkboxes', 'Organizers', 'FR-27'],
    ['Setup – Calibration', 'Calibrate cameras', 'Camera frame and floor plan side by side, point pairs, reprojection error', 'Organizers', 'FR-28'],
    ['Setup – Stations', 'Manage stations', 'Station list, status, key rotation, live code preview', 'Organizers', 'FR-29'],
    ['Reports', 'Review occupancy', 'Occupancy charts per zone, export', 'Organizers', 'FR-32'],
    ['App – Consent', 'Inform and ask for consent', 'Plain-language notice, accept / decline', 'Attendees', 'FR-02'],
    ['App – Tracking status', 'Show session state', 'Enrolled status, tracking indicator, End session button', 'Attendees', 'FR-01, FR-33'],
    ['App – Station scanner', 'Scan checkpoint codes', 'Camera viewfinder, confirmation', 'Attendees', 'FR-13'],
], ['left', 'left', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.12  Mapping Quality Attributes to the Architecture'))
A(CAP('T', 'Table 4.16', 'Architectural tactics for non-functional requirements'))
A(TABLE([1000, 1600, 3900, 2288], ['NFR ID', 'Quality Attribute', 'Architectural Tactic', 'Where Applied'], [
    ['NFR-01', 'Performance', 'In-process TensorRT inference; in-memory live state; publish–subscribe instead of request chains; 2 Hz batched push', 'Vision workers, Redis, API'],
    ['NFR-02', 'Alert latency', 'Rules evaluated on every fusion update; alerts pushed immediately, outside the 2 Hz batch', 'Fusion, API'],
    ['NFR-03', 'Scalability', 'Multi-camera batching; Re-ID only on new tracks; adaptive frame rate; thermal guard', 'Vision workers'],
    ['NFR-04', 'Accuracy (cameras)', 'Calibration tool with reprojection-error check; foot-point projection', 'Setup, vision'],
    ['NFR-05', 'Accuracy (blind spots)', 'EKF with bias and step-scale states; zone HMM; stations in blind zones', 'Fusion'],
    ['NFR-06', 'Security', 'TLS everywhere, JWT, RBAC, schema validation, rate limits', 'Nginx, API'],
    ['NFR-07', 'Replay protection', 'Time-windowed HMAC codes, single use enforced by a unique constraint', 'Checkpoint verifier, database'],
    ['NFR-08', 'Privacy', 'On-site processing only; no faces or video stored; retention job', 'All services, database'],
    ['NFR-09', 'Availability', 'Docker restart policies and health checks; laptop battery as UPS; degraded mode without cameras', 'Deployment, fusion'],
    ['NFR-10', 'Usability', 'Single live screen; colour + shape encoding; evidence on every alert', 'Panel'],
    ['NFR-11', 'Battery use', 'On-device step detection; 5 Hz batched packets', 'Mobile app'],
    ['NFR-12', 'Maintainability', 'Separate services; repository and strategy patterns; simulator-based tests for fusion', 'All layers'],
    ['NFR-13', 'Portability', 'Flutter for Android and iOS; standards-based web panel', 'Clients'],
], ['center', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '4.13  Summary'))
A(P('This chapter presented an event-driven service architecture that runs entirely on one GPU laptop at the venue. Vision workers turn camera streams into floor-plan sightings; a fusion service combines them with phone steps and station scans through an extended Kalman filter and a zone hidden Markov model; a rules engine raises alerts; and an API pushes everything to a web panel and a mobile app. The chapter documented the components and their interfaces, the deployment, the class, sequence and state models, the database, the API, the AI pipeline, the security mechanisms and the user interface, and it traced every non-functional requirement to the tactic that satisfies it. Chapter 5 describes the implementation and evaluates the results against these designs.'))

REFS4 = {}
