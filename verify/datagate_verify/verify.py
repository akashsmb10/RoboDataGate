"""INDEPENDENT verifier. Must not import anything from `datagate`.
Implements docs/MANIFEST_SPEC.md from scratch: recompute hashes from the data on disk,
check the Merkle root, schema columns, and basic sanity (finite values, increasing time)."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd


def _ep_hash(arr, cols):
    h = hashlib.sha256()
    h.update(b"RDG1|" + f"{arr.shape[0]}x{arr.shape[1]}|".encode() + "|".join(cols).encode() + b"|")
    h.update(np.ascontiguousarray(arr, dtype="<f8").tobytes())
    return h.hexdigest()


def _root(leaves):
    lvl = [bytes.fromhex(x) for x in leaves]
    if not lvl:
        return hashlib.sha256(b"").hexdigest()
    while len(lvl) > 1:
        if len(lvl) % 2:
            lvl.append(lvl[-1])
        lvl = [hashlib.sha256(lvl[i] + lvl[i + 1]).digest() for i in range(0, len(lvl), 2)]
    return lvl[0].hex()


def verify_release(path):
    """Independent implementation; no builder imports. Fail closed on malformed input."""
    root = Path(path); problems = []
    try:
        m = json.loads((root / "manifest.json").read_text())
        cfg = json.loads((root / "config.json").read_text())
        reg = json.loads((root / "registry.json").read_text())
        digest = lambda obj: hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()
        if digest(cfg) != m["config_sha256"]: problems.append("config hash mismatch")
        if digest(reg) != m["registry_sha256"]: problems.append("registry hash mismatch")
        emb = cfg["embodiment"]
        if reg[emb["embodiment_id"]] != emb: problems.append("registry/config disagreement")
        if cfg["schema_version"] != m["schema_version"]: problems.append("schema version mismatch")
        ids = [e["episode_id"] for e in m["episodes"]]
        if ids != sorted(set(ids)): problems.append("episode IDs not unique and sorted")
        leaves, listed = [], set()
        import re
        storage = m["storage"]
        if storage not in ("csv", "parquet"): raise ValueError("invalid storage")
        for e in m["episodes"]:
            ident = e["episode_id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", ident) or e["file"] != f"data/{ident}.{storage}":
                problems.append("unsafe path or ID"); continue
            listed.add(e["file"]); f = root / e["file"]
            if f.is_symlink() or not f.is_file(): problems.append(f"missing or unsafe file {e['file']}"); continue
            df = pd.read_csv(f, float_precision="round_trip") if storage == "csv" else pd.read_parquet(f)
            cols = ["t"] + [f"q{i}" for i in range(emb["n_joints"])]
            arr = df.to_numpy(dtype="<f8")
            if list(df.columns) != cols or e["columns"] != cols or len(arr) != e["n_rows"]:
                problems.append(f"{ident}: schema mismatch"); continue
            h = _ep_hash(arr, cols); leaves.append(h)
            if h != e["sha256"]: problems.append(f"{ident}: content hash mismatch")
            if len(arr)<3 or not np.isfinite(arr).all() or np.any(np.diff(arr[:,0])<=0):
                problems.append(f"{ident}: integrity failure"); continue
            for name,value in quality_stats(arr, emb).items():
                if value > cfg["thresholds"][name]: problems.append(f"{ident}: validator {name} failed")
        actual = {p.relative_to(root).as_posix() for p in (root / "data").iterdir()}
        if actual-listed: problems.append("unlisted file in release")
        if _root(leaves) != m["merkle_root"]: problems.append("merkle root mismatch")
    except Exception as exc:
        problems.append(f"invalid release: {exc}")
    return not problems, problems


def quality_stats(a, emb):
    """Recompute the nine statistics from the documented equations."""
    t, q = a[:,0], a[:,1:]; d=np.diff(t); lo=np.array(emb["joint_limits_low"]); hi=np.array(emb["joint_limits_high"])
    ratio=np.max(np.max(np.abs(q-(lo+hi)/2),axis=0)/((hi-lo)/2))
    longest=0
    for col in q.T:
        run=0
        for x,y in zip(col[:-1],col[1:]):
            run=run+1 if x==y else 0; longest=max(longest,run)
    dd=np.diff(q,n=2,axis=0); med=np.median(dd,axis=0); mad=np.median(np.abs(dd-med),axis=0)*1.4826+1e-12
    return {"nonfinite":0., "time_nonmonotonic":0., "jitter":np.std(d)/np.median(d) if len(d)>2 else np.inf,
        "dropped_frames":np.max(d)/np.median(d) if len(d)>2 else np.inf,
        "drift":abs(np.polyfit(np.arange(len(t)),t,1)[0]*emb["control_hz"]-1),
        "joint_limit":np.max(np.maximum(q-hi,lo-q).clip(min=0)/(hi-lo)),
        "unit_scale":abs(np.log10(max(ratio,1e-12))), "frozen_sensor":longest/len(t),
        "spike":np.max(np.abs(dd-med)/mad)}
