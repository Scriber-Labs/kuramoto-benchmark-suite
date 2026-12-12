I’m checking your GitHub, Slack, and browsing history for the Kuramoto Benchmark Suite and the scriber-core audit questions.

Found the repo under Scriber-Labs. I’m reading it now, plus the scriber-core audit template.

The repo README gives me the overview. Next I’m reading the TODO folder, docs, results data, plots, tests, and CI to separate what’s claimed from what’s actually verified.

CI passed on the Dec 6 run. Next I’m reading the TODO agenda, benchmark results, roadmap, preprint, and solver code.

The dim-3 test the TODO asks for already exists, and the last 9 CI runs passed. Next I’m checking the coprime, ZBW, and quantum tests plus the impedance notes.

I’ve written the status readout and opened it in a new tab. It’s built from the Scriber-Labs/kuramoto-benchmark-suite (https://github.com/Scriber-Labs/kuramoto-benchmark-suite) repo, organized around your five audit questions. I couldn’t find a scriber-core repo under Scriber-Labs, so I used the questions as you listed them.

Bottom line: all four engines are built and tested, and the last 9 CI runs passed. But a few headline claims go further than the data committed to the repo supports.

- GA rotor solvers: best tested. RKMK4 matches the exact two-oscillator solution, and DOPRI54 runs backward to its starting point within 1e-12. The dim-3 predictor-corrector test that TODO.md still lists as open already exists (2ae2080), so you can tick it off.

- Quantum SCF bridge: a test asserts it matches a classical Euler step to 1e-12. The mean field is computed classically, and there are no entangling gates. “O(1) depth on NISQ hardware” should be toned down.

- ZBW ensembles: tests only check how the generator is built. Nothing yet tests that the φ-Shield prevents spurious locking. Also, nodes are numbered from 1, so node 1 is coprime with every other node and ends up connected to all of them.

- Coprime sampling: the CRT reconstruction is tested on every frequency bin for four stride pairs. The sub-sampled runs match full-resolution runs to 1e-8.

Fix before citing these results:

- The 4,186× speedup compares RK45 summing over every oscillator pair against a GA solver using the cheaper mean-field shortcut, so it mixes the algorithm with the representation.

- BENCHMARK_RUNDOWN.md describes the sweep as T=10 s with N up to 1000. The committed JSON says T=2.0 s and stops at N=500.

- Several accuracy numbers in BENCHMARK_RUNDOWN.md, and its 12/12 sanity-check table, have no data file in the repo that I could find.

What’s open: the five-stage impedance plan in TODO.md (effective resistance, Dörfler–Bullo test, Sakaguchi α, GA impedance, ZBW frequency response) has no code yet. The three README roadmap items (Qiskit Runtime, MPI/GPU, browser visualizer) haven’t been started either.

I didn’t open the plot images, so the figures section is based on rigorous_results.json, not the PNGs.
