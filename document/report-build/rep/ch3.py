from lib import *
FIG = '/workspaces/crowd-managment/document/report-build/fig'
C = []
A = C.append
IV, PR, DR, LT = 'Interview', 'Proposal', 'Design review', 'Literature'

A(H(2, '3.1  Introduction'))
A(H(3, '3.1.1  Purpose'))
A(P('This Software Requirements Specification (SRS) defines what the Crowd-Aware Tracking System must do and the qualities it must have. It follows the structure of ISO/IEC/IEEE 29148 [@ieee29148]. It is written for the project supervisors, who approve the scope; for the development team, who design and build the system from it; for the testers, who derive test cases from each requirement in Chapter 6; and for the event organizers and security staff who will use the system.'))
A(H(3, '3.1.2  Scope of the Product'))
A(P('The product is the **Crowd-Aware Tracking System**. It identifies every attendee at the entrance of an indoor venue by a QR scan, follows each identified person across the venue\'s CCTV cameras, estimates their zone in areas without camera coverage from their smartphone\'s motion sensors and from scans at checkpoint stations, and presents a live floor map, camera views, zone occupancy and alerts for trespass and over-capacity to organizers and security staff through a web panel.'))
A(P('The product will not recognize faces, will not track people who have not enrolled, will not take automatic physical actions such as locking doors, and will not keep personal data beyond the event and an agreed retention period. Its goals are faster detection of overcrowding and of unauthorized access, and a continuous picture of where people are, at low cost by reusing existing cameras and attendees\' phones.'))
A(H(3, '3.1.3  Definitions, Acronyms and Abbreviations'))
A(CAP('T', 'Table 3.1', 'Definitions and acronyms'))
A(TABLE([2400, 6388], ['Term / Acronym', 'Definition'], [
    ['SRS', 'Software Requirements Specification'],
    ['FR / NFR', 'Functional Requirement / Non-Functional Requirement'],
    ['Zone', 'A named area of the venue (room or region) with a capacity and a list of allowed roles'],
    ['Restricted zone', 'A zone that does not allow every role, e.g. Backstage (staff and security only)'],
    ['Blind spot', 'Part of the venue that no camera covers'],
    ['Role', 'Category of a person from their ticket: attendee, VIP, staff or security'],
    ['Enrollment', 'Binding a person\'s QR identity and role to their appearance at the entrance gate lane'],
    ['Gate lane', 'Single-file entrance lane watched by a dedicated camera, where enrollment happens'],
    ['Checkpoint station', 'ESP32 device with an LCD that shows a rotating, signed QR code in a blind zone'],
    ['Fix', 'An absolute position measurement from a camera sighting or a station scan'],
    ['Confidence', 'The system\'s estimate (0–100%) that a person\'s reported zone is correct'],
    ['Homography', '3 × 3 matrix mapping a camera\'s image pixels to floor coordinates in metres'],
    ['Track / tracklet', 'Sequence of detections of one person in one camera, with a temporary ID'],
    ['EKF / HMM', 'Extended Kalman Filter / Hidden Markov Model, the two fusion algorithms'],
    ['Re-ID', 'Person re-identification: matching a person across cameras by appearance'],
]))
A(SPACER)
A(H(3, '3.1.4  References'))
for t in [
    'ISO/IEC/IEEE 29148:2018, *Systems and software engineering — Life cycle processes — Requirements engineering* [@ieee29148].',
    'Project proposal, *Crowd-Aware Personnel Tracking System*, draft of 16 November 2026.',
    'Stakeholder interviews with event and security staff, 17–19 November 2026.',
    'Design review and decision record, 9 December 2026.',
    'Arab Republic of Egypt, Law No. 151 of 2020 on the Protection of Personal Data [@egypt].',
]:
    A(LI(t, 1))

A(H(2, '3.2  Overall Description'))
A(H(3, '3.2.1  Product Perspective'))
A(P('The system is a new, standalone product. It does not replace an existing system; it works alongside the venue\'s existing CCTV network, which it reads as RTSP video streams without changing the recording system, and alongside the event\'s ticketing system, from which it receives each ticket\'s identifier and role. It adds two components of its own that attendees and staff touch directly: the mobile application and the checkpoint stations. Figure 3.1 shows the system and the external entities it exchanges data with.'))
A(IMG(FIG + '/fig3_1.png', 'fig3_1.png'))
A(CAP('F', 'Figure 3.1', 'System context diagram'))
A(H(3, '3.2.2  Product Functions'))
for t in [
    '**Enrollment:** start an attendee session from the ticket and bind identity and role to the person\'s appearance at the gate lane.',
    '**Vision tracking:** detect, track and re-identify people on every camera and project them onto the floor plan.',
    '**Motion streaming:** receive step and heading data from the mobile app for each active session.',
    '**Checkpoint verification:** generate rotating signed codes on stations and verify scans made by the app.',
    '**Sensor fusion:** estimate each person\'s position, zone and confidence by combining camera fixes, station fixes and phone motion.',
    '**Rules and alerts:** raise trespass, capacity, low-confidence and station-offline alerts.',
    '**Monitoring:** show the live minimap, camera views, occupancy and alerts; locate a person.',
    '**Configuration:** manage zones, capacities, access rules, camera calibration and stations.',
    '**Privacy and reporting:** apply consent and retention rules and produce anonymized occupancy reports.',
]:
    A(LI(t, 1))
A(H(3, '3.2.3  User Classes and Characteristics'))
A(CAP('T', 'Table 3.2', 'User classes'))
A(TABLE([1700, 3088, 1500, 2500], ['User Class', 'Description', 'Technical Expertise', 'Main Privileges'], [
    ['Attendee', 'Any person entering the event, including VIP guests and staff in their role as visitors. Uses the mobile app only.', 'Low', 'Start and end own session; scan stations; view own consent and data notice'],
    ['Security operator', 'Staff member in the control room or on the floor who watches the panel and responds to alerts.', 'Medium', 'View live map, cameras, alerts; acknowledge alerts; locate a person'],
    ['Organizer / administrator', 'Person responsible for the event setup and for the system configuration.', 'Medium–High', 'All operator privileges; manage zones, rules, cameras, stations and users; view reports'],
    ['System technician', 'Team member who installs cameras, the server and stations before the event.', 'High', 'Server and device configuration; no access to personal data beyond the setup'],
], ['left', 'left', 'center', 'left']))
A(SPACER)
A(H(3, '3.2.4  Operating Environment'))
A(P('The server software runs on one on-site workstation with an NVIDIA GPU (at least 8 GB of video memory), Ubuntu Linux 22.04 or later, Python 3.11 or later, PostgreSQL, Redis and an MQTT broker, connected by wired Ethernet to the camera network. Cameras are IP cameras that provide RTSP streams at 1080p or 720p. The web panel runs in current versions of Chrome, Edge or Firefox on desktop computers and tablets on the venue\'s local network. The mobile app runs on Android 9 or later and iOS 15 or later on phones with an accelerometer, a gyroscope and a camera. Checkpoint stations are ESP32 boards with an SPI TFT display, powered from the mains and connected by Wi-Fi.'))
A(H(3, '3.2.5  Design and Implementation Constraints'))
for t in [
    'Personal data must be processed with informed consent and in line with Egypt\'s Personal Data Protection Law [@egypt]; no face recognition may be used.',
    'All video processing must run on one on-site GPU workstation; video must not be sent to external cloud services.',
    'iOS restricts motion-sensor access for background apps, so continuous data cannot be guaranteed on iPhones.',
    'Labelled training data from the venue\'s own cameras is limited; public datasets must be used for pre-training.',
    'The project must be delivered within the gated sprint plan ending on 1 March 2027 by a team of five students.',
]:
    A(LI(t, 1))
A(H(3, '3.2.6  Assumptions and Dependencies'))
for t in [
    'The venue\'s cameras provide RTSP access and their positions do not change after calibration.',
    'The venue provides a floor plan with dimensions, and the doors between zones are known.',
    'Attendees carry a smartphone, install the app and keep it running during the event.',
    'The ticketing system can export each ticket\'s identifier and role before the event.',
    'The server, stations and phones can synchronize their clocks with a network time server.',
    'The entrance can be arranged as a single-file lane with its own camera.',
]:
    A(LI(t, 1))

A(H(2, '3.3  Functional Requirements'))
A(P('Each requirement has a unique identifier, the actor that triggers or benefits from it, a priority (High = must have, Medium = should have, Low = nice to have) and its source.'))
A(CAP('T', 'Table 3.3', 'Functional requirements'))
FR = [
    ('Enrollment and identity', None),
    ('The system shall start an attendee session when the app scans a valid ticket or gate QR code, and issue a signed session token valid only for that event.', 'Attendee', 'High', DR),
    ('The system shall display a consent notice in the app and shall not start tracking until the attendee accepts it.', 'Attendee', 'High', IV),
    ('The system shall bind the identity and role of a gate-lane scan to the single person tracked inside the lane region at the time of the scan.', 'System', 'High', DR),
    ('The system shall reject the binding and ask the attendee to scan again when zero or more than one person is inside the lane region.', 'Attendee', 'High', DR),
    ('The system shall store a reference appearance gallery of 5–10 embeddings per enrolled person.', 'System', 'High', PR),
    ('Vision tracking', None),
    ('The system shall read live RTSP video from every configured camera.', 'Camera', 'High', PR),
    ('The system shall detect people in each frame and track them within each camera with a track identifier.', 'System', 'High', PR),
    ('The system shall convert each person\'s foot point to floor coordinates using the camera\'s homography.', 'System', 'High', DR),
    ('The system shall match each new track to an enrolled person using appearance similarity restricted to people who could have walked to that camera in the elapsed time.', 'System', 'High', PR),
    ('Phone motion and checkpoints', None),
    ('The app shall detect steps and estimate step length and heading from the phone\'s accelerometer and gyroscope.', 'Attendee', 'High', PR),
    ('The app shall send step data to the server over an encrypted WebSocket at least five times per second, and buffer and resend data after a connection loss.', 'Attendee', 'High', PR),
    ('Each checkpoint station shall display a QR code that changes every 10 seconds and is signed with the station\'s secret key.', 'Station', 'High', DR),
    ('The system shall accept a station scan only if its signature is valid, its time window is within one window of the server time, and it has not been used before by the same person.', 'System', 'High', DR),
    ('Each station shall send a heartbeat to the server every 30 seconds.', 'Station', 'Medium', DR),
    ('Fusion and localization', None),
    ('The system shall estimate the position of each enrolled person with an extended Kalman filter updated by steps, camera fixes and station fixes.', 'System', 'High', PR),
    ('The system shall estimate each person\'s zone with a hidden Markov model that allows transitions only between zones connected by a door.', 'System', 'High', PR),
    ('The system shall compute a confidence value for each person\'s zone that decreases with the time since the last fix.', 'System', 'High', IV),
    ('Rules and alerts', None),
    ('The system shall raise a trespass alert when a person\'s zone does not allow that person\'s role, stating whether the evidence is a camera, a station scan or a phone estimate.', 'Security operator', 'High', IV),
    ('The system shall raise a near-capacity alert at 85% and an over-capacity alert at 100% of a zone\'s capacity.', 'Security operator', 'High', IV),
    ('The system shall raise a low-confidence alert for a person without a fix for more than 60 seconds and suggest the nearest station.', 'Security operator', 'Medium', DR),
    ('The system shall raise a station-offline alert when a station misses heartbeats for 90 seconds.', 'Organizer', 'Medium', DR),
    ('Operations panel', None),
    ('The panel shall show a live floor map with each person\'s estimated position, colour-coded by role, with phone-based estimates shown with their uncertainty.', 'Security operator', 'High', IV),
    ('The panel shall show each camera\'s floor area as a top-down warped image under the map markers.', 'Security operator', 'Low', DR),
    ('The panel shall show live camera views with detection boxes and person identifiers.', 'Security operator', 'Medium', IV),
    ('The panel shall list open alerts by severity and allow an operator to acknowledge an alert and locate the related person on the map.', 'Security operator', 'High', IV),
    ('The panel shall show the occupancy of each zone against its capacity.', 'Security operator', 'High', IV),
    ('Configuration and administration', None),
    ('The panel shall allow an organizer to create and edit zones, their capacities and their allowed roles, with immediate effect.', 'Organizer', 'High', DR),
    ('The panel shall allow an organizer to calibrate a camera by marking at least four point pairs and shall display the resulting reprojection error.', 'Organizer', 'High', DR),
    ('The panel shall allow an organizer to register stations, rotate their keys and view their status.', 'Organizer', 'Medium', DR),
    ('The system shall require authentication and enforce role-based permissions for all panel users.', 'All panel users', 'High', IV),
    ('Privacy and reporting', None),
    ('The system shall delete appearance embeddings, tracks and motion data of an event automatically after the configured retention period.', 'System', 'High', IV),
    ('The system shall produce an anonymized report of occupancy per zone over time for an event.', 'Organizer', 'Low', IV),
    ('The app shall allow an attendee to end their session, after which no further data from that phone is processed.', 'Attendee', 'Medium', IV),
]
rows, n = [], 0
for item in FR:
    if item[1] is None:
        rows.append(('**' + item[0] + '**', '', '', '', '', True)); continue
    n += 1
    rows.append((f'FR-{n:02d}',) + item + (False,))
fr_count = n
widths = [900, 4388, 1500, 1000, 1000]
tb = TABLE(widths, ['ID', 'Requirement Description', 'Actor', 'Priority', 'Source'], [r[:5] for r in rows], ['center', 'left', 'left', 'center', 'left'])
# turn group rows into merged, shaded rows
for r in rows:
    if r[5]:
        label = r[0][2:-2]
        trs = re.findall(r'<w:tr><w:trPr><w:cantSplit/></w:trPr>.*?</w:tr>', tb, re.S)
        for tr in trs:
            if '>' + escape(label) + '<' in tr:
                new = ('<w:tr><w:trPr><w:cantSplit/></w:trPr>'
                       + re.sub(r'(<w:tcW [^>]*/>)', r'\1<w:gridSpan w:val="%d"/>' % len(widths), cell(sum(widths), '**' + label + '**', shade='D9E2F3').replace('<w:pPr><w:spacing', '<w:pPr><w:keepNext/><w:spacing'), count=1)
                       + '</w:tr>')
                tb = tb.replace(tr, new, 1); break
A(tb)
A(SPACER)

A(H(2, '3.4  Non-Functional Requirements'))
A(CAP('T', 'Table 3.4', 'Non-functional requirements'))
A(TABLE([1000, 1600, 2900, 3288], ['ID', 'Category', 'Requirement', 'Measure / Acceptance Criterion'], [
    ['NFR-01', 'Performance', 'End-to-end latency from camera frame or phone packet to panel update', '≤ 2 s for 95% of updates'],
    ['NFR-02', 'Performance', 'Alert latency from the triggering event to the alert on the panel', '≤ 2 s for 95% of alerts'],
    ['NFR-03', 'Scalability', 'Simultaneous cameras and people on one GPU workstation', '≥ 4 cameras at ≥ 10 processed frames/s each; ≥ 500 enrolled people'],
    ['NFR-04', 'Accuracy', 'Floor position of people inside camera coverage', 'Median error ≤ 0.5 m against surveyed ground-truth points'],
    ['NFR-05', 'Accuracy', 'Zone estimate in blind spots', 'Correct zone ≥ 90% of the time in the pilot walk test'],
    ['NFR-06', 'Security', 'Transport security and authentication', 'All phone, panel and station traffic over TLS; panel users authenticated; passwords hashed (bcrypt)'],
    ['NFR-07', 'Security', 'Replay protection of checkpoint codes', '100% of replayed or expired codes rejected in testing'],
    ['NFR-08', 'Privacy', 'Data minimization and retention', 'No face images or face templates stored; personal data deleted within the configured retention period'],
    ['NFR-09', 'Availability', 'Operation during the event', '≥ 99% uptime during event hours; services restart automatically after a crash'],
    ['NFR-10', 'Usability', 'Ease of use of the panel and the app', 'SUS score ≥ 70; a new operator locates a person within 30 s after a 10-minute briefing'],
    ['NFR-11', 'Resource use', 'Battery use of the mobile app', '≤ 10% battery per hour on a mid-range Android phone'],
    ['NFR-12', 'Maintainability', 'Code quality and modularity', 'Separate services for vision, fusion, API and panel; unit-test coverage ≥ 70% for fusion and rules'],
    ['NFR-13', 'Portability', 'Supported clients', 'Panel: Chrome, Edge, Firefox; app: Android 9+, iOS 15+ (best effort in background)'],
], ['center', 'left', 'left', 'left']))
A(SPACER)

A(H(2, '3.5  External Interface Requirements'))
A(H(3, '3.5.1  User Interfaces'))
A(P('The **operations panel** is a responsive web application in English with two modes. *Live* mode shows a header with key figures (people inside, share with a recent fix, people in blind spots, median confidence and open alerts), a floor minimap, an alert list, zone occupancy bars and a row of camera views (Figure 3.2). *Setup* mode provides forms for zones and access rules, camera calibration and station management. Colours are used together with shapes and text so that information does not depend on colour alone, and all controls are usable on a tablet.'))
A(P('The **mobile app** has three screens: a consent screen, a session screen that shows the tracking status and offers a button to end the session, and a scanner for checkpoint stations. The app layout supports both Arabic (right-to-left) and English.'))
A(IMG(FIG + '/fig3_2.png', 'fig3_2.png'))
A(CAP('F', 'Figure 3.2', 'Wireframe of the main screen'))
A(H(3, '3.5.2  Hardware Interfaces'))
for t in [
    '**IP cameras:** RTSP/H.264 streams, 720p or 1080p, fixed mounting; one dedicated camera over the entrance gate lane.',
    '**GPU workstation:** NVIDIA GPU with CUDA support and at least 8 GB of video memory; Gigabit Ethernet to the camera network.',
    '**Smartphones:** accelerometer and gyroscope sampled at 50–100 Hz; rear camera for QR scanning.',
    '**Checkpoint stations:** ESP32 microcontroller with 2.4–3.5 inch SPI TFT display (ILI9341 or ST7796 controller), Wi-Fi, mains power.',
]:
    A(LI(t, 1))
A(H(3, '3.5.3  Software Interfaces'))
for t in [
    '**Ticketing system:** CSV or JSON export of ticket identifiers and roles, imported before the event.',
    '**AI libraries:** PyTorch, Ultralytics YOLO and torchreid (OSNet) for inference; OpenCV for decoding video and homography.',
    '**Data stores:** PostgreSQL for identities, roles, venue model and logs; Redis for live state and publish/subscribe between services.',
    '**Operating systems:** Ubuntu Linux on the server; Android and iOS for the app; ESP-IDF on the stations.',
]:
    A(LI(t, 1))
A(H(3, '3.5.4  Communication Interfaces'))
for t in [
    '**Cameras → server:** RTSP over TCP on the local network.',
    '**App ↔ server:** HTTPS REST for session start and scans; WebSocket over TLS for the step stream; JSON messages with a session token.',
    '**Stations ↔ server:** MQTT over TLS for heartbeats and key rotation; the codes themselves are verified without contacting the station.',
    '**Server → panel:** WebSocket over TLS pushing positions about twice per second and alerts immediately; HTTPS REST for configuration.',
    '**Time:** NTP synchronization of server, stations and phones.',
]:
    A(LI(t, 1))

A(H(2, '3.6  System Models'))
A(H(3, '3.6.1  Use Case Diagram'))
A(P('Figure 3.3 shows the actors and the twelve use cases of the system. The organizer inherits all use cases of the security operator.'))
A(IMG(FIG + '/fig3_3.png', 'fig3_3.png', 7600))
A(CAP('F', 'Figure 3.3', 'Use case diagram'))
A(H(3, '3.6.2  Use Case Descriptions'))
A(P('Tables 3.5 to 3.10 describe the six main use cases. The remaining use cases (UC-01, UC-03, UC-06, UC-11, UC-12) follow directly from their requirements.'))
UCS = [
    ('UC-02', 'Enroll at Entrance Gate', 'Attendee', 'Gate-lane camera', 'FR-01 – FR-05',
     'Attendee has accepted the consent notice and started a session in the app (UC-01).',
     '1. Attendee enters the single-file lane and scans the gate QR code with the app.  2. System validates the ticket and reads the role.  3. System finds the one person tracked inside the lane region.  4. System binds identity and role to that track and stores 5–10 appearance embeddings.  5. App shows "Enrolled".',
     '3a. No person or more than one person is in the lane: the system rejects the binding and the app asks the attendee to scan again.  2a. Ticket invalid or already used: the app shows an error and staff are notified.',
     'Attendee is enrolled; their position is tracked from this moment.'),
    ('UC-04', 'Scan Checkpoint Station', 'Attendee', 'Checkpoint station', 'FR-12, FR-13, FR-15',
     'Attendee is enrolled; the station is online.',
     '1. Attendee opens the scanner in the app and scans the code on the station.  2. App sends the code with the session token.  3. System verifies the signature, time window and one-time use.  4. System updates the person\'s position to the station location and resets confidence to 100%.  5. App confirms the scan.',
     '3a. Code expired, replayed or signature invalid: the scan is rejected and logged; the app asks the attendee to scan the current code.',
     'Person\'s position and zone are corrected.'),
    ('UC-05', 'Monitor Live Minimap', 'Security operator', '–', 'FR-22 – FR-24, FR-26',
     'Operator is logged in; at least one camera is running.',
     '1. Operator opens Live mode.  2. System shows the floor map with zones, cameras and stations.  3. System pushes people\'s positions about twice per second and updates occupancy bars and key figures.  4. Operator selects a person to see role, zone, source of the last fix and confidence.',
     '3a. Connection to the server is lost: the panel shows a "reconnecting" banner and the time of the last update.',
     'Operator has a current picture of the venue.'),
    ('UC-07', 'Handle Alert', 'Security operator', '–', 'FR-18 – FR-21, FR-25',
     'Operator is logged in; an alert has been raised.',
     '1. System adds the alert to the list, ordered by severity.  2. Operator reads the alert and its evidence (camera, station or phone estimate).  3. Operator selects "Locate" to highlight the person on the map (extends to UC-08).  4. Operator dispatches staff and selects "Acknowledge".  5. System records who acknowledged the alert and when.',
     '4a. The condition clears before acknowledgement (for example the person leaves the zone): the system marks the alert resolved.',
     'Alert is acknowledged or resolved and logged.'),
    ('UC-09', 'Configure Zones and Access Rules', 'Organizer', '–', 'FR-27, FR-30',
     'Organizer is logged in; the floor plan is loaded.',
     '1. Organizer opens Setup mode.  2. Organizer draws or selects a zone, sets its name and capacity.  3. Organizer ticks the roles allowed in the zone.  4. Organizer saves.  5. System validates the zone and applies it to the rules engine immediately.',
     '5a. Zone overlaps another zone or has no door connection: the system shows a warning and does not save.',
     'New rules are active in Live mode.'),
    ('UC-10', 'Calibrate a Camera', 'Organizer', 'CCTV camera', 'FR-28',
     'Organizer is logged in; the camera stream is available; floor markers are placed in the camera view.',
     '1. Organizer selects a camera.  2. System shows a still frame next to the floor plan.  3. Organizer marks at least four points in the image and the matching points on the plan.  4. System computes the homography and the reprojection error.  5. Organizer accepts the calibration.',
     '4a. Reprojection error above 0.5 m: the system highlights the worst point and asks the organizer to adjust or add points.',
     'Camera detections are projected onto the floor plan.'),
]
for i, (uid, name, actor, sec, reqs, pre, main, alt, post) in enumerate(UCS):
    A(CAP('T', f'Table 3.{5 + i}', f'Use case description – {uid} {name}'))
    A(TABLE([2200, 6588], ['Field', 'Description'], [
        ['Use Case ID', uid], ['Use Case Name', name], ['Primary Actor', actor], ['Secondary Actor', sec],
        ['Related Requirements', reqs], ['Pre-conditions', pre], ['Main Flow', main.replace('  ', '\n')],
        ['Alternative Flows', alt.replace('  ', '\n')], ['Post-conditions', post]], keep=True))
    A(SPACER)
A(H(3, '3.6.3  Activity Diagram'))
A(P('Figure 3.4 shows how the system processes each incoming event, whether it is a video frame, a step packet from a phone or a station scan, up to the update of the panel.'))
A(IMG(FIG + '/fig3_4.png', 'fig3_4.png', 7400))
A(CAP('F', 'Figure 3.4', 'Activity diagram of position estimation and alerting'))

A(H(2, '3.7  AI Component Requirements'))
A(P('The system contains three learned or probabilistic components: person detection and tracking, appearance re-identification, and blind-spot sensor fusion. Table 3.11 states their requirements.'))
A(CAP('T', 'Table 3.11', 'AI component requirements'))
A(TABLE([1100, 1700, 5988], ['ID', 'Aspect', 'Requirement'], [
    ['AIR-01', 'Task type', 'Person detection (bounding boxes), multi-object tracking, closed-set person re-identification, and probabilistic state estimation (EKF position and HMM zone).'],
    ['AIR-02', 'Input', 'Video frames from RTSP cameras resized to the detector input (e.g. 640 × 640); person crops of 256 × 128 for Re-ID; step events (time, length, heading) from phones; station scan events.'],
    ['AIR-03', 'Output', 'Per camera: boxes, track IDs, floor coordinates and 512-dimensional embeddings. Per person: identity, position, zone, confidence and uncertainty.'],
    ['AIR-04', 'Data', 'Detector pre-trained on COCO and fine-tuned on CrowdHuman, then on ≥ 1,000 labelled frames from the venue cameras; Re-ID pre-trained on Market-1501 and MSMT17; fusion tuned on the project simulator, then on pilot walk tests with surveyed ground truth.'],
    ['AIR-05', 'Performance', 'Stable track IDs on pilot footage (IDF1 reported); correct gate binding ≥ 95%; correct cross-camera identity for enrolled people reported as Rank-1; blind-spot zone accuracy ≥ 90% (NFR-05).'],
    ['AIR-06', 'Explainability', 'Every position and alert shows its evidence: the source of the last fix (camera, station or phone), the time since the fix and the confidence value.'],
    ['AIR-07', 'Ethics & privacy', 'Informed consent before tracking; full-body appearance features only, no face recognition; embeddings valid only for the event; detection accuracy checked across lighting conditions and clothing in the pilot.'],
    ['AIR-08', 'Deployment', 'Models served locally on the GPU workstation (PyTorch, optionally exported to TensorRT); no video or personal data leaves the venue.'],
], ['center', 'left', 'left']))
A(SPACER)

A(H(2, '3.8  Summary'))
A(P(f'This chapter specified the Crowd-Aware Tracking System: its context, its users and their privileges, the operating environment and constraints, {fr_count} functional requirements in eight groups, 13 measurable non-functional requirements, the interfaces with cameras, phones, stations and the ticketing system, the use case and activity models, and the requirements of its AI components. Chapter 4 describes the architecture and design that satisfy these requirements.'))

REFS3 = {
    'ieee29148': 'ISO/IEC/IEEE 29148:2018, *Systems and Software Engineering — Life Cycle Processes — Requirements Engineering*, 2018.',
}
