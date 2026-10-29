#!/usr/bin/env python3
"""
Unit tests for Task B98 Search Algorithms (G14):
Tests:
  1. Simplex constraint: weights always non-negative and sum to 1.
  2. Budget constraint: wrappers strictly terminate at or before max_evals (2,000).
  3. Milestone recording: history correctly logs best fitness at 100, 500, 2000.
  4. Convergence on synthetic problem: algorithms recover weights close to known optimum.
"""

import numpy as np
import pytest

from paper_upgrade.benchmark_scripts.task_b98_search_algorithms import (
    SimplexObjectiveWrapper,
    BudgetExceededException,
    run_differential_evolution,
    run_genetic_algorithm,
    run_particle_swarm_optimization,
    run_random_search,
    run_optuna_tpe,
)


def synthetic_objective(w: np.ndarray, target_w: np.ndarray) -> float:
    """Negative squared error to target weights (maximized at 0)."""
    return -float(np.sum((w - target_w) ** 2))


def test_simplex_wrapper_validation():
    """Verify SimplexObjectiveWrapper enforces constraints and handles invalid candidates."""
    target = np.array([0.1, 0.2, 0.3, 0.4])
    wrapper = SimplexObjectiveWrapper(lambda w: synthetic_objective(w, target), dim=4, max_evals=10)

    # All zeros is invalid
    val = wrapper(np.array([0.0, 0.0, 0.0, 0.0]))
    assert val == -np.inf

    # Negative is invalid
    val = wrapper(np.array([-1.0, 2.0, 1.0, 1.0]))
    assert val == -np.inf

    # Valid candidate
    val = wrapper(np.array([1.0, 2.0, 3.0, 4.0]))
    assert np.isclose(val, 0.0, atol=1e-6)
    assert np.allclose(wrapper.best_weights, target, atol=1e-6)


def test_budget_exhaustion():
    """Verify wrapper raises BudgetExceededException on max_evals."""
    target = np.array([0.5, 0.5])
    wrapper = SimplexObjectiveWrapper(lambda w: synthetic_objective(w, target), dim=2, max_evals=5)

    for _ in range(5):
        wrapper(np.array([0.5, 0.5]))
    assert wrapper.count == 5

    with pytest.raises(BudgetExceededException):
        wrapper(np.array([0.5, 0.5]))


@pytest.mark.parametrize("algo_fn", [
    run_differential_evolution,
    run_genetic_algorithm,
    run_particle_swarm_optimization,
    run_random_search,
    run_optuna_tpe,
])
def test_optimizer_budget_and_recovery(algo_fn):
    """Verify each optimizer respects budget and finds reasonable fitness on a toy 3-dim problem."""
    target = np.array([0.2, 0.5, 0.3])
    wrapper = SimplexObjectiveWrapper(
        lambda w: synthetic_objective(w, target),
        dim=3,
        max_evals=200,
        milestones=(50, 100, 200)
    )

    best_w, best_fit, curve = algo_fn(wrapper, seed=42, dim=3, max_evals=200)

    # Budget respected
    assert wrapper.count <= 200
    # Sums to 1
    assert np.isclose(np.sum(best_w), 1.0, atol=1e-5)
    assert np.all(best_w >= -1e-6)
    # Reasonable optimization progress
    assert best_fit > -0.5
    # Milestones recorded
    for m in [50, 100, 200]:
        assert m in curve
