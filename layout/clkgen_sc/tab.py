import json,glob
for f in sorted(glob.glob('r_*.json')):
    try:
        r=json.loads(open(f).read().strip().splitlines()[-1])
        print(f"{r['corner']:3} {r['temp']:5.0f} {r['vdd']:.2f} | dt1 {r['dead_time_p2fall_to_p1a_rise_ns']:5.2f} dt2 {r['dead_time_p1fall_to_p2_rise_ns']:5.2f} early {r['early_open_p1a_fall_to_p1_fall_ns']:5.2f} cc {r['cc_rise_after_p2_fall_ns']:6.2f} ccfall_margin {r['cc_fall_before_p2_rise_ns']:5.2f} I {r['iavg_uA']:.1f} skew {max(abs(v) for p in r['p_vs_pb_skew'].values() for v in p.values()):.2f}")
    except Exception as e: print(f,open(f).read()[-300:])
