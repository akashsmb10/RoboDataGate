# Interview study guide

1. What is an embodiment? A specific robot configuration and its measurement conventions, dimensions and limits.
2. What is an episode? A time-ordered record of a single task execution or rollout.
3. Why harmonize units? Identical values may represent different physical quantities; only compatible, sourced units can be converted.
4. Why are q and -q equivalent? Unit quaternions double-cover SO(3), so both produce the same rotation matrix.
5. Why SLERP? It interpolates orientations along the shortest rotation arc rather than treating quaternion components as independent positions.
6. Why filter before downsampling? Frequencies above the new Nyquist limit can alias into low frequencies.
7. Why split calibration and test episodes? To avoid optimistic performance from tuning thresholds on evaluated data.
8. Why Bonferroni? A union bound allocates the nominal false-positive budget across validators. Estimated quantiles do not guarantee population control.
9. Why inject faults? To evaluate detection against known artificial labels at controlled severities; this does not establish real fault sensitivity.
10. What is the unit of bootstrap? The held-out episode, rather than correlated frames. Intervals here are conditional on calibrated thresholds.
11. Why an independent verifier? Separate implementation can detect corrupt snapshots and builder mistakes, though common specification errors can remain.
12. What is a Merkle root? A tree hash summarizing ordered episode content hashes; not a signature or full provenance proof.

## Two-minute explanation outline

Problem: heterogeneous robot data must be consistent before training or evaluation. Approach: explicit metadata, canonical joint states, empirical quality thresholds, controlled fault experiments and independently checked releases. Evidence: quote only actual local run outputs. Limitations: synthetic experiments, incomplete real-data integration, no hardware validation. Next step: source and pin real datasets and recalibrate on held-out real episodes.
