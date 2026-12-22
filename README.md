# Probe Header Check

A read-only preflight for checking the column contract of simulator golden
CSVs. The comma inside `"v(in,out)"` separates nodes, not CSV columns.

```sh
python probe_header_check.py golden.csv --probe 'v(in,out)'
python probe_header_check.py sweep.csv --axis freq_hz --probe 'v(out)' --probe 'i(v1)'
python -B -m unittest -v
```

The first physical line must be UTF-8, with an optional BOM. It must list
the axis followed by the expected probes, in order. This uses Python's CSV
reader, not a string split. Exit 0 means the header matches, 1 means a
difference, and 2 means missing, unreadable, oversized, or malformed input.
The report distinguishes order changes from missing or extra columns.

It validates **only the header**: no sample values, nested/escaped circuit
syntax, netlist execution, or simulator capabilities. A matching header does
not mean the simulator accepts a given probe in check mode. The first test
covers the quoted differential-probe shape reported in
[zams #750](https://github.com/ds54e/zams/issues/750) with synthetic data.
No third-party dependencies. MIT license.
