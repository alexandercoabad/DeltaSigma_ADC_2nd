# Pinned-ish environment for `make reproduce` (behavioural sweeps + CIC3 RTL check). No PDK: the transistor-level loop runs in the dsm2-* workflows.
FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends make iverilog python3 python3-numpy python3-scipy python3-matplotlib ngspice && rm -rf /var/lib/apt/lists/*
WORKDIR /work
