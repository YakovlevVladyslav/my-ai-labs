from problem import ALL_STATES, VALID_STATES, get_successors, is_goal, is_valid, transition_cost
from visualization import build_graph


def test_states_and_goal():
    assert len(set(ALL_STATES)) == 16
    assert len(set(VALID_STATES)) == 10
    assert not is_valid((2, 2, 2, 2))
    assert [state for state in ALL_STATES if is_goal(state)] == [(1, 1, 1, 1)]


def test_transitions():
    labels = {(): "Один", (1,): "С волком", (2,): "С козой", (3,): "С капустой"}
    for state in ALL_STATES:
        expected = set()
        if is_valid(state):
            for child in VALID_STATES:
                passengers = tuple(i for i in range(1, 4) if state[i] != child[i])
                if (
                    child[0] != state[0]
                    and passengers in labels
                    and all(state[i] == state[0] for i in passengers)
                ):
                    expected.add((child, labels[passengers]))
        successors = get_successors(state)
        assert len(successors) == len(expected)
        assert set(successors) == expected
        for child, action in successors:
            assert (state, action) in get_successors(child)
    assert transition_cost() == 1


def test_graph():
    graph = build_graph()
    assert not graph.is_directed()
    assert set(graph) == set(VALID_STATES)
    assert graph.number_of_edges() == 10
