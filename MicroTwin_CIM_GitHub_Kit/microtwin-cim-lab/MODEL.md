# Experiment 01 · Model and comparison protocol

## Inputs and partitions

For each seed in `11, 22, 33, 44, 55`, NumPy's default random generator draws the following independent arrays in order. Dimensions use input features first for weights.

| Key | Shape | Definition |
| --- | --- | --- |
| `w` | 256 × 64 | Discrete uniform integers from −7 to +7, divided by 7 |
| `cal` | 128 × 256 | Discrete uniform integers from −127 to +127, divided by 127 |
| `test` | 256 × 256 | Same distribution as calibration, disjoint draw |
| `gp`, `gn` | 256 × 64 each | Normalized positive and negative device conductances after programming |
| `written` | 256 × 64 | Differential programmed weights |
| `reference` | 256 × 64 | Ideal test output `test @ w` |

The input and weight grids are already discrete in the reference. No upstream floating-point quantization error is counted. The matrices are synthetic and have no connection to a deployed model.

## Static programming variation

- Map each weight to two devices with nominal conductances `0.1 + 0.8 max(w,0)` and `0.1 + 0.8 max(−w,0)`.
- Draw one independent standard normal array for each leg. Multiply by `0.8 σ`, add to the nominal conductance and clip to [0,1]. Here σ is 0%, 2% or 5% of the nominal conductance swing. It is a per-device standard deviation before clipping.
- Recover the effective weight as `(gp − gn)/0.8`. Hold it fixed across all calibration and test vectors, row partitions and ADC choices. The same noise draws are rescaled for every σ within each seed.

## Conversion

1. Partition the input dimension into tiles of 64, 128 or 256 rows. Compute the differential partial sum on each tile, before digitization.
2. Set a single positive bound A to the 99.9th percentile of absolute calibration partial sums, pooled over vectors, tiles and columns. `reuse64` uses the 64-row value for that seed and σ at every height. `retune` recomputes it for the selected height. No test vector sets A.
3. For b bits let K = 2^(b−1) − 1. Use `Q(z) = A/K × round(K × clip(z/A, −1, 1))` with ties to even. This signed symmetric convention uses 2^b − 1 levels and an exact zero. Differential subtraction precedes the ADC.
4. Sum digitized partials in floating point. One scalar output uses 256 divided by the row count conversions under this readout assumption.

## Metrics

- `error_pct` is 100 times the Frobenius norm of predicted minus reference output, divided by the reference norm. The norm spans all test vectors and columns.
- `clipped_pct` is 100 times the fraction of test partial sums whose magnitude strictly exceeds A before conversion.
- `write_only_error_pct` uses the same error metric with no ADC. The different errors need not add linearly.
- Summary statistics are the arithmetic mean and sample standard deviation (denominator n−1) of per-seed values. Standard deviations describe variation over paired synthetic workloads and programming draws. They do not represent hardware confidence intervals.

## Comparing implementations

Create the optional fixture with `python3 cim.py --export-fixture`. It uses seed 11 and σ = 0.02, with the keys above plus scalar `seed` and `sigma`. Supply `written` and disable additional programming variation if the comparison tool accepts effective weights. Check orientation, sign, range units, zero code, differential subtraction, partial-sum order and rounding before interpreting differences. Start with ideal arithmetic, then enable programming variation alone, then conversion. Report unmatched assumptions explicitly.

The implementation has no external simulator dependency. No simulator-to-simulator agreement has been established. It omits wire resistance, nonlinear current response, drift, read noise, bit slicing, DAC error, peripheral timing and power. It cannot establish device fitness or end-to-end model accuracy.

## Related modeling tools

- [Sandia CrossSim](https://github.com/sandialabs/cross-sim) explores nonideal analog accelerators, array design and ADC assumptions.
- [IBM AIHWKit I/O parameters](https://aihwkit.readthedocs.io/en/latest/api/aihwkit.simulator.parameters.io.html) describe a separate set of analog input and output conventions.

These references are useful when designing an independent reproduction. No code or results from either tool are included.
