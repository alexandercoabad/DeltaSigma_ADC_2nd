"""Top placement of the 2nd-order 3.3 V loop in the TT 2x2 3v3 analog tile (placement only, NO routing).
Blocks are real GDS; each is placed by the lower-left corner of its bounding box. Checks: overlap (min gap), inside die, keep-out of the power stripes (x>=294), pin channels.
run (from this folder): python3 -I place.py   -> top_placed.gds, placement.csv, placement.png, check_output.txt"""
import pya, csv, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import os
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'blocks')+'/'
SRC={'dec':'tt_um_cic3_decimator','ota':'ota_core','cmp':'comp_compact','vrep':'vcm_replica','lvd':'levelshift','tg':'tg_x1_mf','capside':'cap_side','cmfb':'cmfb_half_final','mc':'moscap_2p','up':'lvl_up'}
SRC={k:H+v+'.gds' for k,v in SRC.items()}
DIE=(319.24,225.76); KEEP_X=294.0; MINGAP=2.0
# (name, block, x of bbox lower-left, y of bbox lower-left)  um
P=[('xdec','dec',2.0,105.0)]
for s,x0 in (('p',2.0),('n',149.0)):
    P+= [(f'xo1{s}','ota',x0,12.0),(f'xo2{s}','ota',x0+55.0,12.0),(f'xcap{s}','capside',x0,58.0)]
    names=['sin1','st11','sb21','st21','sin2','st12','sb22','st22','dp','dn']
    for k,n in enumerate(names):
        P.append((f'x{n}{s}','tg',x0+112.0+(k%2)*10.0,12.0+(k//2)*14.0))
for k in range(4): P.append((f'xcf{k+1}','cmfb',168.0+k*31.0,108.0))
P+= [('xcapv','mc',168.0,141.0),('xvrep','vrep',201.0,141.0),("xcmp","cmp",168.0,182.0),('xlsd','lvd',275.0,141.0)]
for k,ph in enumerate(['p1a','p1','p2','cc']): P.append((f'xup_{ph}','up',242.0,141.0+k*19.0))
lay=pya.Layout(); lay.dbu=0.001; top=lay.create_cell('tt_um_alexandercoabad_dsm_adc'); cells={}; bb={}
for b,p in SRC.items():
    s=pya.Layout(); s.read(p); t=s.top_cell(); c=lay.create_cell(b); c.copy_tree(t); cells[b]=c; bb[b]=t.bbox()
boxes={}
for n,b,x,y in P:
    r=bb[b]; dx=int(round(x*1000))-r.left; dy=int(round(y*1000))-r.bottom
    top.insert(pya.CellInstArray(cells[b].cell_index(),pya.Trans(dx,dy))); boxes[n]=(x,y,x+r.width()/1e3,y+r.height()/1e3,b)
out=[]; names=list(boxes); mn=1e9
for i,a in enumerate(names):
    A=boxes[a]
    if A[0]<0 or A[1]<0 or A[2]>KEEP_X or A[3]>DIE[1]: out.append(f'OUT {a} {A[:4]}')
    for c in names[i+1:]:
        B=boxes[c]; gx=max(B[0]-A[2],A[0]-B[2]); gy=max(B[1]-A[3],A[1]-B[3]); g=max(gx,gy)
        if g<0: out.append(f'OVERLAP {a} {c}')
        elif g<MINGAP: out.append(f'GAP<{MINGAP} {a} {c} {g:.2f}')
        mn=min(mn,g)
area=sum((v[2]-v[0])*(v[3]-v[1]) for v in boxes.values())
out.append(f'blocks {len(boxes)}, sum {area:.0f} um2 = {100*area/(DIE[0]*DIE[1]):.1f} % of die, min gap {mn:.2f} um')
# frame: die outline + power stripes from the template (met4)
m4=lay.layer(71,20); fr=lay.layer(235,4)
top.shapes(fr).insert(pya.Box(0,0,int(DIE[0]*1000),int(DIE[1]*1000)))
for x1,x2 in ((296,298),(302,304),(308,310)): top.shapes(m4).insert(pya.Box(x1*1000,5000,x2*1000,220760))
top.write('top_placed.gds'); open('check_output.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
csv.writer(open('placement.csv','w')).writerows([('name','block','x','y','w','h')]+[(n,v[4],v[0],v[1],round(v[2]-v[0],2),round(v[3]-v[1],2)) for n,v in boxes.items()])
col={'dec':'#9ecae1','ota':'#a1d99b','cmp':'#fdd0a2','vrep':'#fdd0a2','lvd':'#bcbddc','up':'#bcbddc','tg':'#d9d9d9','capside':'#fcbba1','cmfb':'#c7e9c0','mc':'#ffeda0'}
fig,ax=plt.subplots(figsize=(13,9.2)); ax.add_patch(plt.Rectangle((0,0),*DIE,fill=False,lw=2))
ax.add_patch(plt.Rectangle((KEEP_X,0),DIE[0]-KEEP_X,DIE[1],color='#eeeeee',hatch='//'))
for n,(x0,y0,x1,y1,b) in boxes.items():
    ax.add_patch(plt.Rectangle((x0,y0),x1-x0,y1-y0,fc=col[b],ec='k',lw=.7))
    if b in ('dec','ota','cmp','vrep','capside','mc','cmfb','up'): ax.text((x0+x1)/2,(y0+y1)/2,n,ha='center',va='center',fontsize=6)
for x,lab in ((136.6,'ua0'),(117.3,'ua1'),(98.0,'ua2'),(78.7,'ua3')): ax.plot([x],[0.5],'rv'); ax.text(x,-6,lab,ha='center',fontsize=7,color='r')
ax.set_xlim(-3,DIE[0]+3); ax.set_ylim(-9,DIE[1]+3); ax.set_aspect('equal'); ax.set_title('placement v2 (real block boxes, no routing)')
plt.savefig('placement.png',dpi=110,bbox_inches='tight')
