"""Run the whole switch-width sweep in one go and write switch_results.md (also usable locally).
usage: SKY130PR=/path/to/skywater-pdk-libs-sky130_fd_pr python3 run_all.py [N] ; N = tone is fs/N (default 256, about 4 kHz; 1024 = 1 kHz, 4x slower)
Cases: widths 1, 2, 4, 8 at tt/27 C, ss/125 C and ff/-40 C. Each case runs in its own process with a timeout, so one hung ngspice run does not stop the rest
(the ss/125 C runs did not finish within 400 s in the sandbox; here the limit is CASE_TIMEOUT seconds, default 1800)."""
import os, sys, json, subprocess, itertools
N=sys.argv[1] if len(sys.argv)>1 else "256"
TO=int(os.environ.get("CASE_TIMEOUT",1800))
env=dict(os.environ,NN=N,MM="1")
rows=[]
for (corner,temp),sc in itertools.product([("tt",27),("ss",125),("ff",-40)],[1,2,4,8]):
    name=f"sc{sc}_{corner}_{temp}"
    try:
        subprocess.run([sys.executable,"run_case.py",name,str(sc),corner,str(temp)],env=env,timeout=TO,check=True,capture_output=True)
        rows.append(json.load(open(name+".json")))
    except Exception as e:
        rows.append(dict(name=name,sc=sc,corner=corner,temp=temp,error=type(e).__name__))
    print(rows[-1],flush=True)
with open("switch_results.md","w") as f:
    f.write(f"| corner | T (C) | width x | HD2 dBc | HD3 dBc | other dBc | max step V |\n|---|---|---|---|---|---|---|\n")
    for r in rows:
        if "error" in r: f.write(f"| {r['corner']} | {r['temp']} | {r['sc']} | {r['error']} | | | |\n")
        else: f.write(f"| {r['corner']} | {r['temp']:.0f} | {r['sc']:g} | {r['HD2_dBc']:.1f} | {r['HD3_dBc']:.1f} | {r['rest_dBc']:.1f} | {r['max_step_V']:.3f} |\n")
print(open("switch_results.md").read())
