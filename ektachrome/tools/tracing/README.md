# Tracing scripts (record)

The working scripts that traced Kodak's EKTACHROME data sheets into `data/` (2026-12-20). They are kept as the record of how
the traces were made, not as a one-command tool: they need Kodak's documents (not included) at the paths written inside,
and they hand intermediate results to each other as `.npy` files in the working folder. The data files they led to are in
`data/`, with their sources in each file's header; the MTF traces have their own tool, `tools/trace_e77_mtf.py`.

EKTACHROME E100 (Kodak E-4000, revised 8-18; vector paths, gold200's digitize_datasheets.py helpers):
- `dig_e4000.py` - characteristic curves, spectral sensitivity, dye density and MTF from the PDF's vector paths.
- `check_e4000.py` - resampling and checks (ISO speed from the traced curves 99.0, box 100; drawn neutral's visual
  density at D50 1.006, Kodak 1.0).

EKTACHROME 64 Professional, EPR (Kodak E-77, December 1977, DS-14; raster scan, ~150 dpi):
- `trace_epr_char2.py` - characteristic curves: page tilt measured on the frame lines, axes calibrated on the chart's
  ticks, lines followed by local maxima with prediction, steep middle traced by rows, labels masked.
- `char_compare.py` - both films' curves on common grids.
- `trace_epr_sens.py`, `assemble_sens.py` - spectral sensitivity, traced in pieces and assembled across crossings.
- `trace_epr_dye.py`, `dye_pieces.py`, `assemble_epr_dye.py` - dye density, the same way.
- Checks: ISO speed from the traced curves 64.2 (box 64); drawn neutral's visual density at D50 0.998 (Kodak 1.0); every
  chart overlaid on the scan and checked by eye.

Not included: Kodak's documents, the intermediate `.npy` files and the overlay images.
