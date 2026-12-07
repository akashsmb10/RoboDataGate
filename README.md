# RoboDataGate

**Robotics dataset harmonization, fault-injection benchmarking and independently verified releases.**

Research engineering prototype for episode-level robot joint-state quality. The offline workflow is executable; real LeRobot integration is experimental and not yet validated on downloaded data. No physical robot or sim-to-real experiments are claimed.

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
python -m datagate.cli demo --out releases/demo6
python -m datagate_verify releases/demo6
python -m datagate.cli demo --embodiment synthetic_arm3 --out releases/demo3
python -m datagate_verify releases/demo3
```

On Linux/macOS activate with `source .venv/bin/activate`. Use a fresh output directory for each run. Run from the repository root. Python 3.10+ is declared; CI targets 3.11.

## Architecture

```mermaid
flowchart TD
 A[Source episodes] --> B[Embodiment registry and explicit mapping]
 B --> C[Canonical joint states in radians and seconds]
 C --> D[Reference episodes: calibrate thresholds]
 C --> E[Held-out episodes: inject faults and benchmark]
 D --> E
 D --> F[Release gate]
 C --> F
 F --> G[Accepted episode files and hash manifest]
 F --> H[Excluded episode reasons]
 G --> I[Independent verifier]
```

## Implemented

- Two fictional robot configurations, with separate releases per embodiment.
- Explicit compatible unit conversions, rigid point transforms, quaternion convention utilities, SLERP and anti-alias filtering before numeric downsampling.
- Nine episode statistics, empirical quantile thresholds with Bonferroni allocation, seven fault injectors and episode-level bootstrap percentile intervals for detection rates.
- Release gate, exclusion reasons, configuration and registry hashes, Merkle tree over logical episode values.
- Independent verifier with no imports from the builder; recomputes hashes and nine statistics.
- Local LeRobot v3 Parquet joint-state adapter requiring explicit mapping, units and revision. It is untested against real snapshots; the supplied revision is a provenance label, not cryptographic proof of the local snapshot.

## Results and interpretation

See `examples/` for output from the actual offline demonstration run. These are synthetic results, not evidence of real robot performance. The clean reference and held-out samples are generated with different seeds. Empirical Bonferroni-split quantiles do not guarantee a population FPR. Bootstrap intervals are conditional on fixed thresholds and the chosen synthetic distribution, not simultaneous confidence bands. Degenerate intervals at zero or one are a known limitation. The smallest severity reaching 90% detection is a grid-based descriptive point estimate, not a confidence bound.

## Real datasets (next research milestone)

Install `python -m pip install -e ".[hub]"`. Obtain a small pinned snapshot after checking its dataset card, licence and `meta/info.json`. Create a sourced registry entry and supply explicit joint indices and per-dimension units to `datagate.adapters.lerobot.load_local_snapshot`. Do not map pixels or normalized gripper values to radians. Do not treat dataset fps as a verified physical control frequency without evidence. The adapter currently supports joint-state subsets only, not images, actions, or mixed joint types. Real-data calibration, multi-embodiment pooled release, dataset-specific mappings, DuckDB reporting and confidence intervals for minimum detectable severity remain future work.

## Reproducibility and security

CSV is the default offline release format (17 significant digits and round-trip parser). Parquet is optional. Hashes cover logical numeric content, not serialized file bytes. The manifest is unsigned: a party able to replace all data and metadata can forge a self-consistent release. Use an external trusted digest or signature for authenticity. See `docs/MANIFEST_SPEC.md` and `docs/LIMITS.md`.

## Interview preparation

See `docs/INTERVIEW.md`. Use measured results only, and distinguish work you personally implemented and verified from starter code or assisted development.
