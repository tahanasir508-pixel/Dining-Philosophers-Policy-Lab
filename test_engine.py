
import time
from simulation.engine import DiningSimulation

simulation = DiningSimulation(
    number_of_philosophers=5,
    policy="ordering",
    meals_per_philosopher=2
)

simulation.start()

while any(
    count < 2
    for count in simulation.meal_counts
):
    time.sleep(0.2)

simulation.stop()

print("\nSimulation Results:")
print(simulation.get_metrics())
