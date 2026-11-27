from math import cos, pi
from random import Random
from statistics import mean

from models import BitChange, Child, Config, Generation, Individual, LENGTH, Mating, Result, Tournament


def objective(x: float) -> float:
    return 0.5 * cos(6 * pi * x) + x**3


def encode(decimal: int) -> str:
    if type(decimal) is not int or not 0 <= decimal < 2**LENGTH:
        raise ValueError("Код должен быть целым числом от 0 до 15.")
    return format(decimal, f"0{LENGTH}b")


def decode(chromosome: str) -> tuple[int, float]:
    if not isinstance(chromosome, str) or len(chromosome) != LENGTH or set(chromosome) - {"0", "1"}:
        raise ValueError("Хромосома должна содержать четыре двоичных бита.")
    decimal = int(chromosome, 2)
    return decimal, decimal / (2**LENGTH - 1)


def evaluate(chromosome: str, number: int) -> Individual:
    decimal, x = decode(chromosome)
    return Individual(number, chromosome, decimal, x, objective(x))


def select(population: tuple[Individual, ...], rng: Random) -> Tournament:
    first, second = rng.sample(population, 2)
    winner = max((first, second), key=lambda individual: individual.fitness)
    return Tournament((first, second), winner)


def crossover_at(first: str, second: str, cut: int) -> tuple[str, str]:
    if not 1 <= cut < LENGTH:
        raise ValueError("Точка разреза должна быть от 1 до 3.")
    return first[:cut] + second[cut:], second[:cut] + first[cut:]


def crossover(first: str, second: str, pc: float, rng: Random) -> tuple[str, str, int | None]:
    if rng.random() >= pc:
        return first, second, None
    cut = rng.randrange(1, LENGTH)
    left, right = crossover_at(first, second, cut)
    return left, right, cut


def mutate(chromosome: str, pm: float, rng: Random) -> tuple[str, tuple[BitChange, ...]]:
    bits = list(chromosome)
    changes = []
    for index, old in enumerate(chromosome):
        if rng.random() < pm:
            new = "1" if old == "0" else "0"
            bits[index] = new
            changes.append(BitChange(index + 1, old, new))
    return "".join(bits), tuple(changes)


def reproduce(
    population: tuple[Individual, ...], config: Config, rng: Random
) -> tuple[list[str], tuple[Mating, ...]]:
    chromosomes = []
    matings = []
    for number in range(1, config.n + 1, 2):
        first = select(population, rng)
        second = select(population, rng)
        left, right, cut = crossover(first.winner.chromosome, second.winner.chromosome, config.pc, rng)
        after_left, changes_left = mutate(left, config.pm, rng)
        after_right, changes_right = mutate(right, config.pm, rng)
        keep_right = number < config.n
        chromosomes.append(after_left)
        if keep_right:
            chromosomes.append(after_right)
        children = (
            Child(number, left, after_left, changes_left, True),
            Child(number + 1, right, after_right, changes_right, keep_right),
        )
        matings.append(Mating((first, second), cut, children))
    return chromosomes, tuple(matings)


def run(config: Config = Config()) -> Result:
    rng = Random(config.seed)
    chromosomes = [encode(rng.randrange(2**LENGTH)) for _ in range(config.n)]
    history = []
    best_so_far = None
    best_generation = 1

    for number in range(1, config.generations + 1):
        population = tuple(evaluate(code, index) for index, code in enumerate(chromosomes, 1))
        scores = [individual.fitness for individual in population]
        best = max(population, key=lambda individual: individual.fitness)
        if best_so_far is None or best.fitness > best_so_far.fitness:
            best_so_far = best
            best_generation = number
        matings = ()
        if number < config.generations:
            chromosomes, matings = reproduce(population, config, rng)
        history.append(Generation(
            number, population, min(scores), mean(scores), best.fitness,
            best, best_so_far, best_generation, matings,
        ))
    return Result(config, tuple(history))
