# Synthetic calibration case

This is a deliberately synthetic teaching example, not a real sensor specification.

R1. For five repeated readings of one stable input, use their arithmetic mean `rawMean` as the input to the calibration function.

R2. The calibration function is `temperatureC = gain * rawMean + offsetC`.

R3. The calibrated coefficients are `gain = 2.0 °C/reading` and `offsetC = 1.0 °C`. Their **standard uncertainties** are `uGain = 0.01 °C/reading` and `uOffsetC = 0.20 °C`.

R4. Estimate the standard uncertainty of `rawMean` as the sample standard deviation divided by the square root of the number of readings. Treat reading noise, gain error, and offset error as mutually independent for this demonstration.

R5. Report the first-order propagated standard uncertainty of `temperatureC`. Accept this calibration point if it is at most `2.0 °C`.

No input distribution, expanded uncertainty, confidence level, or behavior outside this calibration point is specified.
