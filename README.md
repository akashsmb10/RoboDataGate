
# RoboDataGate

### Robotics Data Harmonization, Quality Benchmarking & Independent Verification

A robotics data engineering framework that standardizes heterogeneous robot datasets, detects data quality issues, evaluates validator reliability through controlled fault injection, and generates independently verifiable dataset releases.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy)
![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas)
![Tests](https://img.shields.io/badge/Local_Tests-24_Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-Research_Prototype-blue)

[![Live Dashboard](https://img.shields.io/badge/Live_Dashboard-Explore_RoboDataGate-00897B?style=for-the-badge&logo=github&logoColor=white)](https://akashsmb10.github.io/RoboDataGate/)

### Interactive Live Demo

Explore robot embodiments, data harmonization, fault injection, statistical benchmarking and independent release verification through the interactive research dashboard.

**[Launch RoboDataGate — Robotics Data Intelligence Lab](https://akashsmb10.github.io/RoboDataGate/)**


**[Architecture](#system-architecture) · [Features](#key-features) · [Results](#experimental-results) · [Quick Start](#quick-start) · [Documentation](#documentation)**

---

## Overview

Robotic systems generate large amounts of data through sensors, actuators and control systems. However, datasets from different robots often have inconsistent units, coordinate frames, sampling frequencies and measurement conventions.

RoboDataGate addresses these challenges through a unified data processing and quality evaluation framework.

Unlike conventional data validation pipelines, it also evaluates the reliability of its own validators using controlled fault-injection experiments.

### Project Highlights

| Component | Implementation |
|---|---|
| Robot embodiments | 2 synthetic configurations |
| Automated tests | 24 passed |
| Quality statistics | 9 |
| Fault injection techniques | 7 |
| Fault-severity configurations | 70 |
| Statistical evaluation | Bootstrap confidence intervals |
| Dataset integrity | SHA-256 and Merkle trees |
| Independent release verification | 2/2 passed |

---

## Problem Statement

Consider two robotic systems recording manipulation trajectories:

| Attribute | Robot A | Robot B |
|---|---|---|
| Joint angles | Degrees | Radians |
| Position | Centimetres | Metres |
| Sampling frequency | 30 Hz | 50 Hz |
| Timestamp | Milliseconds | Seconds |
| Coordinate frame | Camera | Robot base |

*Illustrative example.*

Directly combining such datasets can introduce incorrect measurements, inconsistent trajectories and unreliable downstream evaluation.

RoboDataGate provides a structured approach to:

- Standardize heterogeneous measurements.
- Identify structural and statistical inconsistencies.
- Measure fault detection reliability.
- Generate traceable and reproducible dataset releases.

---

## System Architecture

```mermaid
flowchart TD

    A["Source Robot Datasets"] --> B["Embodiment Registry"]
    B --> C["Data Harmonization"]

    C --> D["Canonical Robot Episodes"]

    D --> E["Clean Reference Episodes"]
    D --> F["Held-out Evaluation Episodes"]

    E --> G["Statistical Threshold Calibration"]
    F --> H["Controlled Fault Injection"]

    G --> I["Quality Validation Engine"]
    H --> I

    I --> J["Research Benchmark"]
    J --> K["Detection vs Severity"]
    J --> L["Bootstrap Confidence Intervals"]

    D --> M["Dataset Release Gate"]
    G --> M

    M -->|Accepted| N["Versioned Dataset Release"]
    M -->|Rejected| O["Exclusion Reasons"]

    N --> P["SHA-256 Manifest and Merkle Root"]
    P --> Q["Independent Verifier"]
    N --> Q

    Q -->|PASS| R["Verified Dataset"]
    Q -->|FAIL| S["Integrity or Quality Error"]

    classDef input fill:#1d4ed8,color:#ffffff,stroke:#1e40af
    classDef process fill:#334155,color:#ffffff,stroke:#64748b
    classDef research fill:#6d28d9,color:#ffffff,stroke:#8b5cf6
    classDef success fill:#15803d,color:#ffffff,stroke:#16a34a
    classDef failure fill:#b91c1c,color:#ffffff,stroke:#ef4444

    class A,B input
    class C,D,E,F,G,I,M,N,P process
    class H,J,K,L research
    class Q,R success
    class O,S failure
```

---

## Key Features

### 1. Multi-Embodiment Data Processing

- Robot-specific configurations through YAML registries.
- Explicit joint mappings, dimensions, units and limits.
- Separate experiments for synthetic three-joint and six-joint robots.

### 2. Data Harmonization

- Measurement unit standardization.
- SE(3) coordinate transformation utilities.
- Quaternion convention conversion and normalization.
- SLERP orientation interpolation.
- Numeric resampling with anti-alias filtering.

### 3. Statistically Calibrated Validation

- Nine episode-level quality statistics.
- Empirical quantile-based threshold calibration.
- Bonferroni allocation across validators.
- Separate reference and evaluation episodes.

### 4. Fault-Injection Benchmarking

Seven controlled fault types are evaluated at multiple severity levels:

| Fault | Description |
|---|---|
| Unit scaling | Incorrect measurement scaling |
| Spike | Sudden abnormal observation |
| Jitter | Irregular timestamp intervals |
| Dropped frames | Missing trajectory observations |
| Clock drift | Timing discrepancy |
| Frozen sensor | Repeated sensor measurements |
| NaN injection | Missing numerical values |

Detection rates are evaluated with episode-level bootstrap confidence intervals.

### 5. Independent Release Verification

- SHA-256 hashing of logical episode content.
- Merkle root generation.
- Dataset manifests and exclusion records.
- Independent recomputation of integrity and quality checks.
- Tampering detection.

The verifier uses a separate implementation without importing the dataset builder.

---

## Experimental Results

The following results were obtained from local execution of the synthetic benchmark on Windows.

### Validation Summary

| Experiment | Result |
|---|---|
| Automated test suite | 24/24 passed |
| Six-joint robot experiment | Passed |
| Three-joint robot experiment | Passed |
| Independent release verification | 2/2 passed |

### Clean-Data False-Positive Rate

| Embodiment | Target FPR | Observed FPR | Bootstrap CI |
|---|---:|---:|---:|
| Six-joint robot | 5% | 1% | 0–3% |
| Three-joint robot | 5% | 4% | 1–8% |

Both observed rates were below the configured target, although the three-joint confidence interval extends above 5%.

### Unit-Scaling Fault Detection

| Scaling factor | Six-joint robot | Three-joint robot |
|---|---:|---:|
| 1.05× | 1% | 4% |
| 1.20× | 44% | 31% |
| 2.00× | 99% | 94% |
| 10.00× | 100% | 100% |
| 57.2958× | 100% | 100% |

```mermaid
xychart-beta
    title "Fault Detection vs Unit-Scaling Severity"
    x-axis ["1.05x", "1.20x", "2x", "10x", "57.3x"]
    y-axis "Detection Rate (%)" 0 --> 100
    line [1, 44, 99, 100, 100]
    line [4, 31, 94, 100, 100]
```

First line: six-joint robot.  
Second line: three-joint robot.

### Key Findings

- Detection reliability increases with unit-scaling severity.
- Small scaling faults remain difficult to distinguish from clean observations.
- Both embodiments reach at least 90% observed detection at a tested scaling factor of 2×.
- The six other fault types achieved 100% detection across the tested synthetic severity levels.
- Perfect detection suggests that more challenging and realistic benchmarks are needed.

**Explore benchmark outputs:**

[Six-joint benchmark](examples/benchmark_arm6.csv) · [Three-joint benchmark](examples/benchmark_arm3.csv) · [Execution logs](examples/)

---

## Mathematical Foundations

The framework combines robotics geometry, numerical computing and statistical evaluation.

**Coordinate transformation:**

$$
p_B = R_{BA}p_A+t_{BA}
$$

**Bonferroni false-positive allocation:**

$$
\alpha_i = \frac{0.05}{9}
$$

**Fault detection rate:**

$$
Recall=\frac{TP}{TP+FN}
$$

Additional methods include quaternion algebra, interpolation, empirical quantiles, bootstrap resampling and cryptographic hashing.

---

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core implementation |
| NumPy | Numerical and matrix computations |
| Pandas | Dataset processing |
| SciPy | Interpolation and signal processing |
| PyYAML | Embodiment configuration |
| Pytest | Automated testing |
| Hypothesis | Property-based testing |
| SHA-256 | Dataset integrity |
| Merkle trees | Aggregated integrity verification |
| Hugging Face Hub | Experimental dataset integration |
| PyArrow | Optional Parquet support |

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/akashsmb10/RoboDataGate.git
cd RoboDataGate
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies and run tests

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Verified local result:

```text
........................ [100%]
24 passed
```

### 4. Run the six-joint experiment

```bash
python -m datagate.cli demo --out releases/demo6
```

### 5. Verify the generated release

```bash
python -m datagate_verify releases/demo6
```

Expected output:

```text
PASS
```

### 6. Run the three-joint experiment

```bash
python -m datagate.cli demo --embodiment synthetic_arm3 --out releases/demo3
python -m datagate_verify releases/demo3
```

Run commands from the repository root. Use fresh output directories when repeating experiments.

---

## Repository Structure

```text
RoboDataGate/
├── src/datagate/
│   ├── adapters/       # Dataset integration
│   ├── geometry.py     # Robotics transformations
│   ├── harmonize.py    # Data standardization
│   ├── registry.py     # Robot configurations
│   ├── validators.py   # Data quality statistics
│   ├── calibrate.py    # Threshold calibration
│   ├── faults.py       # Controlled fault injection
│   ├── benchmark.py    # Statistical evaluation
│   ├── release.py      # Dataset release generation
│   ├── schema.py       # Canonical episode format
│   ├── synth.py        # Synthetic data generation
│   └── cli.py          # Pipeline execution
├── verify/             # Independent verifier
├── registry/           # Embodiment configurations
├── tests/              # Automated tests
├── examples/           # Experimental results
├── docs/               # Technical documentation
├── pyproject.toml
└── README.md
```

---

## Limitations & Future Work

The current implementation is a working research prototype evaluated on synthetic robot episodes.

| Component | Status |
|---|---|
| Synthetic multi-embodiment experiments | Completed |
| Fault-injection benchmarking | Completed |
| Bootstrap uncertainty estimation | Implemented |
| Independent release verification | Tested |
| Windows compatibility | Verified |
| LeRobot dataset adapter | Experimental |
| Real robot registry entries | Pending |
| Real-dataset benchmarking | Planned |
| Interactive quality dashboard | Planned |
| Physical hardware validation | Outside current scope |

Synthetic results do not establish real-world robotics performance. Real LeRobot snapshots remain untested, bootstrap intervals can degenerate at extreme detection rates, and unsigned manifests provide integrity checking rather than cryptographic authenticity.

---

## Documentation

- [Source Code](src/datagate/)
- [Independent Verifier](verify/datagate_verify/)
- [Automated Tests](tests/)
- [Experimental Results](examples/)
- [Manifest Specification](docs/MANIFEST_SPEC.md)
- [Technical Limitations](docs/LIMITS.md)
- [Development Roadmap](docs/ROADMAP.md)

---

## Author

**Akash Bailwad**

MSc Mathematics & Scientific Computing  
National Institute of Technology, Warangal

[![GitHub](https://img.shields.io/badge/GitHub-akashsmb10-181717?logo=github)](https://github.com/akashsmb10)

---

<p align="center">
  <b>RoboDataGate</b><br>
  Standardize Data · Measure Quality · Verify Releases
</p>
