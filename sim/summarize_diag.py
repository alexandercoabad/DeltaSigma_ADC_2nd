"""Table of all diagnostic loop runs in results/sim2/diag (TT, 27 C, N = 2048, tone bin 3 = 1.5 kHz at 1.024 MHz, single run each).
HD2/HD3 are the bins at 2x and 3x the tone (+-1 bin, periodic Hann) relative to the tone; the behavioural loop (no noise, gain 117) shows HD2 -84 / HD3 -80 in the same measure."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import diag_metrics as dm
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'sim2', 'diag')
rows = [('base', 'all switches real, 2x width (tg_scale 2)'), ('tg1', 'all real, 1x'), ('tg4', 'all real, 4x'), ('tg8', 'all real, 8x'), ('idealsw', 'all switches ideal (1 kohm)'),
        ('r_sin', 'only the input sampling switch real (2x)'), ('r_top', 'only top-plate switches st1, st2 real (2x)'), ('r_dac', 'only DAC mux, bottom switch sb2, latch real (2x)'),
        ('r_A', 'sin + st1 + st2 real (2x)'), ('r_B', 'all real except sin (2x)'), ('r_C', 'sin + DAC group real (2x)'),
        ('s8_nosin', 'all real except sin, 8x'), ('s8_A', 'sin + st1 + st2 real, 8x'),
        ('c50_x1', '1x switches + 50 pF on vcm'), ('c50_x2', '2x switches + 50 pF on vcm'), ('c50_x4', '4x switches + 50 pF on vcm'), ('c20_x4', '4x + 20 pF on vcm'), ('c10_x4', '4x + 10 pF on vcm'),
        ('w_sin4', 'all 1x except sin 4x'), ('w_top4', 'all 1x except st1, st2 4x'), ('w_st2x4', 'all 1x except st2 4x')]
print('%-9s %-52s %7s %7s %9s %9s' % ('run', 'case', 'HD2', 'HD3', 'out1 pk', 'out2 pk')); print('(units: dBc; peak swing in Vref)')
for n, c in rows:
    f = os.path.join(D, n + '_bits.npy')
    if not os.path.exists(f): continue
    m = dm.metrics(np.load(f), 3); j = json.load(open(os.path.join(D, n + '.json')))
    print('%-9s %-52s %7.1f %7.1f %9.2f %9.2f' % (n, c, m['HD2'], m['HD3'], j['out1_swing_vref'], j['out2_swing_vref']))
print('behavioural (no noise, gain 117, a1 .35 a2 .5 sat 1): HD2 -83.7 HD3 -79.8')
