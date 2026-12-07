# Roadmap: what is done, what you must build

DONE in the scaffold (tested, 13 tests): quaternion/SE(3) utilities, registry loader, synthetic data, 9 validators
with calibrated thresholds, 7 fault injectors, benchmark, deterministic release builder, independent verifier.

YOU BUILD (in this order):
1. Read your own code until you can explain every function. Break things on purpose and watch tests fail.
2. LeRobot adapter (src/datagate/adapters/lerobot.py): read meta/info.json first; pin dataset revision; check licence.
3. Fill registry entries from REAL metadata (aloha_sim.yaml is a placeholder). Add a second, different embodiment.
4. Realistic clean data; re-calibrate; make the fault benchmark informative.
5. Harmonizer: unit detection/conversion per registry, resampling with anti-alias filter, SLERP for rotations.
6. Bootstrap CIs on thresholds and on detection rates; min-detectable-severity with CIs; confusion between faults (RQ2).
7. Per-episode quality table in DuckDB; release gate (exclude failing episodes with recorded reasons).
8. Verifier red-team: 5+ tamper cases; verifier re-runs validators; registry hash check.
9. Property-based tests (hypothesis) for transforms; README with exact commands; limits doc.
10. Optional: cross-release drift (KS/PSI), video frame-count checks, FK consistency, FastAPI dashboard.
