"""Deterministic release builder. Hash spec: docs/MANIFEST_SPEC.md (the verifier re-implements it independently)."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .schema import SCHEMA_VERSION
from .registry import Embodiment
from .calibrate import detect
from .validators import VALIDATORS
import re


def episode_hash(arr, columns):
    h = hashlib.sha256()
    h.update(b"RDG1|" + f"{arr.shape[0]}x{arr.shape[1]}|".encode() + "|".join(columns).encode() + b"|")
    h.update(np.ascontiguousarray(arr, dtype="<f8").tobytes())
    return h.hexdigest()


def merkle_root(leaves):
    level = [bytes.fromhex(x) for x in leaves]
    if not level:
        return hashlib.sha256(b"").hexdigest()
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def build_release(episodes, out_dir, version, embodiment, thresholds, reg_hash, source_note, excluded=None, registry=None, storage="csv"):
    """Publish only accepted episodes; reject duplicate or unsafe identifiers."""
    out = Path(out_dir)
    if (out / "manifest.json").exists() or (out / "data").exists():
        raise ValueError("release directory must be new")
    episodes = list(episodes)
    ids = [e.episode_id for e in episodes]
    if len(set(ids)) != len(ids) or any(not re.fullmatch(r"[A-Za-z0-9_-]+", i) for i in ids):
        raise ValueError("duplicate or unsafe episode ID")
    emb = Embodiment(**embodiment)
    if emb.validate(): raise ValueError(emb.validate())
    if storage not in ("csv", "parquet"): raise ValueError("unsupported storage")
    if registry is None:
        registry = {emb.embodiment_id: embodiment}
    digest = lambda obj: hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()
    if registry.get(emb.embodiment_id) != embodiment: raise ValueError("registry mismatch")
    # The actual bundled registry is authoritative, not an unchecked caller hash.
    actual_hash = digest(registry)
    if reg_hash != actual_hash: raise ValueError("registry hash mismatch")
    cfg = {"thresholds": thresholds, "embodiment": embodiment, "schema_version": SCHEMA_VERSION}
    if set(thresholds) != set(VALIDATORS):
        raise ValueError("incomplete thresholds")
    (out / "data").mkdir(parents=True)
    entries, rejected = [], list(excluded or [])
    for ep in sorted(episodes, key=lambda e: e.episode_id):
        arr, cols = ep.to_array(), ep.columns()
        arr[arr == 0] = 0.0
        if ep.embodiment_id != emb.embodiment_id or ep.q.ndim != 2 or ep.q.shape[1] != emb.n_joints or len(ep.t) < 3:
            rejected.append({"episode_id": ep.episode_id, "reasons": ["schema"]}); continue
        flags = [k for k,v in detect(ep, emb, thresholds).items() if v]
        if not np.isfinite(arr).all() or np.any(np.diff(ep.t)<=0): flags.append("hard_integrity")
        if flags:
            rejected.append({"episode_id": ep.episode_id, "reasons": sorted(set(flags))}); continue
        fname = f"data/{ep.episode_id}.{storage}"
        df = pd.DataFrame(arr, columns=cols)
        if storage == "csv": df.to_csv(out / fname, index=False, float_format="%.17g")
        else: df.to_parquet(out / fname, index=False)
        entries.append({"episode_id": ep.episode_id, "file": fname, "n_rows": int(arr.shape[0]), "columns": cols, "sha256": episode_hash(arr, cols)})
    manifest = {"release_version": version, "schema_version": SCHEMA_VERSION, "registry_sha256": actual_hash,
        "source": source_note, "config_sha256": digest(cfg), "excluded_episodes": rejected,
        "episodes": entries, "merkle_root": merkle_root([e["sha256"] for e in entries]), "storage": storage}
    for name,obj in [("registry.json",registry),("config.json",cfg),("manifest.json",manifest)]:
        (out/name).write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False),encoding="utf-8")
    return manifest
