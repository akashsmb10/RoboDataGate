"""Fault-injection benchmark: detection rate per (fault, severity, validator) and clean FPR."""
import numpy as np
import pandas as pd
from .calibrate import detect
from .faults import FAULTS


def bootstrap_rate(hits, rng, draws=500):
    a = np.asarray(hits, dtype=float)
    if not len(a): raise ValueError("empty benchmark")
    rates = a[rng.integers(0, len(a), (draws, len(a)))].mean(axis=1)
    lo, hi = np.quantile(rates, [.025, .975])
    return dict(detection_rate=float(a.mean()), ci_low=float(lo), ci_high=float(hi), n=len(a))

def run(test_clean, emb, thresholds, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    ci_rng = np.random.default_rng(seed + 10000)
    fp = [any(detect(ep, emb, thresholds).values()) for ep in test_clean]
    rows.append(dict(fault="clean", severity=0.0, validator="ANY", **bootstrap_rate(fp, ci_rng)))
    for fname, (inj, sevs) in FAULTS.items():
        for s in sevs:
            hits = {v: [] for v in thresholds}
            anyhit = []
            for ep in test_clean:
                res = detect(inj(ep, s, rng), emb, thresholds)
                for v, h in res.items():
                    hits[v].append(h)
                anyhit.append(any(res.values()))
            for v, h in hits.items():
                rows.append(dict(fault=fname, severity=s, validator=v, **bootstrap_rate(h, ci_rng)))
            rows.append(dict(fault=fname, severity=s, validator="ANY", **bootstrap_rate(anyhit, ci_rng)))
    return pd.DataFrame(rows)


def min_detectable_severity(df, target=0.9, validator="ANY"):
    """Smallest severity with detection_rate >= target, per fault (None if never).
    Point estimate on the tested severity grid, not a continuous threshold."""
    out = {}
    for f, g in df[(df.validator == validator) & (df.fault != "clean")].groupby("fault"):
        ok = g[g.detection_rate >= target].severity
        out[f] = None if ok.empty else float(ok.min())
    return out
