from pathlib import Path

from benchmark import RUNS, run_benchmarks
from problem import GOAL, START
from visualization import binary, save_visualizations


def main() -> None:
    comparisons = run_benchmarks()
    print(f"Начало {binary(START)}, цель {binary(GOAL)}")
    for item in comparisons:
        result = item.search
        print(f"\n{result.algorithm}")
        if not result.found:
            print("Путь отсутствует")
            continue
        print(binary(result.states[0]))
        for state, action in zip(result.states[1:], result.actions):
            print(f"  → {binary(state)}  {action}")

    print(f"\nСравнение алгоритмов, {RUNS} запусков каждого")
    print(
        f"{'Алгоритм':<12} {'Шаги':>4} {'Цена':>4} {'Обнар.':>7} {'Раскр.':>7} "
        f"{'Frontier':>8} {'Память':>7} {'Сред., мкс':>11} {'Мед., мкс':>10}"
    )
    for item in comparisons:
        result = item.search
        print(
            f"{result.algorithm:<12} {result.transitions:>4} {result.cost:>4} "
            f"{result.discovered:>7} {result.expanded:>7} "
            f"{result.max_frontier:>8} {result.max_memory:>7} "
            f"{item.mean_ns / 1000:>11.2f} {item.median_ns / 1000:>10.2f}"
        )

    for path in save_visualizations(Path(__file__).resolve().parent / "images", comparisons):
        print(path)


if __name__ == "__main__":
    main()
