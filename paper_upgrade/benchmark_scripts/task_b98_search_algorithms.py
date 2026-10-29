#!/usr/bin/env python3
"""
Task B98 Search Algorithms:
Implements the 5 metaheuristic optimizers on the simplex for Task G14:
  1. DE (Differential Evolution via scipy.optimize.differential_evolution)
  2. GA (Genetic Algorithm in numpy)
  3. PSO (Particle Swarm Optimization in numpy)
  4. Random Search (in numpy)
  5. Optuna TPE (Tree-structured Parzen Estimator via optuna)

Strict Budget Convention:
  - Each run is limited to EXACTLY 2,000 evaluations.
  - Objective wrapper records best fitness after 100, 500, and 2,000 evaluations.
  - Candidates are weights on the simplex (dim values in [0, 1], normalized to sum 1).
  - All-zero candidate is invalid (fitness = -inf).
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple, Any
import numpy as np
from scipy.optimize import differential_evolution
import optuna

optuna.logging.set_verbosity(optuna.logging.WARNING)


class BudgetExceededException(Exception):
    """Raised when the evaluation budget is exhausted."""
    pass


class SimplexObjectiveWrapper:
    """
    Wraps an objective function f(w) where w is on the simplex (dim-dimensional, sum=1, w >= 0).
    Enforces a strict max_evals limit and logs budget curve milestones (100, 500, 2000).
    """

    def __init__(
        self,
        objective_func: Callable[[np.ndarray], float],
        dim: int = 6,
        max_evals: int = 2000,
        milestones: Tuple[int, ...] = (100, 500, 2000),
    ):
        self.objective_func = objective_func
        self.dim = dim
        self.max_evals = max_evals
        self.milestones = milestones
        self.count = 0
        self.best_fitness = -np.inf
        self.best_weights: Optional[np.ndarray] = None
        self.history: Dict[int, float] = {}

    def __call__(self, x: np.ndarray) -> float:
        if self.count >= self.max_evals:
            raise BudgetExceededException("Evaluation budget exhausted")

        x_arr = np.asarray(x, dtype=float).flatten()
        if len(x_arr) != self.dim or np.any(x_arr < 0.0) or np.sum(x_arr) <= 1e-12:
            val = -np.inf
            w = None
        else:
            w = x_arr / np.sum(x_arr)
            val = float(self.objective_func(w))

        self.count += 1
        if val > self.best_fitness:
            self.best_fitness = val
            if w is not None:
                self.best_weights = w.copy()

        # Check milestones
        for m in self.milestones:
            if self.count == m or (self.count > m and m not in self.history):
                self.history[m] = self.best_fitness

        return val

    def get_milestone_fitness(self, milestone: int) -> float:
        """Returns the best-so-far fitness at or immediately before milestone."""
        if milestone in self.history:
            return self.history[milestone]
        return self.best_fitness


def run_differential_evolution(
    wrapper: SimplexObjectiveWrapper,
    seed: int,
    dim: int = 6,
    max_evals: int = 2000
) -> Tuple[np.ndarray, float, Dict[int, float]]:
    """Runs Differential Evolution bounded to max_evals."""
    bounds = [(0.0, 1.0)] * dim
    popsize = 15
    # In scipy DE, total evaluations per generation ~ popsize * dim = 90
    maxiter = int(np.ceil(max_evals / (popsize * dim))) + 2

    def de_loss(x):
        try:
            val = wrapper(x)
            return -val
        except BudgetExceededException:
            return -wrapper.best_fitness

    try:
        differential_evolution(
            de_loss,
            bounds=bounds,
            seed=seed,
            maxiter=maxiter,
            popsize=popsize,
            mutation=(0.5, 1.0),
            recombination=0.7,
            polish=False
        )
    except BudgetExceededException:
        pass

    best_w = wrapper.best_weights if wrapper.best_weights is not None else np.ones(dim) / dim
    curve = {m: wrapper.get_milestone_fitness(m) for m in wrapper.milestones}
    return best_w, wrapper.best_fitness, curve


def run_genetic_algorithm(
    wrapper: SimplexObjectiveWrapper,
    seed: int,
    dim: int = 6,
    max_evals: int = 2000,
    pop_size: int = 40
) -> Tuple[np.ndarray, float, Dict[int, float]]:
    """Runs Real-Valued Genetic Algorithm bounded to max_evals."""
    rng = np.random.RandomState(seed)

    # Initialize population
    population = rng.uniform(0.0, 1.0, size=(pop_size, dim))
    fitness = np.full(pop_size, -np.inf)

    try:
        for i in range(pop_size):
            fitness[i] = wrapper(population[i])

        while wrapper.count < max_evals:
            new_pop = []
            # Elitism: retain top 2
            elite_idx = np.argsort(fitness)[-2:]
            new_pop.append(population[elite_idx[1]].copy())
            new_pop.append(population[elite_idx[0]].copy())

            while len(new_pop) < pop_size:
                # Tournament selection (size 3)
                t1 = rng.choice(pop_size, size=3, replace=False)
                p1 = population[t1[np.argmax(fitness[t1])]]
                t2 = rng.choice(pop_size, size=3, replace=False)
                p2 = population[t2[np.argmax(fitness[t2])]]

                # Arithmetic Crossover
                alpha = rng.uniform(0.0, 1.0)
                child = alpha * p1 + (1.0 - alpha) * p2

                # Gaussian Mutation (prob 0.3)
                if rng.rand() < 0.3:
                    mutation = rng.normal(0.0, 0.1, size=dim)
                    child = np.clip(child + mutation, 0.0, 1.0)

                new_pop.append(child)

            population = np.array(new_pop[:pop_size])
            # Re-evaluate
            fitness[0] = wrapper.best_fitness # Elite 1
            fitness[1] = wrapper.best_fitness # Elite 2
            for i in range(2, pop_size):
                if wrapper.count >= max_evals:
                    break
                fitness[i] = wrapper(population[i])

    except BudgetExceededException:
        pass

    best_w = wrapper.best_weights if wrapper.best_weights is not None else np.ones(dim) / dim
    curve = {m: wrapper.get_milestone_fitness(m) for m in wrapper.milestones}
    return best_w, wrapper.best_fitness, curve


def run_particle_swarm_optimization(
    wrapper: SimplexObjectiveWrapper,
    seed: int,
    dim: int = 6,
    max_evals: int = 2000,
    n_particles: int = 40
) -> Tuple[np.ndarray, float, Dict[int, float]]:
    """Runs Particle Swarm Optimization bounded to max_evals."""
    rng = np.random.RandomState(seed)

    # Initialize positions and velocities
    pos = rng.uniform(0.0, 1.0, size=(n_particles, dim))
    vel = rng.uniform(-0.1, 0.1, size=(n_particles, dim))

    pbest_pos = pos.copy()
    pbest_val = np.full(n_particles, -np.inf)

    w = 0.729
    c1 = 1.494
    c2 = 1.494

    try:
        # Initial evaluation
        for i in range(n_particles):
            val = wrapper(pos[i])
            pbest_val[i] = val

        gbest_idx = np.argmax(pbest_val)
        gbest_pos = pbest_pos[gbest_idx].copy()

        while wrapper.count < max_evals:
            for i in range(n_particles):
                r1 = rng.rand(dim)
                r2 = rng.rand(dim)
                vel[i] = (
                    w * vel[i]
                    + c1 * r1 * (pbest_pos[i] - pos[i])
                    + c2 * r2 * (gbest_pos - pos[i])
                )
                vel[i] = np.clip(vel[i], -0.2, 0.2)
                pos[i] = np.clip(pos[i] + vel[i], 0.0, 1.0)

                val = wrapper(pos[i])
                if val > pbest_val[i]:
                    pbest_val[i] = val
                    pbest_pos[i] = pos[i].copy()
                    if val > wrapper.best_fitness:
                        gbest_pos = pos[i].copy()

    except BudgetExceededException:
        pass

    best_w = wrapper.best_weights if wrapper.best_weights is not None else np.ones(dim) / dim
    curve = {m: wrapper.get_milestone_fitness(m) for m in wrapper.milestones}
    return best_w, wrapper.best_fitness, curve


def run_random_search(
    wrapper: SimplexObjectiveWrapper,
    seed: int,
    dim: int = 6,
    max_evals: int = 2000
) -> Tuple[np.ndarray, float, Dict[int, float]]:
    """Runs Uniform Random Search bounded to max_evals."""
    rng = np.random.RandomState(seed)

    try:
        while wrapper.count < max_evals:
            cand = rng.uniform(0.0, 1.0, size=dim)
            wrapper(cand)
    except BudgetExceededException:
        pass

    best_w = wrapper.best_weights if wrapper.best_weights is not None else np.ones(dim) / dim
    curve = {m: wrapper.get_milestone_fitness(m) for m in wrapper.milestones}
    return best_w, wrapper.best_fitness, curve


def run_optuna_tpe(
    wrapper: SimplexObjectiveWrapper,
    seed: int,
    dim: int = 6,
    max_evals: int = 2000
) -> Tuple[np.ndarray, float, Dict[int, float]]:
    """Runs Optuna TPE (Tree-structured Parzen Estimator) bounded to max_evals."""
    sampler = optuna.samplers.TPESampler(seed=seed)
    study = optuna.create_study(direction="maximize", sampler=sampler)

    def optuna_obj(trial: optuna.Trial) -> float:
        x = np.array([trial.suggest_float(f"w_{i}", 0.0, 1.0) for i in range(dim)])
        try:
            return wrapper(x)
        except BudgetExceededException:
            study.stop()
            return wrapper.best_fitness

    try:
        study.optimize(optuna_obj, n_trials=max_evals, catch=(BudgetExceededException,))
    except BudgetExceededException:
        pass

    best_w = wrapper.best_weights if wrapper.best_weights is not None else np.ones(dim) / dim
    curve = {m: wrapper.get_milestone_fitness(m) for m in wrapper.milestones}
    return best_w, wrapper.best_fitness, curve
