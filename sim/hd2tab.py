import glob, json, os, sys, numpy as np
print("| run | strict SNDR (dB) | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | Idd (uA) | diff out2 swing (Vref) |\n|---|---|---|---|---|---|---|")
for jf in sorted(glob.glob(sys.argv[1] + "/*.json")):
    r = json.load(open(jf)); bf = jf[:-5] + "_bits.npy"; n = os.path.basename(jf)[:-5]
    if r.get("SIM_ABORTED") or not os.path.exists(bf): print(f"| {n} | SIM_ABORTED |"); continue
    b = np.load(bf).astype(float); N = len(b); M = int(r["M"]); nb = int(r["band_bins"]); w = np.hanning(N+1)[:-1]
    P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0
    ks = [k for k in range(1, nb+1) if not (M-1 <= k <= M+1)]; tone = P[M-1:M+2].sum(); h2 = P[2*M-1:2*M+2].sum()
    s = 10*np.log10(tone/P[ks].sum()); sh = 10*np.log10(tone/(P[ks].sum()-h2))
    print(f"| {n} | {s:.1f} | {10*np.log10(h2/tone):.1f} | {sh:.1f} | {10*np.log10(P[1]/tone):.1f} | {r.get('Idd_uA_mean',0):.0f} | {r.get('diff_out2_swing_vref',0):.2f} |")
