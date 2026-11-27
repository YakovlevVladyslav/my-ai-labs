from random import Random

import pytest

from genetic_algorithm import crossover, crossover_at, decode, encode, evaluate, mutate, objective, run, select
from models import BitChange, Config


@pytest.mark.parametrize("decimal", range(16))
def test_decoding(decimal):
    code = f"{decimal:04b}"
    assert encode(decimal) == code
    assert decode(code) == (decimal, decimal / 15)


def test_fitness_keeps_negative_values():
    individual = evaluate("0010", 1)
    assert individual.fitness == objective(2 / 15)
    assert individual.fitness == pytest.approx(-0.402138126817103)


def test_global_maximum_on_encoded_grid():
    population = [evaluate(encode(decimal), decimal + 1) for decimal in range(16)]
    assert max(population, key=lambda i: i.fitness) == evaluate("1111", 16)
    assert population[-1].fitness == 1.5
    assert all(i.fitness < 1.5 for i in population[:-1])


def test_tournament_selects_the_better_of_two_distinct_individuals():
    population = tuple(evaluate(encode(i), i + 1) for i in range(16))
    rng = Random(9)
    for _ in range(20):
        tournament = select(population, rng)
        first, second = tournament.candidates
        assert first.number != second.number
        assert tournament.winner == max((first, second), key=lambda i: i.fitness)


def test_crossover_at_fixed_point():
    assert crossover_at("0000", "1111", 2) == ("0011", "1100")


def test_crossover_extremes():
    assert crossover("0000", "1111", 0, Random(1)) == ("0000", "1111", None)
    left, right, cut = crossover("0000", "1111", 1, Random(1))
    assert cut in (1, 2, 3)
    assert (left, right) == crossover_at("0000", "1111", cut)


def test_mutation_extremes():
    assert mutate("0110", 0, Random(1)) == ("0110", ())
    assert mutate("0110", 1, Random(1)) == (
        "1001", (BitChange(1, "0", "1"), BitChange(2, "1", "0"),
                 BitChange(3, "1", "0"), BitChange(4, "0", "1")),
    )


@pytest.mark.parametrize("n", [2, 3, 4, 19, 20])
def test_population_and_generation_counts(n):
    result = run(Config(n=n, generations=33, pm=1))
    assert [g.number for g in result.history] == list(range(1, 34))
    assert result.evaluations == n * 33
    for current, following in zip(result.history, result.history[1:]):
        children = [child for mating in current.matings for child in mating.children]
        assert len(children) == n + n % 2
        assert all(len(child.before) == len(child.after) == 4 for child in children)
        assert [child.after for child in children if child.retained] == [
            i.chromosome for i in following.population
        ]
    for g in result.history:
        assert len(g.population) == n
        assert all(len(i.chromosome) == 4 for i in g.population)
    assert result.history[-1].matings == ()


def test_reproducibility():
    config = Config(seed=123, n=5)
    assert run(config) == run(config)


def test_best_so_far_survives_loss_and_keeps_first_occurrence():
    result = run(Config(n=4, pm=1, pc=0, seed=0))
    seen = []
    for g in result.history:
        seen.append(g.best)
        index = max(range(len(seen)), key=lambda i: seen[i].fitness)
        assert g.best_so_far == seen[index]
        assert g.best_generation == index + 1
    assert any(g.maximum < g.best_so_far.fitness for g in result.history)
    assert result.best == result.history[-1].best_so_far


@pytest.mark.parametrize("kwargs", [
    {"n": 1}, {"n": 21}, {"n": 4.5}, {"generations": 29}, {"generations": 30.5},
    {"pc": -0.1}, {"pm": 1.1}, {"pc": float("nan")}, {"seed": "42"},
])
def test_validation(kwargs):
    with pytest.raises(ValueError):
        Config(**kwargs)


@pytest.mark.parametrize("chromosome", ["011", "01100", "1200", " 001"])
def test_invalid_chromosome(chromosome):
    with pytest.raises(ValueError):
        decode(chromosome)
