"""RTL-vs-model check for the CIC3 decimator: a 2nd-order modulator bit stream (same loop as model/dsm2_explore.py, no noise),
rtl/cic3.v under Icarus Verilog, every output word and code compared with model/cic_model.py.
usage: python3 model/run_check3.py [outdir]"""
import sys, os, subprocess, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import cic_model as m
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'results', 'cic3'); os.makedirs(out, exist_ok=True)
R = 512; K = 128; N = R * K; Mtone = 5; amp = 0.5; a1 = 0.35; a2 = 0.5
x1 = x2 = 0.0; bits = np.zeros(N, int)
for i in range(N):
    u = amp * np.sin(2 * np.pi * Mtone * i / N); b = 1.0 if x2 >= 0 else -1.0; bits[i] = int(b > 0)
    x1n = x1 + a1 * (u - b); x2n = x2 + a2 * (x1 - b); x1 = min(max(x1n, -1.0), 1.0); x2 = min(max(x2n, -1.0), 1.0)
open(os.path.join(out, 'stim.txt'), 'w').write('\n'.join(map(str, bits)) + '\n')
subprocess.run(['iverilog', '-g2005', '-o', os.path.join(out, 'sim.vvp'), f'-Ptb_cic3.NBITS={N}',
                os.path.join(ROOT, 'tb', 'tb_cic3.v'), os.path.join(ROOT, 'rtl', 'cic3.v'), os.path.join(ROOT, 'rtl', 'cic3_adc_out.v')], check=True)
subprocess.run(['vvp', 'sim.vvp'], cwd=out, check=True, stdout=subprocess.DEVNULL)
rtl = [int(l) for l in open(os.path.join(out, 'out_word.txt'))]; cod = [int(l) for l in open(os.path.join(out, 'out_code.txt'))]
ref = m.cic(bits); ok_w = rtl == ref[:len(rtl)] and len(rtl) >= K - 1; ok_c = cod == [m.code(w) for w in ref[:len(cod)]]
# sanity: all-ones input must give R^3 = 2^27 and the saturated code
ones = m.cic([1] * (R * 8)); sat_ok = ones[-1] == 1 << 27 and m.code(ones[-1]) == 65535
res = dict(R=R, order=3, width_bits=28, words=len(rtl), rtl_bit_exact=bool(ok_w), code_bit_exact=bool(ok_c), all_ones_word_is_2_pow_27_and_code_saturates=bool(sat_ok))
json.dump(res, open(os.path.join(out, 'cic3_check.json'), 'w'), indent=1); print(json.dumps(res)); sys.exit(0 if ok_w and ok_c and sat_ok else 1)
