"""Synthetic clean episodes for tests and the offline demo (NOT real robot data)."""
import numpy as np
from .schema import Episode


def make_episodes(emb, n=60, T=300, seed=0, jitter_sd=1e-4):
    rng = np.random.default_rng(seed)
    lo, hi = np.array(emb.joint_limits_low), np.array(emb.joint_limits_high)
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    dt = 1.0 / emb.control_hz
    eps = []
    for i in range(n):
        idx = np.arange(T)
        t = idx * dt + rng.normal(0, jitter_sd, T)
        t[0] = 0.0
        t = np.maximum.accumulate(t) + idx * 1e-12
        k = rng.uniform(0.2, 0.9, size=emb.n_joints)
        f = rng.uniform(0.1, 0.6, size=emb.n_joints)
        ph = rng.uniform(0, 2 * np.pi, size=emb.n_joints)
        q = mid + half * k * np.sin(2 * np.pi * f * (idx * dt)[:, None] + ph)
        q = q + rng.normal(0, 1e-3, q.shape)
        eps.append(Episode(f"ep{i:05d}", emb.embodiment_id, t, q, "synthetic"))
    return eps
