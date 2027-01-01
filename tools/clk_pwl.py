"""Cut one steady-state clock period out of a tb_clk33.py waveform file (out_<corner>_<T>_<vdda>_<vddl>.dat) and write it as a thinned table
for the loop run (sim/run_dsm2_fd_clk.py). usage: python3 clk_pwl.py in.dat out.csv [fclk=1.024e6]
Columns of the .dat (wrdata): time, then value pairs for p1 p1b p1a p1ab p2 p2b cc clk. The window starts 0.02 T before the second rise of p1a
(50 % of VDDA), the place where the ideal loop phases put the p1a rise, so that p1a, p1, p2 keep the generator's own relative timing.
Points are thinned (5 mV steps); the last point repeats the first value so that the table can be repeated (PWL r=0)."""
import sys, numpy as np
f = sys.argv[1]; out = sys.argv[2]; T = 1e9/(float(sys.argv[3].split('=')[1]) if len(sys.argv) > 3 else 1.024e6)
d = np.loadtxt(f); t = d[:, 0]*1e9; names = ['p1', 'p1b', 'p1a', 'p1ab', 'p2', 'p2b']; V = {n: d[:, 1+2*i] for i, n in enumerate(names)}
vdda = float(f.split('_')[-2]); thr = vdda/2
s = np.sign(V['p1a']-thr); i = np.where(np.diff(s) > 0)[0]; r = [t[j]+(thr-V['p1a'][j])/(V['p1a'][j+1]-V['p1a'][j])*(t[j+1]-t[j]) for j in i]
t0 = r[1] - 0.02*T; t1 = t0 + T
m = (t >= t0) & (t <= t1); tt = t[m]-t0; X = np.array([V[n][m] for n in names]).T
X0 = np.array([np.interp(t0, t, V[n]) for n in names]); X1 = np.array([np.interp(t1, t, V[n]) for n in names])
tt = np.r_[0, tt[(tt > 0) & (tt < T)], T]; X = np.vstack([X0, X[(t[m]-t0 > 0) & (t[m]-t0 < T)], X0])
keep = [0]
for k in range(1, len(tt)-1):                 # keep a point when it has moved more than 5 mV from the last kept one; also keep its predecessor so flat parts stay flat
    if np.abs(X[k]-X[keep[-1]]).max() > 5e-3:
        if keep[-1] != k-1: keep.append(k-1)
        keep.append(k)
keep.append(len(tt)-1)
with open(out, 'w') as fo:
    fo.write('t_ns,' + ','.join(names) + '\n')
    for k in keep: fo.write(f'{tt[k]:.4f},' + ','.join(f'{x:.4f}' for x in X[k]) + '\n')
print(out, len(keep), 'points; period', round(T, 3), 'ns; start-to-end mismatch (V):', float(np.abs(X1-X0).max()))
