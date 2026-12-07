from pathlib import Path
import numpy as np
import pandas as pd
from datagate.registry import load_registry, registry_hash
from datagate.synth import make_episodes
from datagate.calibrate import calibrate, detect
from datagate.faults import FAULTS
from datagate.release import build_release
from datagate_verify import verify_release

REG = Path(__file__).resolve().parents[1] / "registry" / "embodiments"

def setup():
    reg = load_registry(REG); emb = reg["synthetic_arm6"]
    ref = make_episodes(emb, n=200, seed=1)
    test = make_episodes(emb, n=100, seed=2)
    return reg, emb, ref, test, calibrate(ref, emb, 0.05)

def test_registry_skips_incomplete_placeholder():
    assert "aloha_sim" not in load_registry(REG)

def test_clean_false_positive_rate_is_controlled():
    _, emb, _, test, thr = setup()
    fpr = np.mean([any(detect(e, emb, thr).values()) for e in test])
    assert fpr <= 0.15   # nominal 0.05; loose bound for 100 episodes

def test_severe_faults_are_detected():
    _, emb, _, test, thr = setup(); rng = np.random.default_rng(0)
    for name, (inj, sev) in FAULTS.items():
        rate = np.mean([any(detect(inj(e, sev[-1], rng), emb, thr).values()) for e in test[:30]])
        assert rate >= 0.9, (name, rate)

def test_release_is_deterministic(tmp_path):
    reg, emb, _, test, thr = setup()
    m1 = build_release(test, tmp_path / "a", "1", emb.__dict__, thr, registry_hash(reg), "t", registry={k:v.__dict__ for k,v in reg.items()})
    m2 = build_release(test, tmp_path / "b", "1", emb.__dict__, thr, registry_hash(reg), "t", registry={k:v.__dict__ for k,v in reg.items()})
    assert m1["merkle_root"] == m2["merkle_root"]

def test_verifier_passes_clean_and_catches_value_tampering(tmp_path):
    reg, emb, _, test, thr = setup()
    build_release(test, tmp_path, "1", emb.__dict__, thr, registry_hash(reg), "t", registry={k:v.__dict__ for k,v in reg.items()})
    ok, probs = verify_release(tmp_path); assert ok, probs
    f = next((tmp_path / "data").glob("*.csv")); df = pd.read_csv(f, float_precision="round_trip")
    df.iloc[5, 1] += 1e-6; df.to_csv(f, index=False, float_format="%.17g")
    ok, probs = verify_release(tmp_path)
    assert not ok and any("hash mismatch" in p for p in probs)

def test_verifier_catches_removed_episode(tmp_path):
    reg, emb, _, test, thr = setup()
    build_release(test, tmp_path, "1", emb.__dict__, thr, registry_hash(reg), "t", registry={k:v.__dict__ for k,v in reg.items()})
    next((tmp_path / "data").glob("*.csv")).unlink()
    ok, _ = verify_release(tmp_path); assert not ok

def test_verifier_catches_unlisted_extra_file(tmp_path):
    reg, emb, _, test, thr = setup()
    build_release(test, tmp_path, "1", emb.__dict__, thr, registry_hash(reg), "t", registry={k:v.__dict__ for k,v in reg.items()})
    pd.DataFrame({"t": [0.0, 1.0], "q0": [0.0, 0.0]}).to_csv(tmp_path / "data" / "rogue.csv", index=False)
    ok, probs = verify_release(tmp_path); assert not ok and any("unlisted" in p for p in probs)
