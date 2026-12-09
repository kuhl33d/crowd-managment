from lib import *
FIG = '/workspaces/crowd-managment/document/report-build/fig'
C = []

A = C.append
A(H(2, '1.1  Overview'))
A(P('Large gatherings such as conferences, exhibitions, concerts, graduation ceremonies and religious or sporting events bring thousands of people into confined spaces for a few hours. Keeping these people safe and the event running smoothly is the work of **crowd management**: planning capacities and routes before the event, and monitoring occupancy, movement and access while it is running so that organizers can act before a problem becomes an incident [@still]. History shows the cost of failure. Several of the deadliest crowd disasters happened at well-planned events where congestion developed faster than organizers could see and respond to it [@helbing].'))
A(P('The main instrument organizers use for live monitoring is the closed-circuit television (CCTV) network. Advances in deep learning have turned CCTV from a passive recording system into a sensor: modern object detectors find people in each video frame in real time, even in dense crowds [@crowdhuman], and tracking algorithms link those detections over time into trajectories [@bytetrack], [@botsort]. The research area of **multi-target multi-camera tracking (MTMCT)** goes one step further and follows the same person across several cameras by comparing their appearance, a task known as **person re-identification (Re-ID)** [@ristani], [@zheng16], [@osnet]. When each camera is calibrated against the floor plan, every detected person can be placed as a point on a shared top-down map of the venue [@hartley].'))
A(P('A second, independent line of research addresses **indoor positioning** without cameras. Every modern smartphone contains an inertial measurement unit (IMU), an accelerometer and gyroscope, from which the walking path of its owner can be estimated by counting steps and integrating heading, a technique called **pedestrian dead reckoning (PDR)** [@harle], [@ronin], [@poulose]. PDR needs no infrastructure, but its error grows steadily with distance walked. Probabilistic filters such as the **Kalman filter** [@kalman] and the **hidden Markov model (HMM)** [@rabiner] are the standard tools for combining such drifting estimates with occasional reliable measurements.'))
A(P('This project sits at the intersection of these fields. It combines multi-camera computer vision, QR-code identity, smartphone inertial sensing and probabilistic sensor fusion into one system that shows organizers, on a live two-dimensional map, where every person in the venue is, including in the areas that no camera can see, and alerts them to overcrowding and to people entering areas they are not allowed in.'))

A(H(2, '1.2  Problem Statement'))
A(P('Event organizers and security staff are responsible for knowing how many people are in each part of the venue and for keeping people out of restricted areas such as backstage, control rooms and VIP lounges. Today this is done with a combination of ticket checks at the entrance, guards at selected doors, and operators watching a wall of CCTV monitors. This approach has four weaknesses:'))
A(LI('**Coverage is incomplete.** Cameras are expensive to install and are never placed everywhere. Corridors, back-of-house areas and rooms with privacy expectations are usually blind spots, and once a person walks out of the frame the system knows nothing about where they are.', 1))
A(LI('**Monitoring is manual and does not scale.** One operator cannot watch dozens of video feeds and judge occupancy or notice a single person entering a restricted door at the same time. Overcrowding and trespass are often noticed late, from a phone call or a complaint.', 1))
A(LI('**Automatic video analytics are anonymous and per-camera.** Commercial people-counting and analytics systems count people in each camera view, but they do not know who a person is, cannot tell a staff member from an attendee, and lose a person whenever they move between non-overlapping cameras. Re-identifying a person in another camera is a known open problem: accuracy drops under occlusion, lighting changes and different viewing angles [@ristani], [@zheng16].', 1))
A(LI('**Dedicated indoor positioning is costly.** Ultra-wideband, Bluetooth-beacon or Wi-Fi fingerprinting systems need installed infrastructure, calibration surveys and often a tag for every person, which is impractical for a one-day event. Phone-only dead reckoning avoids this cost but drifts by metres within seconds without correction [@harle].', 1))
A(P('The impact is delayed response to dangerous crowd density, undetected access to restricted areas, and no reliable record of where people were if an incident has to be investigated. In summary, **organizers cannot continuously locate and identify the people in their venue, because CCTV analytics lose people between and outside cameras and phone-based positioning drifts without a reliable reference.**'))

A(H(2, '1.3  Motivation'))
A(P('**Safety.** Crowd crushes and stampedes are preventable when density is detected early and flow is redirected in time [@still], [@helbing]. A system that shows live occupancy per zone and warns before a zone reaches capacity directly supports that early action.'))
A(P('**Security and access control.** Events increasingly separate attendees, VIP guests, staff and security personnel. Knowing each person\'s role and location allows the system to flag a person in a zone their role does not permit, instead of relying on a guard being present at every door.'))
A(P('**Low cost and fast deployment.** The proposed design reuses equipment that venues and attendees already have: the existing CCTV network and attendees\' own smartphones. The only added hardware is one GPU computer and a few low-cost ESP32 microcontroller stations with small displays. This makes the system practical for temporary events, where installing a dedicated positioning infrastructure is not justified.'))
A(P('**Technical and academic interest.** The project brings together problems that are usually studied separately. Because every person scans a QR code at entry, cross-camera matching becomes **closed-set** matching against a known list of enrolled people, which is far easier than open-world re-identification. Each camera sighting, in turn, acts as an exact position fix that removes the drift of the phone\'s dead reckoning, in the same way that deep PDR systems use Wi-Fi as a correction source [@ronin]. Testing how far this combination can bridge camera blind spots is a contribution of its own.'))
A(P('**Expected benefits.** Organizers gain a single live picture of the venue with prioritized alerts; security staff are directed to the right place faster; attendees benefit from safer, less congested events; and the venue gains anonymized occupancy statistics to improve the layout of future events.'))

A(H(2, '1.4  Project Objectives'))
A(H(3, '1.4.1  Main Objective'))
A(P('To design, implement and evaluate, by March 2027, a hybrid tracking system that locates every enrolled person in a small indoor venue, both inside and outside CCTV coverage, by fusing multi-camera computer vision, QR-bound identity and smartphone inertial sensing, and that presents live positions and crowd and trespass alerts to organizers through a web operations panel.'))
A(H(3, '1.4.2  Specific Objectives'))
for o in [
    '**Detection and tracking:** detect and track people in real time on at least four simultaneous CCTV streams on a single GPU computer, with stable track identities on pilot footage from the venue.',
    '**Floor mapping:** calibrate each camera with a homography so that detected people are placed on the venue floor plan with a median error below 0.5 m inside camera coverage.',
    '**Identity binding:** bind each QR scan at a single-file entry lane to the correct person in the lane camera in at least 95% of scans.',
    '**Cross-camera re-identification:** re-identify enrolled people across non-overlapping cameras using appearance embeddings constrained by the venue layout and walking time.',
    '**Blind-spot tracking:** develop a smartphone application that streams step and heading data, and a fusion engine (extended Kalman filter + hidden Markov model) that estimates the correct zone of a person in camera blind spots at least 90% of the time in a pilot walk test.',
    '**Verified checkpoints:** build ESP32 + LCD stations that display a time-limited, signed QR code that cannot be replayed from a photograph, giving exact position corrections in blind zones.',
    '**Operations panel:** deliver a web panel with a live two-dimensional minimap, camera views, zone occupancy, and alerts for trespass and over-capacity raised within 2 seconds of the triggering event.',
    '**Evaluation:** evaluate each component and the integrated system with the metrics defined in Chapter 5, and in a full pilot at a small real event by 1 March 2027.',
]:
    A(LI(o, 2))

A(H(2, '1.5  Project Scope'))
A(P('Table 1.1 defines what the project will deliver and what it deliberately leaves out. The scope is set for a first pilot in a small indoor venue of about 1,000 m², with two to six cameras and fewer than 500 people.'))
A(CAP('T', 'Table 1.1', 'Project scope'))
A(TABLE([4394, 4394], ['In Scope', 'Out of Scope'], [
    ['Real-time detection, tracking and re-identification on 2–6 indoor IP cameras', 'Large outdoor venues and stadiums with more than 20 cameras'],
    ['Identification of every attendee by QR scan at a single-file entry lane', 'Face recognition or any identification beyond event-scoped appearance features'],
    ['Users: event organizers, security staff, and attendees through the mobile app', 'City-wide or public-space surveillance; tracking people who have not enrolled'],
    ['Blind-spot localization at zone level using the phone\'s IMU', 'Metre-level accuracy inside blind spots'],
    ['Platforms: web panel; Flutter app with full support on Android and best-effort support on iOS', 'Dedicated wearable tags or phones without the app'],
    ['ESP32 + LCD stations with rotating signed QR codes', 'BLE / Wi-Fi beacon positioning (future work)'],
    ['Alerts for trespass, over-capacity and low position confidence', 'Automatic physical actions such as locking doors, and integration with police or emergency systems'],
    ['Personal data kept only for the event and an agreed short period', 'Long-term storage or analysis of individuals across events'],
]))
A(SPACER)

A(H(2, '1.6  Proposed Solution'))
A(P('The proposed system, shown in Figure 1.1, is built from five cooperating parts connected through a central fusion service running on one GPU computer at the venue.'))
A(LI('**Vision service.** Each CCTV stream is processed by a YOLO person detector [@crowdhuman], [@ultralytics] fine-tuned for crowds, and by the BoT-SORT tracker [@botsort], which builds on ByteTrack [@bytetrack]. For every tracked person an OSNet appearance embedding is computed [@osnet]. The bottom-centre of each bounding box (the person\'s feet) is projected onto the floor plan with the camera\'s homography [@hartley], giving the person\'s position in metres.', 1))
A(LI('**Enrollment and identity.** At the entrance, each person scans a QR code in a single-file lane watched by a dedicated camera. Because only one person is in the lane at that moment, the identity and role (attendee, VIP, staff or security) are bound to that person\'s appearance without ambiguity. Elsewhere, matching is limited to enrolled people who could physically have walked to that camera in the elapsed time.', 1))
A(LI('**Mobile application.** A Flutter application on the attendee\'s phone detects steps and estimates heading from the accelerometer and gyroscope, and streams them to the server over a secure WebSocket connection. It also scans the codes shown at the checkpoint stations.', 1))
A(LI('**Checkpoint stations.** ESP32 microcontrollers with small LCD screens are installed in blind zones. Each shows a QR code that changes every 10 seconds and is signed with a secret key, in the style of time-based one-time passwords [@totp]. A scan therefore proves that the phone was at that station at that moment, and resets the person\'s estimated position exactly.', 1))
A(LI('**Fusion service and operations panel.** For each person, an extended Kalman filter combines the phone\'s steps with every camera sighting and station scan, and learns the phone\'s gyroscope bias and step length so that drift slows down. A hidden Markov model over the venue\'s zones then keeps the estimate consistent with walls and doors and carries the person through missed detections. A rules engine compares each person\'s zone with the zone\'s allowed roles and capacity, and the web panel shows the result as a live minimap, with each camera\'s floor area warped to a top-down view under the people\'s markers.', 1))
A(P('Two groups of users interact with the system. **Attendees** install the app from a link on their ticket, scan at the entrance, and keep the app running; scanning a station is optional. **Organizers and security staff** use the panel to watch the live map, open camera views, acknowledge alerts and locate people, and use its setup mode to draw zones, set capacities and access rules, and calibrate cameras.'))
A(IMG(FIG + '/fig1_1.png', 'fig1_1.png'))
A(CAP('F', 'Figure 1.1', 'High-level overview of the proposed system'))

A(H(2, '1.7  Development Methodology'))
A(P('The project follows an **agile, Scrum-based process** [@scrum] with fixed-length sprints, adapted with **quality gates**. Agile development was chosen over a waterfall model because several components carry real technical uncertainty, such as re-identification accuracy on the venue\'s own cameras and phone sensor behaviour across devices, and these risks have to be measured early and the plan adjusted.'))
A(P('Before development, a two-week requirements phase (17–30 November 2026) produced the Software Requirements Specification through stakeholder interviews with event and security staff, use-case definition, functional and non-functional requirements, privacy requirements and a risk register. Development then runs as one one-week setup sprint followed by six two-week sprints. Each sprint ends with a **gate**: a concrete, testable milestone, such as "stable track identities on pilot footage" or "correct re-identification across two cameras", that must pass before the next sprint\'s work begins. A failed gate moves all later sprints back by the time needed to pass it. This keeps the dependencies between components explicit; for example, the fusion engine cannot be validated before the phone data reliably reaches the server.'))
A(P('For the machine-learning components, each sprint also follows the data-science cycle of data preparation, training or tuning, and evaluation against a fixed metric. To reduce the risk of the fusion sprint, a software **simulator** of people walking through the venue, with simulated cameras, phone sensors and stations, is developed in parallel from Sprint 1, so that the Kalman filter and hidden Markov model can be designed and tuned before real hardware is available.'))

A(H(2, '1.8  Project Timeline'))
A(P('Table 1.2 summarizes the work plan, and Figure 1.2 shows it as a Gantt chart with the sprint gates (G0–G6).'))
A(CAP('T', 'Table 1.2', 'Project work plan (Gantt summary)'))
A(TABLE([2929, 1577, 1577, 1239, 1466], ['Phase / Task', 'Start', 'End', 'Duration (weeks)', 'Responsible'], [
    ['Requirements gathering & literature review', '17/11/2026', '21/11/2026', '1', 'All'],
    ['System analysis (SRS), architecture & risk register', '22/11/2026', '30/11/2026', '1', 'Team leader'],
    ['Sprint 0: environment, CI, edge server', '01/12/2026', '07/12/2026', '1', 'Back-end'],
    ['Sprint 1: detection, tracking, homography', '08/12/2026', '21/12/2026', '2', 'Computer vision'],
    ['Sprint 2: Re-ID and QR identity binding', '22/12/2026', '04/01/2027', '2', 'Computer vision'],
    ['Sprint 3: Flutter app and ESP32 stations', '05/01/2027', '18/01/2027', '2', 'Mobile; Embedded'],
    ['Sprint 4: EKF + HMM fusion', '19/01/2027', '01/02/2027', '2', 'Team leader'],
    ['Sprint 5: web operations panel', '02/02/2027', '15/02/2027', '2', 'Front-end'],
    ['Sprint 6: integration, testing and pilot event', '16/02/2027', '01/03/2027', '2', 'All'],
    ['Fusion simulator (parallel)', '08/12/2026', '18/01/2027', '6', 'Team leader'],
    ['Documentation & presentation', '17/11/2026', '01/03/2027', '15', 'All'],
], ['left', 'center', 'center', 'center', 'left']))
A(SPACER)
A(IMG(FIG + '/fig1_2.png', 'fig1_2.png'))
A(CAP('F', 'Figure 1.2', 'Project Gantt chart'))

A(H(2, '1.9  Tools and Technologies'))
A(P('Table 1.3 lists the main tools. Exact versions are fixed in the implementation environment in Chapter 5.'))
A(CAP('T', 'Table 1.3', 'Tools and technologies used'))
A(TABLE([1892, 2163, 1216, 3517], ['Category', 'Tool / Technology', 'Version', 'Purpose'], [
    ['Programming language', 'Python; Dart; TypeScript; C++', '3.11+; 3.x; 5.x; C++17', 'Vision and fusion services; mobile app; web panel; ESP32 firmware'],
    ['Front-end', 'React; HTML5 Canvas', '18+', 'Operations panel: live minimap, camera views, alerts, setup'],
    ['Mobile', 'Flutter', '3.x', 'Attendee app: sensor streaming, step detection, QR scanning'],
    ['Back-end', 'FastAPI; WebSocket; MQTT (Mosquitto); Redis', 'current stable', 'APIs, real-time streams from phones and stations, message passing'],
    ['Database', 'PostgreSQL', '15+', 'Identities, roles, venue model, time-limited event logs'],
    ['AI / ML framework', 'PyTorch; Ultralytics YOLO; torchreid (OSNet); OpenCV; NumPy', '2.x; current', 'Detection, tracking, Re-ID, homography, Kalman filter and HMM'],
    ['Embedded', 'ESP32 with SPI TFT LCD; ESP-IDF / Arduino', '–', 'Rotating signed QR checkpoint stations'],
    ['Hardware', 'NVIDIA GPU workstation; RTSP IP cameras', '–', 'Real-time inference at the venue edge'],
    ['Design & modelling', 'Figma; draw.io', '–', 'Interface design, UML and architecture diagrams'],
    ['Version control & PM', 'Git / GitHub; GitHub Projects', '–', 'Source control, CI, sprint boards'],
], ['left', 'left', 'center', 'left']))
A(SPACER)

A(H(2, '1.10  Team Roles'))
A(P('Table 1.4 shows how the work is divided between the team members.'))
A(CAP('T', 'Table 1.4', 'Team members and responsibilities'))
A(TABLE([2008, 1380, 1757, 3643], ['Member Name', 'Student ID', 'Role', 'Main Responsibilities'], [
    ['[Name]', '[ID]', 'Team leader / Fusion', 'Planning and gates; EKF + HMM fusion engine; simulator; integration'],
    ['[Name]', '[ID]', 'Computer vision engineer', 'Detection, tracking, Re-ID, camera calibration, model fine-tuning'],
    ['[Name]', '[ID]', 'Mobile developer', 'Flutter app: sensors, step and heading estimation, QR scanning'],
    ['[Name]', '[ID]', 'Back-end / Embedded', 'FastAPI services, MQTT and Redis, ESP32 station firmware, security of QR tokens'],
    ['[Name]', '[ID]', 'Front-end / QA', 'React operations panel, usability and system testing, documentation'],
], ['left', 'center', 'left', 'left']))
A(SPACER)

A(H(2, '1.11  Report Organization'))
A(P('The rest of this report is organized as follows. Chapter 2 reviews related work in crowd monitoring, multi-camera tracking, person re-identification and smartphone-based indoor positioning, and compares existing systems. Chapter 3 presents the Software Requirements Specification (SRS). Chapter 4 describes the system architecture and design, including the vision pipeline and the sensor-fusion design. Chapter 5 presents the implementation and results, including the evaluation of the detection, re-identification and fusion components. Chapter 6 presents the test cases and testing results. Finally, the conclusion and future work are presented.'))

C.insert(C.index(SPACER) + 1, P('Because every attendee is identified, the project treats privacy as part of its scope: participation is based on informed consent at entry, no face recognition is used, appearance features are valid only for the event, and personal data is handled in line with Egypt\'s Personal Data Protection Law [@egypt].'))

REFS1 = {
  'still': 'G. K. Still, *Introduction to Crowd Science*. Boca Raton, FL, USA: CRC Press, 2014.',
  'helbing': 'D. Helbing and P. Mukerji, “Crowd disasters as systemic failures: Analysis of the Love Parade disaster,” *EPJ Data Science*, vol. 1, no. 1, art. 7, 2012, doi: 10.1140/epjds7.',
  'ristani': 'E. Ristani and C. Tomasi, “Features for multi-target multi-camera tracking and re-identification,” in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, Salt Lake City, UT, USA, 2018, pp. 6036–6046.',
  'zheng16': 'L. Zheng, Y. Yang, and A. G. Hauptmann, “Person re-identification: Past, present and future,” arXiv:1610.02984, 2016.',
  'crowdhuman': 'S. Shao, Z. Zhao, B. Li, T. Xiao, G. Yu, X. Zhang, and J. Sun, “CrowdHuman: A benchmark for detecting human in a crowd,” arXiv:1805.00123, 2018.',
  'harle': 'R. Harle, “A survey of indoor inertial positioning systems for pedestrians,” *IEEE Communications Surveys & Tutorials*, vol. 15, no. 3, pp. 1281–1293, 2013.',
  'ronin': 'H. Yan, S. Herath, and Y. Furukawa, “RoNIN: Robust neural inertial navigation in the wild: Benchmark, evaluations, and new methods,” arXiv:1905.12853, 2019.',
  'kalman': 'R. E. Kalman, “A new approach to linear filtering and prediction problems,” *Transactions of the ASME, Journal of Basic Engineering*, vol. 82, no. 1, pp. 35–45, 1960.',
  'rabiner': 'L. R. Rabiner, “A tutorial on hidden Markov models and selected applications in speech recognition,” *Proceedings of the IEEE*, vol. 77, no. 2, pp. 257–286, 1989.',
  'bytetrack': 'Y. Zhang, P. Sun, Y. Jiang, D. Yu, F. Weng, Z. Yuan, P. Luo, W. Liu, and X. Wang, “ByteTrack: Multi-object tracking by associating every detection box,” arXiv:2110.06864, 2021.',
  'botsort': 'N. Aharon, R. Orfaig, and B.-Z. Bobrovsky, “BoT-SORT: Robust associations multi-pedestrian tracking,” arXiv:2206.14651, 2022.',
  'osnet': 'K. Zhou, Y. Yang, A. Cavallaro, and T. Xiang, “Omni-scale feature learning for person re-identification,” in *Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV)*, Seoul, South Korea, 2019, pp. 3702–3712.',
  'hartley': 'R. Hartley and A. Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed. Cambridge, U.K.: Cambridge University Press, 2004.',
  'totp': 'D. M’Raihi, S. Machani, M. Pei, and J. Rydell, “TOTP: Time-based one-time password algorithm,” IETF RFC 6238, May 2011.',
  'egypt': 'Arab Republic of Egypt, Law No. 151 of 2020 on the Protection of Personal Data, 2020.',
  'poulose': 'A. Poulose, O. S. Eyobu, and D. S. Han, “An indoor position-estimation algorithm using smartphone IMU sensor data,” *IEEE Access*, vol. 7, 2019.',
  'scrum': 'K. Schwaber and J. Sutherland, *The Scrum Guide*, Nov. 2020. [Online]. Available: https://scrumguides.org',
  'ultralytics': 'G. Jocher, J. Qiu, and A. Chaurasia, “Ultralytics YOLO,” 2023. [Online]. Available: https://github.com/ultralytics/ultralytics',
}
