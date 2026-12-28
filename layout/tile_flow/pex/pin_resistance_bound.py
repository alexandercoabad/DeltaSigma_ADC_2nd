"""Upper bound on the series resistance of each ua pin net of tile.gds (flood met4-via3-met3 from the pin; squares = area / 0.35^2; 0.047 ohm/sq, 3.4 ohm per via3).  run: klayout -b -r pin_resistance_bound.py   (edit the two paths at the top)"""
import pya
l=pya.Layout(); l.read('/home/claude/u3/dsm_adc-main/layout/tile2x2/tile.gds'); top=l.top_cell()
L={n:l.find_layer(*k) for n,k in (('m3',(70,20)),('v3',(70,44)),('m4',(71,20)))}
R={n:pya.Region(top.begin_shapes_rec(i)).merged() for n,i in L.items()}
import re
D=open('/home/claude/u3/dsm_adc-main/def/tt_analog_2x2_3v3.def').read()
pins={}
for m in re.finditer(r'- (ua\[\d\]) \+ NET \S+ \+ DIRECTION (\w+).*?LAYER met4 \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)\s*\+ PLACED \( (\d+) (\d+) \)',D,re.S):
    n,d,x1,y1,x2,y2,px,py=m.groups(); px,py=int(px),int(py)
    pins[n]=pya.Box(px+int(x1),py+int(y1),px+int(x2),py+int(y2))
# flood met4 -> via3 -> met3 -> via3 -> met4 ; the clipped blocks' own metal is included (upper bound, merged shapes)
for n,b in sorted(pins.items()):
    own={'m3':pya.Region(),'m4':R['m4'].interacting(pya.Region(b))}
    ch=True
    while ch:
        ch=False
        hit=R['v3'].interacting(own['m4']+own['m3'])
        for a,bb in (('m4','m3'),('m3','m4')):
            h=R['v3'].interacting(own[a]); add=R[bb].interacting(h); new=(own[bb]+add).merged()
            if new.area()!=own[bb].area(): own[bb]=new; ch=True
    a3=own['m3'].area()/1e6; a4=own['m4'].area()/1e6; v=R['v3'].interacting(own['m3']).count()
    # squares: area / 0.35 um wire width / (0.35 um)  -> length/width
    sq=(a3+a4)/0.35/0.35
    print(n,'met3 %.0f um2 met4 %.0f um2 via3 %d  squares<=%.0f  R<=%.0f ohm (0.047/sq met3,met4; 3.4 ohm/via3)'%(a3,a4,v,sq,sq*0.047+v*3.4))
