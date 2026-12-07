"""Threshold calibration on clean episodes with a Bonferroni-split false-positive budget."""
import numpy as np
from .validators import VALIDATORS


def clean_stats(episodes, emb):
    return {n: np.array([f(ep, emb) for ep in episodes]) for n, f in VALIDATORS.items()}


def calibrate(episodes, emb, alpha_total=0.05):
    """Return {validator: threshold}. Detection rule: statistic > threshold.
    Bonferroni splits the nominal budget; held-out FPR must be measured.
    TODO(student): bootstrap a CI for each threshold over the reference episodes (RQ3)."""
    if not 0 < alpha_total < 1 or not episodes: raise ValueError("invalid calibration input")
    stats = clean_stats(episodes, emb)
    if any(not np.isfinite(v).all() for v in stats.values()): raise ValueError("nonfinite reference statistics")
    a = alpha_total / len(VALIDATORS)
    return {n: float(np.quantile(v, 1 - a)) for n, v in stats.items()}


def detect(ep, emb, thresholds):
    return {n: bool(VALIDATORS[n](ep, emb) > thr) for n, thr in thresholds.items()}
