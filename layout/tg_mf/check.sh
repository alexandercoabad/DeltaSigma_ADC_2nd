#!/usr/bin/env bash
# Pipeline wrapper: the 1.8 V small-device transmission gate (check_small.sh); prints its verdict as "TG CHECK: PASS/FAIL".
cd "$(dirname "$0")"; bash check_small.sh
