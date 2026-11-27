from dataclasses import dataclass

LENGTH = 4
THEORETICAL_MAX = 1.5


@dataclass(frozen=True)
class Config:
    n: int = 4
    pc: float = 0.8
    pm: float = 0.05
    generations: int = 30
    seed: int = 42

    def __post_init__(self) -> None:
        if type(self.n) is not int or not 2 <= self.n <= 20:
            raise ValueError("N должно быть целым числом от 2 до 20.")
        if type(self.generations) is not int or self.generations < 30:
            raise ValueError("G должно быть целым числом не меньше 30.")
        if type(self.seed) is not int:
            raise ValueError("Seed должен быть целым числом.")
        for name, probability in (("Pc", self.pc), ("Pm", self.pm)):
            if type(probability) not in (int, float) or not 0 <= probability <= 1:
                raise ValueError(f"{name} должно быть числом от 0 до 1.")


@dataclass(frozen=True)
class Individual:
    number: int
    chromosome: str
    decimal: int
    x: float
    fitness: float


@dataclass(frozen=True)
class Tournament:
    candidates: tuple[Individual, Individual]
    winner: Individual


@dataclass(frozen=True)
class BitChange:
    position: int
    old: str
    new: str


@dataclass(frozen=True)
class Child:
    number: int
    before: str
    after: str
    changes: tuple[BitChange, ...]
    retained: bool


@dataclass(frozen=True)
class Mating:
    tournaments: tuple[Tournament, Tournament]
    cut: int | None
    children: tuple[Child, Child]


@dataclass(frozen=True)
class Generation:
    number: int
    population: tuple[Individual, ...]
    minimum: float
    average: float
    maximum: float
    best: Individual
    best_so_far: Individual
    best_generation: int
    matings: tuple[Mating, ...]


@dataclass(frozen=True)
class Result:
    config: Config
    history: tuple[Generation, ...]

    @property
    def best(self) -> Individual:
        return self.history[-1].best_so_far

    @property
    def best_generation(self) -> int:
        return self.history[-1].best_generation

    @property
    def error(self) -> float:
        return abs(THEORETICAL_MAX - self.best.fitness)

    @property
    def optimum_generation(self) -> int | None:
        return self.best_generation if self.error <= 1e-12 else None

    @property
    def evaluations(self) -> int:
        return sum(len(generation.population) for generation in self.history)
