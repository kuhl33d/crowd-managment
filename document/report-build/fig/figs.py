import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import datetime as dt, matplotlib.dates as md
plt.rcParams['font.family']='DejaVu Serif'
NAVY='#1F3864'
# ---- Figure 1.1 block diagram ----
fig,ax=plt.subplots(figsize=(10,6.2),dpi=200);ax.set_xlim(0,100);ax.set_ylim(0,62);ax.axis('off')
def box(x,y,w,h,title,lines,fc,ec=NAVY):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',fc=fc,ec=ec,lw=1.4))
    ax.text(x+w/2,y+h-2.6,title,ha='center',va='top',fontsize=10.5,weight='bold',color=NAVY)
    ax.text(x+w/2,y+h-6.6,'\n'.join(lines),ha='center',va='top',fontsize=8.3,color='#222',linespacing=1.35)
def arr(x1,y1,x2,y2,t='',dx=0,dy=1.2):
    ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',color='#444',lw=1.3))
    if t: ax.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,ha='center',va='bottom',fontsize=7.6,color='#444',style='italic',bbox=dict(fc='white',ec='none',pad=1))
box(1,44,22,16,'CCTV cameras',['RTSP IP cameras','incl. gate-lane camera'],'#EAF2FB')
box(1,23,22,16,'Attendee phones',['Flutter app','accelerometer + gyroscope','step + heading'],'#EAF2FB')
box(1,2,22,16,'ESP32 stations',['LCD with rotating','signed QR in blind zones'],'#EAF2FB')
box(37,40,27,20,'Vision service (GPU)',['YOLO detection','BoT-SORT tracking','OSNet Re-ID embeddings','homography → floor (x, y)'],'#FFF4E5','#B26B00')
box(37,6,27,28,'Fusion service',['identity gallery (QR ↔ appearance)','cross-camera association','per-person EKF (drift correction)','HMM over venue zones','rules engine: trespass, density'],'#E8F5EE','#1D6B4F')
box(74,30,25,22,'Operations panel',['2D minimap + CCTV texture','camera tiles','alerts and occupancy','setup: zones, calibration'],'#F3ECFA','#5B2C83')
box(74,4,25,18,'Data store',['identities and roles','venue model','event logs (time-limited)'],'#F2F2F2','#555')
arr(23.6,52,37,52,'video\nstreams',dy=0.8)
arr(23.6,31,37,24,'steps\n(WebSocket)',dy=1.8)
arr(23.6,10,37,13,'QR scan\n(via phone)',dy=-7.5)
arr(50.5,40,50.5,34.4,'sightings',dx=5.5,dy=-1.6)
arr(64.6,24,74,36,'positions,\nalerts',dx=0.6,dy=0.6)
arr(64.6,13,74,13,'logs',dy=0.6)
ax.text(86,56.5,'Organizers / security',ha='center',fontsize=9,weight='bold',color='#5B2C83')
arr(86,55.5,86,52.5)
plt.savefig('fig1_1.png',bbox_inches='tight',facecolor='white');plt.close()
# ---- Figure 1.2 Gantt ----
T=[('SRS & stakeholder discovery','2026-11-17','2026-11-30','#7F7F7F'),
('Sprint 0: environment & edge server','2026-12-01','2026-12-07','#2E75B6'),
('Sprint 1: detection & tracking','2026-12-08','2026-12-21','#2E75B6'),
('Sprint 2: Re-ID & QR binding','2026-12-22','2027-01-04','#2E75B6'),
('Sprint 3: Flutter app & ESP32 stations','2027-01-05','2027-01-18','#2E75B6'),
('Sprint 4: EKF + HMM fusion','2027-01-19','2027-02-01','#2E75B6'),
('Sprint 5: operations panel','2027-02-02','2027-02-15','#2E75B6'),
('Sprint 6: integration & pilot','2027-02-16','2027-03-01','#2E75B6'),
('Fusion simulator (parallel)','2026-12-08','2027-01-18','#1D8A6B'),
('Documentation & report','2026-11-17','2027-03-01','#B26B00')]
fig,ax=plt.subplots(figsize=(10,4.6),dpi=200)
D=lambda s:dt.datetime.strptime(s,'%Y-%m-%d')
for i,(n,a,b,c) in enumerate(T):
    ax.barh(i,(D(b)-D(a)).days+1,left=md.date2num(D(a)),color=c,height=.6)
for g,lab in [('2026-12-07','G0'),('2026-12-21','G1'),('2027-01-04','G2'),('2027-01-18','G3'),('2027-02-01','G4'),('2027-02-15','G5'),('2027-03-01','G6')]:
    x=md.date2num(D(g))+1;ax.axvline(x,color='#C00000',lw=.6,ls=':');ax.text(x,-1.0,'◆'+lab,ha='center',fontsize=7,color='#C00000')
ax.set_yticks(range(len(T)));ax.set_yticklabels([t[0] for t in T],fontsize=8.5);ax.invert_yaxis();ax.set_ylim(len(T)-.4,-1.5)
ax.xaxis.set_major_locator(md.WeekdayLocator(byweekday=md.TU,interval=2));ax.xaxis.set_major_formatter(md.DateFormatter('%d %b'));plt.xticks(fontsize=8)
ax.grid(axis='x',color='#ddd',lw=.5);ax.set_axisbelow(True)
for s in ['top','right']:ax.spines[s].set_visible(False)
plt.savefig('fig1_2.png',bbox_inches='tight',facecolor='white');plt.close()
