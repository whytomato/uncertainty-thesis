"""Recompute the demo from the supplied data and check the SysML text."""

from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

from calibration import calibrate

ROOT = Path(__file__).resolve().parent


def main() -> None:
    with (ROOT / "readings.csv").open(newline="") as file:
        readings = [float(row["raw"]) for row in csv.DictReader(file)]

    raw_mean = statistics.mean(readings)
    raw_mean_variance = statistics.variance(readings) / len(readings)
    gain, u_gain = 2.0, 0.01
    offset_c, u_offset_c = 1.0, 0.20
    output = calibrate(raw_mean, gain, offset_c)
    terms = {
        "reading_noise": gain**2 * raw_mean_variance,
        "gain": raw_mean**2 * u_gain**2,
        "offset": u_offset_c**2,
    }
    variance = sum(terms.values())
    standard_uncertainty = math.sqrt(variance)

    model = (ROOT / "calibration.sysml").read_text()
    # sysmlpy is an independent third-party parser, not the OMG reference implementation.
    try:
        from sysmlpy import analyze, loads
        from sysmlpy.evaluator import evaluate_expression
    except ImportError as exc:
        raise SystemExit("Install sysmlpy==0.75.0 to run model checks") from exc
    parsed = loads(model)
    analysis = analyze(parsed)
    errors = [{"code": issue.code, "message": issue.message} for issue in analysis.errors]
    if errors:
        raise SystemExit(json.dumps(errors, ensure_ascii=False, indent=2))

    round_tripped_model = str(parsed)
    psum_annotations = (
        "rawMeanUncertainty", "gainUncertainty", "offsetUncertainty",
    )
    assert all(name in round_tripped_model for name in psum_annotations)

    model_output = evaluate_expression(
        "temperatureC", model=parsed,
        element="CalibrationUncertainty::CalibrationChain",
    )
    model_variance = evaluate_expression(
        "temperatureVariance", model=parsed,
        element="CalibrationUncertainty::CalibrationChain",
    )

    # Check the generated expressions against the independently executed source.
    assert math.isclose(raw_mean, 100.0)
    assert math.isclose(raw_mean_variance, 0.5)
    assert math.isclose(output, 201.0)
    assert math.isclose(variance, 3.04)
    assert math.isclose(model_output, output)
    assert math.isclose(model_variance, variance)

    result = {
        "readings": readings,
        "raw_mean": raw_mean,
        "raw_mean_standard_uncertainty": math.sqrt(raw_mean_variance),
        "temperature_c": output,
        "variance_terms_c2": terms,
        "temperature_variance_c2": variance,
        "temperature_standard_uncertainty_c": standard_uncertainty,
        "evaluated_sysml_temperature_c": model_output,
        "evaluated_sysml_variance_c2": model_variance,
        "requirement_r5": "pass" if standard_uncertainty <= 2.0 else "fail",
        "sysmlpy_0_75_0": {"parse": "pass", "semantic_errors": errors,
                              "warnings": sorted({i.code for i in analysis.warnings})},
        "psum_concept_metadata_round_trip": list(psum_annotations),
        "psum_specification_conformance": "not_checked",
        "omg_reference_validator": "not_run_java_runtime_unavailable",
    }
    (ROOT / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
