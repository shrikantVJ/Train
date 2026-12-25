#!/usr/bin/env bash
# Runs a heavy command in one of N shared slots so parallel agents do not exhaust the machine.
N=${SLOTS:-3}; mkdir -p /tmp/khidki-slots
while :; do for i in $(seq 1 "$N"); do exec {fd}>"/tmp/khidki-slots/$i"; if flock -n "$fd"; then OMP_NUM_THREADS=2 nice -n 5 "$@"; exit $?; fi; exec {fd}>&-; done; sleep 2; done
