"""2x2 3v3 tile floorplan v0 for the second-order loop (caps set E, vcm 10 pF, OTA_SCALE 0.5 layout).
Real bounding boxes for the blocks that exist (GDS from the first-order 3.3 V tile and the CIC3 1x1 macro); PLACEHOLDER rectangles (area from the budget) for blocks without layout.
Run: python3 floorplan_v0.py   -> floorplan_v0.png, floorplan_v0.json, prints overlap and area check."""
import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
DIE=(319.24,225.76); KEEPOUT_X=294.0   # power stripes VGND/VDPWR/VAPWR at x 296..310 in the first-order tile
# name: (w,h,kind)   kind: real = GDS bbox, ph = placeholder
B={ 'dec':(161.0,111.52,'real'), 'ota':(50.93,41.11,'real'), 'cmp':(69.91,38.63,'real'), 'vrep':(25.74,37.19,'real'),
    'ls':(12.29,16.93,'real'), 'capside':(78.0,46.0,'ph'), 'capvcm':(124.0,58.0,'ph'), 'tg':(9.0,10.0,'ph'), 'rcm':(30.0,11.0,'ph'), 'cmfb':(20.0,22.0,'ph')}
E_=[]
def put(n,b,x,y): E_.append([n,b,x,y])
put('xdec','dec',0.0,100.45)
for k in range(4): put(f'xota{k+1}','ota',6+k*54.0,6.0)               # OTA row
put('xcapp','capside',6.0,52.0); put('xcapn','capside',88.0,52.0)        # Cs1,Ci1,Cs2,Ci2 per side
put('xcapv','capvcm',170.0,48.0)                                         # vcm capacitor 10 pF
for k in range(20): put(f'xtg{k+1}','tg',224.0+(k%7)*10.0,6.0+(k//7)*12.0)   # 20 transmission gates (10 per side)
put('xcmp','cmp',170.0,112.0); put('xvrep','vrep',246.0,112.0)
for k in range(8): put(f'xls{k+1}','ls',166.0+k*14.0,154.0)             # 6 clock phases + cc up, comparator out down
for k in range(4): put(f'xcmfb{k+1}','cmfb',170.0+k*24.0,174.0)
for k in range(8): put(f'xrcm{k+1}','rcm',170.0+(k%4)*30.0,199.0+(k//4)*11.0)   # 8 x 1 MOhm CMFB sense resistors (placeholder)
boxes={}
for n,b,x,y in E_:
    w,h,k=B[b]; boxes[n]=(x,y,x+w,y+h,b,k)
bad=[]
names=list(boxes)
for i in range(len(names)):
    a=boxes[names[i]]
    if a[0]<0 or a[1]<0 or a[2]>KEEPOUT_X or a[3]>DIE[1]-4: bad.append(('OUT',names[i],a[:4]))
    for j in range(i+1,len(names)):
        c=boxes[names[j]]
        if a[0]<c[2] and c[0]<a[2] and a[1]<c[3] and c[1]<a[3]: bad.append(('OVERLAP',names[i],names[j]))
area=sum((v[2]-v[0])*(v[3]-v[1]) for v in boxes.values()); real=sum((v[2]-v[0])*(v[3]-v[1]) for v in boxes.values() if v[5]=='real')
print('blocks',len(boxes),'sum of block areas %.0f um2 = %.1f %% of the tile (real %.0f, placeholder %.0f)'%(area,100*area/(DIE[0]*DIE[1]),real,area-real))
print('problems:',bad or 'none')
col={'dec':'#9ecae1','ota':'#a1d99b','cmp':'#fdd0a2','vrep':'#fdd0a2','ls':'#bcbddc','capside':'#fcbba1','capvcm':'#fcbba1','tg':'#d9d9d9','rcm':'#ffeda0','cmfb':'#c7e9c0'}
fig,ax=plt.subplots(figsize=(13,9.2)); ax.add_patch(plt.Rectangle((0,0),*DIE,fill=False,lw=2))
ax.add_patch(plt.Rectangle((KEEPOUT_X,0),DIE[0]-KEEPOUT_X,DIE[1],color='#eeeeee',hatch='//',fill=True)); ax.text(296,100,'power stripes\nVGND VDPWR VAPWR',rotation=90,fontsize=7)
for n,(x0,y0,x1,y1,b,k) in boxes.items():
    ax.add_patch(plt.Rectangle((x0,y0),x1-x0,y1-y0,fc=col[b],ec='k' if k=='real' else 'r',ls='-' if k=='real' else '--',lw=.8))
    if b in ('dec','ota','cmp','vrep','capside','capvcm'): ax.text((x0+x1)/2,(y0+y1)/2,n+('\n(real)' if k=='real' else '\n(placeholder)'),ha='center',va='center',fontsize=7)
ax.set_xlim(-3,DIE[0]+3); ax.set_ylim(-3,DIE[1]+3); ax.set_aspect('equal'); ax.set_title('2x2 3v3 tile, floorplan v0 (black = real GDS box, red dashed = placeholder)\nua[7:0] pins on the bottom edge, digital pins on the top edge')
plt.savefig('floorplan_v0.png',dpi=110,bbox_inches='tight')
json.dump({n:{'x':v[0],'y':v[1],'w':v[2]-v[0],'h':v[3]-v[1],'block':v[4],'kind':v[5]} for n,v in boxes.items()},open('floorplan_v0.json','w'),indent=1)
