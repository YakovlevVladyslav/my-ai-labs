from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from time import perf_counter_ns
from typing import Callable

from problem import ACTIONS, GOAL, START, State, get_successors, heuristic, is_valid, transition_cost


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    states: list[State]
    actions: list[str]
    transitions: int
    cost: int
    discovered: int
    expanded: int
    max_frontier: int
    max_memory: int
    time_ns: int


Parents = dict[State, tuple[State, str] | None]


def make_result(
    algorithm: str,
    started: int,
    end: State | None,
    parents: Parents,
    expanded: int,
    max_frontier: int,
    max_memory: int,
    reverse: bool = False,
) -> SearchResult:
    states = []
    actions = []
    current = end
    while current is not None:
        states.append(current)
        link = parents[current]
        if link is None:
            break
        current, action = link
        actions.append(action)
    if not reverse:
        states.reverse()
        actions.reverse()
    transitions = len(actions)
    return SearchResult(
        algorithm, end is not None, states, actions, transitions,
        transitions * transition_cost(), len(parents), expanded,
        max_frontier, max_memory, perf_counter_ns() - started,
    )


def uninformed_search(
    algorithm: str,
    start: State,
    goal: State,
    *,
    depth_first: bool = False,
    reverse: bool = False,
    use_rule: bool = False,
) -> SearchResult:
    started = perf_counter_ns()
    if reverse:
        start, goal = goal, start
    if not is_valid(start) or not is_valid(goal):
        return make_result(algorithm, started, None, {}, 0, 0, 0)

    parents: Parents = {start: None}
    frontier = deque([start])
    pop = frontier.pop if depth_first else frontier.popleft
    max_frontier = 1
    max_memory = 2
    expanded = 0
    while frontier:
        state = pop()
        if state == goal:
            return make_result(
                algorithm, started, state, parents, expanded, max_frontier, max_memory, reverse,
            )
        expanded += 1
        if use_rule and state == START:
            successors = [((1, 0, 1, 0), ACTIONS[2])]
        else:
            successors = get_successors(state)
        if depth_first:
            successors.reverse()
        for child, action in successors:
            if child not in parents:
                # The action names identify passengers and apply in both directions.
                parents[child] = (state, action)
                frontier.append(child)
        max_frontier = max(max_frontier, len(frontier))
        max_memory = max(max_memory, len(frontier) + len(parents))
    return make_result(algorithm, started, None, parents, expanded, max_frontier, max_memory)


def bfs(start: State = START, goal: State = GOAL) -> SearchResult:
    return uninformed_search("BFS", start, goal)


def dfs(start: State = START, goal: State = GOAL) -> SearchResult:
    return uninformed_search("DFS", start, goal, depth_first=True)


def reverse_bfs(start: State = START, goal: State = GOAL) -> SearchResult:
    return uninformed_search("Reverse BFS", start, goal, reverse=True)


def hybrid_bfs(start: State = START, goal: State = GOAL) -> SearchResult:
    return uninformed_search("Hybrid BFS", start, goal, use_rule=True)


def a_star(start: State = START, goal: State = GOAL) -> SearchResult:
    started = perf_counter_ns()
    if not is_valid(start) or not is_valid(goal):
        return make_result("A*", started, None, {}, 0, 0, 0)

    # The assignment's heuristic estimates the distance to the canonical goal.
    estimate = heuristic if goal == GOAL else lambda state: 0
    order = count()
    parents: Parents = {start: None}
    g_score = {start: 0}
    frontier = [(estimate(start), next(order), 0, start)]
    max_frontier = 1
    max_memory = 3
    expanded = 0
    while frontier:
        _, _, cost, state = heappop(frontier)
        if cost != g_score[state]:
            continue
        if state == goal:
            return make_result("A*", started, state, parents, expanded, max_frontier, max_memory)
        expanded += 1
        for child, action in get_successors(state):
            candidate = cost + transition_cost()
            if child not in g_score or candidate < g_score[child]:
                g_score[child] = candidate
                parents[child] = (state, action)
                heappush(frontier, (candidate + estimate(child), next(order), candidate, child))
        max_frontier = max(max_frontier, len(frontier))
        max_memory = max(max_memory, len(frontier) + len(parents) + len(g_score))
    return make_result("A*", started, None, parents, expanded, max_frontier, max_memory)


ALGORITHMS: tuple[Callable[[], SearchResult], ...] = (bfs, dfs, a_star, reverse_bfs, hybrid_bfs)
