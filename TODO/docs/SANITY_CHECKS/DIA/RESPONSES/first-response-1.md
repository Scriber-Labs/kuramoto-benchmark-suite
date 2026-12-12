I’m checking your GitHub, Slack, and browsing history for the Kuramoto Benchmark Suite and the scriber-core audit questions.

Found the repo under Scriber-Labs. I’m reading it now, plus the scriber-core audit template.

The repo README gives me the overview. Next I’m reading the TODO folder, docs, results data, plots, tests, and CI to separate what’s claimed from what’s actually verified.

CI passed on the Dec 6 run. Next I’m reading the TODO agenda, benchmark results, roadmap, preprint, and solver code.

The dim-3 test the TODO asks for already exists, and the last 9 CI runs passed. Next I’m checking the coprime, ZBW, and quantum tests plus the impedance notes.

I’ve written the status readout and opened it in a new tab. It’s built from the Scriber-Labs/kuramoto-benchmark-suite (https://github.com/Scriber-Labs/kuramoto-benchmark-suite) repo, organized around your five audit questions. I couldn’t find a scriber-core repo under Scriber-Labs, so I used the questions as you listed them.

Historical note: the original narration above and the linked status-readout PDF are retained as provenance. Their CI count and benchmark claims describe the earlier audit; use the updated status below for current benchmark conclusions.

Updated Bottom line (Dec 12, 2026): the revised schema-3 sweep and generated table are in `data/benchmark/rigorous_results.json` and `docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md`. The previous 4,186× headline is withdrawn. With the corrected `vectorized_geometric` mean-field path, GA Euler remains slower than RK45 in all 14 sampled rows and has larger phase error. RKMK4 timing varies by size, step, and coupling context; these measurements are not equal-accuracy solver rankings. The result metadata says `git_dirty: true`, so clean-commit provenance remains open.

- Benchmark methodology: RK45, GA Euler, and RKMK4 are compared within pairwise and mean-field coupling contexts using shared seeded inputs. The GA mean-field path is `vectorized_geometric`; the sweep records a DOP853 reference, warm-up plus median timings, order-parameter RMSE, and maximum chordal phase error. Pairwise rows stop at N=200; mean-field rows extend to N=500. `ENFORCE_NYQUIST` is false in the sweep metadata. The runtime-versus-error plot is not a strict equal-accuracy timing comparison. The refreshed artifact is still dirty-worktree provenance; do not describe it as a clean-commit run.

- GA rotor solvers: the benchmark now measures GA Euler and RKMK4. The seeded 3D DOP853 convergence test measures approximately second-order convergence for both RKMK4 and DOPRI54 in one S² case; this does not establish their order for all inputs. The 3D rotor-to-vector torque map is corrected, and a separate test demonstrates that unprojected Euclidean RK45 can drift off S². The dim-3 predictor-corrector test still checks finiteness only, not accuracy or norm preservation.

- Quantum SCF bridge: the README, learning guide, benchmark rundown, CLI, and solver docs now qualify the classically computed mean field and generated single-qubit gate layer; none claims demonstrated end-to-end hardware execution or constant-depth full simulation.

- ZBW ensembles: the benchmark changes do not test whether the φ-Shield prevents spurious phase-locking. The high-effective-resistance/locking check remains open. The 1-based coprime construction also makes node 1 adjacent to every other node, so retain that topology caveat.

- Coprime sampling: the prior CRT-bin and subsampling test findings are unaffected. Continuous-frequency recovery between bins remains untested.

- Other open work: the benchmark changes do not affect the impedance/effective-resistance agenda in `TODO/TODO.md`. The previous status of the Qiskit Runtime, MPI/GPU, and browser-visualizer roadmap items was not re-audited here; treat those statements in the original readout as historical.

Verification of the original “Fix before citing these results” items:

- The mixed 4,186× comparison is withdrawn. The refreshed sweep compares RK45, GA Euler, and RKMK4 in matched coupling contexts; pairwise runs stop at N=200. This does not provide strict equal-accuracy performance matching, and clean-commit provenance remains open.
- The sweep description now agrees with the canonical metadata: T=2.0 s, N in [50, 100, 200, 500], dt in [0.05, 0.01], schema version 3, RKMK4 included, and `ENFORCE_NYQUIST=false`.
- The unsupported DOPRI54, quantum/shot-sampling accuracy rows and “12/12” diagnostic claim are no longer presented as verified measurements in the current rundown; the old diagnostics are explicitly marked unverified pending exported data.
- The current rundown no longer labels the measured Euler run as RKMK3/RKMK4, and it describes historical time-reversal error as a dimensionless phase error rather than a time. The old values remain in this historical response trail/PDF and should not be cited as current results.

CI runs #34–#46 passed, with #46 on commit `3851cf4`; CI does not run the benchmark sweep. The current local full suite passes (123 tests); Ruff and Black checks pass, and targeted `git diff --check` passes (Git only warns about LF-to-CRLF conversion for one test file). The old result artifact is archived as `scripts/data/benchmark/archive/rigorous_results_legacy.json`; cite only the canonical artifact for current results.

TODO impact:

- 🚨 START HERE: the README claim-audit task, Stage 3 half-angle regression, Stage 0 phase-lag search, and Stage 4 shared-RHS groundwork are complete. Stage 1/5 still need phase-sensitive locking and response work against RK45/DOP853.
- Path C: the benchmark, norm-tolerance, and quantum-depth claims in the learning guide are corrected. The physical-units-and-CRT-clocks capstone contains no “picosecond”, speedup, or related benchmark headline wording; Problem 17/CRT and Problem 18 remain unaffected.

The current benchmark plot is generated at `plots/benchmarks/runtime_vs_phase_error.png`; the results above refer to the JSON and generated rundown, not an independent visual audit of that image.
