# MicroTwin CIM Lab

**When you grow an analog array from 64 to 256 rows, should you add ADC bits or recalibrate the range?**

A reproducible NumPy experiment for analog compute-in-memory (CIM). Model a differential conductance pair, vary programming noise, digitize the partial sums and compare the output with an ideal matrix product.

[Explore the notebook](experiment.ipynb) · [Inspect the model](cim.py) · [Download the summary](results/summary.csv) · [Discuss a benchmark](mailto:jennyma@microtwin.us.com?subject=CIM%20benchmark%20from%20GitHub)

![With 256 rows and 2% programming noise, the 6-bit error drops from 18.65% to 5.63% after recalibration.](results/range-vs-bits.png)

At 256 rows, **10.41%** of partial sums exceed the range inherited from 64 rows. Two extra ADC bits give finer steps inside that range, but the largest values still saturate. Recalibrating on separate inputs cuts clipping to **0.10%**. Once the range fits, adding two bits reduces error from 5.63% to 4.79%.

These are synthetic matrix-vector multiplication results. The experiment makes no predictions about silicon performance, model accuracy, energy or latency.

## Reproduce the experiment

Run from this directory with Python and NumPy. The reference run used Python 3.12 and NumPy 2.3.5.

```bash
python3 -m pip install -r requirements.txt
python3 cim.py
python3 -m unittest -v
```

The sweep writes [270 individual trials](results/runs.csv) and [54 configurations](results/summary.csv). Each configuration uses the same five seed IDs. The two policies coincide at 64 rows as a control. To regenerate the chart, install `requirements-figure.txt` and run `python3 figure.py`.

## What changes when a tile grows?

The baseline reuses one 64-row ADC range. The alternative calibrates one range per tile height. In both cases the range is shared by all output columns and row tiles. We keep the programmed matrix and test vectors identical within each seed.

| Rows per tile | ADC conversions per output | Reuse 64-row range | Calibrate for this height |
| ---: | ---: | ---: | ---: |
| 64 | 4 | 5.67% | 5.67% |
| 128 | 2 | 8.51% | 5.66% |
| 256 | 1 | 18.65% | 5.63% |

Values are mean relative output errors at 6 bits and 2% per-device programming standard deviation. Fewer conversions here come from the assumed differential readout. Hardware implementations can differ.

### A counterexample at 4 bits

At 128 rows and 2% programming noise, recalibration lowers clipping from 2.13% to 0.11%, yet relative error **rises from 12.54% to 14.37%**. The wider range also increases the spacing between available output levels. With 15 signed levels, that cost can outweigh the reduction in clipping. The 99.9th percentile is a fixed policy in this study, with no claim of optimality.

## Change one assumption

Run [experiment.ipynb](experiment.ipynb) in a local Jupyter environment with NumPy. The last cell lets you change the calibration percentile. Try 99.0 or 99.99 on the same inputs. Wide ranges can reduce clipping while increasing the rounding step.

For an independent comparison run `python3 cim.py --export-fixture`. Load `results/fixture.npz` with `numpy.load`. It contains one synthetic realization with the split inputs, ideal weights, programmed conductances and ideal output. See [the comparison protocol](MODEL.md) before comparing simulators.

## Work with MicroTwin US

We welcome reproducible comparisons of ADC calibration and programming variation. Which practical constraint should the next experiment include — a shared bound across layers, a limited calibration budget or an input distribution shift?

Open a technical issue with a synthetic example, or [propose a private benchmark by email](mailto:jennyma@microtwin.us.com?subject=CIM%20benchmark%20from%20GitHub). Start with dimensions, precision, and one metric. Keep proprietary files, device data and model weights out of public issues.
