# 💫 Kuramoto Benchmark Suite

A Python toolkit for simulating Kuramoto oscillator networks and examining numerical solver behavior. It includes a functional dataset API, a `kuramoto` CLI, solver comparisons, network topologies, and analysis utilities.

[![CI/CD Pipeline](https://github.com/Scriber-Labs/kuramoto-benchmark-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/Scriber-Labs/kuramoto-benchmark-suite/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/kuramoto-benchmark-suite.svg)](https://pypi.org/project/kuramoto-benchmark-suite/)
[![Python versions](https://img.shields.io/pypi/pyversions/scriber-core.svg)](https://pypi.org/project/scriber-core/)

> **Status:** Active research software.

## 🔰 Overview

- **Purpose:** Generate synthetic oscillator trajectories and compare selected classical ODE and geometric-rotor integration paths under documented configurations.
- **Intended users:** Scriber Labs, researchers, and numerical-methods developers.
- **Scope:** Classical RK45 and geometric rotor solvers, network topologies, order-parameter and spectral analysis, coprime sampling, ZBW experiments, quantum-SCF simulation, and OpenQASM generation.

Solver and benchmark outputs are numerical experiments, not physical measurements or claims of solver superiority. The benchmark rundown identifies its methods, parameters, and current evidence limits.

## 🚀 Quick start

### 📋 Requirements

- Python `>=3.10` (the package requirement in `pyproject.toml`).
- `uv` for the repository's canonical environment and lockfile workflow.

### 💽 Install from a repository checkout

From the repository root:

```shell
uv sync --extra dev
uv run kuramoto --help
```

### 📊 Generate a starter dataset

```shell
uv run kuramoto datasetforbeginners --output data/examples/demo_dataset.npz
```

The command writes a NumPy `.npz` dataset at the requested path. Its starter run uses 50 oscillators, a small-world topology, and a fixed seed (`27`).

## 🌐 Python API

The package exports `generate_kuramoto_dataset` from `kuramoto`:

```python
import numpy as np
from kuramoto import generate_kuramoto_dataset

result = generate_kuramoto_dataset(
    n_oscillators=8,
    natural_frequencies=np.zeros(8),
    coupling=1.0,
    timesteps=100,
    dt=0.01,
    seed=27,
)

print(result["theta"].shape)  # (100, 8)
```

The API returns a dictionary. Common fields include `theta` (phases, shape `(timesteps, n_oscillators)`), `time`, `omega`, `dtheta`, and `adjacency`. For subsystem details and CLI options, see the [CLI user guide](docs/user-guide/CLI_USER_GUIDE.md).

## 🎛️ Configuration and parameters

The functional API accepts oscillator count, natural frequencies, coupling, timestep count, `dt`, adjacency or a named topology, noise level, seed, solver name, and optional symmetry metrics. See `generate_kuramoto_dataset` in `src/kuramoto/api.py` for the signature and defaults.

The checked-in `data/benchmark/config.json` specifies 50 oscillators, coupling strength `1.5`, complete topology, 2,000 timesteps, `dt=0.05`, seed `27`, and normally distributed frequencies with mean `0` and standard deviation `1`. Run it with a selected solver using:

```shell
uv run kuramoto generate \
  --config data/benchmark/config.json \
  --solver rk45 \
  --output data/benchmark/example_run.npz
```

The CLI also supports dedicated analysis, quantum-SCF, QASM, and export commands; consult `uv run kuramoto --help` for the installed command list.

## ➡️ Benchmark and research workflow

The reproducible solver sweep is implemented in `scripts/rigorous_benchmarks.py`:

```shell
uv run python scripts/rigorous_benchmarks.py
```

Its defaults are `N=(50, 100, 200, 500)`, `dt=(0.05, 0.01)`, final time `2.0`, coupling `1.5`, seed `27`, and three timing repeats after one warm-up. It compares RK45, GA Euler, and RKMK4 against a DOP853 numerical reference; pairwise coupling runs are capped at `N=200`. DOP853 is a numerical reference, not exact physical ground truth.

The sweep writes `data/benchmark/rigorous_results.json` and `plots/benchmarks/runtime_vs_phase_error.png`, and updates the generated-results section of [the benchmark rundown](docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md). Use `--skip-report` to avoid changing that report. The JSON records configuration and Git provenance; a dirty working tree is identified in its metadata. Timing results depend on the machine and software environment, so preserve those details when reporting comparisons.

## 📨 Outputs and reproducibility

- CLI generation writes `.npz` files containing the dataset fields described above; optional symmetry metrics are included when requested.
- The benchmark sweep writes JSON metrics and a runtime-versus-phase-error plot. `generate` can also export an OpenQASM file, and the CLI has a Dash telemetry export command.
- Repository examples, tests, scripts, configurations, and notebook code use seed `27`. Pass an explicit seed when you need a different reproducible run; use the committed `uv.lock` to reproduce dependency resolution.
- For timing or accuracy reports, record the exact command/configuration, Git revision and dirty state, Python/dependency versions, and relevant hardware. The benchmark JSON records the Git revision and dirty flag.
- Notebook code examples have been updated to seed `27`; their previously saved outputs were not rerun and may still reflect earlier inputs.

## 🧪 Tests

The test suite is under `tests/`; pytest adds `src/` to the import path through `pyproject.toml`.

```shell
uv run pytest
```

Tests cover dataset generation and determinism, CLI smoke paths, solver invariants, coprime sampling, quantum-rotor behavior, analytics, and the configured benchmark pipeline.

## ⛰️ Limitations

- Benchmark comparisons cover the methods, parameter values, coupling contexts, and hardware used for each run; they are not general performance guarantees.
- The benchmark's DOP853 trajectory is a high-accuracy numerical reference, not a physical ground truth.
- The tested 3D RKMK4/DOPRI54 convergence evidence is limited to a particular seeded case; do not infer their nominal method orders on all $\mathbb{S}^2$ dynamics.
- The quantum-SCF path computes the mean field classically. Statevector/expectation/shot-sampling simulation and QASM export do not demonstrate quantum-hardware execution or end-to-end quantum speedup.
- The proposed phase-locking mitigation from the ZBW golden-ratio frequency grid has not been validated.
- Hardware integration and distributed MPI/GPU acceleration are listed as future work in the existing roadmap.

## 📜  Documentation

- [CLI user guide](docs/user-guide/CLI_USER_GUIDE.md)
- [Benchmark rundown](docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md) (contains an AI-generated-content notice and cautions about interpreting results)
- [Research preprint draft](docs/ai-generated-research-notebook/RESEARCH_PREPRINT.md) (AI-assisted working draft; not submission-ready or a publication citation)

## 🔖 Citation

> eigenscribe. (2026). *Kuramoto Benchmark Suite* (Version 2.1.1) [Computer software]. GitHub. https://github.com/Scriber-Labs/kuramoto-benchmark-suite.git

## ©️ License

This project is distributed under the [MIT License](LICENSE).

---

<p style="display: flex; align-items: center; gap: 8px">
  <img src="assets/images/logo.png" alt="Eigenscribe logo" width="25">
  <em>Eigenscribe Inc. 2025-2026. Owner of the Scriber Labs Research Framework and The Scriber Experience.</em>
</p>
