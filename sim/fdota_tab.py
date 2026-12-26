"""Summary table of the fdota_dc.py runs: python3 sim/fdota_tab.py dir_with_json"""
import sys, glob, json, os
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.json'))):
    n = os.path.basename(f)[:-5]
    for r in json.load(open(f)):
        lp = r.get('loop', {}); k = next(iter(lp), None); v = lp.get(k, {}) if k else {}
        rows.append((n, r['vc_mV'], r['cm_at_0_mV'], r['cm_min_mV'], r['cm_max_mV'], r['diff_gain_peak'], k or '', v.get('strict', ''), v.get('HD2', '')))
print("| case | input CM offset (mV) | output CM at 0 (mV re vcm) | CM min / max over the sweep (mV) | gain peak | loop model | strict SNDR (dB) | HD2 (dBc) |\n|---|---|---|---|---|---|---|---|")
for n, vc, c0, cmn, cmx, g, k, s, h in rows:
    print(f"| {n} | {vc:g} | {c0:.1f} | {cmn:.0f} / {cmx:.0f} | {g:.0f} | {k} | {s} | {h} |")
print("\nloop_SE = one inverter OTA alone, single-ended loop; loop_DIFF = the two OTAs with the real CMFB, differential loop. The loop model is sim/bm_static.py (ideal switches and comparator, no noise): a quick screen, not the transistor-level result (dsm2-fd4).")
