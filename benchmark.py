
import csv
import random
import statistics
import threading
import time
import os
import platform
from pathlib import Path

import matplotlib.pyplot as plt


# ============================================================
# CONFIGURATION
# ============================================================

POLICIES = ["ordering", "arbitrator", "odd_even"]
PHILOSOPHER_COUNTS = [1, 2, 4, 8, 16]

TOTAL_MEALS = 100
MEAL_DURATION = 0.005

WARMUP_TRIALS = 2
MEASURED_TRIALS = 7

RESULTS_DIR = Path("results")
CPU_CORES = os.cpu_count() or 1


# ============================================================
# ONE BENCHMARK RUN
# ============================================================

def run_benchmark(n, policy):

    if n < 1:
        raise ValueError("Philosopher count must be positive.")

    fork_count = max(2, n)

    forks = [threading.Lock() for _ in range(fork_count)]
    arbitrator = threading.Semaphore(max(1, n - 1))

    base = TOTAL_MEALS // n
    remainder = TOTAL_MEALS % n

    quotas = [
        base + (1 if i < remainder else 0)
        for i in range(n)
    ]

    meal_counts = [0] * n
    waiting_times = [0.0] * n
    max_waiting_times = [0.0] * n

    metrics_lock = threading.Lock()
    start_barrier = threading.Barrier(n + 1)

    def get_fork_order(pid):

        left = pid
        right = (pid + 1) % fork_count

        if policy == "ordering":
            return min(left, right), max(left, right)

        if policy == "odd_even":
            if pid % 2 == 0:
                return left, right
            return right, left

        return left, right

    def worker(pid):

        first, second = get_fork_order(pid)

        start_barrier.wait()

        for _ in range(quotas[pid]):

            wait_start = time.perf_counter()
            acquired_permit = False

            try:

                if policy == "arbitrator":
                    arbitrator.acquire()
                    acquired_permit = True

                forks[first].acquire()

                try:
                    forks[second].acquire()

                    try:

                        waited = time.perf_counter() - wait_start

                        # Controlled simulated eating time.
                        # Forks remain locked during this period.
                        time.sleep(MEAL_DURATION)

                        with metrics_lock:
                            meal_counts[pid] += 1
                            waiting_times[pid] += waited

                            max_waiting_times[pid] = max(
                                max_waiting_times[pid],
                                waited
                            )

                    finally:
                        forks[second].release()

                finally:
                    forks[first].release()

            finally:
                if acquired_permit:
                    arbitrator.release()

    threads = []

    for pid in range(n):

        thread = threading.Thread(
            target=worker,
            args=(pid,),
            daemon=True
        )

        threads.append(thread)
        thread.start()

    start_time = time.perf_counter()

    start_barrier.wait()

    deadline = time.perf_counter() + 30

    for thread in threads:

        remaining = deadline - time.perf_counter()

        if remaining <= 0:
            break

        thread.join(timeout=remaining)

    elapsed = time.perf_counter() - start_time

    if any(thread.is_alive() for thread in threads):
        raise RuntimeError(
            f"Possible deadlock or timeout: {policy}, p={n}"
        )

    total_meals = sum(meal_counts)

    if total_meals != TOTAL_MEALS:
        raise RuntimeError(
            f"Expected {TOTAL_MEALS} meals, got {total_meals}"
        )

    average_wait = sum(waiting_times) / TOTAL_MEALS
    maximum_wait = max(max_waiting_times, default=0)

    throughput = total_meals / elapsed

    sum_meals = sum(meal_counts)
    sum_squares = sum(x * x for x in meal_counts)

    fairness = (
        sum_meals ** 2 / (n * sum_squares)
        if sum_squares else 0
    )

    return {
        "policy": policy,
        "philosophers": n,
        "total_meals": total_meals,
        "elapsed": elapsed,
        "throughput": throughput,
        "average_wait": average_wait,
        "maximum_wait": maximum_wait,
        "fairness": fairness
    }


# ============================================================
# STATISTICS
# ============================================================

def summarize(trials):

    times = [x["elapsed"] for x in trials]
    throughputs = [x["throughput"] for x in trials]
    waits = [x["average_wait"] for x in trials]
    max_waits = [x["maximum_wait"] for x in trials]
    fairness = [x["fairness"] for x in trials]

    return {
        "mean_time": statistics.mean(times),
        "median_time": statistics.median(times),
        "std_time": statistics.stdev(times),
        "mean_throughput": statistics.mean(throughputs),
        "mean_wait": statistics.mean(waits),
        "mean_max_wait": statistics.mean(max_waits),
        "mean_fairness": statistics.mean(fairness)
    }


# ============================================================
# SPEEDUP AND EFFICIENCY
# ============================================================

def calculate_scalability(summaries):

    results = []

    for policy in POLICIES:

        rows = [
            row for row in summaries
            if row["policy"] == policy
        ]

        baseline = next(
            row for row in rows
            if row["philosophers"] == 1
        )

        for row in rows:

            p = row["philosophers"]

            speedup = (
                baseline["mean_time"] / row["mean_time"]
            )

            efficiency = speedup / p * 100

            result = dict(row)

            result["speedup"] = speedup
            result["efficiency_percent"] = efficiency

            results.append(result)

    return results


# ============================================================
# SAVE CSV FILES
# ============================================================

def save_csv(filename, rows):

    RESULTS_DIR.mkdir(exist_ok=True)

    path = RESULTS_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved: {path}")


# ============================================================
# GRAPHS
# ============================================================

def generate_graphs(results):

    graphs = [
        ("mean_time", "Execution Time", "Seconds",
         "execution_time.png"),

        ("mean_throughput", "Throughput", "Meals per second",
         "throughput.png"),

        ("mean_wait", "Average Waiting Time", "Seconds",
         "average_waiting_time.png"),

        ("mean_max_wait", "Maximum Waiting Time", "Seconds",
         "maximum_waiting_time.png"),

        ("mean_fairness", "Fairness Index", "Jain's fairness index",
         "fairness.png"),

        ("speedup", "Simulation Speedup", "Speedup",
         "speedup.png"),

        ("efficiency_percent", "Simulation Efficiency", "Percent",
         "efficiency.png")
    ]

    for key, title, ylabel, filename in graphs:

        plt.figure(figsize=(9, 5))

        for policy in POLICIES:

            rows = sorted(
                [
                    row for row in results
                    if row["policy"] == policy
                ],
                key=lambda row: row["philosophers"]
            )

            x = [row["philosophers"] for row in rows]
            y = [row[key] for row in rows]

            plt.plot(x, y, marker="o", label=policy)

        plt.title(title)
        plt.xlabel("Number of philosopher threads")
        plt.ylabel(ylabel)
        plt.xticks(PHILOSOPHER_COUNTS)
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()

        plt.savefig(RESULTS_DIR / filename, dpi=300)
        plt.close()

    # Execution time variability
    plt.figure(figsize=(9, 5))

    for policy in POLICIES:

        rows = sorted(
            [r for r in results if r["policy"] == policy],
            key=lambda r: r["philosophers"]
        )

        plt.errorbar(
            [r["philosophers"] for r in rows],
            [r["mean_time"] for r in rows],
            yerr=[r["std_time"] for r in rows],
            marker="o",
            capsize=4,
            label=policy
        )

    plt.title("Execution Time and Trial Variability")
    plt.xlabel("Number of philosopher threads")
    plt.ylabel("Seconds")
    plt.xticks(PHILOSOPHER_COUNTS)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / "execution_time_variability.png",
        dpi=300
    )
    plt.close()

    print("All graphs generated.")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 65)
    print("DINING PHILOSOPHERS SYNCHRONIZATION POLICY BENCHMARK")
    print("=" * 65)

    print("Operating system:", platform.platform())
    print("Python version:", platform.python_version())
    print("Logical CPU cores:", CPU_CORES)
    print("Total meals:", TOTAL_MEALS)
    print("Meal duration:", MEAL_DURATION)
    print("Warm-up trials:", WARMUP_TRIALS)
    print("Measured trials:", MEASURED_TRIALS)

    configurations = [
        (policy, p)
        for policy in POLICIES
        for p in PHILOSOPHER_COUNTS
    ]

    random.Random(42).shuffle(configurations)

    raw_results = []
    summaries = []

    for policy, p in configurations:

        print("\n" + "-" * 60)
        print(f"Policy: {policy.upper()} | Philosophers: {p}")

        for i in range(WARMUP_TRIALS):

            run_benchmark(p, policy)

            print(f"Warm-up {i + 1} completed")

        trials = []

        for trial_number in range(1, MEASURED_TRIALS + 1):

            result = run_benchmark(p, policy)
            trials.append(result)

            raw_results.append({
                "policy": policy,
                "philosophers": p,
                "trial": trial_number,
                "elapsed": result["elapsed"],
                "throughput": result["throughput"],
                "average_wait": result["average_wait"],
                "maximum_wait": result["maximum_wait"],
                "fairness": result["fairness"],
                "total_meals": result["total_meals"]
            })

            print(
                f"Trial {trial_number}: "
                f"Time={result['elapsed']:.4f}s | "
                f"Throughput={result['throughput']:.2f} | "
                f"Wait={result['average_wait']:.5f}s"
            )

        stats = summarize(trials)

        summaries.append({
            "policy": policy,
            "philosophers": p,
            "total_meals": TOTAL_MEALS,
            **stats
        })

        print(
            f"Mean time: {stats['mean_time']:.4f}s | "
            f"Mean throughput: {stats['mean_throughput']:.2f}"
        )

    results = calculate_scalability(summaries)

    RESULTS_DIR.mkdir(exist_ok=True)

    save_csv("benchmark_results.csv", raw_results)
    save_csv("scalability_summary.csv", results)

    generate_graphs(results)

    print("\n" + "=" * 100)
    print("FINAL POLICY COMPARISON")
    print("=" * 100)

    print(
        f"{'Policy':<13}{'p':<6}{'Time':<12}"
        f"{'Throughput':<15}{'Avg Wait':<13}"
        f"{'Fairness':<12}{'Speedup':<10}"
    )

    for row in sorted(
        results,
        key=lambda x: (
            POLICIES.index(x["policy"]),
            x["philosophers"]
        )
    ):

        print(
            f"{row['policy']:<13}"
            f"{row['philosophers']:<6}"
            f"{row['mean_time']:<12.4f}"
            f"{row['mean_throughput']:<15.2f}"
            f"{row['mean_wait']:<13.5f}"
            f"{row['mean_fairness']:<12.4f}"
            f"{row['speedup']:<10.2f}"
        )

    print("\nBENCHMARK COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
