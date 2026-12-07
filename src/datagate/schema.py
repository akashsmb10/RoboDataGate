"""Canonical episode representation.

Canonical conventions: SI units (m, rad, s), right-handed frames, quaternions xyzw,
time in seconds from episode start. TODO(student): add a Pydantic model, a schema version
policy and a per-episode metadata table (episode_id, source, embodiment_id, n_steps, fps).
"""
from dataclasses import dataclass
import numpy as np

SCHEMA_VERSION = "1.0"


@dataclass
class Episode:
    episode_id: str
    embodiment_id: str
    t: np.ndarray         # (T,) seconds
    q: np.ndarray         # (T, n_joints) radians
    source: str = "unknown"

    def columns(self):
        return ["t"] + [f"q{i}" for i in range(self.q.shape[1])]

    def to_array(self):
        return np.column_stack([self.t, self.q]).astype("<f8")
