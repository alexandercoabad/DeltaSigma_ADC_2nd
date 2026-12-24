# Targets that work today (no PDK, no layout tools needed): behavioural sweeps and the CIC3 RTL check.
# Layout, schematic and extraction targets are not wired up yet: see docs/REUSE_MAP.md and layout/README_1v8_origin.md.
# Requirements: Python 3 (numpy), Icarus Verilog.
_ := $(shell find $(CURDIR) -name '*.sh' ! -perm -u+x -exec chmod u+x {} + 2>/dev/null)
.PHONY: behav settle osr256 cic3 test reproduce
behav:    ## OSR x Cs sweep and coefficient / swing / gain / reference-noise sweeps (about 15 s)
	python3 model/sweeps/s1.py | tee model/results/results_behavioural.txt
	python3 model/sweeps/s2.py | tee -a model/results/results_behavioural.txt
settle:   ## OTA settling and slewing, nfac, load (about 10 s); the OTA numbers in model/dsm2_settle.py are ASSUMED until measured
	python3 model/sweeps/s3.py | tee model/results/results_settle.txt
osr256:   ## primary target: OSR 256, 1.024 MHz, 2 kHz band, 12 bit: gain, Cs, swing, reference noise, offset, settling (1.024 vs 2.048 MHz) and the CIC3 R = 256 code-width study (about 2 min)
	python3 model/sweeps/s8_osr256.py | tee model/results/results_osr256.txt
	python3 model/sweeps/s9_cic_osr256.py | tee model/results/results_cic_osr256.txt
cic3:     ## CIC3 R = 256 RTL vs bit-exact model (Icarus), 16-bit code and its serial stream, fails if not bit-exact; OUTW=12 make cic3 for a 12-bit code
	python3 model/run_check3.py results/cic3
test: cic3
	@echo "test: OK"
reproduce: cic3 behav settle osr256   ## what CI runs (no PDK, about 3 min): CIC3 RTL bit-exact check, behavioural sweeps, settling, OSR 256 study + code width
	@echo "reproduce: OK"
