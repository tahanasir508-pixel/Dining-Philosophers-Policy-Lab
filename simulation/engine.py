
import threading
import time

from simulation.workload import calculate_meal_result


class DiningSimulation:

    def __init__(self, number_of_philosophers=5, policy="ordering",
                 meals_per_philosopher=3, on_state_change=None):

        self.number = number_of_philosophers
        self.policy = policy
        self.meals_per_philosopher = meals_per_philosopher
        self.on_state_change = on_state_change

        self.forks = [
            threading.Lock()
            for _ in range(self.number)
        ]

        self.arbitrator = threading.Semaphore(self.number - 1)

        self.states = ["Thinking"] * self.number
        self.meal_counts = [0] * self.number
        self.workload_results = [0] * self.number
        self.waiting_times = [0.0] * self.number
        self.wait_counts = [0] * self.number
        self.max_waiting_times = [0.0] * self.number

        self.stop_event = threading.Event()
        self.threads = []

        self.start_time = None
        self.total_meals = 0
        self.metrics_lock = threading.Lock()

    def update_state(self, philosopher_id, state):

        with self.metrics_lock:
            self.states[philosopher_id] = state

        if self.on_state_change:
            self.on_state_change(philosopher_id, state)

    def get_fork_order(self, philosopher_id):

        left = philosopher_id
        right = (philosopher_id + 1) % self.number

        if self.policy == "ordering":
            return min(left, right), max(left, right)

        if self.policy == "odd_even":
            if philosopher_id % 2 == 0:
                return left, right
            return right, left

        return left, right

    def philosopher(self, philosopher_id):

        while (
            not self.stop_event.is_set()
            and self.meal_counts[philosopher_id] < self.meals_per_philosopher
        ):

            self.update_state(philosopher_id, "Thinking")
            time.sleep(0.5)

            if self.stop_event.is_set():
                break

            self.update_state(philosopher_id, "Hungry")
            wait_start = time.perf_counter()

            if self.policy == "arbitrator":
                self.arbitrator.acquire()
                acquired_permit = True
            else:
                acquired_permit = False

            first, second = self.get_fork_order(philosopher_id)

            try:
                self.forks[first].acquire()

                try:
                    self.forks[second].acquire()

                    try:
                        waited = time.perf_counter() - wait_start

                        with self.metrics_lock:
                            self.waiting_times[philosopher_id] += waited
                            self.wait_counts[philosopher_id] += 1
                            self.max_waiting_times[philosopher_id] = max(
                                self.max_waiting_times[philosopher_id],
                                waited
                            )

                        if self.stop_event.is_set():
                            break

                        self.update_state(philosopher_id, "Eating")

                        # Calculate the result for this meal
                        meal_index = self.meal_counts[philosopher_id]

                        meal_result = calculate_meal_result(
                            philosopher_id,
                            meal_index
                        )

                        time.sleep(1)

                        with self.metrics_lock:
                            self.meal_counts[philosopher_id] += 1
                            self.workload_results[philosopher_id] += meal_result
                            self.total_meals += 1

                    finally:
                        self.forks[second].release()

                finally:
                    self.forks[first].release()

            finally:
                if acquired_permit:
                    self.arbitrator.release()

        if self.meal_counts[philosopher_id] >= self.meals_per_philosopher:
            self.update_state(philosopher_id, "Finished")
        else:
            self.update_state(philosopher_id, "Thinking")

    def start(self):

        self.start_time = time.perf_counter()

        for i in range(self.number):
            thread = threading.Thread(
                target=self.philosopher,
                args=(i,),
                daemon=True
            )

            self.threads.append(thread)
            thread.start()

    def stop(self):

        self.stop_event.set()

        for fork in self.forks:
            fork.acquire()
            fork.release()

        for thread in self.threads:
            thread.join(timeout=2)

    def get_metrics(self):
        elapsed = 0

        if self.start_time:
            elapsed = time.perf_counter() - self.start_time

        with self.metrics_lock:
            meals = list(self.meal_counts)
            workload_results = list(self.workload_results)
            waiting = list(self.waiting_times)
            wait_counts = list(self.wait_counts)
            max_waiting = list(self.max_waiting_times)
            total_meals = self.total_meals

        sum_meals = sum(meals)
        sum_squares = sum(count ** 2 for count in meals)

        if sum_squares > 0:
            fairness = (sum_meals ** 2) / (
                self.number * sum_squares
            )
        else:
            fairness = 0.0

        total_waits = sum(wait_counts)
        total_waiting_time = sum(waiting)

        average_waiting = (
            total_waiting_time / total_waits
            if total_waits > 0 else 0.0
        )

        maximum_waiting = max(max_waiting, default=0.0)

        throughput = (
            total_meals / elapsed
            if elapsed > 0 else 0
        )

        return {
            "total_meals": total_meals,
            "throughput": throughput,
            "waiting_times": waiting,
            "meal_counts": meals,
            "workload_results": workload_results,
            "elapsed": elapsed,
            "fairness_index": fairness,
            "average_waiting_time": average_waiting,
            "max_waiting_time": maximum_waiting
        }
