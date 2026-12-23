# Targets that work today (no PDK, no layout tools needed): behavioural sweeps and the CIC3 RTL check.
# Layout, schematic and extraction targets are not wired up yet: see docs/REUSE_MAP.md and layout/README_1v8_origin.md.
# Requirements: Python 3 (numpy), Icarus Verilog.
_ := $(shell find $(CURDIR) -name '*.sh' ! -perm -u+x -exec chmod u+x {} + 2>/dev/null)
.PHONY: behav settle cic3 test
behav:    ## OSR x Cs sweep and coefficient / swing / gain / reference-noise sweeps (about 15 s)
	python3 model/sweeps/s1.py | tee model/results/results_behavioural.txt
	python3 model/sweeps/s2.py | tee -a model/results/results_behavioural.txt
settle:   ## OTA settling and slewing, nfac, load (about 10 s); the OTA numbers in model/dsm2_settle.py are ASSUMED until measured
	python3 model/sweeps/s3.py | tee model/results/results_settle.txt
cic3:     ## CIC3 RTL vs bit-exact model (Icarus), fails if not bit-exact
	python3 model/run_check3.py results/cic3
test: cic3
	@echo "test: OK"
