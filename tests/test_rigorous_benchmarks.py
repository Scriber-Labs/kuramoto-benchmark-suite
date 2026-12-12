import json
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("clifford")

from kuramoto.model import KuramotoModel
from kuramoto.solvers.rotor import RotorSolver
from scripts.rigorous_benchmarks import (
    DT_LIST,
    GA_METHOD,
    N_LIST,
    REPORT_END,
    REPORT_START,
    RKMK4_METHOD,
    SEED,
    T_MAX,
    accuracy_metrics,
    rhs_mean_field,
    rhs_pairwise,
    run_rigorous_benchmarks,
    run_rk45,
)

ROOT = Path(__file__).resolve().parents[1]


def test_pairwise_and_mean_field_rhs_are_equivalent():
    """The two all-to-all implementations must represent the same ODE."""
    phases = np.array([-1.2, -0.3, 0.4, 1.1])
    omega = np.array([-0.5, 0.2, 0.7, -0.1])

    pairwise = rhs_pairwise(omega, coupling=1.5)(0.0, phases)
    mean_field = rhs_mean_field(omega, coupling=1.5)(0.0, phases)
    model = KuramotoModel(
        n_oscillators=phases.size,
        natural_frequencies=omega,
        coupling_strength=1.5,
        random_seed=42,
    )
    model_rhs = model._rhs(0.0, phases)

    assert np.allclose(pairwise, mean_field, atol=1e-14)
    assert np.allclose(pairwise, model_rhs, atol=1e-14)


def test_rotor_half_angle_matches_dop853_for_uncoupled_oscillators():
    """Check rotor phase extraction against a DOP853 angle-space reference."""
    omega = np.array([-0.7, 0.2, 1.1])
    initial_phases = np.array([0.3, 1.7, -2.4])
    times = np.linspace(0.0, 1.5, 31)
    solver = RotorSolver(
        n_oscillators=omega.size,
        natural_frequencies=omega,
        initial_phases=initial_phases,
    )

    _, rotor_phases = solver.simulate(
        K=0.0,
        t_eval=times,
        dt_internal=0.05,
        enforce_nyquist=False,
        method="geometric",
    )
    reference = run_rk45(
        rhs_mean_field(omega, coupling=0.0),
        initial_phases,
        times,
        method="DOP853",
    )
    phase_error = np.angle(np.exp(1j * (rotor_phases - reference)))

    assert np.max(np.abs(phase_error)) < 1e-10


def test_accuracy_metrics_detect_phase_error_and_ignore_wrapping():
    """Chordal error is phase-sensitive but invariant to adding full turns."""
    reference = np.array([[0.1, 0.5], [0.2, 0.7]])
    shifted = reference + 2.0 * np.pi

    metrics = accuracy_metrics(shifted, reference)

    assert metrics["rmse_r"] == pytest.approx(0.0, abs=1e-14)
    assert metrics["max_chordal"] == pytest.approx(0.0, abs=1e-14)


def test_checked_in_result_metadata_matches_benchmark_constants():
    """The canonical result artifact identifies the configured sweep and revision."""
    results_path = ROOT / "data" / "benchmark" / "rigorous_results.json"
    metadata = json.loads(results_path.read_text(encoding="utf-8"))["metadata"]

    assert metadata["schema_version"] == 3
    assert metadata["SEED"] == SEED
    assert metadata["T_MAX"] == T_MAX
    assert metadata["N_LIST"] == list(N_LIST)
    assert metadata["DT_LIST"] == list(DT_LIST)
    assert metadata["git_sha"]


def test_small_benchmark_writes_provenance_metrics_and_plot(tmp_path):
    """A tiny sweep exercises the complete benchmark pipeline without long runs."""
    output_dir = tmp_path / "data"
    plots_dir = tmp_path / "plots"
    report_path = tmp_path / "rundown.md"
    report_path.write_text(
        f"Before\n{REPORT_START}\nPlaceholder\n{REPORT_END}\nAfter\n",
        encoding="utf-8",
    )
    results = run_rigorous_benchmarks(
        n_list=(4,),
        dt_list=(0.05,),
        t_max=0.1,
        repeats=1,
        output_dir=output_dir,
        plots_dir=plots_dir,
        report_path=report_path,
    )

    saved = json.loads(
        (output_dir / "rigorous_results.json").read_text(encoding="utf-8")
    )
    assert saved["metadata"]["schema_version"] == 3
    assert saved["metadata"]["N_LIST"] == [4]
    assert saved["metadata"]["git_sha"]
    assert saved["metadata"]["ENFORCE_NYQUIST"] is False
    assert saved["metadata"]["GA_METHOD"] == GA_METHOD == "vectorized_geometric"
    assert saved["metadata"]["RKMK4_METHOD"] == RKMK4_METHOD == "rkmk4"
    assert {run["context"] for run in results["runs"]} == {"pairwise", "mean_field"}
    assert all("max_chordal" in run["ga"] for run in results["runs"])
    assert all("max_chordal" in run["rkmk4"] for run in results["runs"])
    assert all("time_rkmk4" in run for run in results["runs"])
    assert (plots_dir / "runtime_vs_phase_error.png").exists()
    report = report_path.read_text(encoding="utf-8")
    assert "| 4 | 0.05 | pairwise |" in report
    assert "| 4 | 0.05 | mean_field |" in report
    assert "RKMK4 max chordal" in report
    assert "Placeholder" not in report
