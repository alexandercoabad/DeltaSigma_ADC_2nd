# What is an FFT bin? A short guide using the delta-sigma ADC tests

Written for students. The numbers are the ones used in the DeltaSigma_ADC_2nd tests (25 December 2026).

## 1. The idea

We record the ADC output for a fixed time, then ask: how much of the recording is a slow wave, how much a faster wave, and so on? The answer is a list of strengths, one per frequency slot. Each slot is a **bin**, and its number says how far up the frequency dial it sits.

Think of a radio dial split into equal slots. A pure musical note lights up one slot. Hiss spreads a little over all of them.

## 2. How wide is a bin?

    bin width = sampling rate / number of samples = fclk / N

In our tests: fclk = 1.024 MHz and N = 8192 clocks, so

    bin width = 1,024,000 / 8192 = 125 Hz

| Bin | Frequency | Role in our tests |
|---|---|---|
| 0 | 0 Hz | The average (DC) level. Removed before measuring. |
| 1 | 125 Hz | A very slow hum. This is where the spur appeared. |
| 3 | 375 Hz | A low test tone used in earlier tables. |
| 8 | 1000 Hz | Exactly 1 kHz, the usual speech-band test tone. |
| 9 | 1125 Hz | The test tone now used for the headline number. |
| 16 | 2000 Hz | Top of the 2 kHz band we care about (N / (2 x OSR) = 16 bins). |

The band bins are 1 to 16. A longer record has narrower bins: at N = 16384 each bin is 62.5 Hz, so the same 125 Hz hum would sit at bin 2.

## 3. Why the test tone sits exactly on a bin

If the tone frequency is a whole number of bins (here fin = M x 125 Hz, M = 9), the record holds a whole number of cycles. This is called **coherent sampling**. The tone then lights up one slot (a Hann window spreads it over three) and does not smear into its neighbours. If the tone falls between bins, its energy leaks into many bins and looks like noise.

## 4. How SNDR is measured

SNDR = signal power divided by everything else in the band (noise plus distortion), in dB.
- Signal: the tone's bins.
- Everything else: all other band bins, 1 to 16.

**What counts as signal is a choice.** The first test harness treated bins M-3 to M+3 as signal. With the tone at bin 3 that is bins 0 to 6, so bin 1 (the hum) was counted as signal and not as noise. The result was 87 dB. Counting only the three bins the tone really occupies (M-1 to M+1, the "strict" definition) gives 71.4 dB. Moving the tone to bin 9 keeps bin 1 outside the window and gives the true score. A 15 dB difference came purely from the definition.

Lesson: always report the tone frequency, the record length, the window, and which bins count as signal.

## 5. Reading a spur

A spur is a single bin that sticks up above its neighbours. Example from our results: with the tone at bin 9, bin 1 was -72 dBc (72 dB below the tone) while every other band bin was below -111 dBc. Total noise is the sum of all the bins, so that one bin set the SNDR at about 72 dB. Like a faint fridge hum in an otherwise silent room: it is the loudest thing there.

How to find what causes a spur: change one thing at a time and watch the bin.

| Test | Result on bin 1 | Meaning |
|---|---|---|
| Add kT/C noise | unchanged | not a noiseless pattern |
| 200 pF on vcm | unchanged | not vcm settling |
| Input 0.10 V instead of 0.15 V | same absolute level | does not scale with the signal |
| OTA core 80 um to 160 um | -72 to -99 dBc | the OTA is involved |

## 6. Which frequencies are standard?

- **Standard:** bin width = fclk / N; putting the tone on a bin; windowing before the FFT; removing the mean.
- **Our choices:** the 1.024 MHz clock, the 2 kHz band, N = 8192, and the tone bin. Many setups use about 1 kHz, a prime bin number (so harmonics do not land on each other), or a tone near a quarter of the band edge. At N = 8192 and 1.024 MHz, 1 kHz is exactly bin 8.

## 7. Try it

    import numpy as np
    fclk, N, M = 1.024e6, 8192, 9
    t = np.arange(N) / fclk
    x = np.sin(2*np.pi*(M*fclk/N)*t)             # tone exactly on bin 9
    X = np.abs(np.fft.rfft(x*np.hanning(N+1)[:-1]))**2
    print(np.argsort(X)[-3:])                    # the three bins the tone occupies: 8, 9, 10

Change M to 9.5 and see the energy spread over many bins.
