"""Validators expose a scalar statistic per episode. A threshold calibrated on clean data
turns the statistic into a detector with a nominal false-positive budget (see calibrate.py)."""
import numpy as np


def _clean_dt(ep):
    d = np.diff(ep.t)
    return d[np.isfinite(d) & (d > 0)]


def stat_nonfinite(ep, emb):
    return float((~np.isfinite(ep.q)).sum() + (~np.isfinite(ep.t)).sum())


def stat_time_nonmonotonic(ep, emb):
    t = ep.t[np.isfinite(ep.t)]
    return float((np.diff(t) <= 0).sum())


def stat_jitter(ep, emb):
    d = _clean_dt(ep)
    return float(np.std(d) / np.median(d)) if len(d) > 2 else float("inf")


def stat_dropped(ep, emb):
    d = _clean_dt(ep)
    return float(np.max(d) / np.median(d)) if len(d) > 2 else float("inf")


def stat_drift(ep, emb):
    ok = np.isfinite(ep.t)
    idx = np.arange(len(ep.t))[ok]
    if len(idx) < 2: return float("inf")
    slope = np.polyfit(idx, ep.t[ok], 1)[0]
    return float(abs(slope * emb.control_hz - 1.0))


def stat_joint_limit(ep, emb):
    lo, hi = np.array(emb.joint_limits_low), np.array(emb.joint_limits_high)
    q = np.nan_to_num(ep.q, nan=0.0, posinf=1e12, neginf=-1e12)
    viol = np.maximum(q - hi, lo - q).clip(min=0) / (hi - lo)
    return float(viol.max())


def stat_unit_scale(ep, emb):
    lo, hi = np.array(emb.joint_limits_low), np.array(emb.joint_limits_high)
    half = (hi - lo) / 2
    q = np.nan_to_num(ep.q, nan=0.0, posinf=1e12, neginf=-1e12)
    ratio = (np.abs(q - (hi + lo) / 2).max(axis=0) / half).max()
    return float(abs(np.log10(max(ratio, 1e-12))))


def stat_frozen(ep, emb):
    same = np.diff(np.nan_to_num(ep.q, nan=0.0), axis=0) == 0
    best = 0
    for j in range(same.shape[1]):
        run = 0
        for v in same[:, j]:
            run = run + 1 if v else 0
            best = max(best, run)
    return best / max(len(ep.t), 1)


def stat_spike(ep, emb):
    d2 = np.diff(np.nan_to_num(ep.q, nan=0.0), n=2, axis=0)
    if len(d2) == 0: return float("inf")
    med = np.median(d2, axis=0)
    mad = np.median(np.abs(d2 - med), axis=0) * 1.4826 + 1e-12
    return float((np.abs(d2 - med) / mad).max())


VALIDATORS = {
    "nonfinite": stat_nonfinite,
    "time_nonmonotonic": stat_time_nonmonotonic,
    "jitter": stat_jitter,
    "dropped_frames": stat_dropped,
    "drift": stat_drift,
    "joint_limit": stat_joint_limit,
    "unit_scale": stat_unit_scale,
    "frozen_sensor": stat_frozen,
    "spike": stat_spike,
}
