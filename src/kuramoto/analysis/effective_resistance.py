# src/analysis/effective_resistance.py
"""
effective_resistance.py

Effective resistance and synchronization diagnostics for graph Laplacians.

This module provides pairwise effective-resistance calculations and synchronization diagnostics for connected,
undirected graphs represented by combinatorial Laplacians. Laplacian edge weights are interpreted as conductances
(coupling strengths for synchronization calculations).


Classes
-------
SyncDiagnostics
    Frozen result container for edge-stress and optional phase-state metrics.

Functions
---------
resistance_matrix
    Compute the dense pairwise effective-resistance matrix.
pairwise_resistance
    Return the effective resistance between two vertices.
kirchhoff_index
    Sum effective resistances over all unordered vertex pairs.
sync_diagnostics
    Compute a linearized edge-stress criterion and optional phase-state metrics.


Run this module directly to execute its lightweight smoke tests.


Author: Eigenscribe
Date: December 21, 2026
Last Updated: December 21, 2026
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from kuramoto.analysis.laplacian import laplacian_pseudoinverse, validate_laplacian


# ---------------------------------------------------------------------------- #
# 📚 Model Class
# ---------------------------------------------------------------------------- #

@dataclass(frozen=True)
class SyncDiagnostics:
    """Frequency criterion and, optionally, a supplied state's Jacobian gap."""

    edge_stress: float
    criterion_passes: bool
    max_edge_phase_diff: float | None = None
    cohesive: bool | None = None
    sync_gap: float | None = None
    fixed_point_residual: float | None = None

# ---------------------------------------------------------------------------- #
# 🔰 Core Definitions
# ---------------------------------------------------------------------------- #

def resistance_matrix(laplacian: NDArray) -> NDArray[np.float64]:
    """Compute the pairwise effective-resistance matrix of a connected graph.

    For vertices ``i`` and ``j``, the effective resistance is computed from the Moore-Penrose pseudoinverse ``L^dagger``
    of the graph Laplacian ``L``:

    ``R[i, j] = L^dagger[i, i] + L^dagger[j, j] - 2 * L^dagger[i, j]``

    The input Laplacian is validated, and its pseudoinverse is computed by
    :func:`kuramoto.analysis.laplacian.laplacian_pseudoinverse`. The resulting matrix is symmetrized, negative values
    from numerical roundoff are clipped to zero, and its diagonal is set to zero. The input array is not modified.

    Parameters
    ----------
    laplacian : NDArray
         Finite, nonempty square combinatorial Laplacian of an undirected, connected graph. It must be symmetric within
         numerical tolerance, have nonpositive off-diagonal entries within tolerance, and have row sums close to zero.
         Edge weights are interpreted as conductances.

    Returns
    -------
    NDArray[np.float64]
        Dense ``(n, n)`` array of pairwise effective resistances, where ``n`` is the number of vertices. The matrix is
        symmetric, nonnegative, and has a zero diagonal. For a single-vertex graph, returns a ``(1, 1)`` zero matrix.

    Raises
    ------
    ValueError
        If the input is not a valid Laplacian, represents a disconnected graph, or has algebraic connectivity too small
        to distinguish reliably from zero at floating-point precision.

    Notes
    -----
    The effective resistance between two vertices is the voltage difference required to carry one unit of current
    between them. For an unweighted graph, each edge has unit conductance. For a weighted graph, the Laplacian weights
    are conductances, so the resulting resistance is expressed in the corresponding resistance units.
    """

    pinv = laplacian_pseudoinverse(laplacian)
    diagonal = np.diag(pinv)
    result = diagonal[:, None] + diagonal[None, :] - 2 * pinv
    result = np.maximum((result + result.T) / 2, 0)
    np.fill_diagonal(result, 0)

    return result


def pairwise_resistance(laplacian: NDArray, i: int, j: int) -> float:
    """Return the effective resistance between two vertices.

    The resistance is obtained from the pairwise effective-resistance matrix computed by :func:`resistance_matrix`. For
    vertices ``i`` and ``j``, it is based on the Moore-Penrose pseudoinverse ``L^dagger`` of the graph Laplacian ``L``:

    ``R[i, j] = L^dagger[i, i] + L^dagger[j, j] - 2 * L^dagger[i, j]``

    The Laplacian is validated as part of the matrix computation. This function computes the full resistance matrix
    before selecting the requiested pair.

    Parameters
    ----------
    laplacian : NDArray
        Finite, nonempty square combinatorial Laplacian of an undirected, connected graph. It must be symmetric within
        numerical tolerance, have nonpositive off-diagonal entries within tolerance, and have row sums close to zero.
        Edge weights are interpreted as conductances.
    i : int
        Zero-b ased index of the first vertex, in the range ``[0, n)``.
    j : int
        Zero-based indexx of the second vertex in the range ``[0, n)``.

    Returns
    -------
    float
        Effective resistance between vertices ``i`` and ``j``. The value is nonnegative, and is zero when ``i`` and
        ``j`` refer to the same vertex.

    Raises
    ------
    ValueError
        If ``laplacian`` is not a valid Laplacian, represents a disconnected graph, or has algebraic connectivity too
        small to distinguish reliably from zero at floating-point precision.
    IndexError
        If either vertex index is outside the valid range or cannot be used as an array index.

    Notes
    -----
    Effective resistance is the voltage difference required to carry one unit of current between two vertices. For an
    unweighted graphy, each edge has unit conductance. For a weighted graph, Laplacian edge weights are conductances, so
    the resistance is expressed in the corresponding resistance units.
    """

    result = resistance_matrix(laplacian)

    if not 0 <= i < len(result) or not 0 <= j < len(result):
        raise IndexError("node index out of bounds")

    return float(result[i, j])


def kirchhoff_index(laplacian: NDArray) -> float:
    """Compute the Kirchhoff index of a connected graph.

    The Kirchhoff index is the sum of the effective resistances over all unordered pairs of distinct vertices:

    ``Kf(G) = sum_{i < j} R[i, j]``

    where ``R`` is the pairwise effective-resistance matrix. The matrix is computed by :func:`resistance_matrix`, and
    the input Laplacian is not modified. For a connected graph with Laplacian eigenvalues ``0 = lambda_1 < lambda_2 <=
    ... <= lambda_n``, the index is also ``n * sum_{k=2}^n (1 / lambda_k)``.

    Parameters
    ----------
    laplacian : NDArray
        Finite, nonempty square combinatorial Laplacian of an undirected, connected graph. It must be symmetric within
        numerical tolerance, have nonpositive off-diagonal entries within tolerance, and have row sums close to zero.
        Edge weights are interpreted as conductances.

    Returns
    -------
    float
        Sum of effective resistances over unordered pairs of distinct vertices. For a single-vertex graph, returns
        ``0.0``.

    Raises
    ------
    ValueError
        If ``laplacian`` is not a valid Laplacian, represents a disconnected graph, or has algebraic connectivity too
        small to distinguish reliably from zero at floating-point precision.

    Notes
    -----
    The Kirchhoff index summarizes the graph's total pairwise effective resistance. For an unweighted graph, each edge
    has unit conductance. For a weighted graph, Laplacian edge weights are conductances, so the index is expressed in
    the corresponding resistance units. This function computes the full resistance matrix before summing its upper
    triangle.
    """

    result = resistance_matrix(laplacian)
    return float(np.triu(result, 1).sum())


def sync_diagnostics(
    laplacian: NDArray,
    omega: NDArray,
    phases: NDArray | None = None,
) -> SyncDiagnostics:
    """Compute linearized edge stress and optional phase-state diagnostics.

    The edge-stress estimate is formed by applying the Laplacian Moore-Penrose pseudoinverse to the mean-centered
    natural frequencies, then measuring the largest absolute estimated phase difference across graph edges. The
    criterion passes exactly when this stress is less than ``1``; it is a diagnostic, not a universal test for
    synchronization.

    If ``phases`` is provided, the function also computes the maximum absolute wrapped edge-phase difference, whether
    the state is cohesive (all differences are less than ``pi / 2``, the smallest eigenvalue of the Jacobian on the
    subspace orthogonal to uniform phase shifts, and the maximum absolute fixed-point residual. A positive Jacobian gap
    establishes local exponential stability only when the supplied phases are an actual phase-locked state.

    The Laplacian must contain the graph's actual coupling weights, interpreted as edge conductances. It must be a valid
    Laplacian of a connected undirected graph. The input arrays are not modified.

    Parameters
    ----------
    laplacian : NDArray
        Finite, nonempty square combinatorial Laplacian for a connected, undirected graph. It must be symmetric within
        numerical tolerance, have nonpositive off-diagonal entries within  tolerance, and have row sums close to zero.
        Its edge weights represent the coupling strengths.
    omega : NDArray
        Finite one-dimensional array of natural frequencies, with one value per vertex.
    phases : NDArray or None, optional
        Finite one-dimensional array of phase angles in radians, with one value per vertex. If omitted, only the
        edge-stress diagnostic is returned.

    Returns
    -------
    SyncDiagnostics
        Edge stress and criterion result, plus phase-state diagnostics when ``phases`` is provided. For a single-vertex
        graph, the edge stress is zero; if phases are supplied, the jacobian gap is ``None``.

    Raises
    ------
    ValueError
        If ``laplacian`` is invalid or disconnected, its algebraic connectivity cannot be resolved reliably at
        floating-point precision, or ``omega`` or ``phases`` is not a finite vector with one value per vertex.

    Notes
    -----
    Natural frequencies are centered by subtracting their mean before the linearized estimate and residual are computed.
    Edge-phase differences are wrapped to the principal interval before their absolute values are evaluated.`
    """

    lap = validate_laplacian(laplacian)
    pinv = laplacian_pseudoinverse(lap)  # Also enforces connectivity
    n = len(lap)
    omega = np.asarray(omega, dtype=float)
    if omega.shape != (n,) or not np.isfinite(omega).all():
        raise ValueError("omega must be a finite vector with one value per node")
    centered = omega - omega.mean()
    i, j = np.where(np.triu(-lap, 1) > 0)
    linear_phases = pinv @ centered
    stress = float(np.max(np.abs(linear_phases[i] - linear_phases[j]))) if i.size else 0.0
    if phases is None:
        return SyncDiagnostics(stress, stress < 1)

    theta = np.asarray(phases, dtype=float)
    if theta.shape != (n,) or not np.isfinite(theta).all():
        raise ValueError("phases must be a finite vector with one value per node")
    delta = theta[:, None] - theta[None, :]
    wrapped = np.angle(np.exp(1j * delta[i, j]))
    max_diff = float(np.max(np.abs(wrapped))) if i.size else 0.0
    weights = -lap.copy()
    np.fill_diagonal(weights, 0)
    weighted = weights * np.cos(delta)
    jac_lap = np.diag(weighted.sum(axis=1)) - weighted
    if n > 1:
        basis = np.linalg.svd(np.ones((n, 1)), full_matrices=True)[0][:, 1:]
        gap = float(np.linalg.eigvalsh(basis.T @ jac_lap @ basis)[0])
    else:
        gap = None
    residual = centered - np.sum(weights * np.sin(delta), axis=1)
    return SyncDiagnostics(
        edge_stress=stress,
        criterion_passes=stress < 1,
        max_edge_phase_diff=max_diff,
        cohesive=max_diff < np.pi / 2,
        sync_gap=gap,
        fixed_point_residual=float(np.max(np.abs(residual))),
    )


# ---------------------------------------------------------------------------- #
# 💨 Smoke tests / example usage
# ---------------------------------------------------------------------------- #

def _run_smoke_test() -> None:
    """
    Sanity check for spectral tools.
    """

    from kuramoto.analysis.laplacian import laplacian_from_adjacency
    from eigenscribe.frontend import GRADIENT_PRESETS, multi_gradient

    print(
          "💨 " +
          multi_gradient(
        "Running spectral analysis smoke tests...",
               GRADIENT_PRESETS["eigenscribe"],
               golden_ratio_scale=True,
        )
    )

    lap = laplacian_from_adjacency(np.ones((3, 3)) - np.eye(3))
    np.testing.assert_allclose(pairwise_resistance(lap, 0, 1), 2 / 3)
    np.testing.assert_allclose(kirchhoff_index(lap), 2)
    result = sync_diagnostics(lap, np.zeros(3), np.zeros(3))
    assert result.criterion_passes and result.cohesive and result.sync_gap > 0
    assert result.fixed_point_residual < 1e-12

    print(
        "✅ " +
        multi_gradient(
            "All Laplacian smoke test passed.",
            GRADIENT_PRESETS["aurora"],
            golden_ratio_scale=True,
        )
    )


# ---------------------------------------------------------------------------- #
# 🔥 Entry point
# ---------------------------------------------------------------------------- #

def main() -> None:
    """
    Main entry point for smoke tests.
    """
    _run_smoke_test()

if __name__ == "__main__":
    main()
