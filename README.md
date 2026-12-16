# MicroTwin CIM Lab

[MicroTwin US](https://microtwin.us.com/?utm_source=github) is a compute-in-memory modeling platform for engineers evaluating analog arrays. Explore how device programming variation, active row count and analog-to-digital converter (ADC) settings affect matrix multiplication error. The accompanying MicroTwin CIM Lab repository contains the NumPy reference experiment behind the browser simulator.

**[Run the simulator](https://microtwin.us.com/simulator/?utm_source=github)** · [Test your CSV files locally](https://microtwin.us.com/test/?utm_source=github) · [Explore the benchmarks](https://microtwin.us.com/benchmarks/?utm_source=github)

[Semiconductor modeling](https://microtwin.us.com/semiconductors/?utm_source=github) · [Technical guides](https://microtwin.us.com/resources/?utm_source=github) · [Request a demo](https://microtwin.us.com/demo/?topic=semiconductors&utm_source=github)

## When an array grows from 64 to 256 rows, should you add ADC bits or recalibrate?

Start with 256 active rows, a 6-bit ADC and a per-device programming standard deviation of 2% of the conductance swing. Compare the range inherited from 64 rows with a range calibrated for 256 rows using separate input vectors.

| Synthetic experiment | Reuse the 64-row range | Recalibrate for 256 rows |
| --- | ---: | ---: |
| Browser default, seed 11 | 18.25% | 5.55% |
| Benchmark mean, five seeds | 18.65% | 5.63% |

Each percentage measures relative output error against the ideal matrix product. The first row is a single run. The second averages seeds 11, 22, 33, 44 and 55.

[See the interactive calibration study](https://microtwin.us.com/benchmarks/?utm_source=github)

Across five seeds, **10.41%** of partial sums exceed the inherited range. Adding two ADC bits brings error from 18.65% to 18.60%. The largest values still saturate. Recalibrating at 6 bits cuts clipping to **0.10%** and error to **5.63%**. Increasing precision to 8 bits after recalibration brings error to 4.79%.

## Try your own matrices

[Open the local CSV comparison](https://microtwin.us.com/test/?utm_source=github). The browser processes the matrices on your device. Provide normalized values in the interval [−1, 1].

- **Weights W** — up to 256 input rows by 128 output columns.
- **Inputs X** — up to 256 vectors. Each vector must have one value per row of W.
- **Optional calibration inputs** — use the same vector width as X. Keep calibration and evaluation vectors separate.

For example, 32 vectors of length 256 and a 256 × 64 weight matrix produce a 32 × 64 reference output.

## Reproduce the synthetic benchmark

Run these commands from the directory containing `cim.py`. The reference run used Python 3.12 and NumPy 2.3.5.

```bash
python3 -m pip install -r requirements.txt
python3 cim.py
python3 -m unittest -v
```

The sweep writes [270 individual trials](https://microtwin.us.com/data/runs.csv) and [54 configuration summaries](https://microtwin.us.com/data/summary.csv). Each configuration uses the same five seed IDs. To reproduce the browser default, select seed 11, 2% programming variation, 256 rows and 6 bits in the individual trials. Compare the `reuse64` and `retune` rows.

To regenerate the chart, install `requirements-figure.txt` and run `python3 figure.py`.

## What changes when a tile grows?

The model represents each weight with a differential conductance pair. It digitizes each tile’s partial sum and adds the results. Within a seed, both range policies use the same programmed weights and test vectors. A single bound applies across all tiles and output columns for each policy and height.

| Rows per tile | ADC conversions per output | Reuse 64-row range | Calibrate for this height |
| ---: | ---: | ---: | ---: |
| 64 | 4 | 5.67% | 5.67% |
| 128 | 2 | 8.51% | 5.66% |
| 256 | 1 | 18.65% | 5.63% |

Values are five-seed mean relative output errors at 6 bits and 2% per-device programming variation. At 64 rows both policies use the same range, providing a control. Conversion counts assume differential subtraction before the ADC.

### A counterexample at 4 bits

At 128 rows and 2% programming variation, recalibration lowers clipping from 2.13% to 0.11% and **raises relative error from 12.54% to 14.37%**. A wider range increases the spacing between output levels. With only 15 signed levels, the rounding cost can outweigh the benefit of less clipping.

## Change one assumption

Open `experiment.ipynb` in a local Jupyter environment with NumPy. The default range uses the 99.9th percentile of absolute calibration partial sums. Try 99.0 or 99.99 in the last cell to see how the rounding step and clipping change together.

For an independent comparison, run `python3 cim.py --export-fixture`. Load `results/fixture.npz` with `numpy.load`. The seed 11 fixture includes separate inputs for calibration and testing, ideal weights, programmed conductances and the ideal output. Review [the comparison protocol](https://microtwin.us.com/resources/compare-simulators/?utm_source=github) before comparing implementations.

This synthetic study measures matrix multiplication error. It excludes wire resistance, read noise, drift and peripheral timing. Silicon performance, energy, latency and end-to-end model accuracy require separate validation.

## Work with MicroTwin US

[Request a semiconductor modeling demo](https://microtwin.us.com/demo/?topic=semiconductors&utm_source=github) or [propose a benchmark by email](mailto:jennyma@microtwin.us.com?subject=CIM%20benchmark%20from%20GitHub). Start with array dimensions, precision and one target metric. Use only synthetic examples in public discussions. Keep proprietary files, device data and model weights private.
