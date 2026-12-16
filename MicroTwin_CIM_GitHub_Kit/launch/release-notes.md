# v0.1.0 · ADC range transfer in analog CIM arrays

What changes when the number of active rows quadruples and the ADC keeps its old range?

We simulated a 256 × 64 matrix with differential conductance pairs. With a 2% programming standard deviation per device and 256 active rows, increasing resolution from 6 to 8 bits reduced relative output error from 18.65% to 18.60% under the inherited range. Recalibrating the range at 6 bits reduced it to 5.63%.

This release includes the NumPy model, a worked notebook, calibration and test splits, nine automated tests and per-seed results. Use `python3 cim.py --export-fixture` to generate inputs for a comparison.

All results are synthetic. We welcome reproductions that document how the converter range is set and where differential subtraction happens.
