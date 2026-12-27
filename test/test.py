# SPDX-License-Identifier: Apache-2.0
# Tests of the CIC3 decimator wrapper against the bit-accurate Python model (cic_model.py).
import math
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, First, Timer
from cocotb.utils import get_sim_time
import cic_model

import os
LOG2R = int(os.environ.get('LOG2R', '8'))   # must match localparam LOG2R of src/project.v (8: R = 256, 9: R = 512)
R = 1 << LOG2R
OUTW = 16
FULL = 65535


def dsm2_bits(n, amp=0.5, cycles=1, a1=0.5, a2=0.5, sat=1.5):
    """2nd-order 1-bit delta-sigma bitstream of a sine (the loop of model/run_check3.py of the ADC repository: a1 = a2 = 0.5, integrators limited to +-1.5, no noise):
    deterministic and reproducible; amp = fraction of full scale"""
    x1 = x2 = 0.0; bits = []
    for k in range(n):
        u = amp * math.sin(2 * math.pi * cycles * k / n)
        b = 1.0 if x2 >= 0 else -1.0
        bits.append(1 if b > 0 else 0)
        x1n = x1 + a1 * (u - b); x2n = x2 + a2 * (x1 - b)
        x1 = min(max(x1n, -sat), sat); x2 = min(max(x2n, -sat), sat)
    return bits


async def start(dut):
    cocotb.start_soon(Clock(dut.clk, 976, unit="ns").start())   # about 1.024 MHz
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1


class Receiver:
    """serial receiver as in tb_cic3.v: after every rising clock edge look at FS and SDO (uo[1], uo[0]); MSB first, a word starts when FS is seen"""
    def __init__(self): self.sw = 0; self.sk = 0; self.words = []; self.fs_at = []; self.n = 0; self.busy_at = []

    def sample(self, o):
        sdo, fs = o & 1, (o >> 1) & 1
        if fs: self.sw = sdo; self.sk = 1; self.fs_at.append(self.n)
        elif 0 < self.sk < OUTW: self.sw = (self.sw << 1) | sdo; self.sk += 1
        elif self.sk == 0: assert sdo == 0, f"SDO must be 0 while idle (clock {self.n})"
        if self.sk == OUTW: self.words.append(self.sw); self.sk = 0
        self.n += 1


async def run_bits(dut, bits):
    """drive one bit per clock (changing a little after the rising edge), feed every clock's uo_out to the serial receiver, return the received words"""
    rx = Receiver()
    for b in bits:
        dut.ui_in.value = b
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        o = int(dut.uo_out.value)
        assert o & 0xFC == 0, f"uo[7:2] must be 0, got {o:#04x}"
        rx.sample(o)
    return rx


@cocotb.test()
async def test_pins(dut):
    await start(dut)
    assert (int(dut.uio_oe.value) & 0x7F) == 0x00, "uio[6:0] must be inputs (only uio_oe[7] = cc is driven)"
    assert (int(dut.uio_out.value) & 0x03) == 0, "uio_out[1:0] unused, must be 0"
    assert int(dut.uo_out.value) == 0, "SDO, FS and uo[7:2] are 0 after reset"


TOL = 1   # 28 Dec: the decimator is Hogenauer-pruned (cic3p_adc_out, P3 = 1, PC = 4): codes differ from the full-width model by at most 1 LSB of 16 bits (docs/CIC3_PRUNED.md); with P3 = PC = 0 set TOL = 0 (bit-exact)


@cocotb.test()
async def test_against_model(dut):
    """2nd-order delta-sigma bitstream of a sine: every 16-bit word received on SDO is within TOL (pruning, 1 LSB) of the model code of the full-width decimator"""
    await start(dut)
    bits = dsm2_bits(R * 40)
    exp = [cic_model.code(w, LOG2R) for w in cic_model.cic(bits, LOG2R)]
    seen = (await run_bits(dut, bits)).words
    dut._log.info(f"{len(seen)} words, first {seen[:6]}, model {exp[:6]}")
    # the model output index may be shifted by the start-up (the first held value is 0)
    ok = False
    for a in range(5):
        m = min(len(seen) - a, len(exp)) - 3
        ok = ok or (m > 12 and max(abs(x - y) for x, y in zip(seen[a:a + m], exp[:m])) <= TOL)
    assert ok, f"{seen[:8]} vs {exp[:8]}"
    assert max(seen[4:]) > 45000 and min(seen[4:]) < 21000, "the decimated sine should swing around mid-scale (32768)"


@cocotb.test()
async def test_dc_levels(dut):
    """all-ones saturates at 65535, all-zeros gives 0, 0101... gives mid-scale 32768"""
    await start(dut)
    w = (await run_bits(dut, [1] * (8 * R))).words
    assert w[-1] == FULL, w[-5:]
    w = (await run_bits(dut, [0] * (8 * R))).words
    assert w[-1] == 0, w[-5:]
    w = (await run_bits(dut, [k & 1 for k in range(10 * R)])).words
    assert abs(w[-1] - 32768) <= 4, w[-5:]


@cocotb.test()
async def test_frame_sync(dut):
    """FS is high for exactly one clock (the MSB), once every R clocks; SDO is 0 outside the 16 bits of a word"""
    await start(dut)
    rx = await run_bits(dut, dsm2_bits(R * 6))
    f = rx.fs_at
    assert len(f) >= 5, f
    assert [b - a for a, b in zip(f, f[1:])] == [R] * (len(f) - 1), f


def phases(dut):
    o = int(dut.uio_out.value); oe = int(dut.uio_oe.value)
    return dict(p1a=(o >> 2) & 1, p1ab=(o >> 3) & 1, p1=(o >> 4) & 1, p1b=(o >> 5) & 1, p2=(o >> 6) & 1, p2b=(o >> 7) & 1, cc=(oe >> 7) & 1)


@cocotb.test()
async def test_clock_phases(dut):
    """the standard-cell clock generator: p1/p1a and p2 never overlap, p1a opens before p1, cc only inside p1a, one pulse of every phase per clock"""
    await start(dut)
    log = []          # (time ns, phases) at every change of a phase pin

    async def monitor():
        prev = None
        while True:
            await First(dut.uio_out.value_change, dut.uio_oe.value_change)
            p = phases(dut)
            if p != prev:
                log.append((get_sim_time("ns"), p)); prev = p
    cocotb.start_soon(monitor())
    n = 20
    await ClockCycles(dut.clk, n)
    # no overlap at any logged instant
    for t, p in log:
        assert not (p["p1"] and p["p2"]), f"p1 and p2 high together at {t} ns"
        assert not (p["p1a"] and p["p2"]), f"p1a and p2 high together at {t} ns"
        assert not (p["cc"] and p["p2"]), f"cc and p2 high together at {t} ns"
    rises = {k: [t for i, (t, p) in enumerate(log) if p[k] and (i == 0 or not log[i - 1][1][k])] for k in ("p1a", "p1", "p2", "cc")}
    falls = {k: [t for i, (t, p) in enumerate(log) if i > 0 and not p[k] and log[i - 1][1][k]] for k in ("p1a", "p1", "p2", "cc")}
    for k in rises:
        assert n - 2 <= len(rises[k]) <= n + 1 and abs(len(rises[k]) - len(falls[k])) <= 1, (k, len(rises[k]), len(falls[k]))
    # p1a opens (falls) before p1, and closes (rises) before p1. The gate-level run is zero-delay (the sky130 models only carry the UNIT_DELAY on primitives, not on these cells), so
    # there p1a and p1 change in the same simulation step: the order check is t1 - ta >= 0 and the real dead times come from the post-layout timing checks, not from this test.
    for ta in rises["p1a"][:n - 3]:
        assert any(0 <= t1 - ta < 100 for t1 in rises["p1"]), "p1 must follow p1a"
    for ta in falls["p1a"][:n - 3]:
        assert any(0 <= t1 - ta < 100 for t1 in falls["p1"]), "p1 must open after p1a"
    d = [t1 - ta for ta in rises["p1a"][:5] for t1 in rises["p1"] if t1 >= ta]
