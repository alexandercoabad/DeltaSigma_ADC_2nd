"""usage: run_case.py <name> <sc> <corner> <temp_C>   (env NN, MM: tone = fs/NN*MM; default 1024 / 1 = 1 kHz at 1.024 MHz)"""
import sys, json, swtb
name,sc,corner,temp=sys.argv[1],float(sys.argv[2]),sys.argv[3],float(sys.argv[4])
hd2,hd3,rest,step=swtb.run(name,sc=sc,corner=corner,temp=temp)
r=dict(name=name,sc=sc,corner=corner,temp=temp,HD2_dBc=hd2,HD3_dBc=hd3,rest_dBc=rest,max_step_V=step)
print(json.dumps(r)); open(name+".json","w").write(json.dumps(r))
