# WicroTwin CIM Lab

Can reducing ADC clipping increase output error? This repository contains the NumPy experiment behind WicroTwin’s analog compute-in-memory array simulator.

**[Run the 4-bit example](https://wicrotwin.us.com/simulator/?rows=128&bits=4&sigma=2&utm_source=github)** · [Inspect all five seeds](https://wicrotwin.us.com/data/runs.csv) · [Read the calibration guide](https://wicrotwin.us.com/resources/adc-range-and-precision/?utm_source=github)

Switch to 6 bits and repeat the simulation. With 128 active rows and 2% programming variation, the effect of recalibration on output error reverses.

For a separate model-level study, [explore the Qwen2.5-14B replay](https://wicrotwin.us.com/benchmarks/?mode=full&record=large&utm_source=github#twin). Both examples use simulated devices.
