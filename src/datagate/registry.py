"""Embodiment registry: the single source of truth for units, limits, rates and frames."""
import hashlib
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
import yaml


@dataclass(frozen=True)
class Embodiment:
    embodiment_id: str
    n_joints: int
    joint_names: list
    joint_limits_low: list
    joint_limits_high: list
    units: dict = field(default_factory=dict)
    control_hz: float = 0.0
    quaternion_order: str = "xyzw"
    base_frame: str = "base_link"

    def validate(self):
        errs = []
        if self.n_joints <= 0:
            errs.append("n_joints must be > 0")
        for name in ("joint_names", "joint_limits_low", "joint_limits_high"):
            if len(getattr(self, name)) != self.n_joints:
                errs.append(f"{name} length != n_joints")
        if not errs and any(l >= h for l, h in zip(self.joint_limits_low, self.joint_limits_high)):
            errs.append("limit low >= high")
        if self.control_hz <= 0:
            errs.append("control_hz must be > 0")
        if self.quaternion_order not in ("xyzw", "wxyz"):
            errs.append("quaternion_order must be xyzw or wxyz")
        return errs


def load_embodiment(path):
    e = Embodiment(**yaml.safe_load(Path(path).read_text()))
    errs = e.validate()
    if errs:
        raise ValueError(f"{path}: " + "; ".join(errs))
    return e


def load_registry(directory):
    out = {}
    for p in sorted(Path(directory).glob("*.yaml")):
        try:
            e = load_embodiment(p)
            out[e.embodiment_id] = e
        except ValueError as ex:
            print(f"[registry] skipped incomplete entry: {ex}")
    return out


def registry_hash(reg):
    blob = json.dumps({k: asdict(v) for k, v in sorted(reg.items())}, sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()
