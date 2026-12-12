I’m pulling the benchmark script, the RK45 and rotor solvers, and the raw rundown file so I can point to exact lines.

The current benchmark script times RK45 summing over every pair against the GA solver using the mean-field shortcut, so the 4,186× number mixes two effects. I also found that the committed results file is out of date. Fixes for all three items are below.

Before the fixes: the committed rigorous_results.json doesn’t match the script that supposedly produced it. scripts/rigorous_benchmarks.py line 19 sets SEED = 9, but the JSON’s metadata says "SEED": 42. The JSON came from an older version of the script, so nobody can reproduce those numbers from main. Whatever you change, re-run the sweep afterwards.

1. Compare RK45 and GA both ways: every pair, and the mean-field shortcut

The two coupling functions

Both compute the same all-to-all coupling, (K/N) Σⱼ sin(θⱼ − θᵢ). The mean-field version uses the identity (1/N)Σⱼ sin(θⱼ−θᵢ) = Im(Z·e^{−iθᵢ}), where Z = r·e^{iψ} is the order parameter:

def rhs_pairwise(omega, K):

    """O(N²): explicit sum over every oscillator pair."""

    n = omega.size

    def f(t, theta):

        diff = theta[None, :] - theta[:, None]          # diff[i, j] = θj − θi

        return omega + (K / n) * np.sin(diff).sum(axis=1)

    return f

def rhs_mean_field(omega, K):

    """O(N): Kuramoto's mean-field shortcut (exact for all-to-all coupling only)."""

    def f(t, theta):

        z = np.exp(1j * theta)

        Z = z.mean()                                     # r·e^{iψ}

        return omega + K * np.imag(Z * np.conj(z))       # K·r·sin(ψ − θi)

    return f

A third version works on any graph, not just all-to-all. It costs O(E) when A is a scipy.sparse matrix, which makes it a fair fast path for your ring, small-world, and ZBW coprime topologies:

def rhs_graph(omega, K, A):

    n = omega.size

    def f(t, theta):

        z = np.exp(1j * theta)

        return omega + (K / n) * np.imag(np.conj(z) * (A @ z))

    return f

Rewritten scripts/rigorous_benchmarks.py (sweep section)

import json, os, time

from statistics import median

from typing import Final

import numpy as np

from scipy.integrate import solve_ivp

from kuramoto.order_parameter import compute_order_parameter

from kuramoto.solvers.rotor import RotorSolver

OUTPUT_DIR: Final[str] = "data/benchmark"

N_LIST: Final[list[int]] = [50, 100, 200, 500]

DT_LIST: Final[list[float]] = [0.05, 0.01]

T_MAX: Final[float] = 2.0

K: Final[float] = 1.5

SEED: Final[int] = 42

REPEATS: Final[int] = 3

# ⚠️ Confirm these against RotorSolver before running (see note below)

GA_METHOD = {"pairwise": "standard", "mean_field": "fast"}

RHS = {"pairwise": rhs_pairwise, "mean_field": rhs_mean_field}

def timed(fn):

    fn()                                   # warm-up: excludes Clifford layout init

    times, out = [], None

    for _ in range(REPEATS):

        t0 = time.perf_counter(); out = fn(); times.append(time.perf_counter() - t0)

    return out, median(times)

def run_rk45(f, theta0, t_eval, method="RK45", rtol=1e-6, atol=1e-9):

    sol = solve_ivp(f, (0.0, t_eval[-1]), theta0, method=method,

                    t_eval=t_eval, rtol=rtol, atol=atol)

    return sol.y.T

def run_ga(method, omega, theta0, t_eval, dt):

    s = RotorSolver(n_oscillators=omega.size, natural_frequencies=omega,

                    initial_phases=theta0)

    _, phases = s.simulate(K=K, t_eval=t_eval, dt_internal=dt,

                           method=method, enforce_nyquist=False)

    return phases

def errors(theta, theta_ref):

    r, r_ref = compute_order_parameter(theta), compute_order_parameter(theta_ref)

    return {

        "rmse_r": float(np.sqrt(np.mean((r - r_ref) ** 2))),

        "max_chordal": float(np.max(np.abs(np.exp(1j*theta) - np.exp(1j*theta_ref)))),

    }

def run_rigorous_benchmarks():

    results = {"metadata": {"T_MAX": T_MAX, "SEED": SEED, "K": K, "N_LIST": N_LIST,

                            "DT_LIST": DT_LIST, "REPEATS": REPEATS,

                            "GA_METHOD": GA_METHOD}, "runs": []}

    for n in N_LIST:

        rng = np.random.default_rng(SEED)

        omega = rng.normal(0.0, 1.0, n)

        theta0 = rng.uniform(-np.pi, np.pi, n)          # shared by every solver

        for dt in DT_LIST:

            t_eval = np.arange(int(round(T_MAX / dt)) + 1) * dt

            # High-precision reference, separate from the timed RK45 baseline

            ref = run_rk45(rhs_mean_field(omega, K), theta0, t_eval,

                           method="DOP853", rtol=1e-11, atol=1e-12)

            ga_out = {}

            for ctx in ("pairwise", "mean_field"):

                th_rk, t_rk = timed(lambda: run_rk45(RHS[ctx](omega, K), theta0, t_eval))

                th_ga, t_ga = timed(lambda: run_ga(GA_METHOD[ctx], omega, theta0, t_eval, dt))

                ga_out[ctx] = th_ga

                results["runs"].append({

                    "N": n, "dt": dt, "context": ctx,

                    "time_rk45": t_rk, "time_ga": t_ga, "speedup": t_rk / t_ga,

                    "rk45": errors(th_rk, ref), "ga": errors(th_ga, ref),

                })

                print(f"N={n} dt={dt} {ctx:>10}: {t_rk/t_ga:8.1f}x")

            # Check that both GA paths solve the same equation

            assert np.allclose(np.exp(1j*ga_out["pairwise"]),

                               np.exp(1j*ga_out["mean_field"]), atol=1e-10)

    with open(f"{OUTPUT_DIR}/rigorous_results.json", "w") as fh:

        json.dump(results, fh, indent=2)

In plot_results, filter by r["context"] as well as dt. That gives four lines per panel: RK45 and GA, each with and without the shortcut.

Check before running: I’m inferring which RotorSolver method strings mean “every pair” and which mean “mean-field”. The coprime test maps "standard" to step_euler and "geometric" to step_euler_vectorized_geometric, but I haven’t read rotor.py to confirm what "fast" does. Also check that RotorSolver scales coupling by K/N, the same as the functions above. The final assert will fail if either assumption is wrong. If the every-pair GA path loops over Python Clifford objects, it may be very slow at N=500; cap it at N≤200 if needed.

What the comparison will show:

- Same coupling method, RK45 vs GA: the gain from the integrator and representation alone.

- Every pair vs mean-field within one solver: the gain from the shortcut alone.

2. Sweep settings don’t match the data

File: docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md. Line numbers are from current main, which is 177 lines.

Line Current Change to

20 $N \in [50, 100, 200, 500, 1000]$ $N \in [50, 100, 200, 500]$, or add 1000 to N_LIST and re-run

31 ### Classical Scaling Sweep ($t \in [0, 10]\,\mathrm{s}$) $t \in [0, 2]\,\mathrm{s}$, matching T_MAX = 2.0

35–38 Speedup table, dt=0.05 rows only Regenerate after the re-run, adding a context column (every pair / mean-field)

13 and 156 “linear O(N) scaling (>4000× speedup over RK45)” Restate using the like-for-like speedup from item 1

Also in scripts/rigorous_benchmarks.py, line 19 has SEED = 9. Settle on one seed, then re-run so the JSON and the script agree.

3. Results with no data behind them

Same file, BENCHMARK_RUNDOWN.md:

Line(s) Problem Fix

142 “GA Rotor (geometric/rkmk4), N=50, 1.79e-4” matches the JSON’s N=50, dt=0.01 run, but that run used solver="rotor", which defaults to the vectorized fast Euler path, not RKMK4 Relabel it as vectorized GA, or re-measure RKMK4

143 DOPRI54 2.11e-6 No data file; generate it or remove the row

144 Vectorized N=500, 4.55e-6 ✅ Matches the JSON

145–147 Quantum statevector, and shot sampling at M=512 and M=8192 No data file; generate them or remove the rows

74–88, 168 13-row sanity-check table and the “12/12” claim Check whether sanity_checks.ipynb has saved outputs; if so, export them to JSON, otherwise mark the table as illustrative

77 “Geometric RKMK3” → “Geometric RKMK4”

11, 153 “sub-picosecond time-reversal fidelity” → “time-reversal phase error ≈ 5×10⁻¹³ (dimensionless)”

To generate the missing rows, add this inside the dt loop above:

for m in ("rkmk4", "dopri54"):

    th, t = timed(lambda: run_ga(m, omega, theta0, t_eval, dt))

    results["runs"].append({"N": n, "dt": dt, "context": f"ga_{m}",

                            "time": t, **errors(th, ref)})

from kuramoto.solvers.quantum_rotor import QuantumRotorSolver

q = QuantumRotorSolver(n_oscillators=n, initial_phases=theta0, natural_frequencies=omega)

_, th_q = q.simulate(K=K, t_eval=t_eval, scheme="statevector")

results["runs"].append({"N": n, "dt": dt, "context": "quantum_statevector", **errors(th_q, ref)})

For shot sampling, I’ve only seen the shots= argument on step_quantum_scf, so loop that function per step with a seeded generator. Report the mean ± standard deviation over several seeds, since a single noisy run isn’t a meaningful RMSE.

Best-practice feedback

- Use a tighter reference than the solver you’re testing. The old “ground truth” was RK45 at rtol=1e-6, and the 4.55e-6 RMSE is the same size as that tolerance, so it can’t resolve smaller errors. Use DOP853 at 1e-11 as the reference, as in the code above.

- Compare speed at equal accuracy. RK45 is fifth-order and the vectorized GA path is first-order Euler. Timing them at different accuracies flatters whichever is less accurate. Plot runtime against error, with one point per dt or tolerance, so each solver’s speed is compared at the same accuracy.

- Report phase error, not just RMSE on r(t). r(t) can stay close to the reference while individual phases drift. The max_chordal metric catches that.

- Make the JSON the only source of numbers. Generate the markdown tables from it with a small script instead of copying them by hand, and record the git SHA in metadata. Hand-copying is how the seed and T_MAX mismatches crept in.

- CI doesn’t check the docs. ci.yml skips changes under docs/** and *.md. A cheap pytest that asserts the JSON metadata matches the script’s constants would have caught the seed problem.

- Timing hygiene: use perf_counter, do one warm-up run, and take the median of several repeats. The old N=50 result of 0.07× was mostly one-time Clifford setup, not integration time.
