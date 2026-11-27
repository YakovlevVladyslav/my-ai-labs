import pandas as pd
import streamlit as st

from experiments import SERIES_SIZE, run_experiments
from genetic_algorithm import run
from models import Config, Generation, LENGTH, Result
from visualization import plot_experiments, plot_history, plot_objective


def population_table(history: tuple[Generation, ...]) -> pd.DataFrame:
    return pd.DataFrame(
        [(g.number, i.number, i.chromosome, i.decimal, i.x, i.fitness)
         for g in history for i in g.population],
        columns=["Поколение", "Особь", "Хромосома", "Десятичное значение", "x", "Fitness"],
    )


def statistics_table(result: Result) -> pd.DataFrame:
    return pd.DataFrame(
        [(g.number, g.minimum, g.average, g.maximum, g.best_so_far.fitness)
         for g in result.history],
        columns=["Поколение", "Min fitness", "Avg fitness", "Max fitness", "Best-so-far fitness"],
    )


def generation_log(g: Generation) -> str:
    lines = [f"Поколение {g.number}", "Популяция"]
    for i in g.population:
        lines.append(f"№{i.number} | {i.chromosome} | b={i.decimal} | x={i.x:.8f} | fitness={i.fitness:.8f}")
    lines.append(f"Статистика | min={g.minimum:.8f} | avg={g.average:.8f} | max={g.maximum:.8f}")
    lines.append(f"Лучшая особь поколения: №{g.best.number} ({g.best.chromosome})")
    lines.append(
        f"Лучшее за историю: {g.best_so_far.chromosome} | "
        f"fitness={g.best_so_far.fitness:.8f} | впервые в поколении {g.best_generation}"
    )

    for pair, mating in enumerate(g.matings, 1):
        lines.extend(("", f"Пара {pair} → поколение {g.number + 1}"))
        for parent, tournament in enumerate(mating.tournaments, 1):
            candidates = ", ".join(
                f"№{i.number} ({i.chromosome}, {i.fitness:.8f})" for i in tournament.candidates
            )
            lines.append(f"Турнир {parent}: {candidates} → родитель №{tournament.winner.number}")
        crossover = "нет" if mating.cut is None else f"да, точка разреза {mating.cut}"
        lines.append(f"Кроссовер: {crossover}")
        for child in mating.children:
            status = "" if child.retained else " (лишний потомок, исключён из популяции)"
            lines.append(f"Потомок №{child.number}: {child.before} → {child.after}{status}")
            if not child.changes:
                lines.append("  Мутаций нет")
            for change in child.changes:
                lines.append(f"  Бит {change.position}: {change.old} → {change.new}")
    return "\n".join(lines)


def download_csv(label: str, table: pd.DataFrame, name: str, key: str) -> None:
    st.download_button(label, table.to_csv(index=False).encode("utf-8-sig"), name, "text/csv", key=key)


def show_result(result: Result, key: str) -> None:
    best = result.best
    config = result.config
    st.caption(
        f"N = {config.n} · L = {LENGTH} · Pc = {config.pc} · Pm = {config.pm} · "
        f"G = {config.generations} · Seed = {config.seed}"
    )
    columns = st.columns(4)
    values = (
        ("Хромосома", best.chromosome),
        ("Десятичное значение", best.decimal),
        ("Найденное x", f"{best.x:.6f}"),
        ("Лучший fitness", f"{best.fitness:.6f}"),
    )
    for column, (label, value) in zip(columns, values):
        column.metric(label, value)
    st.write(
        f"Первое появление лучшего решения — поколение **{result.best_generation}**. "
        f"Абсолютная ошибка по fitness — **{result.error:.6f}**."
    )
    if result.optimum_generation is None:
        st.info("Глобальный максимум не достигнут.")
    else:
        st.success(f"Глобальный максимум достигнут в поколении {result.optimum_generation}.")

    plots, tables, details = st.tabs(["Графики", "Таблицы", "Поколение и логи"])
    with plots:
        graph = st.selectbox(
            "График",
            ["Целевая функция", "Максимум поколения", "Минимум, среднее и максимум", "Исторический максимум"],
            key=f"{key}_plot",
        )
        fields = {
            "Максимум поколения": ("maximum",),
            "Минимум, среднее и максимум": ("minimum", "average", "maximum"),
            "Исторический максимум": ("best_so_far",),
        }
        figure = plot_objective(result) if graph == "Целевая функция" else plot_history(result, *fields[graph])
        st.pyplot(figure)

    with tables:
        statistics = statistics_table(result)
        population = population_table(result.history)
        st.subheader("Статистика поколений")
        st.dataframe(statistics, hide_index=True)
        download_csv("Скачать статистику (CSV)", statistics, "statistics.csv", f"{key}_stats")
        st.subheader("Эволюция популяции")
        st.dataframe(population, hide_index=True)
        download_csv("Скачать эволюцию популяции (CSV)", population, "population.csv", f"{key}_population")

    with details:
        number = st.selectbox("Поколение", range(1, config.generations + 1), key=f"{key}_generation")
        generation = result.history[number - 1]
        st.dataframe(population_table((generation,)), hide_index=True)
        st.code(generation_log(generation), language=None)
        full_log = "\n\n".join(generation_log(g) for g in result.history)
        st.download_button("Скачать все логи (TXT)", full_log, "generations.txt", "text/plain", key=f"{key}_log")


def show_experiments() -> None:
    experiments = st.session_state.get("experiments")
    if experiments is None:
        st.info("Нажмите «Запустить эксперименты» для сравнения четырёх конфигураций.")
        return

    seed = experiments[0].result.config.seed
    st.caption(f"Seed отдельных запусков — {seed}. Серии используют seed от {seed} до {seed + SERIES_SIZE - 1}.")
    comparisons = []
    summaries = []
    for experiment in experiments:
        r = experiment.result
        c = r.config
        s = experiment.series
        comparisons.append((experiment.name, c.n, LENGTH, c.pc, c.pm, c.generations,
                            r.best.chromosome, r.best.x, r.best.fitness,
                            r.optimum_generation, r.evaluations, r.error))
        summaries.append((experiment.name, s.success_percent, s.average_best, s.std_best,
                          s.average_optimum_generation))

    comparison = pd.DataFrame(comparisons, columns=[
        "Эксперимент", "N", "L", "Pc", "Pm", "G", "Хромосома", "x", "Лучший fitness",
        "Поколение достижения максимума", "Вычисления fitness", "Абсолютная ошибка",
    ])
    generation_column = "Поколение достижения максимума"
    comparison[generation_column] = comparison[generation_column].astype("Int64")
    summary = pd.DataFrame(summaries, columns=[
        "Эксперимент", "Успех, %", "Средний лучший fitness", "Стандартное отклонение",
        "Среднее поколение достижения (успешные запуски)",
    ])
    st.subheader("Отдельные запуски")
    st.dataframe(comparison, hide_index=True)
    download_csv("Скачать сравнение (CSV)", comparison, "experiments.csv", "comparison")
    st.pyplot(plot_experiments(experiments))
    st.subheader(f"Серии по {SERIES_SIZE} запусков")
    st.dataframe(summary, hide_index=True)
    download_csv("Скачать статистику серий (CSV)", summary, "series.csv", "series")
    index = st.selectbox("Подробности эксперимента", range(len(experiments)),
                         format_func=lambda index: experiments[index].name, key="selected_experiment")
    show_result(experiments[index].result, f"experiment_{index}")


def main() -> None:
    st.set_page_config(page_title="Генетический алгоритм · Лабораторная №5", layout="wide")
    st.title("Поиск максимума генетическим алгоритмом")
    st.markdown(r"Лабораторная №5 · Вариант 13 · $f(x)=0.5\cos(6\pi x)+x^3$, $x\in[0,1]$")
    defaults = Config()

    with st.sidebar:
        st.header("Параметры")
        n = st.number_input("Размер популяции N", 2, 20, defaults.n)
        pc = st.number_input("Вероятность кроссовера Pc", 0.0, 1.0, defaults.pc, step=0.01, format="%.4f")
        pm = st.number_input("Вероятность мутации Pm", 0.0, 1.0, defaults.pm, step=0.01, format="%.4f")
        g = st.number_input("Количество поколений G", min_value=30, value=defaults.generations)
        seed_text = st.text_input("Seed генератора", str(defaults.seed))
        st.caption("Длина хромосомы — 4 бита. Эксперименты используют фиксированные конфигурации и указанный seed.")
        start = st.button("Запустить алгоритм", type="primary")
        experiment_start = st.button("Запустить эксперименты")
        if start or experiment_start:
            try:
                seed = int(seed_text)
            except ValueError:
                st.error("Seed должен быть целым числом.")
            else:
                if start:
                    st.session_state.result = run(Config(n, pc, pm, g, seed))
                if experiment_start:
                    with st.spinner("Выполняются серии экспериментов…"):
                        st.session_state.experiments = run_experiments(seed)
    individual, experiments = st.tabs(["Запуск алгоритма", "Эксперименты"])
    with individual:
        result = st.session_state.get("result")
        if result is None:
            st.info("Задайте параметры и нажмите «Запустить алгоритм».")
        else:
            show_result(result, "single")
    with experiments:
        show_experiments()


if __name__ == "__main__":
    main()
