# Initial technical post

When a compute-in-memory array grows from 64 to 256 active rows, would you spend two more ADC bits or recalibrate first?

At MicroTwin US, we tried both on a synthetic differential array. With a range inherited from 64 rows, 10.41% of partial sums clipped. At 256 rows, moving from 6 to 8 bits barely changed relative output error (18.65% to 18.60%). Recalibrating at 6 bits brought it down to 5.63%.

These are means over five paired seeds at 2% programming noise per device. The NumPy code and raw results make it easy to change the assumptions.

Which constraint would matter more in your design — shared ADC ranges across layers or limited calibration samples?

A counterexample worth reproducing is the 128-row, 4-bit case. The wider range cuts clipping but increases relative error from 12.54% to 14.37%. Does your converter convention change the outcome?
