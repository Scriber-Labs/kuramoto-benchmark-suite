I’m checking your GitHub, Slack, and browsing history for the Kuramoto Benchmark Suite and the scriber-core audit questions.

Found the repo under Scriber-Labs. I’m reading it now, plus the scriber-core audit template.

The repo README gives me the overview. Next I’m reading the TODO folder, docs, results data, plots, tests, and CI to separate what’s claimed from what’s actually verified.

CI passed on the Dec 6 run. Next I’m reading the TODO agenda, benchmark results, roadmap, preprint, and solver code.

The dim-3 test the TODO asks for already exists, and the last 9 CI runs passed. Next I’m checking the coprime, ZBW, and quantum tests plus the impedance notes.

I’ve written the status readout and opened it in a new tab. It’s built from the Scriber-Labs/kuramoto-benchmark-suite (https://github.com/Scriber-Labs/kuramoto-benchmark-suite) repo, organized around your five audit questions. I couldn’t find a scriber-core repo under Scriber-Labs, so I used the questions as you listed them.

Historical note: the original narration above and the linked status-readout PDF are retained as provenance. Their CI count and benchmark claims describe the earlier audit; use the updated status below for current benchmark conclusions.

Updated Bottom line (Dec 12, 2026): the benchmark sweep has been revised and its canonical results are in `data/benchmark/rigorous_results.json`; the generated table is in `docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md`. The previous 4,186× headline is withdrawn. In the tested settings, GA Euler is slower than RK45 and has larger phase error; these results do not rank RKMK4, DOPRI54, or the GA solver family as a whole. The checked-in result metadata says `git_dirty: true`, so rerun from a clean worktree if clean-commit provenance is required.

- Benchmark methodology: RK45 and GA Euler are compared within both explicit pairwise and mean-field coupling contexts, using shared seeded inputs. The sweep records a DOP853 reference, warm-up plus median timings, order-parameter RMSE, and maximum chordal phase error. Pairwise rows stop at N=200; mean-field rows extend to N=500. The runtime-versus-error plot does not constitute a strict equal-accuracy timing comparison: the methods have different errors at the tested time steps, so avoid claiming a speed advantage at equal accuracy.

- GA rotor solvers: retain the specific RKMK4 exact two-node and DOPRI54 round-trip test findings from the original audit, but remove the broad “best tested” ranking. The new benchmark measures GA Euler only. The dim-3 predictor-corrector test checks finiteness, not accuracy or norm preservation; that test exists, but it does not close those validation gaps.

- Quantum SCF bridge: the README, learning guide, benchmark rundown, CLI, and solver docs now qualify the classically computed mean field and generated single-qubit gate layer; none claims demonstrated end-to-end hardware execution or constant-depth full simulation.

- ZBW ensembles: the benchmark changes do not test whether the φ-Shield prevents spurious phase-locking. The high-effective-resistance/locking check remains open. The 1-based coprime construction also makes node 1 adjacent to every other node, so retain that topology caveat.

- Coprime sampling: the prior CRT-bin and subsampling test findings are unaffected. Continuous-frequency recovery between bins remains untested.

- Other open work: the benchmark changes do not affect the impedance/effective-resistance agenda in `TODO/TODO.md`. The previous status of the Qiskit Runtime, MPI/GPU, and browser-visualizer roadmap items was not re-audited here; treat those statements in the original readout as historical.

Verification of the original “Fix before citing these results” items:

- The mixed 4,186× comparison is resolved in the current benchmark: the old headline is withdrawn, and both solvers are run against each coupling context. Pairwise GA/RK45 comparisons are capped at N=200. This fixes the algorithm-versus-representation mismatch, but not equal-accuracy performance matching.
- The sweep description now agrees with the canonical metadata: T=2.0 s, N in [50, 100, 200, 500], and dt in [0.05, 0.01].
- The unsupported DOPRI54, quantum/shot-sampling accuracy rows and “12/12” diagnostic claim are no longer presented as verified measurements in the current rundown; the old diagnostics are explicitly marked unverified pending exported data.
- The current rundown no longer labels the measured Euler run as RKMK3/RKMK4, and it describes historical time-reversal error as a dimensionless phase error rather than a time. The old values remain in this historical response trail/PDF and should not be cited as current results.

The full pytest suite passes (116 tests), including the dedicated half-angle/DOP853 regression; Ruff, Black, and targeted `git diff --check` also pass. CI was not rerun, so do not treat the old “last 9 CI runs passed” wording as current. The old result artifact is archived as `scripts/data/benchmark/archive/rigorous_results_legacy.json`; cite only the canonical artifact for current results.

TODO impact:

- 🚨 START HERE: the README claim-audit task and the dedicated Stage 3 half-angle regression are now complete. Stage 1/5 notes direct phase-sensitive locking and response work to RK45/DOP853; Stage 4 remains open and now points to the production RHS in `KuramotoModel._rhs` plus both benchmark helpers.
- Path C: the benchmark, norm-tolerance, and quantum-depth claims in the learning guide are corrected. The physical-units-and-CRT-clocks capstone contains no “picosecond”, speedup, or related benchmark headline wording; Problem 17/CRT and Problem 18 remain unaffected.

The current benchmark plot is generated at `plots/benchmarks/runtime_vs_phase_error.png`; the results above refer to the JSON and generated rundown, not an independent visual audit of that image.
