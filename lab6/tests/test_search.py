import pytest

from problem import GOAL, START, VALID_STATES, get_successors, heuristic, is_valid, transition_cost
from search import ALGORITHMS, bfs, dfs


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_solution(algorithm):
    result = algorithm()
    assert result.found
    assert result.states[0] == START
    assert result.states[-1] == GOAL
    assert all(map(is_valid, result.states))
    assert len(set(result.states)) == len(result.states)
    assert result.transitions == len(result.actions) == len(result.states) - 1
    assert result.cost == result.transitions * transition_cost()
    for state, child, action in zip(result.states, result.states[1:], result.actions):
        assert (child, action) in get_successors(state)
    if algorithm is not dfs:
        assert result.transitions == 7


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_missing_and_zero_length_paths(algorithm):
    result = algorithm(START, (1, 0, 0, 0))
    assert not result.found
    assert result.states == result.actions == []
    assert result.cost == result.transitions == 0

    result = algorithm(GOAL, GOAL)
    assert result.found
    assert result.states == [GOAL]
    assert result.expanded == result.transitions == 0
    assert result.discovered == result.max_frontier == 1


def test_heuristic_admissibility_and_consistency():
    assert heuristic(GOAL) == 0
    for state in VALID_STATES:
        shortest = bfs(state, GOAL)
        assert shortest.found
        assert 0 <= heuristic(state) <= shortest.cost
        for child, _ in get_successors(state):
            assert heuristic(state) <= transition_cost() + heuristic(child)
