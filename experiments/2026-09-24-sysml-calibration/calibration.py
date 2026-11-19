"""Synthetic source implementation for the calibration case."""


def calibrate(raw_mean: float, gain: float, offset_c: float) -> float:
    return gain * raw_mean + offset_c
