"""LEF for the 1x2 tile: signal pins = met4 rectangles of def/tt_analog_1x2.def, power pins = the stripes of topdef.py (pin-only LEF, like the 2x2 one)."""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import topdef as T
TOP = 'tt_um_alexandercoabad_dsm_adc'
o = ['VERSION 5.7 ;', '  NOWIREEXTENSIONATPIN ON ;', '  DIVIDERCHAR "/" ;', '  BUSBITCHARS "[]" ;', 'MACRO ' + TOP, '  CLASS BLOCK ;', '  FOREIGN %s ;' % TOP, '  ORIGIN 0.000 0.000 ;', '  SIZE %.3f BY %.3f ;' % T.DIE]
def pin(n, d, use, rects):
    o.extend(['  PIN ' + n, '    DIRECTION %s ;' % d, '    USE %s ;' % use])
    for x1, y1, x2, y2 in rects: o.extend(['    PORT', '      LAYER met4 ;', '        RECT %.3f %.3f %.3f %.3f ;' % (x1, y1, x2, y2), '    END'])
    o.append('  END ' + n)
pin('VGND', 'INOUT', 'GROUND', [(T.STRIPES['VGND'][0], T.STRIPE_Y[0], T.STRIPES['VGND'][1], T.STRIPE_Y[1])])
pin('VDPWR', 'INOUT', 'POWER', [(T.STRIPES['VDPWR'][0], T.STRIPE_Y[0], T.STRIPES['VDPWR'][1], T.STRIPE_Y[1])])
D = open(os.path.join(H, '..', '..', 'def', 'tt_analog_1x2.def')).read(); dirs = dict(re.findall(r'- (\S+) \+ NET \S+ \+ DIRECTION (\w+)', D))
for n in sorted(T.ALLPINS): pin(n, {'INPUT': 'INPUT', 'OUTPUT': 'OUTPUT', 'INOUT': 'INOUT'}[dirs[n]], 'SIGNAL', [T.ALLPINS[n]])
o.extend(['END ' + TOP, 'END LIBRARY', ''])
open(sys.argv[1], 'w').write('\n'.join(o)); print('wrote', sys.argv[1], len(T.ALLPINS) + 2, 'pins')
