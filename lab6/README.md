# Лабораторная работа № 6. Представление задачи и поиск в пространстве состояний

## Цель работы

Формализовать задачу переправы волка, козы и капусты, реализовать пять стратегий поиска и сравнить длину решений, число обработанных состояний, время и размер структур поиска.

## Теория и модель

Пространство состояний представляется графом. Вершина описывает одну конфигурацию задачи, а ребро соответствует разрешённому действию. Стратегия контроля определяет, какую вершину из множества ожидающих раскрытия (`frontier`) обработать следующей. Раскрытие вершины даёт её соседей.

Задача задаётся шестёркой **Z = (S, S₀, Sɢ, R, C, f)**.

| Компонент | Значение |
|---|---|
| S | Множество допустимых двоичных кортежей (человек, волк, коза, капуста) |
| S₀ | Начальное состояние (0, 0, 0, 0) |
| Sɢ | Множество целей {(1, 1, 1, 1)} |
| R | Правила переправы человека с одним пассажиром или без пассажиров |
| C | Единичная стоимость каждого перехода |
| f | Оценка приоритета в A*, f(s) = g(s) + h(s), где g — стоимость найденного пути от начала |

Ноль обозначает левый берег, единица — правый. Позиция человека одновременно задаёт положение лодки, поскольку он участвует в каждом действии. Фиксированный порядок позволяет проверять правила по компонентам кортежа, а неизменяемость позволяет использовать состояние как ключ словаря.

Обозначим компоненты как Ч, В, К, П. Состояние допустимо, если Ч = К или одновременно В ≠ К и П ≠ К. При Ч ≠ К на берегу козы запрещено присутствие волка и капусты. Из 16 конфигураций допустимы `0000, 0001, 0010, 0100, 0101, 1010, 1011, 1101, 1110, 1111`. Запрещены `0011, 0110, 0111, 1000, 1001, 1100`.

| Действие | Условие перед переправой | Изменяемые компоненты |
|---|---|---|
| Один | Человек находится на берегу отправления | Ч |
| С волком | Ч = В | Ч и В |
| С козой | Ч = К | Ч и К |
| С капустой | Ч = П | Ч и П |

Изменение компонента заменяет её значение b на 1 − b. Остальные компоненты сохраняются. Оба конца перехода должны быть допустимы. После переправы человек и пассажир по-прежнему на одном берегу, поэтому каждый допустимый переход обратим и граф имеет 10 неориентированных рёбер.

## Стратегии и псевдокод

В BFS и DFS состояние отмечается при помещении во frontier. Запись о предшественнике хранит также действие. При достижении цели цепочка записей восстанавливает маршрут. При исчерпании frontier возвращается пустой путь.

### BFS

FIFO-очередь раскрывает состояния в порядке увеличения расстояния от начала. При стоимости каждого ребра 1 первый найденный путь до цели кратчайший.

```text
очередь ← [начало], пред[начало] ← пусто
пока очередь содержит состояния
    s ← извлечь из головы
    если s = цель, восстановить путь
    для каждого допустимого перехода s → t
        если t отсутствует в пред
            записать пред[t] и действие, добавить t в хвост
вернуть отсутствие решения
```

### DFS

Стек отдаёт последнее добавленное состояние. Соседи кладутся в обратном порядке перечисления, чтобы первым обработать первого соседа. Первая достигнутая цель завершает поиск.

```text
стек ← [начало], пред[начало] ← пусто
пока стек содержит состояния
    s ← снять вершину стека
    если s = цель, восстановить путь
    для каждого допустимого перехода s → t в обратном порядке
        если t отсутствует в пред
            записать пред[t] и действие, положить t в стек
вернуть отсутствие решения
```

### A*

h(s) — число пассажиров на левом берегу. Каждый из них должен хотя бы раз прибыть на правый берег, а один переход переносит максимум одного пассажира. Следовательно, h(s) не превышает истинную оставшуюся стоимость. За один переход h(s) уменьшается максимум на 1, поэтому для любого ребра s → t выполняется h(s) ≤ 1 + h(t). Вместе с h(цель) = 0 это доказывает согласованность. Возвраты и переправы человека в одиночку могут увеличить фактическую оставшуюся стоимость.

```text
g[начало] ← 0, пред[начало] ← пусто
куча ← [(h(начало), порядок добавления, 0, начало)]
пока куча содержит записи
    извлечь запись с минимальным приоритетом
    если её стоимость отличается от g[s], пропустить запись
    если s = цель, восстановить путь
    для каждого допустимого перехода s → t
        если t ещё не обнаружено или g[s] + 1 < g[t]
            g[t] ← g[s] + 1
            обновить пред[t] и действие, добавить t с приоритетом g[t] + h(t)
вернуть отсутствие решения
```

### Reverse BFS

Поиск запускается от цели. Благодаря обратимости генератор переходов одновременно перечисляет предшественников. Название действия указывает пассажира, поэтому одинаково для обоих направлений. При восстановлении цепочка уже идёт от исходного начала к исходной цели.

```text
запустить BFS от цели с условием остановки в исходном начале
при наличии пути пройти по пред от исходного начала до цели
вернуть состояния и действия в порядке прохождения цепочки
```

### Hybrid BFS

Из `0000` допустима только перевозка козы. При остальных действиях коза остаётся без человека с волком или капустой. После выполнения правила остаток маршрута ищется в ширину. Поскольку правило обязательно для любого решения, оптимальность BFS сохраняется.

```text
поместить начало в очередь и зарегистрировать его обнаружение
при раскрытии начала применить правило 0000 → 1010 (с козой)
записать первое действие, предшественника и поместить 1010 в очередь
продолжить BFS с той же очередью и словарём предшественников
```

## Эксперимент

В серии выполняется 1000 запусков каждого алгоритма. `perf_counter_ns()` измеряет поиск, включая инициализацию структур, применение правила Hybrid BFS и восстановление пути. Печать, построение графиков, сохранение файлов и расчёт статистики выполняются вне замеров.

| Метрика | Определение |
|---|---|
| Длина | Число переходов в восстановленном пути |
| Стоимость | Сумма стоимостей переходов |
| Обнаружено | Число уникальных состояний, хотя бы раз добавленных во frontier, включая корневое |
| Раскрыто | Число извлечений, при которых обработаны переходы. Целевое состояние и устаревшие записи кучи исключены |
| Максимум frontier | Максимум одновременно ожидающих записей, включая устаревшие записи, ещё находящиеся в куче |
| Память | Пиковая сумма числа записей во frontier, словаре предшественников и, для A*, словаре g_score. Запись учитывается в каждой структуре, где она хранится. Результат измеряется в записях |
| Среднее и медиана | Среднее арифметическое и медиана длительности одного запуска в микросекундах |

### Пути и результаты

| Стратегия | Последовательность состояний |
|---|---|
| BFS | 0000 → 1010 → 0010 → 1110 → 0100 → 1101 → 0101 → 1111 |
| DFS | 0000 → 1010 → 0010 → 1110 → 0100 → 1101 → 0101 → 1111 |
| A* | 0000 → 1010 → 0010 → 1110 → 0100 → 1101 → 0101 → 1111 |
| Reverse BFS | 0000 → 1010 → 0010 → 1011 → 0001 → 1101 → 0101 → 1111 |
| Hybrid BFS | 0000 → 1010 → 0010 → 1110 → 0100 → 1101 → 0101 → 1111 |

В маршруте Reverse BFS капусту перевозят перед волком. В остальных маршрутах волка перевозят перед капустой. В обоих случаях коза переправляется первой, возвращается на левый берег после доставки первого из двух других пассажиров и переправляется последней.

Фактический запуск на Windows с Python 3.13.2. Таблица и график времени построены по одной серии замеров.

| Алгоритм | Шаги | Стоимость | Обнаружено | Раскрыто | Макс. frontier | Память | Среднее, мкс | Медиана, мкс |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BFS | 7 | 7 | 10 | 9 | 2 | 11 | 40.56 | 37.00 |
| DFS | 7 | 7 | 10 | 7 | 3 | 13 | 36.36 | 30.00 |
| A* | 7 | 7 | 10 | 9 | 2 | 21 | 50.97 | 43.30 |
| Reverse BFS | 7 | 7 | 10 | 9 | 2 | 11 | 46.58 | 37.80 |
| Hybrid BFS | 7 | 7 | 10 | 9 | 2 | 11 | 43.65 | 34.50 |

### Вывод программы

![Консольный вывод, часть 1](images/console1.png)

![Консольный вывод, часть 2](images/console2.png)

### Граф пространства состояний

![Граф состояний с оптимальным путём BFS](images/state_graph.png)

### Сравнительные графики

![Обнаруженные и раскрытые состояния](images/visited_comparison.png)
![Среднее и медианное время](images/time_comparison.png)
![Пиковые размеры структур поиска](images/memory_comparison.png)

### Анализ и заключение

Все стратегии вернули пути длиной 7. В графе две ветви между `0010` и `1101`, каждая длиной 3. От начала до развилки требуется 2 перехода, от места соединения ветвей до цели ещё 2. Поэтому кратчайший маршрут содержит 7 переправ. DFS получил одну из кратчайших ветвей при заданном порядке соседей. После добавления соседей в стек он раскрыл 7 из 10 обнаруженных состояний.

BFS, Reverse BFS и Hybrid BFS обнаружили по 10 состояний, раскрыли по 9 и хранили одновременно максимум 11 записей. Правило Hybrid BFS заменило генерацию переходов для корня, которому в полном графе соответствует единственное ребро. Медиана Hybrid BFS составила 34.50 мкс при 37.00 мкс у BFS, а среднее время составило 43.65 мкс при 40.56 мкс у BFS. Устойчивое преимущество по времени из этой серии установить нельзя.

A* раскрыл столько же состояний, сколько BFS. Здесь оценка по оставшимся пассажирам слабо различает ветви и не учитывает возвраты. A* достиг пика в 21 запись из-за отдельного словаря стоимостей, а медиана 43.30 мкс стала наибольшей в серии. DFS показал наименьшую медиану, 30.00 мкс, при 13 записях в пике. Различия времени относятся к конкретному запуску и зависят от среды. На этом графе порядок обхода повлиял на число раскрытий DFS, обратный поиск выбрал другой оптимальный маршрут, а эвристика сохранила оптимальность без сокращения числа раскрытий.

## Контрольные вопросы

1. **Что такое пространство состояний и как оно формируется?** Это множество представимых конфигураций вместе с переходами между ними. Здесь перебираются все 16 кортежей, затем правила безопасности оставляют 10 вершин, а правила переправы определяют рёбра.
2. **Что представляют собой правила перехода и стратегия контроля?** Правила вычисляют допустимые соседние состояния и действия. Стратегия контроля решает, какое из обнаруженных состояний раскрывать следующим.
3. **Чем различаются прямые и поисковые методы решения задач?** Прямой метод применяет известное предметное правило или вычисляет решение по формуле. Поисковый метод рассматривает конфигурации и выбирает дальнейшие действия по стратегии. Hybrid BFS сочетает эти подходы.
4. **Каковы преимущества и недостатки BFS и DFS?** BFS полон на конечном графе и оптимален при равной стоимости рёбер, но широкие уровни увеличивают очередь. DFS быстро углубляется в ветвь и часто держит меньше состояний во frontier, но может долго исследовать тупиковую ветвь и не гарантирует кратчайший путь. В обеих реализациях словарь предшественников занимает память пропорционально числу обнаруженных состояний.
5. **Что такое эвристика и как она влияет на поиск?** Это оценка оставшейся стоимости пути. В A* она влияет на приоритет раскрытия. Согласованная оценка позволяет сохранить оптимальность, а точная оценка может уменьшить число раскрытий.
6. **Почему важно эффективное представление состояний?** Оно упрощает проверку ограничений, сравнение конфигураций и обнаружение повторов. Здесь одинаковые конфигурации всегда имеют одинаковый неизменяемый ключ.
7. **Что такое зацикливание и как его предотвратить?** При зацикливании поиск повторно проходит по одним переходам, например возвращается после переправы. BFS и DFS отсекают ранее обнаруженные состояния. A* создаёт повторную запись только при улучшении стоимости и пропускает устаревшие записи.

## Установка, запуск и тестирование

Из корня проекта с Python 3.10 или новее выполните:

```text
python -m pip install -r requirements.txt
python -X utf8 main.py
python -m pytest -q
```

Программа печатает маршруты и сводку замеров, а четыре PNG сохраняет в папку `images` рядом с `main.py`.

## Приложение. Полный исходный код

### problem.py

```python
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
```

### search.py

```python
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
```

### benchmark.py

```python
from dataclasses import dataclass
from statistics import mean, median

from search import ALGORITHMS, SearchResult

RUNS = 1000


@dataclass
class BenchmarkResult:
    search: SearchResult
    mean_ns: float
    median_ns: float


def run_benchmarks() -> list[BenchmarkResult]:
    comparisons = []
    for algorithm in ALGORITHMS:
        result = algorithm()
        durations = [result.time_ns]
        for _ in range(RUNS - 1):
            durations.append(algorithm().time_ns)
        comparisons.append(BenchmarkResult(result, mean(durations), median(durations)))
    return comparisons
```

### visualization.py

```python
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
```

### main.py

```python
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
```

### tests/test_problem.py

```python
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
```

### tests/test_search.py

```python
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
```

### requirements.txt

```text
networkx>=3.2
matplotlib>=3.8
pytest>=8
```
