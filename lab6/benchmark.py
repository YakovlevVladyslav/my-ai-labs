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
