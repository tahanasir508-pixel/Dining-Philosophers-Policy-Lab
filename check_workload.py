
import time
from simulation.workload import calculate_meal_result

start = time.perf_counter()

results = []

for philosopher_id in range(8):
    for meal_index in range(13):
        results.append(
            calculate_meal_result(philosopher_id, meal_index)
        )

elapsed = time.perf_counter() - start

print("Calculations completed:", len(results))
print("Time taken:", round(elapsed, 4), "seconds")
print("Sample results:", results[:5])
