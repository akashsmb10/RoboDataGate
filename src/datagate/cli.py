import argparse
from pathlib import Path
from .registry import load_registry, registry_hash
from .synth import make_episodes
from .calibrate import calibrate
from .benchmark import run, min_detectable_severity
from .release import build_release


def demo(out, embodiment_id="synthetic_arm6"):
    reg = load_registry(Path(__file__).resolve().parents[2] / "registry" / "embodiments")
    emb = reg[embodiment_id]
    ref = make_episodes(emb, n=200, seed=1)    # clean reference for calibration
    test = make_episodes(emb, n=100, seed=2)   # held-out clean episodes
    thr = calibrate(ref, emb, alpha_total=0.05)
    df = run(test, emb, thr, seed=3)
    Path(out).mkdir(parents=True, exist_ok=True)
    df.to_csv(Path(out) / "benchmark.csv", index=False)
    print(df[df.validator == "ANY"].to_string(index=False))
    print("min detectable severity (>=90% detection):", min_detectable_severity(df))
    m = build_release(test, out, "0.1.0", emb.__dict__, thr, registry_hash(reg), "synthetic demo data", registry={k:v.__dict__ for k,v in reg.items()})
    print("release written:", out, "merkle_root:", m["merkle_root"][:16], "...")
    print("verify with: PYTHONPATH=verify python -m datagate_verify", out)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    d = sub.add_parser("demo"); d.add_argument("--out", default="releases/demo")
    d.add_argument("--embodiment", default="synthetic_arm6", choices=["synthetic_arm6", "synthetic_arm3"])
    a = ap.parse_args()
    demo(a.out, a.embodiment) if a.cmd == "demo" else ap.print_help()


if __name__ == "__main__":
    main()
