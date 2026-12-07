"""Fault injectors with a severity parameter. Each returns a NEW Episode."""
import copy
import numpy as np


def _c(ep):
    return copy.deepcopy(ep)


def scale_units(ep, factor, rng=None):
    e = _c(ep); e.q = e.q * factor; return e


def spike(ep, magnitude, rng):
    e = _c(ep); i = int(rng.integers(2, len(e.t) - 2)); j = int(rng.integers(0, e.q.shape[1]))
    e.q[i, j] += magnitude * e.q[:, j].std(); return e


def jitter(ep, sd_fraction, rng):
    e = _c(ep); dt = np.median(np.diff(e.t))
    e.t = np.maximum.accumulate(e.t + rng.normal(0, sd_fraction * dt, len(e.t)))
    e.t = e.t + np.arange(len(e.t)) * 1e-12; return e


def drop_frames(ep, gap_frames, rng):
    e = _c(ep); n = len(e.t); gap = int(gap_frames)
    if gap <= 0 or gap >= n - 10:
        return e
    s = int(rng.integers(5, n - gap - 5)); keep = np.r_[0:s, s + gap:n]
    e.t, e.q = e.t[keep], e.q[keep]; return e


def clock_drift(ep, epsilon, rng=None):
    e = _c(ep); e.t = e.t * (1 + epsilon); return e


def freeze(ep, run_fraction, rng):
    e = _c(ep); n = len(e.t); L = int(run_fraction * n)
    if L < 2:
        return e
    s = int(rng.integers(0, n - L)); j = int(rng.integers(0, e.q.shape[1]))
    e.q[s:s + L, j] = e.q[s, j]; return e


def insert_nan(ep, count, rng):
    e = _c(ep)
    indices = rng.choice(e.q.size, size=min(int(count), e.q.size), replace=False)
    e.q.flat[indices] = np.nan
    return e


# fault name -> (injector, severities from mild to severe)
FAULTS = {
    "unit_scale": (scale_units, [1.05, 1.2, 2.0, 10.0, 57.2958]),
    "spike": (spike, [2, 5, 10, 20, 50]),
    "jitter": (jitter, [0.01, 0.05, 0.1, 0.3, 0.6]),
    "dropped_frames": (drop_frames, [1, 2, 3, 5, 10]),
    "clock_drift": (clock_drift, [1e-4, 1e-3, 1e-2, 5e-2, 2e-1]),
    "frozen_sensor": (freeze, [0.02, 0.05, 0.1, 0.3, 0.6]),
    "nan": (insert_nan, [1, 2, 5, 10, 20]),
}
