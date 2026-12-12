from __future__ import annotations

from statistics import median
from time import perf_counter

import numpy as np
from tabulate import tabulate

from kuramoto.solvers import RotorSolver

N_LIST = (50, 100, 200, 500)
COUPLING = 1.5
T_MAX = 2.0
DT_INTERNAL = 0.005
SEED = 42
REPEATS = 3


def _time_solver(n: int, method: str, t_eval: np.ndarray) -> float:
    """Time one coupling-path run, excluding solver construction."""
    solver = RotorSolver(n_oscillators=n, dim=2, seed=SEED)
    started = perf_counter()
    solver.simulate(
        K=COUPLING,
        t_eval=t_eval,
        dt_internal=DT_INTERNAL,
        method=method,
    )
    return perf_counter() - started


def benchmark_scaling() -> None:
    """Compare pairwise and mean-field coupling paths of the same rotor solver."""
    print("Timing RotorSolver coupling paths: pairwise vs complete-graph mean field")
    t_eval = np.linspace(0.0, T_MAX, 10)
    methods = (
        ("Pairwise", "standard"),
        ("Mean-field", "vectorized_geometric"),
    )

    results = []

    for n in N_LIST:
        print(f"  - Testing N={n}...")
        timings = {}
        for label, method in methods:
            _time_solver(n, method, t_eval)  # Warm-up.
            timings[label] = median(
                _time_solver(n, method, t_eval) for _ in range(REPEATS)
            )

        pairwise_time = timings["Pairwise"]
        mean_field_time = timings["Mean-field"]
        ratio = pairwise_time / max(mean_field_time, 1e-12)
        results.append(
            [
                n,
                f"{pairwise_time:.4f}s",
                f"{mean_field_time:.4f}s",
                f"{ratio:.2f}",
            ]
        )

    print("\nMedian coupling-path timings:")
    print(
        tabulate(
            results,
            headers=[
                "N",
                "Pairwise standard",
                "Mean-field vectorized",
                "Pairwise / mean-field ratio",
            ],
            tablefmt="github",
        )
    )
    print(
        "Ratio compares coupling paths within RotorSolver; it is not a cross-solver "
        "speedup or an equal-accuracy result."
    )


if __name__ == "__main__":
    benchmark_scaling()
