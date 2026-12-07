# Limitations

- Synthetic data is unrealistically clean; high recall is not real-world evidence. No hardware, MuJoCo, or sim-to-real results.
- Real LeRobot adapter is untested on actual Parquet snapshots in this environment; real registry entries and source licences must be verified separately. ALOHA placeholder is excluded.
- Canonical release schema stores time and rotational joint state only. Geometry utilities are not an end-to-end pose harmonizer. Cross-embodiment releases are separate; no assumption of semantic equivalence across different joints.
- Filtering assumes numeric trajectories that can be approximated on a uniform grid; large gaps and angular wrapping require additional policy. No anti-alias orientation filter.
- Thresholds are empirical, not a guaranteed FPR; bootstrap intervals conditional on fixed calibration and independent episodes. Minimum detectable severity is a grid point estimate. No independent hardware labels or real fault validation.
- Hashes provide integrity against accidental edits, not authentication. The data Merkle root does not commit to every manifest field or episode identity; protect the whole manifest externally.
- No action/video ingestion, DuckDB quality table, physical system identification, or real robot calibration.
