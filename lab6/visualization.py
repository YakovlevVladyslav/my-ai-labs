from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

from benchmark import BenchmarkResult
from problem import GOAL, START, VALID_STATES, State, get_successors


def binary(state: State) -> str:
    return "".join(map(str, state))


def build_graph() -> nx.Graph:
    graph = nx.Graph()
    graph.add_nodes_from(VALID_STATES)
    for state in VALID_STATES:
        for child, action in get_successors(state):
            graph.add_edge(state, child, action=action)
    return graph


def draw_state_graph(path: Path, solution: list[State]) -> None:
    graph = build_graph()
    layout = {
        "0000": (0, 0), "1010": (1.4, 0), "0010": (2.8, 0),
        "1110": (4.2, 1), "0100": (5.8, 1),
        "1011": (4.2, -1), "0001": (5.8, -1),
        "1101": (7.2, 0), "0101": (8.6, 0), "1111": (10, 0),
    }
    positions = {state: layout[binary(state)] for state in graph}
    colors = [
        "#a3e0bb" if state == START else "#ffcf81" if state == GOAL else "#e4edf8"
        for state in graph
    ]
    fig, ax = plt.subplots(figsize=(13, 4.2), layout="constrained")
    nx.draw_networkx(
        graph, positions, ax=ax, node_color=colors, edge_color="#a2adba",
        labels={state: binary(state) for state in graph}, node_size=1450,
    )
    nx.draw_networkx_edges(
        graph, positions, ax=ax, edgelist=list(zip(solution, solution[1:])),
        edge_color="#2663a8", width=3,
    )
    nx.draw_networkx_edge_labels(
        graph, positions, ax=ax, edge_labels=nx.get_edge_attributes(graph, "action"),
        rotate=False, font_size=9,
    )
    ax.set_title("Граф допустимых состояний")
    ax.set_xlabel("Зелёный — начало   ·   Оранжевый — цель   ·   Синие рёбра — путь BFS")
    ax.margins(x=0.09, y=0.45)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def draw_comparison(
    path: Path, names: list[str], title: str, unit: str,
    series: list[tuple[str, list[float]]],
) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 4.5), layout="constrained")
    width = 0.72 / len(series)
    for index, (label, values) in enumerate(series):
        offset = width * (index - (len(series) - 1) / 2)
        bars = ax.bar(
            [i + offset for i in range(len(names))], values, width,
            label=label, color=("#2663a8", "#ce703a")[index],
        )
        ax.bar_label(bars, fmt="%g" if unit != "мкс" else "%.2f", padding=3, fontsize=9)
    ax.set_xticks(range(len(names)), names)
    ax.set_title(title, pad=12)
    ax.set_ylabel(unit)
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.22)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.2)
    ax.legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def save_visualizations(directory: Path, comparisons: list[BenchmarkResult]) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    paths = [
        directory / name for name in (
            "state_graph.png", "visited_comparison.png", "time_comparison.png",
            "memory_comparison.png",
        )
    ]
    results = [item.search for item in comparisons]
    names = [result.algorithm for result in results]
    draw_state_graph(paths[0], results[0].states)
    draw_comparison(paths[1], names, "Обнаружение и раскрытие состояний", "состояния", [
        ("Обнаружено", [result.discovered for result in results]),
        ("Раскрыто", [result.expanded for result in results]),
    ])
    draw_comparison(paths[2], names, "Время поиска", "мкс", [
        ("Среднее", [item.mean_ns / 1000 for item in comparisons]),
        ("Медиана", [item.median_ns / 1000 for item in comparisons]),
    ])
    draw_comparison(paths[3], names, "Пиковый размер структур поиска", "записи", [
        ("Все структуры", [result.max_memory for result in results]),
        ("Frontier", [result.max_frontier for result in results]),
    ])
    return paths
