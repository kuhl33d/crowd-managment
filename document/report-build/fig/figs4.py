import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, math, sys
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, Circle, Ellipse
plt.rcParams['font.family'] = 'DejaVu Serif'
NAVY = '#1F3864'; GREY = '#444'
BLUE, ORANGE, GREEN, PURPLE, GREYF, RED = '#EAF2FB', '#FFF4E5', '#E8F5EE', '#F3ECFA', '#F2F2F2', '#FDECEA'
ONLY = sys.argv[1:]

def new(w, h, W=100, H=70):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off'); return fig, ax
def save(fig, n): fig.savefig(n, bbox_inches='tight', facecolor='white'); plt.close(fig)
def box(ax, x, y, w, h, title, lines=(), fc=BLUE, ec=NAVY, fs=9, lfs=7.6, round_=True, tc=NAVY, lw=1.3):
    if round_: ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.25,rounding_size=1.2', fc=fc, ec=ec, lw=lw))
    else: ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw))
    if lines:
        ax.text(x + w / 2, y + h - 1.4, title, ha='center', va='top', fontsize=fs, weight='bold', color=tc)
        ax.text(x + w / 2, y + h - 1.4 - fs * 0.38, '\n'.join(lines), ha='center', va='top', fontsize=lfs, color='#222', linespacing=1.3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha='center', va='center', fontsize=fs, weight='bold', color=tc)
def arr(ax, p, q, t='', off=(0, 0), both=False, ls='-', fs=7.2, c=GREY, head='-|>'):
    ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<|-|>' if both else head, color=c, lw=1.1, ls=ls, shrinkA=0, shrinkB=0))
    if t: ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], t, ha='center', va='center', fontsize=fs, style='italic', color='#333', bbox=dict(fc='white', ec='none', pad=0.8))
def poly(ax, pts, t='', at=None, c=GREY, ls='-', head=True, fs=7.2):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=c, lw=1.1, ls=ls)
    if head: ax.annotate('', xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle='-|>', color=c, lw=1.1, shrinkA=0, shrinkB=0))
    if t: ax.text(at[0], at[1], t, fontsize=fs, style='italic', color='#333', ha='center', va='center', bbox=dict(fc='white', ec='none', pad=0.8))
def cyl(ax, x, y, w, h, t, fc=GREYF):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec='#555', lw=1.2))
    ax.add_patch(Ellipse((x + w / 2, y + h), w, 2.4, fc=fc, ec='#555', lw=1.2)); ax.add_patch(Ellipse((x + w / 2, y), w, 2.4, fc=fc, ec='#555', lw=1.2))
    ax.add_patch(Rectangle((x + .15, y), w - .3, .1, fc=fc, ec='none'))
    ax.text(x + w / 2, y + h / 2 - .3, t, ha='center', va='center', fontsize=8, weight='bold', color='#333')

# ===================== 4.1 high-level architecture =====================
if not ONLY or '41' in ONLY:
    fig, ax = new(10, 7.8, 100, 78)
    ax.set_ylim(-4, 74)
    ax.text(1, 72, 'Clients and devices', fontsize=9, weight='bold', color='#555')
    box(ax, 1, 60, 21, 10, 'Attendee phone', ['Flutter app', 'steps, heading, QR scan'])
    box(ax, 26, 60, 21, 10, 'Operator browser', ['React operations panel', 'Live and Setup modes'])
    box(ax, 51, 60, 21, 10, 'Checkpoint station', ['ESP32 + LCD', 'rotating signed QR'])
    box(ax, 76, 60, 22, 10, 'IP cameras (2–6)', ['RTSP H.264 streams', 'incl. gate-lane camera'])
    ax.add_patch(Rectangle((1, -3.5), 97, 57.5, fc='#FAFBFC', ec=NAVY, lw=1.2, ls='--'))
    ax.text(97, -2, 'Edge server: GPU laptop, Docker Compose', fontsize=9, weight='bold', color=NAVY, ha='right')
    box(ax, 4, 38, 24, 10, 'Nginx', ['TLS termination', 'serves panel, routes /api, /ws'], fc=GREYF, ec='#555', tc='#333')
    box(ax, 4, 22, 24, 12, 'API service (FastAPI)', ['REST + WebSocket endpoints', 'auth, sessions, enrollment,', 'scans, config, live push'], fc=ORANGE, ec='#B26B00', tc='#7a4a00')
    box(ax, 38, 38, 22, 10, 'MQTT broker', ['Mosquitto (TLS)', 'heartbeats, key rotation'], fc=GREYF, ec='#555', tc='#333')
    box(ax, 72, 34, 24, 14, 'Vision workers (GPU)', ['decode → YOLO → BoT-SORT', '→ OSNet embeddings', '→ homography to floor'], fc=ORANGE, ec='#B26B00', tc='#7a4a00')
    box(ax, 40, 18, 26, 14, 'Fusion service', ['identity association', 'EKF per person, zone HMM', 'rules and alert engine'], fc=GREEN, ec='#1D6B4F', tc='#1D6B4F')
    cyl(ax, 76, 18, 18, 8, 'Redis\npub/sub + live state')
    cyl(ax, 6, 5, 20, 8, 'PostgreSQL')
    cyl(ax, 42, 4, 22, 7, 'Model files\n(TensorRT / PyTorch)')
    arr(ax, (11.5, 60), (11.5, 48.6), 'HTTPS / WSS', (0, 1))
    arr(ax, (36.5, 60), (22, 48.6), 'HTTPS / WSS', (2, 1))
    arr(ax, (61.5, 60), (51, 48.6), 'MQTT / TLS', (2, 1))
    arr(ax, (87, 60), (84, 48.6), 'RTSP', (2.5, 1))
    arr(ax, (16, 38), (16, 34.6))
    arr(ax, (38, 41), (28.6, 30), 'MQTT bridge', (2, 1), both=True)
    arr(ax, (84, 34), (85, 27.6), 'sightings', (4.5, 0))
    arr(ax, (76, 22), (66.6, 24), 'subscribe / publish', (0, 2.2), both=True)
    poly(ax, [(28.6, 28), (34, 28), (34, 14.5), (76, 14.5), (78.5, 17.4)], 'live state, alerts', (55, 14.5))
    arr(ax, (16, 22), (16, 13.6), 'SQL', (2.5, 0))
    arr(ax, (40, 20), (26.6, 10), 'logs', (1, 1.6))
    arr(ax, (53, 11.6), (53, 17.4), both=True)
    poly(ax, [(64.5, 8), (90, 8), (90, 33.4)], 'load models', (77, 8))
    save(fig, 'fig4_1.png')

# ===================== 4.2 component diagram =====================
def comp(ax, x, y, w, h, name, sub='', fc=BLUE, ec=NAVY):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.2))
    ax.add_patch(Rectangle((x + w - 4.2, y + h - 3.2), 3, 2.2, fc='white', ec=ec, lw=.8))
    ax.add_patch(Rectangle((x + w - 4.9, y + h - 2.7), 1.4, .5, fc='white', ec=ec, lw=.7)); ax.add_patch(Rectangle((x + w - 4.9, y + h - 1.9), 1.4, .5, fc='white', ec=ec, lw=.7))
    ax.text(x + w / 2 - 1, y + h / 2 + (1 if sub else 0), '«component»\n' + name, ha='center', va='center', fontsize=7.6, color='#222', weight='bold', linespacing=1.25)
    if sub: ax.text(x + w / 2 - 1, y + 1.6, sub, ha='center', va='bottom', fontsize=6.4, color='#444', style='italic')
def lolli(ax, p, q, name, off=(0, 1.6)):
    """provider at p (circle at q end of a stick), consumer arrow comes to q"""
    ax.plot([p[0], q[0]], [p[1], q[1]], color=GREY, lw=1)
    ax.add_patch(Circle(q, .9, fc='white', ec=GREY, lw=1))
    ax.text(q[0] + off[0], q[1] + off[1], name, ha='center', fontsize=6.6, color='#1F4E79', weight='bold')
if not ONLY or '42' in ONLY:
    fig, ax = new(10, 7.4, 100, 74)
    comp(ax, 14, 58, 22, 10, 'Mobile App', 'Flutter')
    comp(ax, 48, 58, 20, 10, 'Station Firmware', 'ESP-IDF')
    comp(ax, 78, 58, 20, 10, 'Operations Panel', 'React')
    comp(ax, 2, 36, 20, 10, 'Enrollment\nService')
    comp(ax, 27, 36, 20, 10, 'Motion\nGateway')
    comp(ax, 52, 36, 20, 10, 'Checkpoint\nVerifier')
    comp(ax, 78, 36, 20, 10, 'Panel API &\nLive Push')
    comp(ax, 2, 12, 23, 11, 'Vision Pipeline', 'detector, tracker, Re-ID, projector', fc=ORANGE, ec='#B26B00')
    comp(ax, 33, 12, 22, 11, 'Fusion Engine', 'association, EKF, zone HMM', fc=GREEN, ec='#1D6B4F')
    comp(ax, 62, 12, 16, 11, 'Rules & Alerts', fc=GREEN, ec='#1D6B4F')
    comp(ax, 84, 12, 14, 11, 'Persistence', 'repositories', fc=GREYF, ec='#555')
    # client -> service interfaces
    lolli(ax, (12, 46), (12, 51), 'ISession', (-6, -.4)); arr(ax, (18, 58), (12.6, 51.7), ls='--')
    lolli(ax, (37, 46), (37, 51), 'IMotionStream', (-8, -.4)); arr(ax, (25, 58), (36.3, 51.7), ls='--')
    lolli(ax, (58, 46), (58, 51), 'IScan', (-4.5, -.4)); arr(ax, (33, 58), (57.2, 51.4), ls='--')
    lolli(ax, (66, 46), (66, 51), 'IStation', (5.5, -.4)); arr(ax, (62, 58), (65.6, 51.8), ls='--')
    lolli(ax, (88, 46), (88, 51), 'ILive / IConfig', (8, -.4)); arr(ax, (88, 58), (88, 51.9), ls='--')
    # service -> core interfaces
    lolli(ax, (13, 23), (13, 29), 'ISightings', (-6.5, -.4)); arr(ax, (12, 36), (12.9, 29.9), ls='--')
    lolli(ax, (40, 23), (40, 29), 'IMotionEvents', (-8.5, -.4)); arr(ax, (37, 36), (39.6, 29.8), ls='--')
    lolli(ax, (49, 23), (49, 29), 'IScanEvents', (7, -.4)); arr(ax, (60, 36), (49.6, 29.7), ls='--')
    lolli(ax, (70, 23), (70, 29), 'IAlerts', (-4.8, -.4)); arr(ax, (84, 36), (70.7, 29.6), ls='--')
    lolli(ax, (93, 23), (93, 29), 'IRepository', (0, 1.4)); arr(ax, (93, 36), (93, 29.9), ls='--')
    # core internal
    lolli(ax, (25, 17.5), (29, 17.5), 'ISightings', (0, -3)); arr(ax, (33, 17.5), (29.9, 17.5), ls='--')
    lolli(ax, (55, 17.5), (58.5, 17.5), 'IPersonState', (0, -3)); arr(ax, (62, 17.5), (59.4, 17.5), ls='--')
    lolli(ax, (84, 17.5), (81, 17.5), '', (0, 0)); arr(ax, (78, 17.5), (80.1, 17.5), ls='--')
    ax.text(2, 3, 'Lollipop = provided interface; dashed arrow = required interface (depends on).', fontsize=7, color='#555', style='italic')
    save(fig, 'fig4_2.png')

# ===================== 4.3 deployment diagram =====================
def node(ax, x, y, w, h, title, fc='#F7F9FC', d=1.6, fs=8.2):
    ax.add_patch(Polygon([(x, y + h), (x + d, y + h + d), (x + w + d, y + h + d), (x + w, y + h)], fc='#DCE3EE', ec=NAVY, lw=1.1))
    ax.add_patch(Polygon([(x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)], fc='#C9D3E3', ec=NAVY, lw=1.1))
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=NAVY, lw=1.2))
    ax.text(x + 1, y + h - 1.2, title, fontsize=fs, weight='bold', color=NAVY, va='top')
def art(ax, x, y, w, h, t):
    ax.add_patch(Rectangle((x, y), w, h, fc='white', ec='#777', lw=.9)); ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=6.8, color='#222')
if not ONLY or '43' in ONLY:
    fig, ax = new(10, 7.6, 100, 76)
    node(ax, 28, 14, 44, 44, '«device» GPU laptop (edge server)')
    ax.text(29, 53.2, 'NVIDIA RTX laptop GPU ≥ 8 GB · 8-core CPU · 32 GB RAM\nUbuntu 22.04 · NVIDIA driver + CUDA · on AC power', fontsize=6.6, color='#333', va='top')
    node(ax, 30, 16, 39, 31, '«execution environment» Docker Engine', fc='#FFFFFF', d=1.1, fs=7.4)
    for i, t in enumerate(['nginx', 'api', 'fusion', 'vision-worker\n(GPU)', 'mosquitto', 'redis', 'postgres', 'retention-job']):
        art(ax, 31.5 + (i % 4) * 9.3, 34 - (i // 4) * 10, 8.4, 7, '«container»\n' + t)
    node(ax, 1, 56, 23, 12, '«device» IP camera ×6', fs=7.4); ax.text(2, 60, 'RTSP server, H.264', fontsize=6.8)
    node(ax, 1, 32, 23, 12, '«device» PoE switch', fs=7.4); ax.text(2, 36, 'Gigabit, camera VLAN', fontsize=6.8)
    node(ax, 75, 56, 23, 12, '«device» Wi-Fi\naccess point', fs=7.4); ax.text(76, 59, 'venue LAN, WPA2/3', fontsize=6.8)
    node(ax, 75, 32, 23, 12, '«device» ESP32\nstation ×3', fs=7.4); ax.text(76, 34.5, 'firmware: QR generator,\nMQTT client', fontsize=6.6)
    node(ax, 75, 8, 23, 12, '«device» Smartphone', fs=7.4); ax.text(76, 11, 'Android 9+ / iOS 15+\nFlutter app', fontsize=6.6)
    node(ax, 1, 8, 23, 12, '«device» Operator\nPC / tablet', fs=7.4); ax.text(2, 10.5, 'Chrome / Edge / Firefox\nReact panel', fontsize=6.6)
    arr(ax, (12, 56), (12, 44.4), 'RTSP', (3, 0), head='-')
    arr(ax, (24, 38), (28, 38), 'Ethernet', (0, -2), head='-')
    arr(ax, (75, 58), (72, 54), 'Ethernet', (-3.5, 2.6), head='-')
    arr(ax, (88, 56), (88, 45.6), 'Wi-Fi · MQTT/TLS', (0, 0), head='-')
    arr(ax, (88, 21.6), (88, 32), 'Wi-Fi / 4G · HTTPS, WSS', (0, 0), head='-')
    arr(ax, (24, 16), (28, 18), 'HTTPS, WSS', (0, -3.4), head='-')
    save(fig, 'fig4_3.png')

# ===================== 4.4 class diagram =====================
def cls(ax, x, y, w, name, attrs, ops=(), fc=BLUE):
    lh = 1.75; h = 2.4 + lh * len(attrs) + (lh * len(ops) + .6 if ops else .4)
    top = y
    ax.add_patch(Rectangle((x, top - h), w, h, fc='white', ec=NAVY, lw=1.1))
    ax.add_patch(Rectangle((x, top - 2.4), w, 2.4, fc=fc, ec=NAVY, lw=1.1))
    ax.text(x + w / 2, top - 1.2, name, ha='center', va='center', fontsize=7.6, weight='bold', color=NAVY)
    yy = top - 2.4 - .3
    for a in attrs: ax.text(x + .6, yy - lh / 2, a, fontsize=6.1, va='center', color='#222'); yy -= lh
    if ops:
        ax.plot([x, x + w], [yy - .1, yy - .1], color=NAVY, lw=.8); yy -= .3
        for o in ops: ax.text(x + .6, yy - lh / 2, o, fontsize=6.1, va='center', color='#222'); yy -= lh
    return (x, top - h, w, h)
def rel(ax, p, q, m1='', m2='', t='', kind='assoc', toff=(0, 1.2)):
    ax.plot([p[0], q[0]], [p[1], q[1]], color='#555', lw=.9)
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    if kind in ('comp', 'agg'):
        pts = [p, (p[0] + ux * 1.4 - uy * .7, p[1] + uy * 1.4 + ux * .7), (p[0] + ux * 2.8, p[1] + uy * 2.8), (p[0] + ux * 1.4 + uy * .7, p[1] + uy * 1.4 - ux * .7)]
        ax.add_patch(Polygon(pts, fc='#555' if kind == 'comp' else 'white', ec='#555', lw=.9))
    def lab(pt, s, sgn):
        if s: ax.text(pt[0] + ux * 2.6 * sgn - uy * 1.3, pt[1] + uy * 2.6 * sgn + ux * 1.3, s, fontsize=6.3, ha='center', va='center', color='#333')
    lab(p, m1, 1); lab(q, m2, -1)
    if t: ax.text((p[0] + q[0]) / 2 + toff[0], (p[1] + q[1]) / 2 + toff[1], t, fontsize=6.3, style='italic', ha='center', color='#333', bbox=dict(fc='white', ec='none', pad=.5))
if not ONLY or '44' in ONLY:
    fig, ax = new(10, 8.4, 100, 84)
    E = cls(ax, 2, 82, 19, 'Event', ['- id: UUID', '- name: str', '- startsAt, endsAt', '- retentionDays: int'])
    Z = cls(ax, 28, 82, 21, 'Zone', ['- id: str', '- name: str', '- polygon: Polygon', '- capacity: int', '- allowedRoles: Set[Role]'], ['+ allows(role): bool'])
    D = cls(ax, 56, 82, 15, 'Door', ['- id: str', '- at: Point'])
    S = cls(ax, 78, 82, 20, 'Station', ['- id: str', '- position: Point', '- keyVersion: int', '- lastSeen: datetime'], ['+ verify(code, t): bool'])
    C = cls(ax, 2, 60, 21, 'Camera', ['- id: str', '- rtspUrl: str', '- H: Matrix3x3', '- reprojError: float'], ['+ toFloor(u, v): Point'])
    P = cls(ax, 30, 56, 21, 'Person', ['- id: UUID', '- ticketId: str', '- role: Role', '- consentAt: datetime'])
    SE = cls(ax, 58, 58, 18, 'Session', ['- token: str', '- deviceOs: str', '- startedAt, endedAt'], ['+ end()'])
    EM = cls(ax, 82, 44, 16, 'Embedding', ['- vector: float[512]', '- quality: float'])
    T = cls(ax, 2, 34, 21, 'Track', ['- cameraId: str', '- trackId: int', '- bbox: Box', '- footPoint: Point'])
    PS = cls(ax, 30, 34, 23, 'PersonState (EKF)', ['- x, y, heading: float', '- gyroBias, stepScale', '- P: Matrix5x5', '- lastFix: datetime'], ['+ predict(step)', '+ update(z, R)', '+ confidence(): float'], fc=GREEN)
    HM = cls(ax, 60, 34, 21, 'ZoneHMM', ['- belief: Dict[Zone, float]', '- transitions: Matrix'], ['+ step(emission)', '+ clamp(zone)', '+ mostLikely(): Zone'], fc=GREEN)
    AL = cls(ax, 30, 12, 23, 'Alert', ['- kind: AlertKind', '- severity: int', '- evidence: str', '- raisedAt, ackAt'], ['+ acknowledge(user)'], fc=RED)
    U = cls(ax, 62, 12, 18, 'User', ['- username: str', '- passwordHash', '- role: UserRole'])
    ax.text(84, 12, '«enumeration»\nRole', fontsize=7, weight='bold', color=NAVY, va='top'); ax.text(84, 7.6, 'ATTENDEE\nVIP\nSTAFF\nSECURITY', fontsize=6.2, va='top')
    rel(ax, (21, 76), (28, 76), '1', '1..*', kind='comp')
    rel(ax, (49, 76), (56, 76), '2', '*', 'connects')
    rel(ax, (78, 75), (49, 72), '*', '1', 'located in', toff=(6, -2.2))
    rel(ax, (11, E[1]), (11, 60), '1', '*', kind='comp')
    rel(ax, (18, E[1]), (36, 56), '1', '*', kind='comp')
    rel(ax, (51, 52), (58, 52), '1', '*', kind='comp')
    rel(ax, (51, 47.5), (82, 40.5), '1', '5..10', kind='comp')
    rel(ax, (11, 60 - (C[3])), (11, 34), '1', '*', 'produces')
    rel(ax, (23, 31), (30, 49), '*', '0..1', 'matched to', toff=(-3.5, 0))
    rel(ax, (40, P[1]), (40, 34), '1', '1', kind='comp')
    rel(ax, (53, 26), (60, 26), '1', '1', kind='comp')
    rel(ax, (40, PS[1]), (40, 12), '1', '*', 'raises')
    rel(ax, (62, 6), (53, 6), '0..1', '*', 'acknowledges')
    save(fig, 'fig4_4.png')

# ===================== sequence diagram helper =====================
def seq(fname, parts, msgs, w=10, H=None, width=100, note=None, frames=()):
    n = len(parts); H = H or (12 + 4.2 * len(msgs))
    fig, ax = new(w, H / 10 * 1.05, width, H)
    xs = [width * (i + .5) / n for i in range(n)]
    for x, p in zip(xs, parts):
        bw = min(15, width / n - 2)
        box(ax, x - bw / 2, H - 6.5, bw, 5, p, fs=7.6, round_=False)
        ax.plot([x, x], [H - 6.5, 2], color='#888', lw=.9, ls='--')
    y = H - 10
    ys = []
    for m in msgs:
        a, b, t = m[0], m[1], m[2]; ret = len(m) > 3 and m[3] == 'ret'
        if a == b:
            x = xs[a]; ax.plot([x, x + 4, x + 4, x + .4], [y + .6, y + .6, y - 1.4, y - 1.4], color=GREY, lw=1)
            ax.annotate('', xy=(x + .3, y - 1.4), xytext=(x + 1.5, y - 1.4), arrowprops=dict(arrowstyle='-|>', color=GREY, lw=1))
            ax.text(x + 4.8, y - .4, t, fontsize=6.7, va='center', color='#222')
        else:
            ax.annotate('', xy=(xs[b], y), xytext=(xs[a], y), arrowprops=dict(arrowstyle='-|>' if not ret else '->', color=GREY, lw=1, ls='--' if ret else '-', shrinkA=0, shrinkB=0))
            ax.text((xs[a] + xs[b]) / 2, y + .9, t, fontsize=6.7, ha='center', color='#222', bbox=dict(fc='white', ec='none', pad=.3))
        ys.append(y); y -= 4.2
    for (i0, i1, label, guards) in frames:
        top, bot = ys[i0] + 3.2, ys[i1] - 2.2
        ax.add_patch(Rectangle((1, bot), width - 2, top - bot, fc='none', ec='#7a4a00', lw=1))
        ax.add_patch(Polygon([(1, top), (8, top), (8, top - 1.4), (7, top - 2.2), (1, top - 2.2)], fc='#FFF4E5', ec='#7a4a00', lw=1))
        ax.text(1.6, top - 1.1, label, fontsize=6.8, weight='bold', va='center', color='#7a4a00')
        for gi, gt in guards:
            if gi != i0:
                ax.plot([1, width - 1], [ys[gi] + 2.6, ys[gi] + 2.6], color='#7a4a00', lw=.9, ls='--')
            ax.text(width - 2, (top - 1.1) if gi == i0 else ys[gi] + 1.6, gt, fontsize=6.6, color='#7a4a00', style='italic', va='center', ha='right')
    if note: ax.text(width / 2, .6, note, fontsize=6.8, ha='center', color='#555', style='italic')
    save(fig, fname)

if not ONLY or '45' in ONLY:
    seq('fig4_5.png', ['Attendee\n(app)', 'API service', 'Vision worker\n(gate camera)', 'Fusion service', 'PostgreSQL'], [
        (0, 1, 'POST /api/sessions (ticket, consent)'),
        (1, 4, 'validate ticket, create person + session'),
        (1, 0, 'session token', 'ret'),
        (0, 1, 'POST /api/enroll (gate QR, t)'),
        (1, 3, 'enroll(person, t)'),
        (3, 2, 'tracks in lane ROI at t'),
        (2, 3, 'tracks + best crops', 'ret'),
        (3, 3, 'compute 5–10 OSNet embeddings'),
        (3, 4, 'store gallery, enrolled_at'),
        (3, 1, 'enrolled', 'ret'),
        (1, 0, '"Enrolled"', 'ret'),
        (3, 1, 'retry (0 or ≥2 people in lane)', 'ret'),
        (1, 0, '"Please scan again"', 'ret'),
    ], frames=[(7, 12, 'alt', [(7, '[exactly one track]'), (11, '[otherwise]')])])

if not ONLY or '46' in ONLY:
    seq('fig4_6.png', ['Attendee\n(app)', 'API service', 'Redis', 'Fusion\n(EKF + HMM)', 'Rules &\nalerts', 'Operator\npanel'], [
        (0, 1, 'WSS steps {t, len, heading}'),
        (1, 2, 'publish motion.{person}'),
        (2, 3, 'steps', 'ret'),
        (3, 3, 'EKF predict per step; HMM update'),
        (3, 4, 'state(zone = Backstage, conf = 0.82)'),
        (4, 4, 'role ATTENDEE not allowed'),
        (4, 2, 'publish alert (trespass, evidence = phone)'),
        (2, 1, 'alert', 'ret'),
        (1, 5, 'WSS push alert + position'),
        (0, 1, 'POST /api/scans (station S3 code)'),
        (1, 3, 'verified station fix (11.5, 23.0)'),
        (3, 3, 'EKF update, HMM clamp to Z6'),
        (3, 1, 'position (src = qr, conf = 1.0)', 'ret'),
        (1, 5, 'WSS push: evidence upgraded to station scan'),
        (5, 1, 'POST /api/alerts/{id}/ack'),
    ], frames=[(9, 13, 'opt', [(9, '[attendee scans a station]')])])

# ===================== 4.7 state diagram =====================
def st(ax, x, y, w, h, t, fc=BLUE):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.2,rounding_size=2.2', fc=fc, ec=NAVY, lw=1.2))
    ax.text(x, y, t, ha='center', va='center', fontsize=8, weight='bold', color=NAVY)
if not ONLY or '47' in ONLY:
    fig, ax = new(10, 6.4, 100, 64)
    ax.add_patch(Circle((6, 50), 1.4, fc='#222'))
    st(ax, 22, 50, 20, 7, 'Session started')
    st(ax, 56, 50, 20, 7, 'Visible\n(camera fix)', GREEN)
    st(ax, 56, 24, 20, 7, 'Blind\n(phone estimate)', ORANGE)
    st(ax, 88, 24, 18, 7, 'Low\nconfidence', RED)
    st(ax, 22, 12, 18, 7, 'Ended')
    ax.add_patch(Circle((6, 12), 1.6, fc='white', ec='#222', lw=1.1)); ax.add_patch(Circle((6, 12), .9, fc='#222'))
    arr(ax, (7.4, 50), (12, 50))
    arr(ax, (32, 51), (46, 51), 'gate scan /\nbinding accepted', (0, 3.4))
    ax.annotate('', xy=(18, 53.6), xytext=(26, 53.6), arrowprops=dict(arrowstyle='-|>', color=GREY, lw=1, connectionstyle='arc3,rad=1.2'))
    ax.text(22, 60.5, 'binding rejected / scan again', fontsize=7, style='italic', ha='center')
    arr(ax, (53, 46.5), (53, 27.5), 'no camera\nfix > 1.5 s', (-6, 0))
    arr(ax, (59, 27.5), (59, 46.5), 'camera re-match\nor station scan', (7.5, 0))
    arr(ax, (66, 25), (79, 25), 'no fix > 60 s', (0, 1.6))
    poly(ax, [(88, 27.5), (88, 50), (66.2, 50)], 'camera re-match /\nstation scan', (88, 40))
    arr(ax, (79, 22.5), (66, 22.5), 'station scan', (0, -1.6))
    poly(ax, [(46, 24), (36, 24), (25, 15.6)], 'session ended /\nevent over', (36, 20))
    arr(ax, (13, 12), (7.6, 12))
    ax.text(66, 5, 'In every state the rules engine checks zone access and capacity on each update.', fontsize=7, style='italic', ha='center', color='#555')
    save(fig, 'fig4_7.png')

# ===================== 4.8 DFD level 1 =====================
def proc(ax, x, y, w, h, n, t):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.2,rounding_size=1.8', fc=GREEN, ec='#1D6B4F', lw=1.2))
    ax.plot([x, x + w], [y + h - 2.6, y + h - 2.6], color='#1D6B4F', lw=.9)
    ax.text(x + w / 2, y + h - 1.3, n, ha='center', va='center', fontsize=7, weight='bold', color='#1D6B4F')
    ax.text(x + w / 2, y + (h - 2.6) / 2, t, ha='center', va='center', fontsize=7.2, color='#222')
def store(ax, x, y, w, n, t):
    ax.add_patch(Rectangle((x, y), w, 3.6, fc=GREYF, ec='none')); ax.plot([x, x + w], [y, y], color='#555', lw=1); ax.plot([x, x + w], [y + 3.6, y + 3.6], color='#555', lw=1)
    ax.plot([x + 4.5, x + 4.5], [y, y + 3.6], color='#555', lw=1); ax.plot([x, x], [y, y + 3.6], color='#555', lw=1)
    ax.text(x + 2.25, y + 1.8, n, ha='center', va='center', fontsize=7, weight='bold'); ax.text(x + 5.2, y + 1.8, t, va='center', fontsize=7)
def ext(ax, x, y, w, h, t):
    ax.add_patch(Rectangle((x, y), w, h, fc=BLUE, ec=NAVY, lw=1.2)); ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=7.6, weight='bold', color=NAVY)
if not ONLY or '48' in ONLY:
    fig, ax = new(10, 8, 100, 80)
    ext(ax, 2, 73, 14, 6, 'Attendee'); ext(ax, 28, 73, 14, 6, 'Ticketing'); ext(ax, 55, 73, 14, 6, 'CCTV camera'); ext(ax, 84, 73, 14, 6, 'Station')
    ext(ax, 2, 0.5, 14, 5, 'Organizer'); ext(ax, 84, 0.5, 14, 5, 'Operator')
    proc(ax, 2, 52, 18, 10, '3.0', 'Ingest motion')
    proc(ax, 26, 52, 18, 10, '1.0', 'Manage sessions\n& enrollment')
    proc(ax, 52, 52, 18, 10, '2.0', 'Process video')
    proc(ax, 80, 52, 18, 10, '4.0', 'Verify station\nscans')
    proc(ax, 38, 30, 18, 10, '5.0', 'Fuse & localize')
    proc(ax, 66, 30, 18, 10, '6.0', 'Evaluate rules\n& alerts')
    proc(ax, 2, 11, 18, 9, '7.0', 'Configure venue')
    proc(ax, 80, 8, 18, 10, '8.0', 'Serve panel')
    store(ax, 26, 44, 24, 'D1', 'Identities & sessions')
    store(ax, 24, 20, 20, 'D2', 'Venue model')
    store(ax, 60, 12, 18, 'D3', 'Live state')
    store(ax, 30, 1, 28, 'D4', 'Event log (positions, alerts)')
    arr(ax, (9, 73), (9, 62.4), 'steps', (-3, 0))
    arr(ax, (14, 73), (30, 62.4), 'consent, ticket,\ngate QR', (3.5, 2.6))
    arr(ax, (35, 73), (35, 62.4), 'ticket list', (4.8, 0))
    arr(ax, (62, 73), (61, 62.4), 'video', (3, 0))
    arr(ax, (91, 73), (89, 62.4), 'codes,\nheartbeats', (5.5, 0))
    arr(ax, (52, 57), (44.4, 57), 'gate-lane\ntracks', (0, 3))
    arr(ax, (35, 52), (35, 47.8), 'person, gallery', (-8.5, 0))
    arr(ax, (14, 52), (40, 36), 'step events', (-3, -2.2))
    arr(ax, (44, 44), (46, 40.4), 'gallery', (3.2, 0.6))
    arr(ax, (58, 52), (50, 40.4), 'sightings', (4.5, 0))
    arr(ax, (86, 52), (56.4, 38), 'station fixes', (6, 3))
    arr(ax, (56.4, 35), (66, 35), 'person states', (0, 1.6))
    arr(ax, (36, 23.8), (41, 29.6), 'venue graph,\naccess rules', (-6, 0.5))
    arr(ax, (20.4, 16), (24.6, 20.4), both=True)
    arr(ax, (9, 5.2), (9, 10.6))
    ax.text(10, 8, 'zones, rules,\ncalibration', fontsize=7, style='italic', va='center')
    arr(ax, (54, 30), (66, 15.8), 'positions', (-2.5, -1.5))
    arr(ax, (50, 30), (50, 4.8), 'position log', (4.6, -6))
    arr(ax, (78.2, 14), (80, 14))
    arr(ax, (80, 30), (87, 18.4), 'alerts', (2.6, 0))
    arr(ax, (80, 10), (58.4, 3.4), 'alerts, acks', (0, -1.5))
    arr(ax, (91, 5.6), (91, 7.6), both=True)
    save(fig, 'fig4_8.png')

# ===================== 4.9 ERD (crow's foot) =====================
def ent(ax, cx, cy, name, keys, w=19):
    h = 3 + 1.7 * len(keys)
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc='white', ec=NAVY, lw=1.1))
    ax.add_patch(Rectangle((cx - w / 2, cy + h / 2 - 2.8), w, 2.8, fc=NAVY, ec=NAVY))
    ax.text(cx, cy + h / 2 - 1.4, name, ha='center', va='center', fontsize=7.4, weight='bold', color='white')
    for i, k in enumerate(keys): ax.text(cx - w / 2 + .7, cy + h / 2 - 4 - i * 1.7, k, fontsize=6.3, va='center')
    return (cx, cy, w, h)
def edge(e, d):
    cx, cy, w, h = e
    return {'l': (cx - w / 2, cy), 'r': (cx + w / 2, cy), 't': (cx, cy + h / 2), 'b': (cx, cy - h / 2)}[d]
def foot(ax, pts, a='one', b='many', label='', at=None):
    xs, ys = zip(*pts); ax.plot(xs, ys, color='#333', lw=1)
    def mark(p, q, kind):
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        if kind == 'many':
            for s in (-1, 0, 1): ax.plot([p[0] + nx * 1.1 * s, p[0] + ux * 1.8], [p[1] + ny * 1.1 * s, p[1] + uy * 1.8], color='#333', lw=1)
            t = (p[0] + ux * 2.4, p[1] + uy * 2.4); ax.plot([t[0] - nx, t[0] + nx], [t[1] - ny, t[1] + ny], color='#333', lw=1) if False else None
        if kind in ('one', 'many'):
            for d_ in ((1.6, 1.6) if kind == 'one' else (2.6,)):
                pass
        if kind == 'one':
            for d_ in (1.2, 2.0):
                c = (p[0] + ux * d_, p[1] + uy * d_); ax.plot([c[0] - nx, c[0] + nx], [c[1] - ny, c[1] + ny], color='#333', lw=1)
        if kind == 'zeroone':
            c = (p[0] + ux * 1.2, p[1] + uy * 1.2); ax.plot([c[0] - nx, c[0] + nx], [c[1] - ny, c[1] + ny], color='#333', lw=1)
            ax.add_patch(Circle((p[0] + ux * 2.6, p[1] + uy * 2.6), .65, fc='white', ec='#333', lw=1))
    mark(pts[0], pts[1], a); mark(pts[-1], pts[-2], b)
    if label: ax.text(at[0], at[1], label, fontsize=6.4, style='italic', ha='center', va='center', bbox=dict(fc='white', ec='none', pad=.5))
if not ONLY or '49' in ONLY:
    fig, ax = new(10, 8, 100, 80)
    X = [12, 37, 62, 87]; Y = [68, 46, 24, 6]
    US = ent(ax, X[0], Y[0], 'APP_USER', ['PK id', 'username', 'role'])
    CA = ent(ax, X[1], Y[0], 'CAMERA', ['PK id', 'FK event_id', 'homography'])
    ZR = ent(ax, X[2], Y[0], 'ZONE_ROLE', ['PK,FK zone_id', 'PK role'])
    DO = ent(ax, X[3], Y[0], 'DOOR', ['PK id', 'FK zone_a, zone_b'])
    AL = ent(ax, X[0], Y[1], 'ALERT', ['PK id', 'FK event_id', 'FK person_id', 'FK zone_id', 'FK ack_by'])
    EV = ent(ax, X[1], Y[1], 'EVENT', ['PK id', 'name', 'retention_days'])
    ZO = ent(ax, X[2], Y[1], 'ZONE', ['PK id', 'FK event_id', 'capacity'])
    ST = ent(ax, X[3], Y[1], 'STATION', ['PK id', 'FK zone_id', 'key_enc'])
    PL = ent(ax, X[0], Y[2], 'POSITION_LOG', ['PK id', 'FK person_id', 'FK zone_id', 't, x, y, source'])
    PE = ent(ax, X[1], Y[2], 'PERSON', ['PK id', 'FK event_id', 'ticket_id (UQ)', 'role'])
    SS = ent(ax, X[2], Y[2], 'STATION_SCAN', ['PK id', 'FK person_id', 'FK station_id', 'window'])
    SE = ent(ax, X[0], Y[3], 'SESSION', ['PK id', 'FK person_id', 'token_hash'])
    EM = ent(ax, X[1], Y[3], 'EMBEDDING', ['PK id', 'FK person_id', 'vector'])
    foot(ax, [edge(EV, 't'), edge(CA, 'b')], 'one', 'many', 'has', (X[1] + 3, 58))
    foot(ax, [edge(EV, 'r'), edge(ZO, 'l')], 'one', 'many', 'has', (49.5, Y[1] + 1.4))
    foot(ax, [edge(EV, 'b'), edge(PE, 't')], 'one', 'many', 'admits', (X[1] + 4, 36))
    foot(ax, [edge(EV, 'l'), edge(AL, 'r')], 'one', 'many', 'logs', (24.5, Y[1] + 1.4))
    foot(ax, [edge(ZO, 't'), edge(ZR, 'b')], 'one', 'many', 'allows', (X[2] + 4, 58))
    foot(ax, [(X[2] + 9.5, Y[1] + 2), (X[3] - 9.5, Y[0] - 2.5)], 'one', 'many', 'connects (×2)', (75, 58))
    foot(ax, [edge(ZO, 'r'), edge(ST, 'l')], 'one', 'many', 'contains', (74.5, Y[1] + 1.4))
    foot(ax, [edge(US, 'b'), edge(AL, 't')], 'zeroone', 'many', 'acknowledges', (X[0] + 6, 58))
    foot(ax, [edge(PE, 'l'), edge(PL, 'r')], 'one', 'many', 'traced by', (24.5, Y[2] + 1.4))
    foot(ax, [edge(PE, 'r'), edge(SS, 'l')], 'one', 'many', 'scans', (49.5, Y[2] + 1.4))
    foot(ax, [edge(ST, 'b'), (X[3], Y[2]), edge(SS, 'r')], 'one', 'many', 'receives', (X[3] + 4, 32))
    foot(ax, [(X[1] - 5, Y[2] - 4.9), (X[0] + 9.5, Y[3])], 'one', 'many', 'opens', (20, 12))
    foot(ax, [edge(PE, 'b'), edge(EM, 't')], 'one', 'many', 'described by', (X[1] + 6.5, 15.5))
    foot(ax, [(X[0] + 4, Y[1] - 5.75), (X[1] - 5, Y[2] + 4.9)], 'many', 'zeroone', 'about', (22, 34))
    save(fig, 'fig4_9.png')

# ===================== 4.10 relational schema =====================
def tbl(ax, x, y, w, name, cols):
    lh = 1.6; h = 2.6 + lh * len(cols)
    ax.add_patch(Rectangle((x, y - h), w, h, fc='white', ec=NAVY, lw=1))
    ax.add_patch(Rectangle((x, y - 2.6), w, 2.6, fc=NAVY, ec=NAVY))
    ax.text(x + w / 2, y - 1.3, name, ha='center', va='center', fontsize=7, weight='bold', color='white')
    for i, (k, c, t) in enumerate(cols):
        yy = y - 2.6 - lh * (i + .5)
        if i % 2: ax.add_patch(Rectangle((x, yy - lh / 2), w, lh, fc='#F3F6FB', ec='none'))
        ax.text(x + .5, yy, k, fontsize=5.6, va='center', weight='bold', color='#7a4a00')
        ax.text(x + 4.4, yy, c, fontsize=5.9, va='center')
        ax.text(x + w - .5, yy, t, fontsize=5.6, va='center', ha='right', color='#555')
    return y - h
if not ONLY or '410' in ONLY:
    fig, ax = new(10, 8.6, 100, 86)
    W = 23.5; cx = [1, 26, 51, 76]
    b = tbl(ax, cx[0], 85, W, 'event', [('PK', 'id', 'uuid'), ('', 'name', 'varchar(120)'), ('', 'venue_name', 'varchar(120)'), ('', 'starts_at', 'timestamptz'), ('', 'ends_at', 'timestamptz'), ('', 'retention_days', 'int')])
    b = tbl(ax, cx[0], b - 2.5, W, 'zone', [('PK', 'id', 'varchar(8)'), ('FK', 'event_id → event', 'uuid'), ('', 'name', 'varchar(60)'), ('', 'polygon', 'jsonb'), ('', 'capacity', 'int')])
    b = tbl(ax, cx[0], b - 2.5, W, 'zone_role', [('PK FK', 'zone_id → zone', 'varchar(8)'), ('PK', 'role', 'role_enum')])
    tbl(ax, cx[0], b - 2.5, W, 'door', [('PK', 'id', 'varchar(8)'), ('FK', 'zone_a → zone', 'varchar(8)'), ('FK', 'zone_b → zone', 'varchar(8)'), ('', 'x, y', 'real')])
    b = tbl(ax, cx[1], 85, W, 'camera', [('PK', 'id', 'varchar(8)'), ('FK', 'event_id → event', 'uuid'), ('', 'name', 'varchar(60)'), ('', 'rtsp_url', 'text'), ('', 'homography', 'real[9]'), ('', 'coverage', 'jsonb'), ('', 'reproj_error_m', 'real')])
    b = tbl(ax, cx[1], b - 2.5, W, 'station', [('PK', 'id', 'varchar(8)'), ('FK', 'zone_id → zone', 'varchar(8)'), ('', 'x, y', 'real'), ('', 'key_enc', 'bytea'), ('', 'key_version', 'int'), ('', 'last_seen_at', 'timestamptz')])
    tbl(ax, cx[1], b - 2.5, W, 'app_user', [('PK', 'id', 'serial'), ('UQ', 'username', 'varchar(40)'), ('', 'password_hash', 'varchar(72)'), ('', 'role', 'user_role_enum'), ('', 'created_at', 'timestamptz')])
    b = tbl(ax, cx[2], 85, W, 'person', [('PK', 'id', 'uuid'), ('FK', 'event_id → event', 'uuid'), ('UQ', 'ticket_id', 'varchar(40)'), ('', 'role', 'role_enum'), ('', 'consent_at', 'timestamptz'), ('', 'enrolled_at', 'timestamptz')])
    b = tbl(ax, cx[2], b - 2.5, W, 'session', [('PK', 'id', 'uuid'), ('FK', 'person_id → person', 'uuid'), ('', 'token_hash', 'char(64)'), ('', 'device_os', 'varchar(20)'), ('', 'started_at', 'timestamptz'), ('', 'ended_at', 'timestamptz')])
    tbl(ax, cx[2], b - 2.5, W, 'embedding', [('PK', 'id', 'bigserial'), ('FK', 'person_id → person', 'uuid'), ('', 'vector', 'bytea (512 × f32)'), ('', 'quality', 'real'), ('', 'created_at', 'timestamptz')])
    b = tbl(ax, cx[3], 85, W, 'position_log', [('PK', 'id', 'bigserial'), ('FK', 'person_id → person', 'uuid'), ('FK', 'zone_id → zone', 'varchar(8)'), ('', 't', 'timestamptz'), ('', 'x, y', 'real'), ('', 'source', 'source_enum'), ('', 'confidence', 'real')])
    b = tbl(ax, cx[3], b - 2.5, W, 'station_scan', [('PK', 'id', 'bigserial'), ('FK', 'person_id → person', 'uuid'), ('FK', 'station_id → station', 'varchar(8)'), ('', 'window', 'bigint'), ('', 'accepted', 'boolean'), ('', 't', 'timestamptz'), ('UQ', '(person, station, window)', '')])
    tbl(ax, cx[3], b - 2.5, W, 'alert', [('PK', 'id', 'bigserial'), ('FK', 'event_id → event', 'uuid'), ('FK', 'person_id → person', 'uuid null'), ('FK', 'zone_id → zone', 'varchar(8) null'), ('', 'kind', 'alert_kind_enum'), ('', 'severity', 'smallint'), ('', 'evidence', 'jsonb'), ('', 'raised_at', 'timestamptz'), ('FK', 'ack_by → app_user', 'int null'), ('', 'ack_at, resolved_at', 'timestamptz')])
    save(fig, 'fig4_10.png')

# ===================== 4.11 AI pipeline =====================
if not ONLY or '411' in ONLY:
    fig, ax = new(10, 6.2, 100, 62)
    ax.add_patch(Rectangle((0.5, 33), 99, 28, fc='#FBFCFE', ec='#8EAADB', lw=1, ls='--')); ax.text(1.5, 59, 'Offline: build and validate models (between events)', fontsize=8, weight='bold', color='#1F4E79')
    ax.add_patch(Rectangle((0.5, 1), 99, 29, fc='#FBFEFC', ec='#7FB89A', lw=1, ls='--')); ax.text(1.5, 2.5, 'Online: run at the venue (during an event)', fontsize=8, weight='bold', color='#1D6B4F')
    S = [('Data sources', ['CrowdHuman,', 'Market-1501, MSMT17,', 'venue frames']), ('Labelling', ['boxes in CVAT,', 'gate-lane ID pairs']), ('Preprocessing', ['640 px, augmentation;', '256×128 Re-ID crops']),
         ('Training', ['YOLO11 fine-tune,', 'OSNet fine-tune']), ('Evaluation', ['mAP, IDF1/HOTA,', 'Rank-1, zone acc.']), ('Model registry', ['versioned weights', '+ metrics (DVC)'])]
    for i, (t, l) in enumerate(S):
        box(ax, 1.5 + i * 16.4, 38, 14.6, 15, t, l, fc=BLUE, lfs=6.6, fs=8)
        if i: arr(ax, (1.5 + i * 16.4 - 1.8, 45.5), (1.5 + i * 16.4 - .1, 45.5))
    O = [('Export', ['ONNX → TensorRT', 'FP16 engines'], ORANGE), ('Vision workers', ['detect, track,', 'embed, project'], ORANGE), ('Fusion', ['EKF + zone HMM', '(simulator-tuned)'], GREEN),
         ('Rules & panel', ['alerts, live map', 'occupancy'], GREEN), ('Monitoring', ['FPS, latency, GPU', 'temp, match scores'], GREYF)]
    for i, (t, l, c) in enumerate(O):
        box(ax, 1.5 + i * 19.8, 7, 16.5, 14, t, l, fc=c, lfs=6.6, fs=8)
        if i: arr(ax, (1.5 + i * 19.8 - 3.2, 14), (1.5 + i * 19.8 - .1, 14))
    poly(ax, [(92, 37.6), (92, 31.5), (9.8, 31.5), (9.8, 21.4)], 'deploy approved version', (50, 31.5))
    poly(ax, [(96, 21.4), (96, 34.5), (8.8, 34.5), (8.8, 37.6)], 'hard cases and new labelled frames → retraining', (52, 34.5))
    box(ax, 52, 54.6, 44, 4, 'Simulator: tunes EKF / HMM parameters before pilots', fc=GREEN, ec='#1D6B4F', fs=7, tc='#1D6B4F')
    save(fig, 'fig4_11.png')

if not ONLY or '412' in ONLY:
    seq('fig4_12.png', ['IP camera', 'Vision worker', 'TensorRT\nmodels', 'Redis', 'Fusion +\nrules', 'API → panel'], [
        (0, 1, 'RTSP frame'),
        (1, 1, 'decode + resize (≈ 8 ms)'),
        (1, 2, 'batch of frames from all cameras'),
        (2, 1, 'boxes (detector ≈ 18 ms / batch)', 'ret'),
        (1, 1, 'BoT-SORT update (≈ 3 ms)'),
        (1, 2, 'crops of new / uncertain tracks'),
        (2, 1, '512-d embeddings (≈ 8 ms)', 'ret'),
        (1, 1, 'foot point × H, gallery match (≈ 2 ms)'),
        (1, 3, 'publish sightings (≈ 1 ms)'),
        (3, 4, 'sightings', 'ret'),
        (4, 4, 'EKF update, HMM, rules (≈ 3 ms)'),
        (4, 3, 'publish positions / alerts'),
        (3, 5, 'positions batched at 2 Hz; alerts at once (≤ 500 ms)'),
    ], note='Budgeted latencies for a laptop RTX GPU with 4 cameras; end-to-end target ≤ 2 s (NFR-01). Values to be replaced by measurements in Chapter 5.')

# ===================== 4.13 navigation map =====================
if not ONLY or '413' in ONLY:
    fig, ax = new(10, 6.6, 100, 66)
    ax.add_patch(Rectangle((0.5, 1), 63, 63, fc='#FBFCFE', ec='#8EAADB', lw=1, ls='--')); ax.text(1.5, 62, 'Operations panel (web)', fontsize=8.5, weight='bold', color='#1F4E79')
    ax.add_patch(Rectangle((66, 1), 33.5, 63, fc='#FBFEFC', ec='#7FB89A', lw=1, ls='--')); ax.text(67, 62, 'Mobile app', fontsize=8.5, weight='bold', color='#1D6B4F')
    sc = lambda x, y, t, c=BLUE, w=15: box(ax, x, y, w, 6, t, fc=c, fs=7.4)
    sc(2, 52, 'Login', GREYF)
    sc(24, 52, 'Live operations', ORANGE, 17)
    sc(2, 38, 'Person detail'); sc(23, 38, 'Camera view'); sc(44, 38, 'Alert detail')
    sc(24, 24, 'Setup (hub)', ORANGE, 17)
    sc(2, 10, 'Zones & rules'); sc(18, 10, 'Calibration'); sc(34, 10, 'Stations'); sc(50, 6, 'Users', w=12)
    sc(46, 52, 'Reports', w=15)
    arr(ax, (17, 55), (24, 55))
    arr(ax, (41, 55), (46, 55), both=True)
    arr(ax, (28, 52), (12, 44.4), both=True); arr(ax, (32.5, 52), (30.5, 44.4), both=True); arr(ax, (38, 52), (50, 44.4), both=True)
    poly(ax, [(51, 38), (51, 35), (9.5, 35), (9.5, 37.6)], 'Locate', (30, 35))
    poly(ax, [(41.2, 53.5), (61.8, 53.5), (61.8, 27), (41.2, 27)], 'organizer\nonly', (61.8, 31), head=True)
    poly(ax, [(24, 27), (21, 27), (21, 46), (24, 53.5)], 'back to Live', (17.5, 32), head=True)
    arr(ax, (28, 24), (9.5, 16.4), both=True); arr(ax, (31, 24), (25.5, 16.4), both=True); arr(ax, (35.5, 24), (41.5, 16.4), both=True); arr(ax, (40, 24), (56, 12.4), both=True)
    s2 = lambda x, y, t, c=GREEN: box(ax, x, y, 26, 6, t, fc=c, ec='#1D6B4F', fs=7.4, tc='#1D6B4F')
    s2(70, 52, 'Install link / open app', GREYF); s2(70, 42, 'Consent'); s2(70, 32, 'Ticket scan & enrollment'); s2(70, 20, 'Tracking status (home)', ORANGE); s2(70, 8, 'Station scanner')
    arr(ax, (83, 52), (83, 48.4)); arr(ax, (83, 42), (83, 38.4)); arr(ax, (83, 32), (83, 26.4), 'enrolled', (5, 0))
    arr(ax, (80, 20), (80, 14.4), both=True)
    poly(ax, [(96.4, 23), (98.4, 23), (98.4, 9), (96.4, 9)], '', None, head=False)
    ax.text(83, 3.5, 'End session → exit app', fontsize=6.8, ha='center', style='italic')
    arr(ax, (90, 20), (90, 6.0) if False else (90, 14.4), 'end', (3, 0))
    save(fig, 'fig4_13.png')
print('ok')
