// Synthetic example. Values and first-order propagation refer to one calibration point.
package CalibrationUncertainty {
    private import ScalarValues::*;

    // PSUM concept-aligned subset, expressed with native SysML v2 metadata.
    // This is not the full PSUM metamodel or a PSUM conformance claim.
    enum def UncertaintyNature { Aleatory; Epistemic; }
    enum def UncertaintyKind { Content; }
    metadata def PSUMUncertainty {
        attribute kind : UncertaintyKind;
        attribute nature : UncertaintyNature;
        attribute sourceId : String;
        attribute evidenceId : String;
        attribute standardUncertainty : Real;
    }

    part def CalibrationChain {
        // R1, readings.csv: rawMean is the arithmetic mean of five readings.
        attribute rawMean : Real = 100.0 {
            metadata rawMeanUncertainty : PSUMUncertainty {
                kind = UncertaintyKind::Content;
                nature = UncertaintyNature::Aleatory;
                sourceId = "reading_variation";
                evidenceId = "readings_csv";
                standardUncertainty = 0.7071067811865476;
            }
        }
        attribute rawMeanVariance : Real = 0.5;

        // R3: gain and offset standard uncertainties are squared here.
        attribute gain : Real = 2.0 {
            metadata gainUncertainty : PSUMUncertainty {
                kind = UncertaintyKind::Content;
                nature = UncertaintyNature::Epistemic;
                sourceId = "gain_calibration_knowledge";
                evidenceId = "requirement_r3";
                standardUncertainty = 0.01;
            }
        }
        attribute gainVariance : Real = 0.0001;
        attribute offsetC : Real = 1.0 {
            metadata offsetUncertainty : PSUMUncertainty {
                kind = UncertaintyKind::Content;
                nature = UncertaintyNature::Epistemic;
                sourceId = "offset_calibration_knowledge";
                evidenceId = "requirement_r3";
                standardUncertainty = 0.20;
            }
        }
        attribute offsetVariance : Real = 0.04;

        // R2 and calibration.py:5.
        attribute temperatureC : Real = gain * rawMean + offsetC;

        // R4-R5: first-order propagation, valid under the stated independence assumption.
        attribute temperatureVariance : Real = gain * gain * rawMeanVariance
            + rawMean * rawMean * gainVariance + offsetVariance;
    }
}
