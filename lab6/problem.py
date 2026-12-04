from itertools import product

State = tuple[int, int, int, int]
START: State = (0, 0, 0, 0)
GOAL: State = (1, 1, 1, 1)
ACTIONS = ("Один", "С волком", "С козой", "С капустой")


def is_valid(state: State) -> bool:
    if len(state) != 4 or any(side not in (0, 1) for side in state):
        return False
    human, wolf, goat, cabbage = state
    return human == goat or (wolf != goat and cabbage != goat)


def is_goal(state: State) -> bool:
    return state == GOAL


def get_successors(state: State) -> list[tuple[State, str]]:
    if not is_valid(state):
        return []
    successors = []
    for passenger, action in enumerate(ACTIONS):
        if state[passenger] != state[0]:
            continue
        human, wolf, goat, cabbage = state
        successor = (
            1 - human,
            1 - wolf if passenger == 1 else wolf,
            1 - goat if passenger == 2 else goat,
            1 - cabbage if passenger == 3 else cabbage,
        )
        if is_valid(successor):
            successors.append((successor, action))
    return successors


def transition_cost() -> int:
    return 1


def heuristic(state: State) -> int:
    return state[1:].count(0)


ALL_STATES: tuple[State, ...] = tuple(product((0, 1), repeat=4))
VALID_STATES = tuple(state for state in ALL_STATES if is_valid(state))
