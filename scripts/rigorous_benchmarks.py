from __future__ import annotations

import argparse
import json
import subprocess
from functools import partial
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Callable, Final

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp

from kuramoto.model import _kuramoto_rhs
from kuramoto.order_parameter import compute_order_parameter
from kuramoto.solvers.rotor import RotorSolver

ROOT: Final[Path] = Path(__file__).resolve().parents[1]
OUTPUT_DIR: Final[Path] = ROOT / "data" / "benchmark"
PLOTS_DIR: Final[Path] = ROOT / "plots" / "benchmarks"
REPORT_PATH: Final[Path] = (
    ROOT / "docs" / "ai-generated-research-notebook" / "BENCHMARK_RUNDOWN.md"
)
N_LIST: Final[tuple[int, ...]] = (50, 100, 200, 500)
DT_LIST: Final[tuple[float, ...]] = (0.05, 0.01)
T_MAX: Final[float] = 2.0
SEED: Final[int] = 42
COUPLING: Final[float] = 1.5
REPEATS: Final[int] = 3
PAIRWISE_MAX_N: Final[int] = 200
GA_METHOD: Final[str] = "vectorized_geometric"
RKMK4_METHOD: Final[str] = "rkmk4"
ENFORCE_NYQUIST: Final[bool] = False
RK45_RTOL: Final[float] = 1e-6
RK45_ATOL: Final[float] = 1e-9
REFERENCE_RTOL: Final[float] = 1e-11
REFERENCE_ATOL: Final[float] = 1e-12
REPORT_START: Final[str] = "<!-- BEGIN GENERATED BENCHMARK RESULTS -->"
REPORT_END: Final[str] = "<!-- END GENERATED BENCHMARK RESULTS -->"

PhaseArray = NDArray[np.float64]
RHS = Callable[[float, PhaseArray], PhaseArray]


def rhs_pairwise(omega: PhaseArray, coupling: float) -> RHS:
    """Build the explicit all-to-all Kuramoto right-hand side."""

    adjacency = np.ones((omega.size, omega.size), dtype=np.float64)
    np.fill_diagonal(adjacency, 0.0)

    def evaluate(_time: float, phases: PhaseArray) -> PhaseArray:
        return _kuramoto_rhs(phases, omega, adjacency, coupling)

    return evaluate


def rhs_mean_field(omega: PhaseArray, coupling: float) -> RHS:
    """Build the O(N) mean-field right-hand side for a complete graph."""

    def evaluate(_time: float, phases: PhaseArray) -> PhaseArray:
        return _kuramoto_rhs(phases, omega, None, coupling, complete_graph=True)

    return evaluate


def run_rk45(
    rhs: RHS,
    initial_phases: PhaseArray,
    times: NDArray[np.float64],
    method: str = "RK45",
    rtol: float = RK45_RTOL,
    atol: float = RK45_ATOL,
) -> PhaseArray:
    """Integrate one trajectory with SciPy and return phases as (time, node)."""

    solution = solve_ivp(
        rhs,
        (float(times[0]), float(times[-1])),
        initial_phases,
        method=method,
        t_eval=times,
        rtol=rtol,
        atol=atol,
    )
    if not solution.success:
        raise RuntimeError(f"{method} integration failed: {solution.message}")
    return solution.y.T


def run_rotor(
    method: str,
    omega: PhaseArray,
    initial_phases: PhaseArray,
    times: NDArray[np.float64],
    coupling: float,
) -> PhaseArray:
    """Integrate one rotor trajectory using a fixed output-sized internal step."""

    solver = RotorSolver(
        n_oscillators=omega.size,
        natural_frequencies=omega,
        initial_phases=initial_phases,
    )
    _, phases = solver.simulate(
        K=coupling,
        t_eval=times,
        dt_internal=float(times[1] - times[0]),
        enforce_nyquist=ENFORCE_NYQUIST,
        method=method,
    )
    return phases


def timed_median(
    function: Callable[[], PhaseArray], repeats: int
) -> tuple[PhaseArray, float]:
    """Warm up once, then return the last output and median elapsed seconds."""

    if repeats < 1:
        raise ValueError("repeats must be at least one")

    function()
    measurements: list[float] = []
    output: PhaseArray | None = None
    for _ in range(repeats):
        started = perf_counter()
        output = function()
        measurements.append(perf_counter() - started)

    if output is None:
        raise RuntimeError("benchmark produced no trajectory")
    return output, float(median(measurements))


def accuracy_metrics(phases: PhaseArray, reference: PhaseArray) -> dict[str, float]:
    """Measure order-parameter RMSE and maximum per-oscillator chordal error."""

    order_parameter = compute_order_parameter(phases)
    reference_order_parameter = compute_order_parameter(reference)
    return {
        "rmse_r": float(
            np.sqrt(np.mean((order_parameter - reference_order_parameter) ** 2))
        ),
        "max_chordal": float(
            np.max(np.abs(np.exp(1j * phases) - np.exp(1j * reference)))
        ),
    }


def git_provenance() -> tuple[str | None, bool | None]:
    """Return the checked-out Git SHA and whether the worktree has changes."""

    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None, None
    return revision, bool(status.strip())


def plot_results(results: dict[str, object], plots_dir: Path) -> None:
    """Plot measured runtime against trajectory error for both coupling paths."""

    runs = results["runs"]
    if not isinstance(runs, list) or not runs:
        raise ValueError("results must contain at least one benchmark run")

    plots_dir.mkdir(parents=True, exist_ok=True)
    figure, axis = plt.subplots(figsize=(9, 6))
    marker_styles = {"pairwise": "o", "mean_field": "s"}
    for run in runs:
        context = run["context"]
        for solver_name, metric_key, time_key in (
            ("RK45", "rk45", "time_rk45"),
            ("GA Euler", "ga", "time_ga"),
            ("RKMK4", "rkmk4", "time_rkmk4"),
        ):
            metrics = run[metric_key]
            runtime = float(run[time_key])
            error = max(float(metrics["max_chordal"]), np.finfo(float).tiny)
            axis.scatter(
                runtime,
                error,
                marker=marker_styles[context],
                label=f"{solver_name} / {context} (N={run['N']}, dt={run['dt']})",
            )

    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("Median runtime (s; one warm-up excluded)")
    axis.set_ylabel("Maximum chordal phase error vs DOP853")
    axis.set_title("Runtime versus accuracy by solver and coupling implementation")
    axis.grid(True, which="both", alpha=0.3)
    axis.legend(fontsize="small")
    figure.tight_layout()
    figure.savefig(plots_dir / "runtime_vs_phase_error.png")
    plt.close(figure)


def update_report_table(report_path: Path, runs: list[dict[str, object]]) -> None:
    """Replace the report's generated results table using the benchmark JSON data."""

    report = report_path.read_text(encoding="utf-8")
    if REPORT_START not in report or REPORT_END not in report:
        raise ValueError(f"Generated table markers are missing from {report_path}")

    rows = [
        "| N | dt | Coupling path | RK45 median (s) | GA Euler median (s) | "
        "RKMK4 median (s) | RK45 / GA Euler | RK45 / RKMK4 | "
        "RK45 max chordal | GA Euler max chordal | RKMK4 max chordal |",
        "| ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for run in runs:
        rk45_metrics = run["rk45"]
        ga_metrics = run["ga"]
        rows.append(
            "| {N} | {dt:g} | {context} | {time_rk45:.6g} | {time_ga:.6g} | "
            "{time_rkmk4:.6g} | {speedup:.3g}x | {rkmk4_speedup:.3g}x | "
            "{rk45_error:.3e} | {ga_error:.3e} | {rkmk4_error:.3e} |".format(
                N=run["N"],
                dt=run["dt"],
                context=run["context"],
                time_rk45=run["time_rk45"],
                time_ga=run["time_ga"],
                time_rkmk4=run["time_rkmk4"],
                speedup=run["speedup"],
                rkmk4_speedup=run["rkmk4_speedup"],
                rk45_error=rk45_metrics["max_chordal"],
                ga_error=ga_metrics["max_chordal"],
                rkmk4_error=run["rkmk4"]["max_chordal"],
            )
        )

    start = report.index(REPORT_START) + len(REPORT_START)
    end = report.index(REPORT_END)
    updated = f"{report[:start]}\n\n" + "\n".join(rows) + f"\n\n{report[end:]}"
    report_path.write_text(updated, encoding="utf-8")


def run_rigorous_benchmarks(
    n_list: tuple[int, ...] = N_LIST,
    dt_list: tuple[float, ...] = DT_LIST,
    t_max: float = T_MAX,
    seed: int = SEED,
    coupling: float = COUPLING,
    repeats: int = REPEATS,
    pairwise_max_n: int = PAIRWISE_MAX_N,
    output_dir: Path = OUTPUT_DIR,
    plots_dir: Path = PLOTS_DIR,
    report_path: Path | None = REPORT_PATH,
) -> dict[str, object]:
    """Run matched-context benchmarks and save JSON, plots, and generated report rows."""

    revision, dirty = git_provenance()
    results: dict[str, object] = {
        "metadata": {
            "schema_version": 3,
            "T_MAX": t_max,
            "SEED": seed,
            "K": coupling,
            "N_LIST": list(n_list),
            "DT_LIST": list(dt_list),
            "REPEATS": repeats,
            "PAIRWISE_MAX_N": pairwise_max_n,
            "GA_METHOD": GA_METHOD,
            "RKMK4_METHOD": RKMK4_METHOD,
            "ENFORCE_NYQUIST": ENFORCE_NYQUIST,
            "RK45_RTOL": RK45_RTOL,
            "RK45_ATOL": RK45_ATOL,
            "REFERENCE_METHOD": "DOP853",
            "REFERENCE_RTOL": REFERENCE_RTOL,
            "REFERENCE_ATOL": REFERENCE_ATOL,
            "TIMING_POLICY": "one warm-up, then median of perf_counter measurements",
            "git_sha": revision,
            "git_dirty": dirty,
        },
        "runs": [],
    }
    runs: list[dict[str, object]] = results["runs"]

    for n in n_list:
        rng = np.random.default_rng(seed)
        omega = rng.normal(0.0, 1.0, n)
        initial_phases = rng.uniform(-np.pi, np.pi, n)

        for dt in dt_list:
            number_of_steps = int(round(t_max / dt))
            if number_of_steps < 1 or not np.isclose(number_of_steps * dt, t_max):
                raise ValueError(
                    "t_max must be a positive integer multiple of every dt"
                )
            times = np.arange(number_of_steps + 1, dtype=np.float64) * dt
            reference = run_rk45(
                rhs_mean_field(omega, coupling),
                initial_phases,
                times,
                method="DOP853",
                rtol=REFERENCE_RTOL,
                atol=REFERENCE_ATOL,
            )

            contexts = [("mean_field", GA_METHOD)]
            if n <= pairwise_max_n:
                contexts.insert(0, ("pairwise", "standard"))

            context_outputs: dict[str, dict[str, PhaseArray]] = {}
            for context, ga_method in contexts:
                rhs = (
                    rhs_pairwise(omega, coupling)
                    if context == "pairwise"
                    else rhs_mean_field(omega, coupling)
                )
                rk45_output, rk45_time = timed_median(
                    partial(run_rk45, rhs, initial_phases, times), repeats
                )
                ga_output, ga_time = timed_median(
                    partial(
                        run_rotor, ga_method, omega, initial_phases, times, coupling
                    ),
                    repeats,
                )
                rkmk4_output, rkmk4_time = timed_median(
                    partial(
                        run_rotor,
                        RKMK4_METHOD,
                        omega,
                        initial_phases,
                        times,
                        coupling,
                    ),
                    repeats,
                )
                context_outputs[context] = {
                    "ga": ga_output,
                    "rkmk4": rkmk4_output,
                }
                run = {
                    "N": n,
                    "dt": dt,
                    "context": context,
                    "ga_method": ga_method,
                    "rkmk4_method": RKMK4_METHOD,
                    "time_rk45": rk45_time,
                    "time_ga": ga_time,
                    "time_rkmk4": rkmk4_time,
                    "speedup": rk45_time / max(ga_time, np.finfo(float).tiny),
                    "rkmk4_speedup": rk45_time / max(rkmk4_time, np.finfo(float).tiny),
                    "rk45": accuracy_metrics(rk45_output, reference),
                    "ga": accuracy_metrics(ga_output, reference),
                    "rkmk4": accuracy_metrics(rkmk4_output, reference),
                }
                runs.append(run)
                print(
                    f"N={n} dt={dt:g} {context:>10}: "
                    f"RK45/GA Euler={run['speedup']:.3g}x | "
                    f"RK45/RKMK4={run['rkmk4_speedup']:.3g}x | "
                    f"RKMK4 max chordal={run['rkmk4']['max_chordal']:.3e}"
                )

            if "pairwise" in context_outputs and "mean_field" in context_outputs:
                for solver_name in ("ga", "rkmk4"):
                    difference = np.max(
                        np.abs(
                            np.exp(1j * context_outputs["pairwise"][solver_name])
                            - np.exp(1j * context_outputs["mean_field"][solver_name])
                        )
                    )
                    if difference > 1e-8:
                        raise AssertionError(
                            f"Pairwise and mean-field {solver_name} paths disagree "
                            f"(max chordal={difference:.3e})"
                        )

    output_dir.mkdir(parents=True, exist_ok=True)
    results_path = output_dir / "rigorous_results.json"
    results_path.write_text(
        json.dumps(results, indent=2, allow_nan=False), encoding="utf-8"
    )
    plot_results(results, plots_dir)
    if report_path is not None:
        update_report_table(report_path, runs)
    print(f"Results saved to {results_path}")
    return results


def _parse_args() -> argparse.Namespace:
    """Parse optional reduced-sweep settings for smoke runs."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n-list", type=int, nargs="+", default=N_LIST)
    parser.add_argument("--dt-list", type=float, nargs="+", default=DT_LIST)
    parser.add_argument("--t-max", type=float, default=T_MAX)
    parser.add_argument("--repeats", type=int, default=REPEATS)
    parser.add_argument("--pairwise-max-n", type=int, default=PAIRWISE_MAX_N)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--plots-dir", type=Path, default=PLOTS_DIR)
    parser.add_argument(
        "--skip-report", action="store_true", help="Do not update the benchmark rundown"
    )
    return parser.parse_args()


def main() -> None:
    """Run the configured benchmark sweep."""

    arguments = _parse_args()
    run_rigorous_benchmarks(
        n_list=tuple(arguments.n_list),
        dt_list=tuple(arguments.dt_list),
        t_max=arguments.t_max,
        repeats=arguments.repeats,
        pairwise_max_n=arguments.pairwise_max_n,
        output_dir=arguments.output_dir,
        plots_dir=arguments.plots_dir,
        report_path=None if arguments.skip_report else REPORT_PATH,
    )


if __name__ == "__main__":
    main()
