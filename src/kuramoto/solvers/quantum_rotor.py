# src/kuramoto/solvers/quantum_rotor.py
"""
Quantum Rotor Solver for Kuramoto synchronization systems.

Implements a classically simulated Self-Consistent Field (SCF) phase update that
can be represented with parallel single-qubit R_Z(phi) rotations. The mean field
and measurement schemes are computed or sampled in Python; a generated gate layer
does not establish end-to-end hardware complexity or performance.

Supported numerical schemes:
1. "statevector": Deterministic phase update for an assumed classical SCF field.
2. "expectation": Analytical Pauli expectation values computed from the updated phases.
3. "shot_sampling": Synthetic finite-shot measurement counts with simulated noise.

Author: Eigenscribe
Review status: Reviewed and maintained by Eigenscribe.
Date: May 2026
"""

from __future__ import annotations

import warnings
from typing import Final, Literal

import numpy as np
from numpy.typing import NDArray

from kuramoto.quantum.circuit_gen import export_to_qasm, generate_scf_angles
from kuramoto.utils import DEFAULT_SEED, resolve_rng
from kuramoto.validation import (
    validate_adjacency,
    validate_intrinsic_frequency_array,
    validate_non_negative_scalar,
    validate_positive_scalar,
    validate_time_axis,
)

__all__: list[str] = [
    "QuantumRotorSolver",
    "step_quantum_scf",
]

# ---------------------------------------------------------------------------- #
# 0️⃣ / 🎭 Definitions, Constants & Types
# ---------------------------------------------------------------------------- #

PhaseArray = NDArray[np.floating]
TimeArray = NDArray[np.floating]
AdjacencyMatrix = NDArray[np.floating]

QuantumScheme = Literal["statevector", "expectation", "shot_sampling"]
VALID_SCHEMES: Final[tuple[str, ...]] = ("statevector", "expectation", "shot_sampling")


# ---------------------------------------------------------------------------- #
# 1️⃣ Public API
# ---------------------------------------------------------------------------- #


def step_quantum_scf(
    phases: PhaseArray,
    omegas: NDArray[np.floating],
    K: float,
    dt: float,
    adjacency_matrix: AdjacencyMatrix | None = None,
    scheme: QuantumScheme = "statevector",
    shots: int = 1024,
    rng: np.random.Generator | None = None,
) -> PhaseArray:
    """
    Perform a single forward time step using the Quantum SCF R_Z scheme.

    Parameters
    ----------
    phases : PhaseArray
        Current oscillator phases (theta_i) of shape (N,).
    omegas : NDArray[np.floating]
        Natural frequencies (omega_i) of shape (N,).
    K : float
        Coupling strength.
    dt : float
        Integration time step.
    adjacency_matrix : AdjacencyMatrix, optional
        Adjacency matrix of shape (N, N) defining the network topology.
    scheme : {"statevector", "expectation", "shot_sampling"}, optional
        Numerical quantum scheme to apply (default: "statevector").
    shots : int, optional
        Number of measurement shots if using "shot_sampling" (default: 1024).
    rng : np.random.Generator, optional
        Random number generator for stochastic sampling.

    Returns
    -------
    PhaseArray
        Updated phase array of shape (N,) wrapped to [-pi, pi].
    """
    if scheme not in VALID_SCHEMES:
        raise ValueError(f"Invalid scheme '{scheme}'. Expected one of {VALID_SCHEMES}.")

    # 1. Compute parallel rotation angles via the Self-Consistent Field (SCF) torque
    # phi_j = (omega_j + K * R * sin(psi - theta_j)) * dt
    dtheta = generate_scf_angles(
        phases,
        omegas,
        K=K,
        dt=dt,
        adjacency_matrix=adjacency_matrix,
    )
    target_phases = phases + dtheta

    if scheme == "statevector":
        # Scheme 1: Ideal unitary single-qubit rotation on |+> state
        # |psi> = R_Z(theta) |+> = ( |0> + e^{i theta} |1> ) / sqrt(2)
        # Exact phase update with zero sampling error:
        return np.arctan2(np.sin(target_phases), np.cos(target_phases))

    elif scheme == "expectation":
        # Scheme 2: Exact Pauli expectation values <X> = cos(theta), <Y> = sin(theta)
        exp_x = np.cos(target_phases)
        exp_y = np.sin(target_phases)
        return np.arctan2(exp_y, exp_x)

    else:  # "shot_sampling"
        # Scheme 3: Projective measurement tomography on Pauli X and Y bases with finite shots
        gen = resolve_rng(rng)
        p_x_plus = (1.0 + np.cos(target_phases)) / 2.0
        p_y_plus = (1.0 + np.sin(target_phases)) / 2.0

        p_x_plus = np.clip(p_x_plus, 0.0, 1.0)
        p_y_plus = np.clip(p_y_plus, 0.0, 1.0)

        # Draw counts for X basis and Y basis
        shots_per_basis = max(1, shots // 2)
        counts_x = gen.binomial(shots_per_basis, p_x_plus)
        counts_y = gen.binomial(shots_per_basis, p_y_plus)

        meas_x = 2.0 * (counts_x / shots_per_basis) - 1.0
        meas_y = 2.0 * (counts_y / shots_per_basis) - 1.0

        return np.arctan2(meas_y, meas_x)


class QuantumRotorSolver:
    """
    Quantum-inspired Kuramoto solver using the Self-Consistent Field (SCF) update.

    The phase dynamics and measurement schemes are simulated on the classical host.
    Optional circuit output describes a parallel single-qubit update after field
    computation; it is not an end-to-end hardware simulation or complexity result.

    Attributes
    ----------
    N : int
        Number of oscillators / qubits.
    omegas : NDArray[np.floating]
        Natural frequencies array of shape (N,).
    phases : PhaseArray
        Current phase state array of shape (N,).
    rng : np.random.Generator
        Internal pseudorandom generator.
    """

    def __init__(
        self,
        n_oscillators: int,
        seed: int | None = DEFAULT_SEED,
        adjacency_matrix: AdjacencyMatrix | None = None,
        natural_frequencies: NDArray[np.floating] | None = None,
        initial_phases: PhaseArray | None = None,
        rng: np.random.Generator | None = None,
    ) -> None:
        """
        Initialize the Quantum Rotor Kuramoto solver.

        Parameters
        ----------
        n_oscillators : int
            Number of coupled oscillators (qubits).
        seed : int, optional, default ``DEFAULT_SEED``
            Seed for random number generator. Pass ``None`` to initialize from
            system entropy.
        adjacency_matrix : AdjacencyMatrix, optional
            Adjacency matrix of shape (N, N) defining the network topology.
        natural_frequencies : NDArray[np.floating], optional
            Array of intrinsic frequencies omega_i. Defaults to standard normal.
        initial_phases : PhaseArray, optional
            Initial phases theta_0. Defaults to uniform [-pi, pi).
        rng : np.random.Generator, optional
            Pre-configured NumPy generator.
        """
        validate_positive_scalar(n_oscillators, "n_oscillators")
        self.N: int = int(n_oscillators)
        self.rng: np.random.Generator = resolve_rng(rng, seed)

        if adjacency_matrix is not None:
            validate_adjacency(adjacency_matrix, self.N)
            self.adjacency_matrix: AdjacencyMatrix | None = np.asarray(
                adjacency_matrix, dtype=float
            )
        else:
            self.adjacency_matrix = None

        if natural_frequencies is not None:
            validate_intrinsic_frequency_array(natural_frequencies, self.N)
            self.omegas: NDArray[np.floating] = np.asarray(
                natural_frequencies,
                dtype=float,
            ).copy()
        else:
            self.omegas = self.rng.normal(0.0, 1.0, size=self.N)

        if initial_phases is not None:
            if len(initial_phases) != self.N:
                raise ValueError(
                    f"initial_phases length {len(initial_phases)} must match n_oscillators {self.N}."
                )
            self.phases: PhaseArray = np.asarray(initial_phases, dtype=float)
        else:
            self.phases = self.rng.uniform(-np.pi, np.pi, size=self.N)

    def step(
        self,
        K: float,
        dt: float,
        scheme: QuantumScheme = "statevector",
        shots: int = 1024,
    ) -> PhaseArray:
        """
        Advance oscillator phases by time increment dt.

        Parameters
        ----------
        K : float
            Coupling strength.
        dt : float
            Time step size.
        scheme : {"statevector", "expectation", "shot_sampling"}, optional
            Quantum execution scheme (default: "statevector").
        shots : int, optional
            Shot count for "shot_sampling" (default: 1024).

        Returns
        -------
        PhaseArray
            Updated phase state.
        """
        validate_non_negative_scalar(K, "K")
        validate_positive_scalar(dt, "dt")

        self.phases = step_quantum_scf(
            self.phases,
            self.omegas,
            K=K,
            dt=dt,
            adjacency_matrix=self.adjacency_matrix,
            scheme=scheme,
            shots=shots,
            rng=self.rng,
        )
        return self.phases

    def simulate(
        self,
        K: float,
        t_eval: TimeArray,
        dt_internal: float | None = None,
        scheme: QuantumScheme = "statevector",
        shots: int = 1024,
    ) -> tuple[TimeArray, NDArray[np.floating]]:
        """
        Simulate Kuramoto dynamics over evaluation time grid t_eval.

        Parameters
        ----------
        K : float
            Coupling constant.
        t_eval : TimeArray
            Array of output timestamps.
        dt_internal : float, optional
            Internal integration sub-step. If None, uses min(diff(t_eval)).
        scheme : {"statevector", "expectation", "shot_sampling"}, optional
            Quantum scheme used for time stepping.
        shots : int, optional
            Measurement shots for "shot_sampling".

        Returns
        -------
        t_eval : TimeArray
            Time points.
        history : NDArray[np.floating]
            Trajectory array of shape (len(t_eval), N).
        """
        validate_non_negative_scalar(K, "K")
        validate_time_axis(t_eval)

        n_times = len(t_eval)
        history = np.zeros((n_times, self.N), dtype=float)
        history[0] = self.phases.copy()

        diffs = np.diff(t_eval)
        if dt_internal is None:
            dt_internal = float(np.min(diffs))
        validate_positive_scalar(dt_internal, "dt_internal")

        # Check Nyquist condition
        omega_max = float(np.max(np.abs(self.omegas)))
        if omega_max > 0 and dt_internal > np.pi / omega_max:
            warnings.warn(
                f"dt_internal ({dt_internal:.4f}) exceeds the Nyquist resolution limit "
                f"(pi / omega_max = {np.pi / omega_max:.4f}). High-frequency dynamics may alias.",
                UserWarning,
                stacklevel=2,
            )

        for i in range(1, n_times):
            t_prev = t_eval[i - 1]
            t_target = t_eval[i]
            t_curr = t_prev

            while t_curr < t_target - 1e-14:
                step_dt = min(dt_internal, t_target - t_curr)
                self.step(K=K, dt=step_dt, scheme=scheme, shots=shots)
                t_curr += step_dt

            history[i] = self.phases.copy()

        return t_eval, history

    def to_qasm(self, K: float, dt: float) -> str:
        """
        Generate OpenQASM 2.0 source for the current step's parallel R_Z layer.

        Parameters
        ----------
        K : float
            Coupling strength.
        dt : float
            Time step size.

        Returns
        -------
        str
            OpenQASM 2.0 code representation.
        """
        angles = generate_scf_angles(
            self.phases,
            self.omegas,
            K=K,
            dt=dt,
            adjacency_matrix=self.adjacency_matrix,
        )
        return export_to_qasm(angles)


# ---------------------------------------------------------------------------- #
# 💨 Smoke Test
# ---------------------------------------------------------------------------- #


def _run_smoke_test() -> None:
    """Quick sanity check for QuantumRotorSolver."""
    solver = QuantumRotorSolver(n_oscillators=5, seed=27)
    t_eval = np.linspace(0.0, 1.0, 10)
    t_out, traj_sv = solver.simulate(K=1.5, t_eval=t_eval, scheme="statevector")
    assert traj_sv.shape == (10, 5)

    solver_exp = QuantumRotorSolver(n_oscillators=5, seed=27)
    _, traj_exp = solver_exp.simulate(K=1.5, t_eval=t_eval, scheme="expectation")
    assert np.allclose(traj_sv, traj_exp, atol=1e-5)

    # Test with custom adjacency matrix
    adj = np.array(
        [
            [0, 1, 0, 0, 1],
            [1, 0, 1, 0, 0],
            [0, 1, 0, 1, 0],
            [0, 0, 1, 0, 1],
            [1, 0, 0, 1, 0],
        ],
        dtype=float,
    )
    solver_adj = QuantumRotorSolver(n_oscillators=5, seed=27, adjacency_matrix=adj)
    _, traj_adj = solver_adj.simulate(K=1.5, t_eval=t_eval, scheme="statevector")
    assert traj_adj.shape == (10, 5)

    qasm = solver_adj.to_qasm(K=1.5, dt=0.05)
    assert "rz(" in qasm
    print("✅ QuantumRotorSolver smoke test passed successfully!")


# ---------------------------------------------------------------------------- #
# 🔥 Entry Point
# ---------------------------------------------------------------------------- #


def main() -> None:
    """Module entry point."""
    _run_smoke_test()


if __name__ == "__main__":
    main()
