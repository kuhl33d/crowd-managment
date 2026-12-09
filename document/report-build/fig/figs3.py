import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle, Polygon, Circle
plt.rcParams['font.family'] = 'DejaVu Serif'
NAVY = '#1F3864'; GREY = '#444'

def arrow(ax, x1, y1, x2, y2, t='', off=(0, 0), both=False, fs=7.8, rad=0.0):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<|-|>' if both else '-|>', color=GREY, lw=1.2, connectionstyle=f'arc3,rad={rad}'))
    if t:
        ax.text((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], t, ha='center', va='center', fontsize=fs, color='#333',
                style='italic', bbox=dict(fc='white', ec='none', pad=1.2))

def ent(ax, x, y, w, h, t, fc='#EAF2FB'):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=NAVY, lw=1.4))
    ax.text(x, y, t, ha='center', va='center', fontsize=9.5, weight='bold', color=NAVY)

# ---------------- Figure 3.1 context diagram ----------------
fig, ax = plt.subplots(figsize=(10, 6.6), dpi=200); ax.set_xlim(0, 100); ax.set_ylim(0, 66); ax.axis('off')
ax.add_patch(Circle((50, 33), 13, fc='#E8F5EE', ec='#1D6B4F', lw=1.8))
ax.text(50, 35, 'Crowd-Aware\nTracking System', ha='center', va='center', fontsize=12, weight='bold', color='#1D6B4F')
ax.text(50, 27.5, '(process 0)', ha='center', fontsize=8.5, color='#1D6B4F')
ent(ax, 12, 56, 20, 8, 'Attendee\n(mobile app)')
ent(ax, 88, 56, 20, 8, 'Security\noperator')
ent(ax, 12, 10, 20, 8, 'CCTV cameras')
ent(ax, 88, 10, 20, 8, 'Organizer /\nadministrator')
ent(ax, 12, 33, 20, 8, 'Checkpoint\nstations (ESP32)')
ent(ax, 88, 33, 20, 8, 'Ticketing\nsystem')
import math
def pair(p, q, t_in, t_out, side=1):
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1; n = math.hypot(dx, dy); ox, oy = -dy / n * 1.3, dx / n * 1.3
    arrow(ax, x1 + ox, y1 + oy, x2 + ox, y2 + oy); arrow(ax, x2 - ox, y2 - oy, x1 - ox, y1 - oy)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ax.text(mx + ox * 4.2, my + oy * 4.2, t_in, ha='center', va='center', fontsize=7.8, style='italic', color='#333')
    ax.text(mx - ox * 4.2, my - oy * 4.2, t_out, ha='center', va='center', fontsize=7.8, style='italic', color='#333')
pair((22, 52), (40, 41), 'QR scan, step\n& heading data', 'session token,\nscan result')
pair((22, 33), (37, 33), 'heartbeat', 'key rotation')
arrow(ax, 20, 14, 40, 25, 'RTSP video', off=(-3, 2))
arrow(ax, 78, 33, 63, 33, 'ticket ID, role', off=(0, 2.2))
pair((60, 41), (78, 52), 'live map, alerts,\ncamera views', 'acknowledge,\nlocate person')
pair((60, 25), (78, 14), 'occupancy\nreports', 'zones, rules,\ncalibration')
plt.savefig('fig3_1.png', bbox_inches='tight', facecolor='white'); plt.close()

# ---------------- Figure 3.2 wireframe ----------------
fig, ax = plt.subplots(figsize=(10, 6.4), dpi=200); ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis('off')
L = '#9AA5A1'; F = '#F4F6F5'
def wb(x, y, w, h, t='', fc=F, fs=8, c='#555', bold=False, ha='center'):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=L, lw=1))
    if t: ax.text(x + (w / 2 if ha == 'center' else 1.2), y + h / 2, t, ha=ha, va='center', fontsize=fs, color=c, weight='bold' if bold else 'normal')
wb(0, 54, 100, 10, fc='#00463C')
ax.text(2, 60.5, 'Live operations', color='white', fontsize=12, weight='bold'); ax.text(2, 56.6, 'Pilot Hall · 6 cameras · 3 QR stations', color='#cfe', fontsize=7.5)
wb(78, 57.5, 9, 4, 'Live', fc='#E6F5C8', fs=8, c='#00463C', bold=True); wb(88, 57.5, 9, 4, 'Setup', fc='#00463C', fs=8, c='white')
for i, (v, l) in enumerate([('148', 'Inside'), ('84%', 'Fixed'), ('23', 'Blind spots'), ('91%', 'Confidence'), ('2', 'Alerts')]):
    ax.text(31 + i * 9.2, 60.2, v, color='white', fontsize=10, weight='bold'); ax.text(31 + i * 9.2, 57.2, l, color='#cfe', fontsize=6.2)
wb(0, 50, 100, 3.2, '[Running] [4x speed] [Ground truth] [CCTV floor texture]          controls', fc='white', fs=7, ha='left')
wb(0, 17, 62, 32, fc='white'); ax.text(1.2, 47, 'Floor minimap', fontsize=8.5, weight='bold', color='#333')
for (x, y, w, h, n, hatch) in [(2, 19, 15, 11, 'Lobby', ''), (17, 19, 30, 19, 'Main Hall', ''), (2, 30, 15, 15, 'Corridor', ''), (47, 19, 13, 11, 'Food Court', ''),
                               (47, 30, 13, 15, 'VIP', '//'), (17, 38, 17, 7, 'Backstage', '//'), (34, 38, 13, 7, 'Control', 'xx')]:
    ax.add_patch(Rectangle((x, y), w, h, fc='#F8FBF9', ec='#333', lw=1.2, hatch=hatch))
    ax.text(x + 0.8, y + 0.8, n, fontsize=6.5, color='#333', bbox=dict(fc='white', ec='none', pad=.6))
import random; random.seed(3)
for _ in range(55):
    ax.add_patch(Circle((random.uniform(18, 46), random.uniform(20, 37)), .45, fc='#1D8A6B', ec='none'))
for _ in range(6):
    ax.add_patch(Circle((random.uniform(3, 16), random.uniform(31, 44)), .55, fc='none', ec='#1D8A6B', lw=1))
ax.add_patch(Circle((39, 41.5), .6, fc='#FF6F59', ec='none')); ax.add_patch(Circle((39, 41.5), 1.5, fc='none', ec='#FF6F59', lw=1.2))
wb(64, 33, 36, 16, fc='white'); ax.text(65.2, 47, 'Alerts', fontsize=8.5, weight='bold', color='#333')
for i, (c, t) in enumerate([('#FF6F59', 'Trespass: P-1047 in Control Room'), ('#B86E00', 'Near capacity: Food Court 79 / 90'), ('#9AA5A1', 'Low confidence: P-1132 · scan at S1')]):
    ax.add_patch(Circle((66.3, 43.5 - i * 3.6), .6, fc=c, ec='none')); ax.text(67.8, 43.5 - i * 3.6, t, fontsize=6.4, va='center', color='#333')
    wb(94, 42.3 - i * 3.6, 5, 2.4, 'Ack', fs=5.6)
wb(64, 17, 36, 15, fc='white'); ax.text(65.2, 30, 'Zone occupancy', fontsize=8.5, weight='bold', color='#333')
for i, (n, r) in enumerate([('Lobby', .3), ('Main Hall', .4), ('Corridor', .2), ('Food Court', .88), ('VIP Lounge', .5)]):
    ax.text(65.2, 27.4 - i * 2.2, n, fontsize=6, va='center'); ax.add_patch(Rectangle((75, 26.8 - i * 2.2), 20 * r, 1.2, fc='#B86E00' if r > .85 else '#1D8A6B', ec='none'))
    ax.add_patch(Rectangle((75, 26.8 - i * 2.2), 20, 1.2, fc='none', ec=L, lw=.6))
for i in range(6):
    wb(i * 16.8, 1, 15.8, 14.5, fc='#1A201E'); ax.text(i * 16.8 + 1, 13.6, f'C{i} · camera', fontsize=6, color='#cfd8d4')
    ax.add_patch(Polygon([(i * 16.8 + 1.5, 3), (i * 16.8 + 14.3, 3), (i * 16.8 + 10.5, 10), (i * 16.8 + 5.3, 10)], fc='#56605B', ec='none'))
    for k in range(3):
        bx = i * 16.8 + 4 + k * 3; ax.add_patch(Rectangle((bx, 4 + k * 1.5), 1.2, 3 - k * .6, fc='none', ec='#6BE3B8', lw=.9))
ax.text(50, -1.6, 'Camera tiles with detections', ha='center', fontsize=7, color='#555')
plt.savefig('fig3_2.png', bbox_inches='tight', facecolor='white'); plt.close()

# ---------------- Figure 3.3 use case diagram ----------------
fig, ax = plt.subplots(figsize=(10, 7.6), dpi=200); ax.set_xlim(0, 100); ax.set_ylim(0, 76); ax.axis('off')
ax.add_patch(Rectangle((22, 2), 56, 72, fc='#FBFCFD', ec=NAVY, lw=1.4)); ax.text(50, 71.5, 'Crowd-Aware Tracking System', ha='center', fontsize=10.5, weight='bold', color=NAVY)
def actor(x, y, n):
    ax.add_patch(Circle((x, y + 4.2), 1.3, fc='white', ec='#222', lw=1.3))
    ax.plot([x, x], [y + 2.9, y - 0.5], c='#222', lw=1.3); ax.plot([x - 2.2, x + 2.2], [y + 1.9, y + 1.9], c='#222', lw=1.3)
    ax.plot([x, x - 1.8], [y - 0.5, y - 3.3], c='#222', lw=1.3); ax.plot([x, x + 1.8], [y - 0.5, y - 3.3], c='#222', lw=1.3)
    ax.text(x, y - 5.6, n, ha='center', fontsize=8.8, weight='bold')
    return (x, y + 1)
UC = {}
def uc(k, x, y, t):
    ax.add_patch(Ellipse((x, y), 25, 5.6, fc='#EAF2FB', ec=NAVY, lw=1.1)); ax.text(x, y, t, ha='center', va='center', fontsize=7.6)
    UC[k] = (x, y)
L1 = [('UC01', 'UC-01 Start session (app)'), ('UC02', 'UC-02 Enroll at entrance gate'), ('UC03', 'UC-03 Stream motion data'), ('UC04', 'UC-04 Scan checkpoint station')]
L2 = [('UC05', 'UC-05 Monitor live minimap'), ('UC06', 'UC-06 View camera feeds'), ('UC07', 'UC-07 Handle alert'), ('UC08', 'UC-08 Locate a person')]
L3 = [('UC09', 'UC-09 Configure zones & rules'), ('UC10', 'UC-10 Calibrate a camera'), ('UC11', 'UC-11 Manage stations'), ('UC12', 'UC-12 View occupancy report')]
for i, (k, t) in enumerate(L1): uc(k, 37, 64 - i * 7, t)
for i, (k, t) in enumerate(L2): uc(k, 63, 64 - i * 7, t)
for i, (k, t) in enumerate(L3): uc(k, 50, 30 - i * 7, t)
def link(a, k, dx):
    x, y = UC[k]; ax.plot([a[0], x + dx], [a[1], y], c='#555', lw=.9)
att = actor(8, 56, 'Attendee')
for k in ['UC01', 'UC02', 'UC03', 'UC04']: link(att, k, -12.5)
sec = actor(92, 56, 'Security operator')
for k in ['UC05', 'UC06', 'UC07', 'UC08']: link(sec, k, 12.5)
org = actor(92, 22, 'Organizer / admin')
for k in ['UC09', 'UC10', 'UC11', 'UC12']: link(org, k, 12.5)
ax.annotate('', xy=(92, 44.5), xytext=(92, 30), arrowprops=dict(arrowstyle='-|>', color='#222', lw=1.1, mutation_scale=14, fc='white'))
ax.text(93, 37.5, 'inherits', fontsize=7, style='italic', color='#333')
stn = actor(8, 21, 'Checkpoint\nstation')
link(stn, 'UC04', -12.5)
cam = actor(8, 36, 'CCTV camera')
link(cam, 'UC02', -12.5)
ax.annotate('', xy=(UC['UC01'][0], UC['UC01'][1] - 2.8), xytext=(UC['UC02'][0], UC['UC02'][1] + 2.8), arrowprops=dict(arrowstyle='-|>', ls='--', color='#555', lw=.9))
ax.text(38.5, 60.6, '«include»', fontsize=6.5, color='#555')
ax.annotate('', xy=(UC['UC07'][0], UC['UC07'][1] - 2.8), xytext=(UC['UC08'][0], UC['UC08'][1] + 2.8), arrowprops=dict(arrowstyle='-|>', ls='--', color='#555', lw=.9))
ax.text(64.5, 46.6, '«extend»', fontsize=6.5, color='#555')
plt.savefig('fig3_3.png', bbox_inches='tight', facecolor='white'); plt.close()

# ---------------- Figure 3.4 activity diagram ----------------
fig, ax = plt.subplots(figsize=(10, 11), dpi=200); ax.set_xlim(0, 100); ax.set_ylim(0, 110); ax.axis('off')
def act(x, y, t, w=24, h=5.4, fc='#EAF2FB'):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.2,rounding_size=2', fc=fc, ec=NAVY, lw=1.2))
    ax.text(x, y, t, ha='center', va='center', fontsize=8)
def dia(x, y, t='', s=3.2):
    ax.add_patch(Polygon([(x, y + s), (x + s * 1.4, y), (x, y - s), (x - s * 1.4, y)], fc='#FFF4E5', ec='#B26B00', lw=1.2))
    if t: ax.text(x + s * 1.6, y + s * .9, t, fontsize=7.5, color='#7a4a00')
def ln(pts, t='', at=None, arrow=True):
    xs, ys = zip(*pts); ax.plot(xs[:-1] if False else xs, ys, c=GREY, lw=1.1)
    if arrow: ax.annotate('', xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle='-|>', color=GREY, lw=1.1))
    if t: ax.text(at[0], at[1], t, fontsize=7.3, color='#333', style='italic', bbox=dict(fc='white', ec='none', pad=.8))
ax.add_patch(Circle((45, 106), 1.6, fc='#222'))
act(45, 98.5, 'Receive input event')
ln([(45, 104.4), (45, 101.2)])
dia(45, 91, 'input type?')
ln([(45, 95.8), (45, 94.2)])
# three branches
act(15, 82, 'Detect & track people\n(YOLO + BoT-SORT)'); act(45, 82, 'Validate session token'); act(75, 82, 'Verify signature &\ntime window')
ln([(40.5, 91), (15, 91), (15, 84.7)], 'video frame', (17, 92.2)); ln([(45, 87.8), (45, 84.7)], 'step packet', (46, 86.3)); ln([(49.5, 91), (75, 91), (75, 84.7)], 'QR scan', (63, 92.2))
act(15, 72, 'Project foot point to\nfloor (homography)'); ln([(15, 79.3), (15, 74.7)])
act(15, 62, 'Match to enrolled identity\n(OSNet + zone/time gate)'); ln([(15, 69.3), (15, 64.7)])
act(15, 52, 'EKF update\n(camera fix)', fc='#E8F5EE'); ln([(15, 59.3), (15, 54.7)])
act(45, 72, 'EKF predict\n(step length, heading)', fc='#E8F5EE'); ln([(45, 79.3), (45, 74.7)])
dia(75, 72, 'valid?'); ln([(75, 79.3), (75, 75.2)])
act(75, 62, 'EKF update\n(station position)', fc='#E8F5EE'); ln([(75, 68.8), (75, 64.7)], 'yes', (76, 66.8))
act(92, 72, 'Reject scan,\nlog attempt', w=14, fc='#FDECEA'); ln([(79.5, 72), (85, 72)], 'no', (81, 73.2))
# merge
ax.add_patch(Polygon([(45, 46), (47.5, 43.5), (45, 41), (42.5, 43.5)], fc='#FFF4E5', ec='#B26B00', lw=1.2))
ln([(15, 49.3), (15, 43.5), (42.5, 43.5)]); ln([(45, 69.3), (45, 46)]); ln([(75, 59.3), (75, 43.5), (47.5, 43.5)])
act(45, 35, 'HMM zone update\n(adjacency, missed detections)', w=30, fc='#E8F5EE'); ln([(45, 41), (45, 37.7)])
act(45, 25.5, 'Check rules: role allowed in zone?\nzone capacity? confidence?', w=34); ln([(45, 32.3), (45, 28.2)])
dia(45, 16.5, 'violation?'); ln([(45, 22.8), (45, 19.7)])
act(75, 16.5, 'Raise alert\n& notify panel', w=18, fc='#FDECEA'); ln([(49.5, 16.5), (66, 16.5)], 'yes', (56, 17.6))
act(45, 7, 'Publish position to panel'); ln([(45, 13.3), (45, 9.7)], 'no', (46, 11.5)); ln([(75, 13.8), (75, 7), (57, 7)])
ax.add_patch(Circle((20, 7), 1.8, fc='white', ec='#222', lw=1.2)); ax.add_patch(Circle((20, 7), 1.0, fc='#222'))
ln([(33, 7), (21.8, 7)])
plt.savefig('fig3_4.png', bbox_inches='tight', facecolor='white'); plt.close()
print('ok')
