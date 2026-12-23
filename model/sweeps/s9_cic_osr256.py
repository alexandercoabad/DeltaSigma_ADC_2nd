import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
"""CIC3 R=256 on a 2nd-order modulator bit stream (OSR 256: 2 kHz band at 1.024 MHz, 4 kS/s out; same ratios at 2.048 MHz / 4 kHz / 8 kS/s).
SNDR of the decimated words over the whole output Nyquist band (0 .. fout/2 = the band edge), CIC droop and aliasing included,
and after truncation to a 12-, 14- and 16-bit code. Coherent: the stimulus is periodic over exactly the K analysed words, periodic Hann window (np.hanning is symmetric and leaks at K = 512).
Noiseless ideal loop (a1=a2=0.5, sat 1.5): this isolates the decimator and the code width, not the analog non-idealities."""
import numpy as np, cic_model as m
R=256; LOG2R=8; K=512; N=R*K; a=.5; LEAD=8
def bits(amp, M, seed=1):
    rng=np.random.default_rng(seed); x1=x2=rng.uniform(-.1,.1); y=np.empty(N+(LEAD+2)*R, int)
    for i in range(len(y)):
        u=amp*np.sin(2*np.pi*M*i/N); b=1. if x2>=0 else -1.; y[i]=b>0
        x1n=x1+a*(u-b); x2n=x2+a*(x1-b); x1=min(max(x1n,-1.5),1.5); x2=min(max(x2n,-1.5),1.5)
    return y
def sndr(z, M, frac=1.0):
    z=np.asarray(z,float); w=np.hanning(len(z)+1)[:-1]; S=np.abs(np.fft.rfft((z-z.mean())*w))**2; nb=int(len(S)*frac)
    sig=S[M-2:M+3].sum(); noi=S[1:nb].sum()-S[max(M-2,1):M+3].sum(); return 10*np.log10(sig/noi)
print('CIC3 R=256, ideal noiseless 2nd-order loop; tone at 0.05 of the band edge; SNDR measured over the lowest fraction of the 0 .. fout/2 band')
print('amp(dBFS)  order  output      band 0.25 (500 Hz)  0.5 (1 kHz)  1.0 (2 kHz edge)')
for amp in (0.5,0.7):
    Mt=13; y=bits(amp, Mt)
    for order in (3,4):
        ws=m.cic(y, LOG2R, order)[LEAD:LEAD+K]
        # order 4 word range is R^4 = 2^32; words are compared at full resolution, then truncated to 12 / 14 bits of that range
        for lab,vals in (('words',[float(v) for v in ws]),
                         ('12-bit',[m.code(v,LOG2R,order,12) for v in ws]),
                         ('14-bit',[m.code(v,LOG2R,order,14) for v in ws]),
                         ('16-bit',[m.code(v,LOG2R,order,16) for v in ws])):
            print('%.2f (%5.1f)  CIC%d  %-8s       %5.1f               %5.1f         %5.1f' % (amp,20*np.log10(amp),order,lab,sndr(vals,Mt,.25),sndr(vals,Mt,.5),sndr(vals,Mt,1.0)))
