from dataclasses import dataclass, replace
from statistics import mean, pstdev

from genetic_algorithm import run
from models import Config, Result

PRESETS = (
    ("Базовый", Config()),
    ("Низкая активность операторов", Config(pc=0.4, pm=0.01)),
    ("Высокая активность операторов", Config(pc=0.9, pm=0.15)),
    ("Увеличенная популяция", Config(n=16)),
)
SERIES_SIZE = 100


@dataclass(frozen=True)
class SeriesStats:
    success_percent: float
    average_best: float
    std_best: float
    average_optimum_generation: float | None


@dataclass(frozen=True)
class Experiment:
    name: str
    result: Result
    series: SeriesStats


def run_experiments(seed: int = 42) -> tuple[Experiment, ...]:
    experiments = []
    for name, preset in PRESETS:
        result = run(replace(preset, seed=seed))
        scores = []
        optimum_generations = []
        for offset in range(SERIES_SIZE):
            trial = result if offset == 0 else run(replace(preset, seed=seed + offset))
            scores.append(trial.best.fitness)
            if trial.optimum_generation is not None:
                optimum_generations.append(trial.optimum_generation)
        series = SeriesStats(
            100 * len(optimum_generations) / SERIES_SIZE,
            mean(scores),
            pstdev(scores),
            mean(optimum_generations) if optimum_generations else None,
        )
        experiments.append(Experiment(name, result, series))
    return tuple(experiments)


if __name__ == "__main__":
    for experiment in run_experiments():
        result = experiment.result
        print(
            experiment.name, result.best.chromosome, f"{result.best.x:.6f}",
            f"{result.best.fitness:.6f}", result.optimum_generation,
            result.evaluations, f"{result.error:.6f}", experiment.series,
            sep=" | ",
        )
