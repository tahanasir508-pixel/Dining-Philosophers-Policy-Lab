import time

from simulation.engine import DiningSimulation
from simulation.workload import calculate_meal_result


NUMBER_OF_PHILOSOPHERS = 5
MEALS_PER_PHILOSOPHER = 2

POLICIES = [
    "ordering",
    "arbitrator",
    "odd_even"
]


def run_serial_baseline():
    """
    Execute the same philosopher workload sequentially.
    """

    meal_counts = [0] * NUMBER_OF_PHILOSOPHERS
    workload_results = [0] * NUMBER_OF_PHILOSOPHERS

    for philosopher_id in range(NUMBER_OF_PHILOSOPHERS):

        for meal_index in range(MEALS_PER_PHILOSOPHER):

            result = calculate_meal_result(
                philosopher_id,
                meal_index
            )

            workload_results[philosopher_id] += result
            meal_counts[philosopher_id] += 1

    return {
        "meal_counts": meal_counts,
        "total_meals": sum(meal_counts),
        "workload_results": workload_results
    }


def run_parallel_version(policy):
    """
    Execute the same workload using the parallel simulation.
    """

    simulation = DiningSimulation(
        number_of_philosophers=NUMBER_OF_PHILOSOPHERS,
        policy=policy,
        meals_per_philosopher=MEALS_PER_PHILOSOPHER
    )

    simulation.start()

    timeout = 60
    start = time.monotonic()

    try:
        while True:

            if all(
                count == MEALS_PER_PHILOSOPHER
                for count in simulation.meal_counts
            ):
                break

            if time.monotonic() - start > timeout:
                raise TimeoutError(
                    f"{policy} simulation did not finish."
                )

            time.sleep(0.05)

        return simulation.get_metrics()

    finally:
        simulation.stop()


def main():

    print("=" * 55)
    print("SERIAL VS PARALLEL CORRECTNESS TEST")
    print("=" * 55)

    serial_result = run_serial_baseline()

    print("\nSERIAL BASELINE")
    print(serial_result)

    for policy in POLICIES:

        print(f"\nTesting policy: {policy}")

        parallel_result = run_parallel_version(policy)

        parallel_data = {
            "meal_counts": parallel_result["meal_counts"],
            "total_meals": parallel_result["total_meals"],
            "workload_results": parallel_result["workload_results"]
        }

        print("Parallel result:")
        print(parallel_data)

        if parallel_data == serial_result:
            print(f"PASS: {policy} matches the serial baseline.")
        else:
            print(f"FAIL: {policy} does not match the serial baseline.")
            raise AssertionError(
                f"Correctness test failed for {policy}"
            )

    print("\n" + "=" * 55)
    print("ALL CORRECTNESS TESTS PASSED")
    print("=" * 55)


if __name__ == "__main__":
    main()