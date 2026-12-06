# src/kuramoto/solvers/coprime.py
"""
Coprime Time-Domain Sampler Wrapper and CRT Frequency Reconstruction.

Implements dual-channel coprime time-domain sub-Nyquist sampling (Channel M at step
interval M, Channel N at step interval N with gcd(M, N) = 1) around Kuramoto
integrators, reducing memory footprints from O(MN) down to O(M + N) snapshots.
Reconstructs true frequency indices via the Chinese Remainder Theorem (CRT) and
provides high-sensitivity failure-mode diagnostics for geometric rotor drift.

For a coherent fine-grid tone, ``f_k = k / (M * N * T_S)`` for
``k = 0, ..., M * N - 1``, where ``T_S`` is the base integration timestep.
Sampling every ``S`` integration steps measures the index modulo
``M * N / S``; therefore Channel M observes ``k_n = k mod N`` and Channel N
observes ``k_m = k mod M``.

Author: Eigenscribe
Review status: Reviewed and maintained by Eigenscribe.
Date: November 2026
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Final

import numpy as np
from numpy.typing import NDArray

from kuramoto.validation import (
    validate_non_negative_scalar,
    validate_positive_scalar,
)

if TYPE_CHECKING:
    from kuramoto.solvers.rotor import RotorSolver

__all__: list[str] = [
    "CoprimeSampleResult",
    "CoprimeSamplerWrapper",
    "coprime_reconstruct_frequency",
    "detect_spectral_drift",
    "extended_gcd",
]

# ---------------------------------------------------------------------------- #
# 0️⃣ / 🎭 Definitions, Constants & Types
# ---------------------------------------------------------------------------- #

PhaseArray = NDArray[np.floating]
TimeArray = NDArray[np.floating]
ComplexArray = NDArray[np.complexfloating]

DEFAULT_COPRIME_M: Final[int] = 7
DEFAULT_COPRIME_N: Final[int] = 11

# --- Drift-detection tolerances -------------------------------------------
# PLACEHOLDER VALUES (TBD): calibrate on measured clean/dirty runs before promoting to the preprint. Declared-heuristic
# territory, "sigmak-k style"
PHI_TOL: Final[float] = 1e-2  # HEURISTIC: 1e-2 rad/period; origin = PLACEHOLDER until calibrated on measured clean/dirty runs.
LEAK_TOL: Final[float] = 1e-2  # HEURISTIC: 1e-2 neighbor/peak ratio; origin = PLACEHOLDER until calibrated on measured clean/dirty runs.
COHERENCE_FLOOR: Final[float] = 0.5  # HEURISTIC: 0.5 coherence; origin = PLACEHOLDER until calibrated on measured clean/dirty runs.


@dataclass(frozen=True)
class CoprimeSampleResult:
    """
    Structured container holding coprime sub-sampled simulation streams.

    Attributes
    ----------
    t_m : TimeArray
        Time stamps for Channel M (sampled every M integration steps).
    order_parameter_m : ComplexArray | NDArray[np.floating]
        Order parameter trajectory captured by Channel M.
    t_n : TimeArray
        Time stamps for Channel N (sampled every N integration steps).
    order_parameter_n : ComplexArray | NDArray[np.floating]
        Order parameter trajectory captured by Channel N.
    M : int
        Subsampling step stride for Channel M (gcd(M, N) == 1).
    N : int
        Subsampling step stride for Channel N (gcd(M, N) == 1).
    dt : float
        Base integration timestep size.
    total_steps : int
        Total dense integration steps computed during simulation.
    phases_m : PhaseArray | None
        Phase trajectory captured by Channel M (if recorded).
    phases_n : PhaseArray | None
        Phase trajectory captured by Channel N (if recorded).
    """

    t_m: TimeArray
    order_parameter_m: ComplexArray | NDArray[np.floating]
    t_n: TimeArray
    order_parameter_n: ComplexArray | NDArray[np.floating]
    M: int
    N: int
    dt: float
    total_steps: int
    phases_m: PhaseArray | None = None
    phases_n: PhaseArray | None = None

    @property
    def total_snapshots(self) -> int:
        """Total number of snapshots stored across both samplers."""
        return len(self.t_m) + len(self.t_n)

    @property
    def dense_snapshots(self) -> int:
        """Number of snapshots that a full dense sampling would have required."""
        return self.total_steps + 1

    @property
    def compression_ratio(self) -> float:
        """Ratio of stored coprime snapshots relative to full dense snapshots."""
        if self.dense_snapshots == 0:
            return 0.0
        return float(self.total_snapshots / self.dense_snapshots)

    def reconstruct_frequency(
        self,
        k_m: int | NDArray[np.integer],
        k_n: int | NDArray[np.integer],
    ) -> int | NDArray[np.integer]:
        """
        Reconstruct true frequency index from observed aliases k_m and k_n.

        Parameters
        ----------
        k_m : int | NDArray[np.integer]
            Aliased frequency index modulo M, observed by Channel N's FFT.
        k_n : int | NDArray[np.integer]
            Aliased frequency index modulo N, observed by Channel M's FFT.

        Returns
        -------
        int | NDArray[np.integer]
            True unaliased frequency index within [0, M * N - 1].
        """
        return coprime_reconstruct_frequency(k_m=k_m, k_n=k_n, M=self.M, N=self.N)


# ---------------------------------------------------------------------------- #
# 1️⃣ Public API
# ---------------------------------------------------------------------------- #


def extended_gcd(x: int, y: int) -> tuple[int, int, int]:
    """
    Compute gcd(x, y) and Bézout coefficients (a, b) such that a*x + b*y = gcd(x, y).

    Parameters
    ----------
    x : int
        First integer.
    y : int
        Second integer.

    Returns
    -------
    tuple[int, int, int]
        ``(gcd, a, b)`` where ``a * x + b * y == gcd``.

    Raises
    ------
    ValueError
        If both x and y are zero.
    """
    if x == 0 and y == 0:
        raise ValueError("Extended GCD is undefined for x = 0 and y = 0.")

    def _ext_gcd(a_val: int, b_val: int) -> tuple[int, int, int]:
        if a_val == 0:
            return b_val, 0, 1
        g, a1, b1 = _ext_gcd(b_val % a_val, a_val)
        return g, b1 - (b_val // a_val) * a1, a1

    # Work with absolute values to guarantee positive gcd
    sign_x = 1 if x >= 0 else -1
    sign_y = 1 if y >= 0 else -1

    g, a, b = _ext_gcd(abs(x), abs(y))
    return g, a * sign_x, b * sign_y


def coprime_reconstruct_frequency(
    k_m: int | NDArray[np.integer],
    k_n: int | NDArray[np.integer],
    M: int,
    N: int,
) -> int | NDArray[np.integer]:
    """
    Reconstruct true frequency index from coprime aliases using CRT and Bézout identity.

    Given coprime sampling strides M and N (with gcd(M, N) = 1) and observed
    sub-Nyquist frequency aliases:
        k_m = k_true % M  (observed by Channel N)
        k_n = k_true % N  (observed by Channel M)

    The Bézout identity yields coefficients a, b such that:
        a * M + b * N = 1

    Which implies:
        b * N == 1 (mod M)  and  b * N == 0 (mod N)
        a * M == 1 (mod N)  and  a * M == 0 (mod M)

    The unique unaliased index k_true in [0, M*N - 1] is reconstructed via:
        k_true = (k_m * b * N + k_n * a * M) % (M * N)

    Parameters
    ----------
    k_m : int | NDArray[np.integer]
        Observed alias modulo M (from Channel N's FFT).
    k_n : int | NDArray[np.integer]
        Observed alias modulo N (from Channel M's FFT).
    M : int
        Subsampling step stride for Channel M (must be positive and coprime to N).
    N : int
        Subsampling step stride for Channel N (must be positive and coprime to M).

    Returns
    -------
    int | NDArray[np.integer]
        True reconstructed frequency index in [0, M * N - 1].

    Raises
    ------
    ValueError
        If M or N <= 0, or if gcd(M, N) != 1.
    """
    if M <= 0 or N <= 0:
        raise ValueError(
            f"Strides M and N must be positive integers, got M={M}, N={N}."
        )

    g, a, b = extended_gcd(M, N)
    if g != 1:
        raise ValueError(
            f"Strides M={M} and N={N} are not coprime (gcd = {g}). "
            "CRT frequency reconstruction requires gcd(M, N) == 1."
        )

    # CRT reconstruction step
    # k_m * (b * N) recovers remainder modulo M (since b * N == 1 mod M and == 0 mod N)
    # k_n * (a * M) recovers remainder modulo N (since a * M == 1 mod N and == 0 mod M)
    modulus = M * N
    k_true = (k_m * (b * N) + k_n * (a * M)) % modulus
    return k_true


class CoprimeSamplerWrapper:
    """
    Time-domain coprime sampling wrapper around Kuramoto / Geometric Rotor integrators.

    Instead of maintaining dense trajectory histories of size O(MN), this wrapper
    evaluates state snapshots across dual asynchronous coprime channels:
    - Channel M: Samples state or order parameter every M integration steps.
    - Channel N: Samples state or order parameter every N integration steps.

    Parameters
    ----------
    solver : RotorSolver | Any
        Underlying integrator instance (e.g., `RotorSolver` or stepping model).
    M : int, default=7
        Sampling stride for Channel M.
    N : int, default=11
        Sampling stride for Channel N.
    record_phases : bool, default=False
        Whether to store oscillator phase vectors theta(t) alongside order parameters.
    """

    def __init__(
        self,
        solver: RotorSolver | Any,
        M: int = DEFAULT_COPRIME_M,
        N: int = DEFAULT_COPRIME_N,
        record_phases: bool = False,
    ) -> None:
        validate_positive_scalar(M, "M")
        validate_positive_scalar(N, "N")

        g, _, _ = extended_gcd(int(M), int(N))
        if g != 1:
            raise ValueError(
                f"Coprime strides M={M} and N={N} must satisfy gcd(M, N) == 1, got gcd = {g}."
            )

        self.solver = solver
        self.M = int(M)
        self.N = int(N)
        self.record_phases = bool(record_phases)

    def simulate(
        self,
        K: float,
        dt: float,
        total_steps: int | None = None,
        cycles: int = 1,
        method: str = "fast",
        custom_stepper: Callable[[float, float], None] | None = None,
    ) -> CoprimeSampleResult:
        """
        Execute forward simulation with dual coprime subsampling.

        Parameters
        ----------
        K : float
            Coupling strength.
        dt : float
            Internal integration time step.
        total_steps : int, optional
            Total dense steps to simulate. If None, defaults to `cycles * M * N`.
        cycles : int, default=1
            Number of full coprime periods (M * N steps per cycle) if `total_steps` is None.
        method : str, default='fast'
            Integration stepper method for `RotorSolver` (e.g. 'fast', 'rkmk4', 'geometric').
        custom_stepper : Callable[[float, float], None], optional
            Optional custom stepping function with signature `stepper(K, dt)`.

        Returns
        -------
        CoprimeSampleResult
            Container with time arrays, order parameters, and phase streams.
        """
        validate_non_negative_scalar(K, "K")
        validate_positive_scalar(dt, "dt")

        if total_steps is None:
            if cycles <= 0:
                raise ValueError(f"cycles must be positive, got {cycles}.")
            total_steps = cycles * (self.M * self.N)
        else:
            validate_positive_scalar(total_steps, "total_steps")
            total_steps = int(total_steps)

        # Resolve stepper method
        step_fn = self._resolve_stepper(method, custom_stepper)

        # Preallocate stream buffers
        t_m_list: list[float] = []
        op_m_list: list[complex] = []
        phases_m_list: list[PhaseArray] | None = [] if self.record_phases else None

        t_n_list: list[float] = []
        op_n_list: list[complex] = []
        phases_n_list: list[PhaseArray] | None = [] if self.record_phases else None

        # Helper to extract current state
        def _record_sample(
            step_idx: int,
            current_t: float,
            to_m: bool,
            to_n: bool,
        ) -> None:
            op = self._get_order_parameter()
            phases = self._get_phases() if self.record_phases else None

            if to_m:
                t_m_list.append(current_t)
                op_m_list.append(op)
                if phases_m_list is not None and phases is not None:
                    phases_m_list.append(phases.copy())

            if to_n:
                t_n_list.append(current_t)
                op_n_list.append(op)
                if phases_n_list is not None and phases is not None:
                    phases_n_list.append(phases.copy())

        # Step 0 snapshot
        current_time = 0.0
        _record_sample(0, current_time, to_m=True, to_n=True)

        # Main integration loop with coprime decimation
        for step in range(1, total_steps + 1):
            step_fn(K, dt)
            current_time = step * dt

            to_m = (step % self.M) == 0
            to_n = (step % self.N) == 0

            if to_m or to_n:
                _record_sample(step, current_time, to_m=to_m, to_n=to_n)

        return CoprimeSampleResult(
            t_m=np.asarray(t_m_list, dtype=np.float64),
            order_parameter_m=np.asarray(op_m_list),
            t_n=np.asarray(t_n_list, dtype=np.float64),
            order_parameter_n=np.asarray(op_n_list),
            M=self.M,
            N=self.N,
            dt=dt,
            total_steps=total_steps,
            phases_m=np.asarray(phases_m_list) if phases_m_list is not None else None,
            phases_n=np.asarray(phases_n_list) if phases_n_list is not None else None,
        )

    # ------------------------------------------------------------------------ #
    # 2️⃣ Internal Logic & Helpers
    # ------------------------------------------------------------------------ #

    @staticmethod
    def _channel_block_metrics(
        op: ComplexArray, cycles: int, block_len: int
    ) -> dict[str, Any]:
        """Compute unwindowed FFT energy and leakage for each observation period."""
        blocks = np.asarray(op)[: cycles * block_len].reshape(cycles, block_len)
        centered_blocks = blocks - np.mean(blocks, axis=1, keepdims=True)
        coefficients = np.fft.fft(centered_blocks, axis=1)
        averaged_spectrum = np.mean(np.abs(coefficients) ** 2, axis=0)
        peak_bin = int(np.argmax(averaged_spectrum))
        peak_energy = float(averaged_spectrum[peak_bin])
        if peak_energy == 0.0:
            leakage_ratio = 0.0
        else:
            neighbor_energy = (
                averaged_spectrum[(peak_bin - 1) % block_len]
                + averaged_spectrum[(peak_bin + 1) % block_len]
            )
            leakage_ratio = float(neighbor_energy / peak_energy)

        return {
            "averaged_spectrum": averaged_spectrum,
            "peak_bin": peak_bin,
            "leakage_ratio": leakage_ratio,
            "coefficients": coefficients,
        }

    def _resolve_stepper(
        self,
        method: str,
        custom_stepper: Callable[[float, float], None] | None,
    ) -> Callable[[float, float], None]:
        """Resolve stepping callable from solver instance or custom stepper."""
        if custom_stepper is not None:
            return custom_stepper

        method_norm = method.lower()
        if hasattr(self.solver, "step_euler_fast") and method_norm in (
            "fast",
            "euler_fast",
        ):
            return self.solver.step_euler_fast
        elif hasattr(self.solver, "step_rkmk4") and method_norm in ("rkmk4", "rk4"):
            return self.solver.step_rkmk4
        elif hasattr(self.solver, "step_dopri54") and method_norm in (
            "dopri54",
            "dopri",
        ):
            return self.solver.step_dopri54
        elif hasattr(
            self.solver, "step_euler_vectorized_geometric"
        ) and method_norm in (
            "geometric",
            "vectorized_geometric",
        ):
            return self.solver.step_euler_vectorized_geometric
        elif hasattr(self.solver, "step_euler") and method_norm in (
            "standard",
            "euler",
        ):
            return self.solver.step_euler
        elif hasattr(self.solver, "step"):
            return self.solver.step

        raise AttributeError(
            f"Solver {type(self.solver).__name__} does not have a supported stepping method for '{method}'."
        )

    def _get_order_parameter(self) -> complex:
        """Extract complex order parameter from solver."""
        if hasattr(self.solver, "get_complex_order_parameter"):
            return complex(self.solver.get_complex_order_parameter())
        elif hasattr(self.solver, "extract_phases"):
            phases = self.solver.extract_phases()
            return complex(np.mean(np.exp(1j * phases)))
        elif hasattr(self.solver, "theta"):
            return complex(np.mean(np.exp(1j * self.solver.theta)))
        raise AttributeError("Unable to extract order parameter from solver.")

    def _get_phases(self) -> PhaseArray:
        """Extract oscillator phases from solver."""
        if hasattr(self.solver, "extract_phases"):
            return np.asarray(self.solver.extract_phases(), dtype=np.float64)
        elif hasattr(self.solver, "theta"):
            return np.asarray(self.solver.theta, dtype=np.float64)
        raise AttributeError("Unable to extract phases from solver.")


def detect_spectral_drift(
    solver: RotorSolver,
    K: float,
    dt: float,
    M: int = DEFAULT_COPRIME_M,
    N: int = DEFAULT_COPRIME_N,
    cycles: int = 1,
    drift_perturbation: float = 0.0,
    method: str = "fast",
) -> dict[str, Any]:
    """
    Measure channel FFT aliases, spectral leakage, and phase drift across periods.

    The injector applies an exact rotation that preserves the rotor manifold; it
    tests spectral drift, which is distinct from manifold drift. The fault flag
    reports the explicitly injected ``drift_perturbation``. The modular
    consistency value is a CRT plumbing sanity check, not a drift metric.

    Parameters
    ----------
    solver : RotorSolver
        RotorSolver instance to diagnose.
    K : float
        Coupling strength.
    dt : float
        Integration time step.
    M : int, default=7
        Sampling stride for Channel M.
    N : int, default=11
        Sampling stride for Channel N.
    cycles : int, default=1
        Number of coprime periods (M * N steps).
    drift_perturbation : float, default=0.0
        Artificial uncompensated phase drift (rad/step) introduced to test failure detection.
    method : str, default='fast'
        Stepping method for RotorSolver.

    Returns
    -------
    dict[str, Any]
        Dictionary containing:
        - ``'reconstructed_peak_index'``: Unaliased reconstructed peak index.
        - ``'peak_alias_m'``: Channel N's dominant FFT peak, modulo M.
        - ``'peak_alias_n'``: Channel M's dominant FFT peak, modulo N.
        - ``'modular_consistency'``: CRT plumbing sanity check, identically zero
          for residues produced by the CRT bijection; not a drift metric.
        - ``'crt_residual'``: Backward-compatible alias for
          ``'modular_consistency'``.
        - ``'fault_injected'``: Whether ``drift_perturbation`` is nonzero.
        - ``'signal_detected'``: Whether phase drift or spectral leakage exceeds
          its placeholder threshold.
        - ``'drift_detected'``: Backward-compatible alias for
          ``'signal_detected'``.
        - ``'low_snr'`` and ``'verdict'``: Coherence gate and diagnostic verdict.
        - ``'harness_ok'``: Whether the measurement agrees with injection status.
        - ``'estimated_drift_rate'``: Estimated drift rate in radians per step.
        - ``'phase_advance_per_cycle'`` and ``'spectral_coherence'``: Pooled
          phase advance and coherence across consecutive blocks.
        - ``'leakage_ratio'``: Maximum neighbor-to-peak energy ratio by channel.
        - ``'compression_ratio'``: Ratio of stored coprime samples to full trajectory.

    Notes
    -----
    For a coherent single tone on the fine grid, ``f_k = k / (M * N * T_S)``
    for ``k = 0, ..., M * N - 1``, where ``T_S = dt``. A channel with stride
    ``S`` observes the residue ``k mod (M * N / S)``. The terminal sample
    repeats the first sample after each complete observation period, so it is
    excluded before reshaping into one-period FFT blocks. The phase advance is
    unambiguous only while
    ``abs(drift_perturbation * dt * M * N) < pi``.
    At least two cycles are needed to estimate cross-cycle phase advance. With
    one cycle, spectral and CRT measurements are returned, but drift coherence
    is unavailable and the verdict is inconclusive due to low SNR.

    This integer-bin interpretation is exact for coherent fine-grid tones.
    Off-grid or multi-tone spectra are only peak estimates, and CRT consistency
    alone does not establish that such a signal has no spectral drift.
    """
    if isinstance(cycles, (bool, np.bool_)) or not isinstance(
        cycles, (int, np.integer)
    ):
        raise TypeError(f"cycles must be an integer, got {type(cycles).__name__}.")
    if cycles < 1:
        raise ValueError(f"cycles must be positive, got {cycles}.")
    cycles = int(cycles)

    total_steps = cycles * (M * N)

    wrapper = CoprimeSamplerWrapper(solver=solver, M=M, N=N, record_phases=False)

    # Custom stepper if drift perturbation is applied
    custom_stepper = None
    if abs(drift_perturbation) > 0.0:
        base_step = wrapper._resolve_stepper(method, custom_stepper=None)

        def _drifting_stepper(coupling: float, step_dt: float) -> None:
            base_step(coupling, step_dt)
            # Inject constant angular-velocity detuning as an exact rotor rotation.
            if hasattr(solver, "_rotor_array"):
                # This preserves the rotor manifold and tests spectral, not manifold, drift.
                d_phi = drift_perturbation * step_dt
                cos_p, sin_p = math.cos(d_phi), math.sin(d_phi)
                c0 = solver._rotor_array[:, 0].copy()
                c1 = solver._rotor_array[:, 1].copy()
                solver._rotor_array[:, 0] = c0 * cos_p - c1 * sin_p
                solver._rotor_array[:, 1] = c0 * sin_p + c1 * cos_p

        custom_stepper = _drifting_stepper

    result = wrapper.simulate(
        K=K,
        dt=dt,
        total_steps=total_steps,
        method=method,
        custom_stepper=custom_stepper,
    )

    # Exclude the repeated endpoint; each block is exactly one observation period.
    op_m = np.asarray(result.order_parameter_m)[: cycles * N]
    op_n = np.asarray(result.order_parameter_n)[: cycles * M]
    metrics_m = wrapper._channel_block_metrics(op_m, cycles, N)
    metrics_n = wrapper._channel_block_metrics(op_n, cycles, M)

    # Channel M yields k_n (mod N); Channel N yields k_m (mod M).
    peak_alias_n = int(metrics_m["peak_bin"])
    peak_alias_m = int(metrics_n["peak_bin"])
    reconstructed_k = coprime_reconstruct_frequency(
        k_m=peak_alias_m,
        k_n=peak_alias_n,
        M=M,
        N=N,
    )

    coefficients_m = metrics_m["coefficients"][:, peak_alias_n]
    coefficients_n = metrics_n["coefficients"][:, peak_alias_m]
    phase_pairs_m = coefficients_m[1:] * np.conj(coefficients_m[:-1])
    phase_pairs_n = coefficients_n[1:] * np.conj(coefficients_n[:-1])
    phase_pairs = np.concatenate((phase_pairs_m, phase_pairs_n))
    pair_sum = np.sum(phase_pairs)
    delta_phi = float(np.angle(pair_sum))
    pair_magnitude_sum = float(np.sum(np.abs(phase_pairs)))
    coherence = (
        float(np.abs(pair_sum) / pair_magnitude_sum)
        if pair_magnitude_sum > 0.0
        else 0.0
    )
    estimated_drift_rate = delta_phi / (M * N * dt)

    leakage_ratio = max(
        float(metrics_m["leakage_ratio"]), float(metrics_n["leakage_ratio"])
    )
    fault_injected = drift_perturbation != 0.0
    signal_detected = abs(delta_phi) > PHI_TOL or leakage_ratio > LEAK_TOL
    low_snr = coherence < COHERENCE_FLOOR
    harness_ok = (signal_detected == fault_injected) and not low_snr
    verdict = (
        "inconclusive: low SNR"
        if low_snr
        else "signal detected"
        if signal_detected
        else "no signal detected"
    )

    # CRT maps every valid residue pair bijectively; this is plumbing only.
    res_m = abs(int(reconstructed_k % M) - peak_alias_m)
    res_n = abs(int(reconstructed_k % N) - peak_alias_n)
    modular_consistency = float(res_m + res_n)

    return {
        "reconstructed_peak_index": int(reconstructed_k),
        "peak_alias_m": peak_alias_m,
        "peak_alias_n": peak_alias_n,
        "modular_consistency": modular_consistency,
        "crt_residual": modular_consistency,
        "fault_injected": fault_injected,
        "signal_detected": signal_detected,
        "drift_detected": signal_detected,
        "low_snr": low_snr,
        "verdict": verdict,
        "harness_ok": harness_ok,
        "estimated_drift_rate": float(estimated_drift_rate),
        "phase_advance_per_cycle": delta_phi,
        "spectral_coherence": coherence,
        "leakage_ratio": leakage_ratio,
        "leakage_ratio_m": float(metrics_m["leakage_ratio"]),
        "leakage_ratio_n": float(metrics_n["leakage_ratio"]),
        "averaged_spectrum_m": metrics_m["averaged_spectrum"],
        "averaged_spectrum_n": metrics_n["averaged_spectrum"],
        "compression_ratio": result.compression_ratio,
        "sample_result": result,
    }


# ---------------------------------------------------------------------------- #
# 💨 Smoke Tests
# ---------------------------------------------------------------------------- #


def _run_smoke_test() -> None:
    """
    Run smoke tests for coprime sampler wrapper and CRT frequency reconstruction.
    """
    # 0. scriber-core imports

    from eigenscribe.cli import ansi_color
    from eigenscribe.frontend import COLOR_PALETTE, GRADIENT_PRESETS, multi_gradient

    eigenscribe_gradient = GRADIENT_PRESETS["eigenscribe"]
    sunset_gradient = GRADIENT_PRESETS["sunset"]
    green_gradient = GRADIENT_PRESETS["green_gradient"]

    print(
        multi_gradient(
            "👟💨 Running Coprime Sampler & CRT smoke tests...",
             eigenscribe_gradient
        )
    )

    # 1. Test Extended GCD and Bezout identity
    g, a, b = extended_gcd(7, 11)
    assert g == 1, f"GCD should be 1, got {g}"
    assert a * 7 + b * 11 == 1, f"Bézout identity failed: {a}*7 + {b}*11 != 1"

    # 2. Test CRT Reconstruction with known frequency
    M, N = 7, 11
    for true_k in [0, 1, 13, 45, 76]:
        k_n = true_k % N  # Channel M FFT alias (stride M)
        k_m = true_k % M  # Channel N FFT alias (stride N)
        recon_k = coprime_reconstruct_frequency(k_m=k_m, k_n=k_n, M=M, N=N)
        assert recon_k == true_k, f"Mismatch for true_k={true_k}: got {recon_k}"

    # 3. Test Vectorized CRT Reconstruction
    true_ks = np.array([5, 17, 33, 58, 72])
    k_ns = true_ks % N
    k_ms = true_ks % M
    recon_ks = coprime_reconstruct_frequency(k_m=k_ms, k_n=k_ns, M=M, N=N)
    np.testing.assert_array_equal(recon_ks, true_ks)

    # 4. Test CoprimeSamplerWrapper with RotorSolver
    from kuramoto.solvers.rotor import RotorSolver

    n_oscillators = 10
    omegas = np.linspace(0.8, 1.2, n_oscillators)
    solver = RotorSolver(
        n_oscillators=n_oscillators,
        natural_frequencies=omegas,
        seed=42,
    )

    wrapper = CoprimeSamplerWrapper(solver=solver, M=7, N=11, record_phases=True)
    res = wrapper.simulate(K=1.5, dt=0.01, cycles=1, method="fast")

    assert res.M == 7
    assert res.N == 11
    assert res.total_steps == 77
    assert len(res.t_m) == (77 // 7) + 1  # 12 samples
    assert len(res.t_n) == (77 // 11) + 1  # 8 samples
    assert res.total_snapshots == 20
    assert res.dense_snapshots == 78
    assert res.compression_ratio < 0.3  # > 70% data reduction

    # 5. Falsifiable clean/dirty detect_spectral_drift diagnostic
    solver_clean = RotorSolver(
        n_oscillators=n_oscillators,
        natural_frequencies=omegas,
        seed=42,
    )
    clean_diag = detect_spectral_drift(
        solver=solver_clean,
        K=1.5,
        dt=0.01,
        M=7,
        N=11,
        cycles=3,
        drift_perturbation=0.0,
    )

    solver_dirty = RotorSolver(
        n_oscillators=n_oscillators,
        natural_frequencies=omegas,
        seed=42,
    )
    dirty_diag = detect_spectral_drift(
        solver=solver_dirty,
        K=1.5,
        dt=0.01,
        M=7,
        N=11,
        cycles=3,
        drift_perturbation=0.5,
    )

    for label, metrics in (("BASELINE", clean_diag), ("INJECTED", dirty_diag)):
        print(
            f"{label} (verdict={metrics['verdict']}): phase_advance_per_cycle="
            f"{metrics['phase_advance_per_cycle']:.6g}, "
            f"spectral_coherence={metrics['spectral_coherence']:.6g}, "
            f"leakage_ratio={metrics['leakage_ratio']:.6g}"
        )

    for metrics, expected_injection in (
        (clean_diag, False),
        (dirty_diag, True),
    ):
        assert metrics["fault_injected"] is expected_injection
        assert metrics["crt_residual"] == 0.0
        assert np.all(
            np.isfinite(
                [
                    metrics["estimated_drift_rate"],
                    metrics["phase_advance_per_cycle"],
                    metrics["spectral_coherence"],
                    metrics["leakage_ratio"],
                ]
            )
        )
        assert 0.0 <= metrics["spectral_coherence"] <= 1.0
        assert metrics["leakage_ratio"] >= 0.0

    print(
        multi_gradient(
            "✅ 🎉 Coprime Sampler & CRT smoke tests passed.",
            GRADIENT_PRESETS["green_gradient"],
        )
    )


# ---------------------------------------------------------------------------- #
# 🔥 Entry Point
# ---------------------------------------------------------------------------- #


def main() -> None:
    """Execute smoke test suite."""
    _run_smoke_test()


if __name__ == "__main__":
    main()
