import numpy as np
from matplotlib.figure import Figure

from experiments import Experiment
from genetic_algorithm import objective
from models import LENGTH, Result


def plot_objective(result: Result) -> Figure:
    fig = Figure(figsize=(8, 3.6), layout="constrained")
    ax = fig.subplots()
    x = np.linspace(0, 1, 600)
    grid = np.linspace(0, 1, 2**LENGTH)
    ax.plot(x, [objective(value) for value in x], label="f(x)")
    ax.scatter(grid, [objective(value) for value in grid],
               color="#235477", label="16 декодированных значений", zorder=3)
    ax.scatter(result.best.x, result.best.fitness, color="#e87722", marker="*", s=180,
               label="Найденное решение", zorder=4)
    ax.set(xlabel="x", ylabel="f(x)", xlim=(-0.02, 1.02))
    ax.grid(alpha=0.2)
    ax.legend(loc="upper left")
    return fig


def plot_history(result: Result, *fields: str) -> Figure:
    fig = Figure(figsize=(8, 3.6), layout="constrained")
    ax = fig.subplots()
    labels = {
        "minimum": "Минимум",
        "average": "Среднее",
        "maximum": "Максимум поколения",
        "best_so_far": "Исторический максимум",
    }
    numbers = [generation.number for generation in result.history]
    for field in fields:
        values = [
            generation.best_so_far.fitness if field == "best_so_far" else getattr(generation, field)
            for generation in result.history
        ]
        if field == "best_so_far":
            ax.step(numbers, values, where="post", label=labels[field])
        else:
            ax.plot(numbers, values, label=labels[field])
    ax.set(xlabel="Поколение", ylabel="Fitness")
    ax.grid(alpha=0.2)
    ax.legend()
    return fig


def plot_experiments(experiments: tuple[Experiment, ...]) -> Figure:
    fig = Figure(figsize=(8, 4), layout="constrained")
    ax = fig.subplots()
    for experiment in experiments:
        history = experiment.result.history
        ax.step([g.number for g in history], [g.best_so_far.fitness for g in history],
                label=experiment.name, where="post", alpha=0.8)
    ax.set(xlabel="Поколение", ylabel="Лучший fitness за историю")
    ax.grid(alpha=0.2)
    ax.legend(loc="lower right")
    return fig
